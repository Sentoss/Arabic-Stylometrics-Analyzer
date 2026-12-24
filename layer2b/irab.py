"""Layer 2b: run the trained i'rab model (training/train_irab.py) on text.

    tagger = IrabTagger("models/irab_model")
    tagger.tag(["قال", "محمد", "هو", "ابن", "مالك"])
    -> [{"word", "role", "func", "rel", "target", "target_word", "hidden", "p_func",
         and, when the word has them, "conj", "part", "subj", "enc", "cm", "ptype", "clause"}, …]
    (conj: the و/ف prefix; part: another prefix; subj / enc: attached pronouns;
     cm: the case or mood the word carries (irab_v7 and earlier only: relegated to the
     مُعرِب spin-off on 8 Dec 2026); ptype: the kind of particle or relative;
     clause: the function of the clause that starts at this word. Models trained
     before these heads existed simply leave them out.)

target is the index of the linked word, or one of the محذوف slots ("محذوف خبر" …),
and is only given when rel is not "none". hidden (verbs only) is True when the
subject is a ضمير مستتر.

Corpus run (one .jsonl per chunk, one segment per line):
    python -m layer2b.irab MODEL_DIR CORPUS_DIR SAMPLE.tsv OUT_DIR [--analyzed analyzed_l2]
The words fed to the model are layer 1's restored spellings, with vowels removed,
cut into segments of at most 40 words at punctuation or before a connective.
"""
import argparse
import csv
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

try:
    from layer2b.prep_labels import relabel, relabel_tagged  # noqa: E402
except ImportError:
    from prep_labels import relabel, relabel_tagged  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "layer2"))
import small_model  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import morph_rules  # noqa: E402

N_SLOTS = 5
CLITICS = ("conj", "part", "subj", "enc", "cm", "ptype", "mn", "p2", "clause", "end")
VOWELS = re.compile(r"[ً-ْٰـ]")
STOP = set(".!?؟:;؛")
CONN = re.compile(r"^(ف|ثم$|و)")


def _torch_model(*args, **kw):
    """The full model (model.pt). PyTorch is imported only here: the released program runs
    the small copy without it (layer2/small_model.py)."""
    import torch
    import torch.nn as nn
    from transformers import AutoModel

    class _Model(nn.Module):
        """Same layout as IrabModel in training/train_irab.py, built from a config
        so that no download is needed at run time."""

        def __init__(self, enc_config, n_roles, n_funcs, n_rels, arc_dim=256, clitics=None):
            super().__init__()
            self.enc = AutoModel.from_config(enc_config)
            h = self.enc.config.hidden_size
            self.drop = nn.Dropout(0.0)
            self.role = nn.Linear(h, n_roles)
            self.func = nn.Linear(h, n_funcs)
            self.rel = nn.Linear(h, n_rels)
            self.hidden = nn.Linear(h, 2)
            self.dep = nn.Sequential(nn.Linear(h, arc_dim), nn.GELU())
            self.head = nn.Sequential(nn.Linear(h, arc_dim), nn.GELU())
            self.slots = nn.Parameter(torch.zeros(N_SLOTS, arc_dim))
            self.bil = nn.Parameter(torch.eye(arc_dim))
            self.clitic = nn.ModuleDict({k: nn.Linear(h, n) for k, n in (clitics or {}).items() if n})

        def forward(self, ids, att, first, wmask):
            hid = self.enc(input_ids=ids, attention_mask=att).last_hidden_state
            x = torch.gather(hid, 1, first.unsqueeze(-1).expand(-1, -1, hid.size(-1)))
            d, h = self.dep(x), self.head(x)
            cand = torch.cat([h, self.slots.unsqueeze(0).expand(h.size(0), -1, -1)], 1)
            arc = d @ self.bil @ cand.transpose(1, 2)
            cmask = torch.cat([wmask, torch.ones(wmask.size(0), N_SLOTS, dtype=torch.bool, device=wmask.device)], 1)
            W = wmask.size(1)
            self_mask = torch.eye(W, W + N_SLOTS, dtype=torch.bool, device=arc.device).unsqueeze(0)
            arc = arc.masked_fill(~cmask.unsqueeze(1) | self_mask, -1e4)
            out = {"role": self.role(x), "func": self.func(x), "rel": self.rel(x),
                   "hidden": self.hidden(x), "target": arc}
            for k, layer in self.clitic.items():
                out[k] = layer(x)
            return out

    return _Model(*args, **kw)


class IrabTagger:
    def __init__(self, model_dir, device=None, max_len=256, batch=16):
        d = Path(model_dir)
        if not (d / "model.pt").exists() and (d / "irab_model" / "model.pt").exists():
            d = d / "irab_model"            # the folder inside irab_model.zip
        cfg = json.load(open(d / "config.json", encoding="utf-8"))
        self.labels = cfg["labels"]
        L = self.labels
        self.clitics = [k for k in CLITICS if k in L]
        self.small = small_model.is_small(d)
        if self.small:
            self.tok = small_model.Tokenizer(d)
            self.model = small_model.SmallIrab(d, self.clitics)
        else:
            import torch
            from transformers import AutoTokenizer
            self.tok = AutoTokenizer.from_pretrained(d / "tokenizer")
            self.model = _torch_model(self._encoder_config(d, cfg["base"]), len(L["roles"]), len(L["funcs"]),
                                      len(L["rels"]), clitics={k: len(L[k]) for k in self.clitics})
            self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
            missing, unexpected = self.model.load_state_dict(torch.load(d / "model.pt", map_location="cpu"),
                                                             strict=False)
            if [k for k in missing if not k.startswith("enc.pooler")] or unexpected:
                raise RuntimeError(f"model.pt does not fit: missing {missing[:5]}, unexpected {unexpected[:5]}")
            self.model.to(self.device).eval()
        self.max_len, self.batch = max_len, batch
        self.slots = L.get("slots", ["محذوف"] * N_SLOTS)

    @staticmethod
    def _encoder_config(d, base):
        from transformers import AutoConfig
        enc_cfg_path = d / "encoder_config"
        if enc_cfg_path.exists():
            enc_cfg = AutoConfig.from_pretrained(enc_cfg_path)
        else:                                # first use: fetch once, keep beside the model
            enc_cfg = AutoConfig.from_pretrained(base)
            try:
                enc_cfg.save_pretrained(enc_cfg_path)
            except OSError:
                pass
        return enc_cfg

    def _probs(self, ids, att, first, wmask):
        """{head: probabilities} as numpy arrays, for one padded batch."""
        if self.small:
            return self.model(ids, att, first, wmask)
        import torch
        with torch.no_grad():
            o = self.model(*(torch.from_numpy(a).to(self.device) for a in (ids, att, first, wmask)))
        return {k: v.float().softmax(-1).cpu().numpy() for k, v in o.items()}

    def tag_many(self, segments, hints=None):
        """segments: list of word lists -> list of lists of per-word dicts.
        hints: the same shape, layer 2a's reading of each word (segments_from_tokens(…, hints=True));
        with them, 2b may not contradict what 2a is sure of (morph_rules.py)."""
        out = [None] * len(segments)
        order = sorted(range(len(segments)), key=lambda i: len(segments[i]))
        for b in range(0, len(order), self.batch):
            idx = order[b:b + self.batch]
            enc = [self._encode(segments[i]) for i in idx]
            L = max(len(e[0]) for e in enc); W = max(max(len(e[1]) for e in enc), 1)
            ids = np.full((len(enc), L), self.tok.pad_token_id, dtype=np.int64)
            att = np.zeros((len(enc), L), dtype=np.int64)
            first = np.zeros((len(enc), W), dtype=np.int64)
            wmask = np.zeros((len(enc), W), dtype=bool)
            for k, (x, f) in enumerate(enc):
                ids[k, :len(x)] = x
                att[k, :len(x)] = 1
                first[k, :len(f)] = f
                wmask[k, :len(f)] = True
            probs = self._probs(ids, att, first, wmask)
            for k, i in enumerate(idx):
                # models up to irab_v7 call both words of في الأرض «جار ومجرور»: rename
                out[i] = relabel_tagged(self._decode(segments[i], enc[k][1], probs, k, W,
                                                     hints[i] if hints else None))
        return out

    def tag(self, words):
        return self.tag_many([words])[0]

    def _encode(self, words):
        clean = [VOWELS.sub("", w) or w for w in words]
        if self.small:
            return self.tok.encode(clean, self.max_len)
        e = self.tok(clean, is_split_into_words=True, truncation=True, max_length=self.max_len)
        wid = e.word_ids()
        first = [i for i, w in enumerate(wid) if w is not None and (i == 0 or wid[i - 1] != w)]
        return e["input_ids"], first

    def _decode(self, words, first, P, k, W, hints=None):
        L = self.labels
        n = len(first)
        res = []
        for i, w in enumerate(words):
            if i >= n:                       # cut off by max_len
                res.append({"word": w})
                continue
            fi = P["func"][k, i].argmax()
            fp = P["func"][k, i][fi]
            rel = L["rels"][int(P["rel"][k, i].argmax())]
            r = {"word": w, "role": L["roles"][int(P["role"][k, i].argmax())],
                 "func": L["funcs"][int(fi)], "p_func": round(float(fp), 3), "rel": rel,
                 "target": None, "target_word": None, "hidden": None}
            if rel != "none":
                arc = P["target"][k, i].copy()
                arc[n:W] = 0                 # padding columns
                t = int(arc.argmax())
                if t < n:
                    r["target"], r["target_word"] = t, words[t]
                else:
                    r["target"] = r["target_word"] = self.slots[t - W]
            if r["func"] in ("فعل ماض", "فعل مضارع", "فعل أمر"):
                r["hidden"] = bool(P["hidden"][k, i].argmax())
            for c in self.clitics:           # attached pieces: "none" when the word has none
                lab = L[c][int(P[c][k, i].argmax())]
                if lab != "none":
                    r[c] = lab
            if hints:
                morph_rules.apply(r, hints[i], bool(P["hidden"][k, i].argmax()))
            res.append(r)
        return res


def segments_from_tokens(tokens, maxw=40, hints=False, positions=False):
    """Cut a chunk's layer-1 tokens into model-sized segments (hints=True: also 2a's reading
    of each word, in the same shape, for tag_many; positions=True: and each word's place in tokens)."""
    segs, cur = [], []
    for i, t in enumerate(tokens):
        if t["status"] == "not_word":
            if (t["raw"] in STOP or t["raw"] == "*" or (t["raw"] == "،" and len(cur) >= 20)) and cur:
                segs.append(cur); cur = []
            continue
        w = VOWELS.sub("", t["restored"] or t["raw"])
        if not re.fullmatch(r"[ء-ي]+", w):
            continue
        cur.append((w, {"pos": t.get("pos") or "", "morph": t.get("morph") or ""}, i))
        if len(cur) >= maxw:
            cut = max((k for k in range(maxw // 2, maxw) if CONN.match(cur[k][0]) and len(cur[k][0]) > 2), default=maxw)
            segs.append(cur[:cut]); cur = cur[cut:]
    if cur:
        segs.append(cur)
    segs = [s for s in segs if len(s) >= 2]
    out = tuple([[x[k] for x in s] for s in segs] for k in (0, 1, 2)[:1 + hints + positions])
    return out if hints else out[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("corpus"); ap.add_argument("sample"); ap.add_argument("out")
    ap.add_argument("--analyzed", default="analyzed_l2")
    ap.add_argument("--worker", default="0/1")
    ap.add_argument("--max-chunks", type=int, default=0)
    a = ap.parse_args()
    tagger = IrabTagger(a.model)
    root, out = Path(a.corpus), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(a.sample, encoding="utf-8"), delimiter="\t"))
    k, n = map(int, a.worker.split("/"))
    todo = [r for r in rows[k::n] if not (out / f"{r['chunk_id']}.jsonl").exists()
            and (root / a.analyzed / f"{r['chunk_id']}.tsv").exists()]
    if a.max_chunks:
        todo = todo[:a.max_chunks]
    print(f"{len(todo)} chunks to tag", flush=True)
    t0, words = time.time(), 0
    for i, r in enumerate(todo, 1):
        toks = list(csv.DictReader(open(root / a.analyzed / f"{r['chunk_id']}.tsv", encoding="utf-8"), delimiter="\t"))
        segs, hints = segments_from_tokens(toks, hints=True)
        tagged = tagger.tag_many(segs, hints)
        tmp = out / f"{r['chunk_id']}.jsonl.part"
        with open(tmp, "w", encoding="utf-8") as f:
            for s in tagged:
                f.write(json.dumps(s, ensure_ascii=False) + "\n")
        tmp.rename(out / f"{r['chunk_id']}.jsonl")
        words += sum(len(s) for s in segs)
        print(f"{i}/{len(todo)} chunks, {words / (time.time() - t0):.0f} words/s", flush=True)


if __name__ == "__main__":
    sys.exit(main())

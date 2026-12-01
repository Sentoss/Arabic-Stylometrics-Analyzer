"""Turn the layer 2 labels into a training set for the morphology model (2a).

Input: labels_{train,val,test}.tsv from build_labels.py.
Output (OUT_DIR):
  {train,val,test}.jsonl.gz  one segment per line:
      {"w": [bare words], "t": [ [[allowed value ids] per feature] | null ]}
      (features in the order of FEATS; value ids index labels.json)
      A word's allowed values are the union over its surviving readings, so a
      tie is "any of these is right" (partial-label training). Words without a
      label (no_match, oov) get null and are ignored by the loss, but stay in
      the input as context.
  labels.json  the value vocabulary of every feature.

The input words are bare (no diacritics): the model must learn to read
unvowelled Classical text, as it will meet it in the corpus.

usage: python layer2/make_dataset.py LABELS_DIR OUT_DIR [--max-words 100]
"""
import argparse
import gzip
import json
import zlib
from collections import Counter, defaultdict
from pathlib import Path

FEATS = ["pos", "prc3", "prc2", "prc1", "prc0", "per", "asp", "vox", "mod", "gen", "num", "stt", "cas", "enc0"]
LABELED = {"unique", "case_tie", "tie"}


def parse_option(opt):
    lex, pos, feats = opt.split("~")[:3]
    d = {"pos": pos}
    for kv in feats.split("|"):
        k, v = kv.split(":", 1)
        if k != "pos":
            d[k] = v
    return d


def sentences(path):
    cur, sid = [], None
    with open(path, encoding="utf-8") as f:
        next(f)
        for line in f:
            line = line.rstrip("\n")
            if not line:
                if cur:
                    yield cur
                cur = []
                continue
            r = line.split("\t")
            if len(r) < 12:
                r += [""] * (12 - len(r))
            cur.append(r)
    if cur:
        yield cur


PATTERN = "pattern"          # 2a's pattern head (stem وزن); see stem_pattern.py
MIN_PATTERN = 20             # rarer patterns are grouped as "other"


def pattern_of(opt):
    p = opt.split("~")
    return p[3] if len(p) > 3 and p[3] else None


def test_lemma(lex):
    """About 1 lemma in 10, by hash: their patterns are hidden in training, so the
    pattern head can be tested on lemmas it has never been taught."""
    return zlib.crc32(lex.encode("utf-8")) % 10 == 0


def pattern_vocab(path):
    c = Counter()
    for sent in sentences(path):
        for r in sent:
            if r[4] in LABELED and r[11]:
                for p in {pattern_of(o) for o in r[11].split(";")} - {None}:
                    c[p] += 1
    keep = sorted(p for p, n in c.items() if n >= MIN_PATTERN)
    return keep + ["other"]


def first_pass(paths):
    vocab = defaultdict(set)
    for path in paths:
        for sent in sentences(path):
            for r in sent:
                if r[4] in LABELED and r[11]:
                    for opt in r[11].split(";"):
                        for k, v in parse_option(opt).items():
                            if k in FEATS:
                                vocab[k].add(v)
    return {k: sorted(vocab[k]) for k in FEATS}


def convert(path, out, vocab, max_words, hide_test_lemmas=False, only_test_lemmas=False):
    """hide_test_lemmas: no pattern label for test lemmas (train, val);
    only_test_lemmas: a pattern label only for test lemmas (test_unseen)."""
    idx = {k: {v: i for i, v in enumerate(vocab[k])} for k in FEATS}
    pidx = {v: i for i, v in enumerate(vocab.get(PATTERN, []))}
    n_seg = n_w = n_lab = 0
    with gzip.open(out, "wt", encoding="utf-8") as o:
        for sent in sentences(path):
            words, targets = [], []
            for r in sent:
                bare, status, options = r[3], r[4], r[11]
                words.append(bare)
                if status in LABELED and options:
                    allowed = defaultdict(set)
                    for opt in options.split(";"):
                        for k, v in parse_option(opt).items():
                            if k in FEATS:
                                if v in idx[k]:
                                    allowed[k].add(idx[k][v])
                    t = [sorted(allowed[k]) for k in FEATS]
                    if pidx:
                        opts = options.split(";")
                        is_test = any(test_lemma(op.split("~")[0]) for op in opts)
                        pats = set()
                        if not (hide_test_lemmas and is_test) and not (only_test_lemmas and not is_test):
                            for op in opts:
                                p = pattern_of(op)
                                if p is not None:
                                    pats.add(pidx.get(p, pidx["other"]))
                        t.append(sorted(pats))
                    targets.append(t)
                    n_lab += 1
                else:
                    targets.append(None)
            for s in range(0, len(words), max_words):
                o.write(json.dumps({"w": words[s:s + max_words], "t": targets[s:s + max_words]},
                                   ensure_ascii=False, separators=(",", ":")) + "\n")
                n_seg += 1
            n_w += len(words)
    return n_seg, n_w, n_lab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--max-words", type=int, default=100)
    ap.add_argument("--patterns", action="store_true",
                    help="add the pattern head's labels (needs labels built with stem patterns in the options)")
    ap.add_argument("--no-hide", action="store_true",
                    help="with --patterns: teach every lemma's pattern (the model for use); the default hides "
                         "~1 lemma in 10 so that test_unseen can measure unseen lemmas")
    ap.add_argument("--vocab", default="", help="reuse this labels.json (keeps value ids, e.g. to continue training)")
    a = ap.parse_args()
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = {s: Path(a.labels_dir) / f"labels_{s}.tsv" for s in ("train", "val", "test")}
    vocab = json.load(open(a.vocab, encoding="utf-8"))["values"] if a.vocab else first_pass(paths.values())
    vocab = {k: vocab[k] for k in FEATS}
    feats = list(FEATS)
    if a.patterns:
        vocab[PATTERN] = pattern_vocab(paths["train"])
        feats.append(PATTERN)
    for split, path in paths.items():
        n_seg, n_w, n_lab = convert(path, out / f"{split}.jsonl.gz", vocab, a.max_words,
                                    hide_test_lemmas=a.patterns and not a.no_hide and split != "test")
        print(f"{split}: {n_seg} segments, {n_w} words, {n_lab} labelled ({n_lab / n_w:.1%})")
    if a.patterns:
        convert(paths["test"], out / "test_unseen.jsonl.gz", vocab, a.max_words, only_test_lemmas=True)
    json.dump({"features": feats, "values": vocab, "aux": [PATTERN] if a.patterns else []},
              open(out / "labels.json", "w"), ensure_ascii=False, indent=1)
    print({k: len(vocab[k]) for k in feats})


if __name__ == "__main__":
    main()

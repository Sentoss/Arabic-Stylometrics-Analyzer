"""Choose sentences for the iʿrāb annotation site (pilot: 500).

Source: the stylometry corpus (authorial chunks of OpenITI texts listed in
sample_syn.tsv); one line of a chunk is one paragraph. Sentences are cut at
sentence-final marks, 6-30 words, without editorial markers. Each keeps its
context: the whole paragraph if it has at most CONTEXT_MAX words, otherwise the
sentence before and the sentence after.

Choice (as for batch 1, tools/select_annotation.py): round-robin over the
constructions the iʿrāb model gets wrong (trigger words, weak functions) and
over sentences it is unsure of; at most --per-author sentences per author and
30% per genre; batch-1 sentences are left out. About 1 sentence in 10 (by hash
of its text) is kept for testing only.

Each sentence comes pre-filled in the shared label scheme (the batch-1 page):
2b (iʿrāb model) gives the function, link, clause, particle type…; 2a gives the
attached pieces (و/ف، ب/ل/ك، the subject and object pronouns, the fused ما/لا/مَن).

usage: python tools/select_site.py IRAB_MODEL CORPUS_DIR OUT.json [--n 500]
"""
import argparse
import collections
import csv
import json
import random
import re
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "layer2", ROOT / "layer2b"):
    sys.path.insert(0, str(p))
from layer2b.irab import IrabTagger  # noqa: E402
from layer2b.make_dataset import collapse, PARTICLE_AS_FUNC, NO_POSITION, PARTICLE_TYPES  # noqa: E402
from select_annotation import TRIGGERS, WEAK  # noqa: E402

CONTEXT_MAX = 120
STOP = re.compile(r"(?<=[.؟!?])\s+")
ARABIC = re.compile(r"[ء-ي]+")
BAD = re.compile(r"[<>#|A-Za-z0-9٠-٩\[\]{}]")
VOWELS = re.compile(r"[ً-ْٰـ]")
ACC_FORM = {'كأن': 'تشبيه', 'لكن': 'استدراك', 'ليت': 'تمنٍّ', 'لعل': 'ترجٍّ', 'إن': 'توكيد', 'أن': 'توكيد', 'ان': 'توكيد'}
KANA = set('كان يكون تكون يكن تكن نكون أكون كانوا كانت كنت كنا ليس ليست لست أصبح أمسى أضحى ظل بات صار زال يزال تزال برح فتئ انفك دام'.split())
KADA = {'كاد': 'مقاربة', 'يكاد': 'مقاربة', 'أوشك': 'مقاربة', 'عسى': 'رجاء', 'طفق': 'شروع', 'أخذ': 'شروع', 'جعل': 'شروع'}
CM = {'none': 'مبني', 'رفع': 'رفع', 'نصب': 'نصب', 'جر': 'جر', 'مضارع مرفوع': 'رفع', 'مضارع منصوب': 'نصب', 'مضارع مجزوم': 'جزم'}
PRON = {"1s": "ي", "1p": "نا", "2ms": "كَ", "2fs": "كِ", "2d": "كما", "2mp": "كم", "2fp": "كن",
        "3ms": "ه", "3fs": "ها", "3d": "هما", "3mp": "هم", "3fp": "هن"}
PART = {"bi_prep": "ب", "li_prep": "ل", "ka_prep": "ك", "la_emph": "ل", "la_rc": "ل", "sa_fut": "س",
        "li_jus": "ل", ">a_ques": "أ", "wa_prep": "و", "bi_part": "ب"}


def test_split(words):
    return zlib.crc32(" ".join(words).encode("utf-8")) % 10 == 0


def words_of(text):
    return [w for w in (VOWELS.sub("", t) for t in text.split()) for w in ARABIC.findall(w)]


def clip(text, n, keep_end):
    """At most n words of a context sentence, cut on the side away from the target."""
    t = text.split()
    if len(t) <= n:
        return text.strip()
    return ("… " + " ".join(t[-n:])) if keep_end else (" ".join(t[:n]) + " …")


def context(lines, li, k):
    """Context for sentence k of line li (lines: a chunk's paragraphs, each a list
    of sentences). The whole paragraph if it holds more than the sentence and has
    at most CONTEXT_MAX words; otherwise the sentence before and the sentence after,
    taken from the neighbouring paragraphs when the sentence opens or closes its own
    (fixed 3 Dec 2026: one-sentence paragraphs used to get no context at all)."""
    sents = lines[li]
    line = " ".join(sents)
    if len(sents) > 1 and len(words_of(line)) <= CONTEXT_MAX:
        return {"before": "", "para": line, "after": ""}
    before = sents[k - 1] if k else next((lines[j][-1] for j in range(li - 1, -1, -1) if lines[j]), "")
    after = sents[k + 1] if k + 1 < len(sents) else next((lines[j][0] for j in range(li + 1, len(lines)) if lines[j]), "")
    return {"before": clip(before, 60, True), "para": sents[k], "after": clip(after, 60, False)}


def chunk_lines(path):
    lines = []
    for line in open(path, encoding="utf-8"):
        line = line.strip().rstrip("*").strip()
        if line:
            lines.append([x for x in STOP.split(line) if x.strip()])
    return lines


def pool_from(corpus, sample, skip):
    meta = list(csv.DictReader(open(corpus / sample, encoding="utf-8"), delimiter="\t"))
    pool = []
    for m in meta:
        p = corpus / m["path"]
        if not p.exists():
            continue
        lines = chunk_lines(p)
        for li, sents in enumerate(lines):
            for k, s in enumerate(sents):
                if BAD.search(s) or not re.search(r"[.؟!?]\s*$", s):
                    continue
                w = words_of(s)
                if not 6 <= len(w) <= 30 or tuple(w) in skip:
                    continue
                pool.append({"chunk": m["chunk_id"], "book": m["book"], "author": m["author"],
                             "genre": m["genre"], "w": w, "text": s.strip(), "ctx": context(lines, li, k)})
    return pool


def fill(words, res):
    """2b's output -> the batch-1 page's fields (same mapping as annot_page/refresh.py)."""
    nasikh_verb_args = any(collapse(r.get('func')) in ('اسم فعل ناسخ', 'خبر فعل ناسخ') or r.get('subj') == 'اسم كان'
                           for r in res)
    out = []
    for i, r in enumerate(res):
        f = r.get('func')
        f = NO_POSITION if f in PARTICLE_AS_FUNC else collapse(f)
        pt = r.get('ptype', 'none')
        b = words[i][1:] if len(words[i]) > 3 and words[i][0] in 'وف' else words[i]
        mn = r.get('mn', '') if r.get('mn', 'none') != 'none' else ''
        if pt == 'حرف ناسخ' and not mn:
            mn = next((v for k, v in ACC_FORM.items() if b.startswith(k)), '')
        if nasikh_verb_args and (b in KANA or b in KADA) and f in ('فعل ماض', 'فعل مضارع', 'فعل أمر'):
            pt, mn = 'فعل ناسخ', KADA.get(b, 'كان وأخواتها')
        if pt in PARTICLE_TYPES:
            f = NO_POSITION
        t = r.get('target')
        out.append({'f': f, 'p': r.get('p_func'), 'r': r.get('rel', 'none'),
                    't': t if isinstance(t, int) or t is None else t, 'h': r.get('hidden'),
                    'conj': r.get('conj', 'none'), 'part': r.get('part', 'none'),
                    'subj': {'اسم كان': 'اسم فعل ناسخ'}.get(r.get('subj', 'none'), r.get('subj', 'none')),
                    'enc': collapse(r.get('enc', 'none')), 'p2': r.get('p2', 'none') or 'none',
                    'pt': pt, 'mn': mn, 'cm': CM.get(r.get('cm', 'none'), ''), 'cl': collapse(r.get('clause', 'none'))})
    return out


def pieces(dis, words):
    """2a's reading of each word -> which attached pieces it has (shown to the annotator)."""
    res = dis.disambiguate(words)
    out = []
    for dw in res:
        a = dw.analyses[0].analysis if dw.analyses else {}
        pc = {}
        if a.get("prc2") in ("wa_conj", "fa_conj", "wa_sub", "fa_sub", "wa_part", "fa_rc", "fa_conn"):
            pc["conj"] = "و" if a["prc2"].startswith("wa") else "ف"
        if a.get("prc1") in PART:
            pc["part"] = PART[a["prc1"]]
        if a.get("prc3") == ">a_ques":
            pc["part"] = "أ"
        e = str(a.get("enc0", "0"))
        if e.startswith(("mA_", "lA_", "man_", "ma_")):
            pc["p2"] = "ما/لا" if not e.startswith("man") else "مَن"
        elif e not in ("0", "na", "None"):
            pc["enc"] = PRON.get(e.split("_")[0], "ضمير")
        if a.get("pos") == "verb":
            per, num, gen, asp = (str(a.get(k)) for k in ("per", "num", "gen", "asp"))
            if (asp == "p" and (per in ("1", "2") or num in ("d", "p"))) or \
               (asp in ("i", "c") and (num in ("d", "p") or (per == "2" and gen == "f"))):
                pc["subj"] = "ضمير متصل"
        out.append(pc)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("corpus"); ap.add_argument("out")
    ap.add_argument("--sample", default="sample_syn.tsv")
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--pool", type=int, default=6000)
    ap.add_argument("--per-author", type=int, default=30)
    ap.add_argument("--skip", default="/home/claude/annot_page/data_v1.json", help="batch-1 sentences to leave out")
    ap.add_argument("--morph", default=str(ROOT / "models" / "morph_model"))
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    skip = set()
    if a.skip and Path(a.skip).exists():
        skip = {tuple(s["w"]) for s in json.load(open(a.skip, encoding="utf-8"))["s"]}
    trig = {k: re.compile(v) for k, v in TRIGGERS.items()}
    pool = pool_from(Path(a.corpus), a.sample, skip)
    seen, uniq = set(), []
    for p in pool:
        if tuple(p["w"]) not in seen:
            seen.add(tuple(p["w"])); uniq.append(p)
    pool = uniq
    for p in pool:
        p["triggers"] = sorted({k for k, r in trig.items() for x in p["w"] if r.match(x)})
    rnd.shuffle(pool)
    with_t = [p for p in pool if p["triggers"]]
    without = [p for p in pool if not p["triggers"]]
    pool = with_t[: int(a.pool * 0.7)] + without[: a.pool - min(len(with_t), int(a.pool * 0.7))]
    print(f"pool: {len(pool)} sentences ({len(with_t)} with a trigger word)", flush=True)

    tagger = IrabTagger(a.model)
    tagged = tagger.tag_many([p["w"] for p in pool])
    for p, t in zip(pool, tagged):
        p["model"] = t
        p["weak"] = sorted({w["func"] for w in t if w.get("func") in WEAK})
        p["unsure"] = sum(1 for w in t if w.get("p_func", 1) < 0.6)

    groups = collections.defaultdict(list)
    for i, p in enumerate(pool):
        for k in p["triggers"] + ["weak:" + w for w in p["weak"]]:
            groups[k].append(i)
        if p["unsure"] >= 2:
            groups["unsure"].append(i)
        groups["any"].append(i)
    for k in groups:
        groups[k].sort(key=lambda i: -pool[i]["unsure"])
    chosen, per_author, per_genre = [], collections.Counter(), collections.Counter()
    genre_cap = int(a.n * 0.3)
    keys = sorted(groups, key=lambda k: len(groups[k]))
    while len(chosen) < a.n and any(groups[k] for k in keys):
        for k in keys:
            while groups[k]:
                i = groups[k].pop(0)
                p = pool[i]
                if i in chosen or per_author[p["author"]] >= a.per_author or per_genre[p["genre"]] >= genre_cap:
                    continue
                chosen.append(i); per_author[p["author"]] += 1; per_genre[p["genre"]] += 1
                p["reason"] = k
                break
            if len(chosen) >= a.n:
                break

    sys.path.insert(0, str(ROOT / "layer2"))
    from camel_tools.morphology.analyzer import Analyzer
    from layer2.lane.lexicon_db import STEMS, lane_db
    from layer2.supplement import ClassicalAnalyzer
    from layer2.disambiguator import ClassicalDisambiguator
    dis = ClassicalDisambiguator(a.morph)
    dis._analyzer = ClassicalAnalyzer(analyzer=Analyzer(lane_db(stems=STEMS), backoff="ADD_PROP"),
                                      keep_backoff=True, mode="text")
    dis.ignore = ("cas", "mod")

    out = []
    for n, i in enumerate(chosen):
        p = pool[i]
        m = fill(p["w"], p["model"])
        focus = [j for j, x in enumerate(p["w"]) if any(trig[k].match(x) for k in p["triggers"])][:2]
        unsure = sorted((j for j, w in enumerate(p["model"]) if w.get("p_func", 1) < 0.6 and j not in focus),
                        key=lambda j: p["model"][j]["p_func"])
        focus = sorted((focus + unsure)[:3])
        out.append({"id": f"s{n + 1:03d}", "book": p["book"], "author": p["author"], "genre": p["genre"],
                    "reason": p["reason"], "split": "test" if test_split(p["w"]) else "train",
                    "text": p["text"], "w": p["w"], "ctx": p["ctx"], "focus": focus,
                    "pc": pieces(dis, p["w"]), "m": m})
        if n % 100 == 0:
            print(f"{n} sentences filled", flush=True)
    rnd.shuffle(out)
    for n, s in enumerate(out):                 # ids in page order
        s["id"] = f"s{n + 1:03d}"
    json.dump({"sentences": out}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"chosen": len(out), "test": sum(s["split"] == "test" for s in out),
                      "reasons": collections.Counter(s["reason"] for s in out).most_common(),
                      "genres": collections.Counter(s["genre"] for s in out),
                      "authors": len({s["author"] for s in out}),
                      "with paragraph": sum(bool(s["ctx"]["para"] != s["text"]) for s in out)},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

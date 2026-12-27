"""The wazn of a word's stem, without its inflection, and a test of it.

`pattern` (features.core_pattern) is the wazn of the whole word without clitics,
so it keeps person, number and gender affixes: كَتَبْتُ, كَتَبُوا and كَتَبَ are three
awzan, يَكْتُبُ and نَكْتُبُ two. Here each analysed word is matched back to its CAMeL
reading (same pattern and lemma), and the wazn is taken from that reading's stem
(layer2.stem_pattern): كَتَبَ / كَتَبْتُ / كَتَبُوا → 1َ2َ3, يَكْتُبُ / نَكْتُبُ → 1ْ2ُ3,
قُلْتُ → 1ُ3. With --traditional (TRADITIONAL) the stem is weighed the grammarians' way
from 2a's full-root table (layer2.wazn): قالَ / قُلْتُ → فَعَل / فُل, يَقُول → فْعُل (the stem,
without the prefix), شَدَّ → فَعَل; a word whose root the table leaves open gets no wazn.
For nouns the feminine ending is kept as a mark (مُكاتَبَة, مُكاتَبات → مُ1ا2َ3ة), the
dual and sound plural endings go; broken plurals keep their own wazn (رِجال).

Left out of every wazn family here: proper nouns, the word الله, and (for the
counts over lemmas) awzan with fewer than MIN_LEMMAS distinct lemmas in the sample.

Families compared (same test as wazn_types: 19 authors, leave-one-book-out):
  pattern   current wazn per word
  stem      stem wazn per word
  stype     stem wazn over distinct lemmas (each wazn's share of the chunk's
            distinct lemma-wazn pairs; the fairer version of ptype)
  ptype     the 7 Dec version, for reference

usage: python -m stylometry.stem_wazn --bench DIR:SAMPLE:ANALYZED --cmp DIR:SAMPLE:ANALYZED --out DIR
"""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from layer2.stem_pattern import stem_pattern
from stylometry import compare
from stylometry.features import read_tokens, chunk_features, core_pattern, bare, CLOSED_POS, UNWEIGHED
from stylometry.methods import Families
from stylometry.wazn_types import mcnemar, COMPARISONS, attribution as _unused  # noqa: F401
from stylometry import wazn_types as WT

MIN_LEMMAS = 5
# the ة written ت before a dual ending or a pronoun suffix: مَسْأَلَتِكَ، رِسالَتِهِ، ثَنِيَّتاهُ، اللُّغَتَيْنِ
FEM_T = re.compile("ت(ا|ي)?ن?(ي|ك|كما|كم|كن|ه|ها|هما|هم|هن|نا)?$")
TRADITIONAL = False
# with TRADITIONAL: write the imperfect with its prefix, always ي (يَقُول, نَقُول, أَقُول → يَفْعُل;
# يُكْرِم → يُفْعِل), as the grammarians do; without it يَفْعِل and يُفْعِل share the stem فْعِل
IMPERFECT_PREFIX = False
MARKS = re.compile(r"[ً-ْٰـ]")
_an = None


def analyzer():
    global _an
    if _an is None:
        from camel_tools.morphology.database import MorphologyDB
        from camel_tools.morphology.analyzer import Analyzer
        _an = Analyzer(MorphologyDB.builtin_db("calima-msa-r13"), backoff="NONE")
    return _an


_can = None
STEM_TAGS = ("PV", "IV", "CV", "NOUN", "ADJ", "ADV", "VERB", "PRON", "NUM", "FOREIGN", "ABBREV")


def classical_analyzer():
    """The pipeline's own dictionary (CAMeL + the Classical supplement + Lane/Arramooz), so
    the token's chosen reading, passives and variants included, can be found again."""
    global _can
    if _can is None:
        from camel_tools.morphology.analyzer import Analyzer
        from layer2.lane.lexicon_db import STEMS, lane_db
        from layer2.supplement import ClassicalAnalyzer
        _can = ClassicalAnalyzer(analyzer=Analyzer(lane_db(stems=STEMS), backoff="NONE"), mode="text")
    return _can


def same_vowels(a, b):
    """Two vowelled words are the same reading: final vowel, sukun, ٱ and the fatha before
    alif left aside."""
    def n(s):
        s = (s or "").replace("ٱ", "ا").replace("\u0652", "")
        s = re.sub("\u064e(?=[اى])", "", s)
        return re.sub("[\u064b-\u0650]+$", "", s)
    return n(a) == n(b)


def own_stem(a):
    """The reading's stem cut out of its own vowelled form by the affixes of its segmentation
    (the supplement's variants keep their base reading's `stem`; 8 Dec audit)."""
    segs = [s.rsplit("/", 1) for s in (a.get("bw") or "").split("+") if "/" in s]
    k = next((i for i, (_, tag) in enumerate(segs) if tag.split("_")[0] in STEM_TAGS), None)
    if k is None:
        return a.get("stem")
    txt = lambda ss: "".join(x for x, _ in ss if x != "(null)")
    pre, suf, d = txt(segs[:k]), txt(segs[k + 1:]), a.get("diac", "")
    if d.startswith(pre) and (not suf or d.endswith(suf)) and len(d) > len(pre) + len(suf):
        return d[len(pre):len(d) - len(suf)] if suf else d[len(pre):]
    return segs[k][0] if segs[k][0] != "(null)" else a.get("stem")


def imperfect_prefix(a):
    """يَ or يُ for an imperfect reading, by the vowel before its stem; "" for anything else."""
    if a.get("asp") != "i" or not a.get("pos", "").startswith("verb"):
        return ""
    segs = [s.rsplit("/", 1) for s in (a.get("bw") or "").split("+") if "/" in s]
    k = next((i for i, (_, tag) in enumerate(segs) if tag.split("_")[0] in STEM_TAGS), None)
    if k is None:
        return ""
    pre = "".join(x for x, _ in segs[:k] if x != "(null)")
    d = a.get("diac", "")
    # the reading's own vowel (a passive made by the supplement keeps its base's segmentation)
    src = d if MARKS.sub("", d).startswith(MARKS.sub("", pre)) else pre
    n = len(MARKS.sub("", pre))
    m = re.match("(?:[^\u064b-\u0652][\u064b-\u0652\u0670]*){%d}" % n, src) if n else None
    v = re.search("[\u064e\u064f\u0650]$", m.group()) if m else None
    return "ي" + v.group() if v else ""


def endless(p):
    """A pattern without its final short vowel or tanwin (chosen apart from the reading)."""
    return re.sub("[ًٌٍَُِْ]+$", "", p or "")


def dotted(root):
    """CAMeL writes some roots without dots (بعض for ب.ع.ض): add them for 3-4 letters."""
    if "." in (root or ""):
        return root
    if root and 3 <= len(root) <= 4 and re.fullmatch("[ء-ي]+", root):
        return ".".join(root)
    return ""


def stem_wazn_of(tok, cache):
    """Stem wazn for one analysed token, or None if no CAMeL reading matches.
    A reading matches on the pattern (without the final vowel) and the lemma; if
    none does, readings that match on the pattern alone are used when they all
    give the same stem wazn (CAMeL lists some readings under a wrong lemma, e.g.
    رَأَيْتُ under راوَنْد)."""
    # the part of speech too: رَدَّ is فَعَل as a verb and فَعْل as a noun, with the same vowels and lemma
    key = (tok["diac"], tok["lemma"], tok["pattern"], tok.get("root", ""), tok.get("pos", ""))
    if key in cache:
        return cache[key]
    lem = MARKS.sub("", tok["lemma"] or "")
    want = endless(tok["pattern"])
    last = max(m.start() for m in re.finditer(r"\d", tok["pattern"]))
    fem = "ة" in tok["pattern"][last + 1:] or "ات" in tok["pattern"][last + 1:]
    if TRADITIONAL and FEM_T.search(MARKS.sub("", tok["pattern"][last + 1:])) \
            and tok.get("pos", "").startswith(("noun", "adj")):
        fem = True      # ثَنِيَّتاهُ, مُصِيبَتِي: the ة written ت before a suffix

    def wazn(a):
        if TRADITIONAL:
            from layer2.wazn import weigh_reading
            # the token's own lemma first: CAMeL lists some readings under a wrong lemma
            # (رَأَى under راوَنْد)
            sp = None
            tries = [(a.get("lex", ""), a.get("root", ""))]
            if dotted(a.get("root", "")) == dotted(tok.get("root", "")):
                tries.insert(0, (tok["lemma"], tok.get("root", "")))    # same root, maybe a wrong lemma
            for lex, root in tries:
                sp = weigh_reading(a.get("stem", ""), lex, a.get("pos", ""), dotted(root),
                                   asp=a.get("asp", ""), vox=a.get("vox", ""), stem=True)
                if sp:
                    break
            if not sp or sp == "-":
                return None
            if fem and a.get("pos", "").startswith(("noun", "adj")):
                sp += "ة"
            return (imperfect_prefix(a) + sp) if IMPERFECT_PREFIX else sp
        sp = stem_pattern(a.get("stem", ""), dotted(a.get("root", "")) or dotted(tok.get("root", "")))
        if not sp or sp == "-":
            return None
        if fem and a.get("pos", "").startswith(("noun", "adj")):
            sp += "ة"
        return sp

    out = None
    if TRADITIONAL and tok.get("raw"):
        # the token's own reading, found by its vowels in the pipeline's dictionary
        cands = [a for a in classical_analyzer().analyze(MARKS.sub("", tok["raw"]))
                 if same_vowels(a.get("diac"), tok["diac"])]
        # the token's part of speech and lemma first (فَحَلَّهُ verb or noun, غَثٌّ / غَثَّ)
        # (then the longest stem: تُعْطِي, يَدْعُونِي are 3rd person more often than 2FS / 3MP)
        cands.sort(key=lambda a: (a.get("pos") != tok.get("pos"),
                                  MARKS.sub("", re.sub(r"_\d+$", "", a.get("lex", ""))) != lem,
                                  -len(own_stem(a) or "")))
        for a in cands:
            if True:
                w = wazn(dict(a, stem=own_stem(a)))
                if w:
                    cache[key] = w
                    return w
    for word in (tok["diac"], tok["raw"]):
        if not word:
            continue
        same = [a for a in analyzer().analyze(word) if endless(a.get("pattern", "")) == want]
        if TRADITIONAL:   # the longest stem first: تَغْلِي is 3FS (stem غْلِي) more often than 2FS (غْل + ِي)
            same.sort(key=lambda a: -len(a.get("stem", "")))
        exact = [w for w in (wazn(a) for a in same
                             if re.sub(r"_\d+$", "", MARKS.sub("", a.get("lex", ""))) == lem) if w]
        if exact:
            out = exact[0]
            break
        loose = {w for w in (wazn(a) for a in same) if w}
        if len(loose) == 1:
            out = loose.pop()
            break
    cache[key] = out
    return out


def features(tokens, text, cache, stats):
    f = chunk_features(tokens, text)
    f["stem"] = Counter()
    pairs = set()
    for t in tokens:
        surf = bare(t["restored"])
        lem = bare(t["lemma"]) if t["lemma"] else surf
        pos = t["pos"] or "UNK"
        if not core_pattern(t["pattern"], t.get("root", "")) or pos in CLOSED_POS or lem in UNWEIGHED:
            continue
        if pos == "noun_prop" or lem == "الله":
            continue
        sw = stem_wazn_of(t, cache)
        stats["words"] += 1
        if sw is None:
            stats["no_reading"] += 1
            continue
        k = pos[:4] + ":" + sw
        f["stem"][k] += 1
        pairs.add((k, lem))
    f["stype_pairs"] = pairs
    return f


def load(data_dir, sample, analyzed, cache, stats):
    root = Path(data_dir)
    rows = list(csv.DictReader(open(root / sample, encoding="utf-8"), delimiter="\t"))
    metas, feats = [], []
    for r in rows:
        p = root / analyzed / f"{r['chunk_id']}.tsv"
        if not p.exists():
            continue
        text = (root / r["path"]).read_text(encoding="utf-8") if r.get("path") else ""
        metas.append(r)
        feats.append(features(read_tokens(p), text, cache, stats))
    # stype: only awzan with at least MIN_LEMMAS distinct lemmas in the sample (no labels used)
    lem_per = defaultdict(set)
    for f in feats:
        for k, l in f["stype_pairs"]:
            lem_per[k].add(l)
    keep = {k for k, s in lem_per.items() if len(s) >= MIN_LEMMAS}
    for f in feats:
        f["stype"] = Counter(k for k, _ in f.pop("stype_pairs") if k in keep)
    return metas, feats, len(keep), len(lem_per)


CONFIGS = {
    "lemmas (300)": [("lemma", 300)],
    "pattern per word (200)": [("pattern", 200)],
    "stem wazn per word (200)": [("stem", 200)],
    "stem wazn over lemmas (200)": [("stype", 200)],
    "old awzan over lemmas (200)": [("ptype", 200)],
    "lemmas + pattern": [("lemma", 300), ("pattern", 200)],
    "lemmas + stem wazn": [("lemma", 300), ("stem", 200)],
    "lemmas + stem wazn over lemmas": [("lemma", 300), ("stype", 200)],
    "combined, pattern": [("lemma", 300), ("function", 150), ("pos", 300), ("pattern", 200)],
    "combined, stem wazn": [("lemma", 300), ("function", 150), ("pos", 300), ("stem", 200)],
    "combined, stem wazn over lemmas": [("lemma", 300), ("function", 150), ("pos", 300), ("stype", 200)],
}
PAIRS = [("pattern per word (200)", "stem wazn per word (200)"),
         ("pattern per word (200)", "stem wazn over lemmas (200)"),
         ("old awzan over lemmas (200)", "stem wazn over lemmas (200)"),
         ("lemmas (300)", "lemmas + stem wazn"),
         ("lemmas (300)", "lemmas + stem wazn over lemmas"),
         ("lemmas + pattern", "lemmas + stem wazn"),
         ("lemmas + pattern", "lemmas + stem wazn over lemmas"),
         ("combined, pattern", "combined, stem wazn"),
         ("combined, pattern", "combined, stem wazn over lemmas")]
FAMS = ("lemma", "function", "pos", "pattern", "ptype", "stem", "stype")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", required=True)
    ap.add_argument("--cmp", required=True)
    ap.add_argument("--out", default="reports/stem_wazn")
    ap.add_argument("--cache", default="/tmp/stem_wazn_cache.json")
    ap.add_argument("--traditional", action="store_true", help="the grammarians' wazn (layer2.wazn)")
    a = ap.parse_args()
    global TRADITIONAL
    TRADITIONAL = a.traditional
    if a.traditional and a.cache == "/tmp/stem_wazn_cache.json":
        a.cache = "/tmp/stem_wazn_trad_cache.json"
    cache = {}
    if Path(a.cache).exists():
        cache = {tuple(json.loads(k)): v for k, v in json.load(open(a.cache)).items()}
    R, stats = {}, Counter()
    bd, bs, ban = a.bench.split(":")
    metas, feats, kept, allw = load(bd, bs, ban, cache, stats)
    json.dump({json.dumps(k, ensure_ascii=False): v for k, v in cache.items()}, open(a.cache, "w"), ensure_ascii=False)
    R["coverage"] = {"words with a wazn": stats["words"], "no matching CAMeL reading": stats["no_reading"],
                     "stem awzan": allw, f"stem awzan with ≥{MIN_LEMMAS} lemmas": kept}
    print(R["coverage"], flush=True)
    WT.CONFIGS.clear(); WT.CONFIGS.update(CONFIGS)
    WT.PAIRS[:] = PAIRS
    fams = Families(feats, families=FAMS)
    R["attribution"] = WT.attribution(metas, fams)
    cd, cs, can = a.cmp.split(":")
    cm, cf, _, _ = load(cd, cs, can, cache, Counter())
    compare.FAMILIES.update({"pattern": 200, "stem": 200, "stype": 200, "ptype": 200, "lemma": 300})
    R["comparisons"] = {}
    for title, (ba, bb) in COMPARISONS.items():
        keep = [i for i, m in enumerate(cm) if m["book"] in ba + bb]
        metas2, feats2 = [cm[i] for i in keep], [cf[i] for i in keep]
        idx = list(range(len(metas2)))
        y = {i: "A" if metas2[i]["book"] in ba else "B" for i in idx}
        unit, fold = compare.units_of(metas2, idx, len(ba) >= 2 and len(bb) >= 2)
        fm = Families(feats2, families=("lemma", "pattern", "stem", "stype"))
        R["comparisons"][title] = {}
        for name, fs in (("pattern", ["pattern"]), ("stem wazn", ["stem"]), ("stem wazn over lemmas", ["stype"]),
                         ("lemmas + pattern", ["lemma", "pattern"]), ("lemmas + stem wazn", ["lemma", "stem"]),
                         ("lemmas + stem wazn over lemmas", ["lemma", "stype"])):
            (lr, _), (cdv, _) = compare.separability(fm, metas2, idx, y, fold, fs)
            R["comparisons"][title][name] = {"logreg": lr, "cosine": cdv}
            print(f"B {title:40} {name:32} logreg {lr:.1%} cosine {cdv:.1%}", flush=True)
    # which stem awzan separate al-Jahiz and al-Tawhidi (over lemmas)
    ba, bb = COMPARISONS["al-Jāḥiẓ vs al-Tawḥīdī"]
    keep = [i for i, m in enumerate(cm) if m["book"] in ba + bb]
    fm = Families([cf[i] for i in keep], families=("stype",))
    M = fm.mats["stype"].toarray()
    ya = np.array([cm[i]["book"] in ba for i in keep])
    from stylometry.profile import readable
    top = np.argsort(-M.mean(0))[:150]
    ds = []
    for j in top:
        x, z = M[ya, j], M[~ya, j]
        sd = np.sqrt((x.var(ddof=1) + z.var(ddof=1)) / 2) or 1
        ds.append((float((x.mean() - z.mean()) / sd), readable("pattern", fm.names["stype"][j]), float(x.mean()) * 1000, float(z.mean()) * 1000))
    ds.sort()
    R["distinctive_jahiz_tawhidi_stype"] = [{"wazn": w, "d": round(d, 2), "A ‰": round(p, 1), "B ‰": round(q, 1)}
                                            for d, w, p, q in ds[:8] + ds[-8:][::-1]]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    json.dump(R, open(out / "results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", out / "results.json")


if __name__ == "__main__":
    main()

"""Awzan counted over distinct lemmas (`ptype`) against awzan counted per word
(`pattern`) and against lemmas.

Why: counted per word, a wazn mostly repeats the frequencies of the few lemmas
that fill it (1ا3 ≈ قال + كان), so it adds little to the lemma features. Counted
over distinct lemmas, a wazn's value is its share of the chunk's vocabulary.
(Suggested in the layer-2a conversation on 7 Dec 2026.)

Three parts:
  A  attribution: the 19-author benchmark, leave-one-book-out (as evaluate.py,
     no genre normalisation), logistic regression and Cosine Delta; chunk and
     book accuracy; paired McNemar tests over the same chunks.
  B  two-way comparisons: the comparison pairs and the same-author controls,
     held-out separability as compare.py.
  C  does richness leak in?  How well each family predicts a chunk's MATTR
     (lemmas without names, window 500) in ridge regression, cross-validated by book.

usage:
  python -m stylometry.wazn_types --bench DATA_DIR:sample40.tsv:analyzed_v9
         --cmp DATA_DIR:sample_cmp.tsv:analyzed_cmp --out reports/wazn_types
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from stylometry import compare
from stylometry.features import load_sample, read_tokens, core_pattern, bare, CLOSED_POS, UNWEIGHED
from stylometry.methods import Families, zscore, cosine_delta, centroids
from stylometry.profile import readable
from stylometry.richness import chunk_richness

CONFIGS = {
    "lemmas (300)": [("lemma", 300)],
    "awzan per word (200)": [("pattern", 200)],
    "awzan over lemmas (200)": [("ptype", 200)],
    "lemmas + awzan per word": [("lemma", 300), ("pattern", 200)],
    "lemmas + awzan over lemmas": [("lemma", 300), ("ptype", 200)],
    "combined, awzan per word": [("lemma", 300), ("function", 150), ("pos", 300), ("pattern", 200)],
    "combined, awzan over lemmas": [("lemma", 300), ("function", 150), ("pos", 300), ("ptype", 200)],
}
PAIRS = [("awzan per word (200)", "awzan over lemmas (200)"),
         ("lemmas (300)", "lemmas + awzan per word"),
         ("lemmas (300)", "lemmas + awzan over lemmas"),
         ("lemmas + awzan per word", "lemmas + awzan over lemmas"),
         ("combined, awzan per word", "combined, awzan over lemmas")]
COMPARISONS = {
    "al-Jāḥiẓ vs al-Tawḥīdī": (
        ["0255Jahiz.BayanWaTabyin", "0255Jahiz.Bukhala", "0255Jahiz.BursanWaCurjan",
         "0255Jahiz.Cuthmaniyya", "0255Jahiz.Hayawan", "0255Jahiz.Rasail", "0255Jahiz.TarbicWaTadwir"],
        ["0414AbuHayyanTawhidi.AkhlaqWazirayn", "0414AbuHayyanTawhidi.Basair",
         "0414AbuHayyanTawhidi.Imtac"]),
    "al-Kāmil vs ʿUyūn": (["0285IbnYazidMubarrad.KamilFiLugha"], ["0276IbnQutaybaDinawari.CuyunAkhbar"]),
    "control: Bayān vs Ḥayawān (al-Jāḥiẓ)": (["0255Jahiz.BayanWaTabyin"], ["0255Jahiz.Hayawan"]),
    "control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī)": (["0414AbuHayyanTawhidi.Imtac"], ["0414AbuHayyanTawhidi.Basair"]),
}
FAMS = ("lemma", "function", "pos", "pattern", "ptype")


def mcnemar(a, b):
    """Exact two-sided McNemar p over paired right/wrong lists."""
    from scipy.stats import binomtest
    n01 = sum(1 for x, y in zip(a, b) if x and not y)
    n10 = sum(1 for x, y in zip(a, b) if y and not x)
    if n01 + n10 == 0:
        return n01, n10, 1.0
    return n01, n10, float(binomtest(n01, n01 + n10, 0.5).pvalue)


# ------------------------------------------------------------------ A
def attribution(metas, fams):
    from sklearn.linear_model import LogisticRegression
    books = defaultdict(set)
    for m in metas:
        if m["status"] == "secure":
            books[m["author"]].add(m["book"])
    cands = sorted(a for a, b in books.items() if len(b) >= 2)
    idx = [i for i, m in enumerate(metas) if m["status"] == "secure" and m["author"] in cands]
    test_books = sorted({metas[i]["book"] for i in idx})
    res = {}
    for name, spec in CONFIGS.items():
        right = {"logreg": {}, "cosine": {}}
        verdict = {"logreg": {}, "cosine": {}}
        for tb in test_books:
            te = [i for i in idx if metas[i]["book"] == tb]
            tr = [i for i in idx if metas[i]["book"] != tb]
            truth = metas[te[0]]["author"]
            X, _ = fams.select(spec, tr)
            Z = zscore(X, tr)
            ytr = [metas[i]["author"] for i in tr]
            lr = LogisticRegression(C=0.1, max_iter=2000).fit(Z[tr], ytr)
            preds = {"logreg": list(lr.predict(Z[te]))}
            C = centroids(Z[tr], ytr, cands)
            preds["cosine"] = [cands[j] for j in cosine_delta(Z[te], C).argmin(1)]
            for meth, p in preds.items():
                for i, x in zip(te, p):
                    right[meth][i] = x == truth
                verdict[meth][tb] = Counter(p).most_common(1)[0][0] == truth
        res[name] = {meth: {"chunk": float(np.mean(list(right[meth].values()))),
                            "book": [int(sum(verdict[meth].values())), len(verdict[meth])],
                            "_right": [right[meth][i] for i in idx],
                            "_books": verdict[meth]} for meth in right}
        print(f"A  {name:30} " + "  ".join(
            f"{m} {res[name][m]['chunk']:.1%} / {res[name][m]['book'][0]}/{res[name][m]['book'][1]} books"
            for m in ("logreg", "cosine")), flush=True)
    tests = {}
    for a, b in PAIRS:
        for meth in ("logreg", "cosine"):
            n01, n10, p = mcnemar(res[a][meth]["_right"], res[b][meth]["_right"])
            bk = [(res[a][meth]["_books"][k], res[b][meth]["_books"][k]) for k in test_books]
            tests[f"{a} → {b} ({meth})"] = {
                "chunks only right in first": n01, "chunks only right in second": n10, "p": p,
                "books gained": sum(1 for x, y in bk if y and not x),
                "books lost": sum(1 for x, y in bk if x and not y)}
    return {"candidates": len(cands), "chunks": len(idx), "books": len(test_books),
            "results": {k: {m: {kk: vv for kk, vv in v.items() if not kk.startswith("_")}
                            for m, v in r.items()} for k, r in res.items()},
            "paired": tests}


# ------------------------------------------------------------------ B
def comparisons(data_dir, sample, analyzed):
    metas_all, feats_all = load_sample(data_dir, analyzed=analyzed, manifest=sample)
    compare.FAMILIES.update({"pattern": 200, "ptype": 200, "lemma": 300})
    out = {}
    for title, (ba, bb) in COMPARISONS.items():
        keep = [i for i, m in enumerate(metas_all) if m["book"] in ba + bb]
        metas, feats = [metas_all[i] for i in keep], [feats_all[i] for i in keep]
        idx = list(range(len(metas)))
        y = {i: "A" if metas[i]["book"] in ba else "B" for i in idx}
        unit, fold = compare.units_of(metas, idx, len(ba) >= 2 and len(bb) >= 2)
        fams = Families(feats, families=("lemma", "pattern", "ptype"))
        out[title] = {}
        for name, fs in [("lemmas (300)", ["lemma"]), ("awzan per word (200)", ["pattern"]),
                         ("awzan over lemmas (200)", ["ptype"]),
                         ("lemmas + awzan per word", ["lemma", "pattern"]),
                         ("lemmas + awzan over lemmas", ["lemma", "ptype"])]:
            (lr, lrv), (cd, cdv) = compare.separability(fams, metas, idx, y, fold, fs)
            books = None
            if len(ba) >= 2:
                books = [sum(1 for v in lrv.values() if v["verdict"] == v["truth"]), len(lrv)]
            out[title][name] = {"logreg": lr, "cosine": cd, "held-out books right (logreg)": books}
            print(f"B  {title:40} {name:28} logreg {lr:.1%}  cosine {cd:.1%}"
                  + (f"  books {books[0]}/{books[1]}" if books else ""), flush=True)
    return out


def wazn_examples(data_dir, sample, analyzed, books_a, books_b, keys, k=6):
    """For each wazn key, the lemmas each side uses in it (by number of chunks)."""
    import csv
    rows = list(csv.DictReader(open(Path(data_dir) / sample, encoding="utf-8"), delimiter="\t"))
    lem = {"A": defaultdict(Counter), "B": defaultdict(Counter)}
    nchunks = Counter()
    for r in rows:
        side = "A" if r["book"] in books_a else "B" if r["book"] in books_b else None
        p = Path(data_dir) / analyzed / f"{r['chunk_id']}.tsv"
        if not side or not p.exists():
            continue
        nchunks[side] += 1
        seen = set()
        for t in read_tokens(p):
            surf = bare(t["restored"])
            l = bare(t["lemma"]) if t["lemma"] else surf
            pos = t["pos"] or "UNK"
            cp = core_pattern(t["pattern"], t.get("root", ""))
            if cp and pos not in CLOSED_POS and l not in UNWEIGHED:
                key = pos[:4] + ":" + cp
                if key in keys:
                    seen.add((key, l))
        for key, l in seen:
            lem[side][key][l] += 1
    return {key: {s: {"distinct lemmas": len(lem[s][key]),
                      "per chunk": round(sum(lem[s][key].values()) / max(nchunks[s], 1), 2),
                      "commonest": [x for x, _ in lem[s][key].most_common(k)]} for s in "AB"}
            for key in keys}


def distinctive_ptype(data_dir, sample, analyzed, ba, bb, k=8):
    metas, feats = load_sample(data_dir, analyzed=analyzed, manifest=sample)
    keep = [i for i, m in enumerate(metas) if m["book"] in ba + bb]
    metas, feats = [metas[i] for i in keep], [feats[i] for i in keep]
    fams = Families(feats, families=("ptype",))
    M = fams.mats["ptype"].toarray()
    ya = np.array([m["book"] in ba for m in metas])
    top = np.argsort(-M.mean(0))[:200]
    out = []
    for j in top:
        a, b = M[ya, j], M[~ya, j]
        sd = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2) or 1
        out.append((float((a.mean() - b.mean()) / sd), fams.names["ptype"][j],
                    float(a.mean()) * 1000, float(b.mean()) * 1000))
    out.sort()
    chosen = out[:k] + out[-k:][::-1]
    ex = wazn_examples(data_dir, sample, analyzed, ba, bb, {c[1] for c in chosen})
    return [{"wazn": readable("pattern", key), "d": round(d, 2),
             "share A ‰": round(sa, 1), "share B ‰": round(sb, 1), **{f"side {s}": ex[key][s] for s in "AB"}}
            for d, key, sa, sb in chosen]


# ------------------------------------------------------------------ C
def richness_leak(data_dir, metas, feats, analyzed, fams):
    from sklearn.linear_model import RidgeCV
    from sklearn.model_selection import GroupKFold, cross_val_predict
    rows, target = [], []
    for i, m in enumerate(metas):
        r = chunk_richness(Path(data_dir) / analyzed / f"{m['chunk_id']}.tsv")
        if r:
            rows.append(i)
            target.append(r["lemma_nn"]["mattr"])
    y = np.array(target)
    groups = [metas[i]["book"] for i in rows]
    out = {"chunks": len(rows)}
    for fam in ("lemma", "pattern", "ptype"):
        X, _ = fams.select([(fam, 200)], rows)
        Z = zscore(X, rows)[rows]
        pred = cross_val_predict(RidgeCV(alphas=np.logspace(-1, 4, 12)), Z, y,
                                 groups=groups, cv=GroupKFold(5))
        r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        cors = np.array([abs(np.corrcoef(Z[:, j], y)[0, 1]) if Z[:, j].std() > 0 else 0
                         for j in range(Z.shape[1])])
        out[fam] = {"R2 (cv by book)": round(float(r2), 3),
                    "mean |r| per feature": round(float(np.nanmean(cors)), 3),
                    "features with |r| > 0.3": int((cors > 0.3).sum())}
        print(f"C  {fam:8} R² {r2:.3f}  mean |r| {np.nanmean(cors):.3f}  |r|>0.3: {(cors > 0.3).sum()}", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", required=True, help="DATA_DIR:SAMPLE:ANALYZED")
    ap.add_argument("--cmp", required=True, help="DATA_DIR:SAMPLE:ANALYZED")
    ap.add_argument("--out", default="reports/wazn_types")
    a = ap.parse_args()
    bd, bs, ban = a.bench.split(":")
    cd, cs, can = a.cmp.split(":")
    R = {}
    metas, feats = load_sample(bd, analyzed=ban, manifest=bs)
    fams = Families(feats, families=FAMS)
    print(f"benchmark: {len(metas)} chunks", flush=True)
    R["attribution"] = attribution(metas, fams)
    R["richness_leak_benchmark"] = richness_leak(bd, metas, feats, ban, fams)
    R["comparisons"] = comparisons(cd, cs, can)
    ba, bb = COMPARISONS["al-Jāḥiẓ vs al-Tawḥīdī"]
    R["distinctive_jahiz_tawhidi"] = distinctive_ptype(cd, cs, can, ba, bb)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    json.dump(R, open(out / "results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", out / "results.json")


if __name__ == "__main__":
    main()

"""Quotation-removal ablation, step 2: features read straight from the chunk
text (no layer 1-2 analysis), on three versions of the same chunks
(corpus/ablation.py): V0 all removed, V1 isnads kept, V2 nothing removed.

Features, the same for every version: word forms (diacritics removed; أ إ آ → ا,
ى → ي, ة → ه, as in quotation matching), the 100 and 300 most frequent (MFW;
the top 100 are nearly all function words), and character 3-4-grams within
words (300 most frequent). Placeholders (<ISNAD>, <Q> ...) are not words.

  A  attribution: 19 candidate authors, leave-one-book-out (as wazn_types),
     logistic regression and Cosine Delta; chunk and book accuracy, per author,
     cross-genre books; paired McNemar V0 vs V1 and V0 vs V2
  B  two-way comparisons and same-author controls (as compare.py)
  C  what changes in the feature lists: transmission words among the MFW

usage: python -m stylometry.ablation_eval ABL_DIR SAMPLE40 SAMPLE_CMP --out DIR
"""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from stylometry import compare
from stylometry.methods import Families, zscore, cosine_delta, centroids
from stylometry.wazn_types import mcnemar, COMPARISONS

AR = re.compile(r"[ء-ي]+")
MARKS = re.compile(r"[ً-ْٰـ]")
VERSIONS = ("V0", "V1", "V2")
CONFIGS = {"MFW 100": [("word", 100)], "MFW 300": [("word", 300)], "char 300": [("char", 300)],
           "MFW 300 + char 300": [("word", 300), ("char", 300)]}
TRANSMISSION = {"حدثنا", "حدثني", "اخبرنا", "اخبرني", "عن", "بن", "ابن", "ابو", "ابي", "سمعت",
                "قال", "ثنا", "انا", "نا", "عبد", "حدثه", "اخبره", "رضي", "عنه", "صلي", "وسلم"}


def norm(w):
    w = MARKS.sub("", w)
    w = re.sub("[أإآ]", "ا", w)
    return w.replace("ى", "ي").replace("ة", "ه")


def text_features(text):
    f = {"word": Counter(), "char": Counter()}
    for w in AR.findall(MARKS.sub("", text)):
        w = norm(w)
        f["word"][w] += 1
        p = f" {w} "
        for n in (3, 4):
            for i in range(len(p) - n + 1):
                f["char"][p[i:i + n]] += 1
    return f


def load(abl, sample, version):
    man = {r["chunk_id"]: r for r in csv.DictReader(open(abl / "manifest.tsv", encoding="utf-8"), delimiter="\t")}
    rows = list(csv.DictReader(open(sample, encoding="utf-8"), delimiter="\t"))
    metas, feats = [], []
    for r in rows:
        if r["chunk_id"] not in man:
            continue
        p = abl / version / r["book"] / (r["chunk_id"][-4:] + ".txt")
        metas.append(r)
        feats.append(text_features(p.read_text(encoding="utf-8")))
    return metas, feats


def attribution(metas, fams):
    from sklearn.linear_model import LogisticRegression
    books = defaultdict(set)
    genres = defaultdict(set)
    for m in metas:
        if m["status"] == "secure":
            books[m["author"]].add(m["book"])
            genres[(m["author"], m["book"])] = m["genre"]
    cands = sorted(a for a, b in books.items() if len(b) >= 2)
    idx = [i for i, m in enumerate(metas) if m["status"] == "secure" and m["author"] in cands]
    test_books = sorted({metas[i]["book"] for i in idx})
    author_of = {metas[i]["book"]: metas[i]["author"] for i in idx}
    cross = {b for b in test_books
             if genres[(author_of[b], b)] not in {genres[(author_of[b], o)] for o in books[author_of[b]] if o != b}}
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
            preds = {"logreg": list(LogisticRegression(C=0.1, max_iter=2000).fit(Z[tr], ytr).predict(Z[te]))}
            C = centroids(Z[tr], ytr, cands)
            preds["cosine"] = [cands[j] for j in cosine_delta(Z[te], C).argmin(1)]
            for meth, p in preds.items():
                for i, x in zip(te, p):
                    right[meth][i] = x == truth
                verdict[meth][tb] = Counter(p).most_common(1)[0][0] == truth
        res[name] = {}
        for meth in right:
            per_author = defaultdict(list)
            for i in idx:
                per_author[metas[i]["author"]].append(right[meth][i])
            res[name][meth] = {
                "chunk": float(np.mean([right[meth][i] for i in idx])),
                "book": int(sum(verdict[meth].values())), "books": len(test_books),
                "cross_genre": [int(sum(verdict[meth][b] for b in cross)), len(cross)],
                "per_author": {a: round(float(np.mean(v)), 3) for a, v in per_author.items()},
                "_right": [right[meth][i] for i in idx], "_books": verdict[meth]}
    return res, idx, test_books


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("abl")
    ap.add_argument("sample40")
    ap.add_argument("sample_cmp")
    ap.add_argument("--out", default="reports/quotation_ablation")
    a = ap.parse_args()
    abl = Path(a.abl)
    R = {"attribution": {}, "comparisons": {}, "mfw": {}}
    keep = {}
    for v in VERSIONS:
        metas, feats = load(abl, a.sample40, v)
        fams = Families(feats, families=("word", "char"))
        res, idx, tbooks = attribution(metas, fams)
        keep[v] = res
        R["attribution"][v] = {k: {m: {kk: vv for kk, vv in d.items() if not kk.startswith("_")}
                                   for m, d in r.items()} for k, r in res.items()}
        for k, r in res.items():
            print(f"A {v} {k:20} " + "  ".join(
                f"{m} {d['chunk']:.1%} / {d['book']}/{d['books']} books, cross-genre {d['cross_genre'][0]}/{d['cross_genre'][1]}"
                for m, d in r.items()), flush=True)
        top = np.argsort(-np.asarray(fams.mats["word"][idx].mean(0)).ravel())[:300]
        words = [fams.names["word"][j] for j in top]
        R["mfw"][v] = {"top300": words,
                       "transmission_in_top100": [w for w in words[:100] if w in TRANSMISSION],
                       "transmission_in_top300": [w for w in words if w in TRANSMISSION]}
    R["paired"] = {}
    for v in ("V1", "V2"):
        for k in CONFIGS:
            for m in ("logreg", "cosine"):
                n01, n10, p = mcnemar(keep["V0"][k][m]["_right"], keep[v][k][m]["_right"])
                bk = keep["V0"][k][m]["_books"]
                bv = keep[v][k][m]["_books"]
                R["paired"][f"V0 → {v}, {k}, {m}"] = {
                    "chunks only right in V0": n01, f"chunks only right in {v}": n10, "p": p,
                    "books gained": sum(1 for b in bk if bv[b] and not bk[b]),
                    "books lost": sum(1 for b in bk if bk[b] and not bv[b])}
    compare.FAMILIES.update({"word": 300, "char": 300})
    for v in VERSIONS:
        metas_all, feats_all = load(abl, a.sample_cmp, v)
        R["comparisons"][v] = {}
        for title, (ba, bb) in COMPARISONS.items():
            keep_i = [i for i, m in enumerate(metas_all) if m["book"] in ba + bb]
            metas = [metas_all[i] for i in keep_i]
            feats = [feats_all[i] for i in keep_i]
            ids = list(range(len(metas)))
            y = {i: "A" if metas[i]["book"] in ba else "B" for i in ids}
            unit, fold = compare.units_of(metas, ids, len(ba) >= 2 and len(bb) >= 2)
            fams = Families(feats, families=("word", "char"))
            R["comparisons"][v][title] = {}
            for name, fs in (("MFW 300", ["word"]), ("char 300", ["char"]), ("MFW 300 + char 300", ["word", "char"])):
                (lr, _), (cd, _) = compare.separability(fams, metas, ids, y, fold, fs)
                R["comparisons"][v][title][name] = {"logreg": lr, "cosine": cd}
                print(f"B {v} {title:40} {name:20} logreg {lr:.1%} cosine {cd:.1%}", flush=True)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    json.dump(R, open(out / "results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", out / "results.json")


if __name__ == "__main__":
    main()

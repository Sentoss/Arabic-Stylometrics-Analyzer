"""Genre normalisation with an outside corpus: does it get attribution across genres?

The first genre-centring test (evaluate.py, `genre_center`) failed: its genre
norms came mostly from the candidates' own books, so removing the norm removed
author signal too. Here the norms come only from books by authors who are NOT
candidates (corpus/normalization_books.tsv: law, criticism, history; status
"norm" in the sample), so they describe the genre, not any candidate.

Leave-one-book-out as in evaluate.py; features and z-scores from the training
rows. Three variants are compared:

  none     no normalisation (the usual result)
  centre   feature centring: every sample of a genre that has outside norm books
           has that genre's mean profile (of the norm books) subtracted
  score    score normalisation (after Barlas & Stamatatos's "normalisation
           corpus"): the outside books of the test book's genre are scored
           against every candidate like the test book; a candidate's score on
           the test book is then taken relative to that candidate's average on
           the outside books (z-scored), so a candidate who attracts every law
           text no longer wins every law book.

Genres without outside books are left as they are in every variant.

usage:
  python -m stylometry.genre_norm DATA_DIR --sample sample_all.tsv --analyzed analyzed_v9
         [--irab irab_v9] [--out reports/genre_norm/evaluation.json]
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from stylometry.evaluate import CONFIGS as BASE_CONFIGS
from stylometry.features import load_sample
from stylometry.methods import Families, zscore, burrows_delta, cosine_delta, centroids

IRAB_CONFIGS = {
    "iʿrāb: all three": [("nfunc", 200), ("nlink", 150), ("nrole", 150)],
    "function words + iʿrāb": [("function", 150), ("nfunc", 200), ("nlink", 150), ("nrole", 150)],
    "combined + iʿrāb": [("lemma", 300), ("function", 150), ("pos", 300), ("pattern", 200),
                         ("nfunc", 200), ("nlink", 150), ("nrole", 150)],
}
METHODS = ("delta", "cosine", "logreg")
VARIANTS = ("none", "centre", "score")


def candidates(metas):
    books = defaultdict(set)
    for m in metas:
        if m["status"] == "secure":
            books[m["author"]].add(m["book"])
    return sorted(a for a, b in books.items() if len(b) >= 2)


def load(data_dir, sample, analyzed, irab=None):
    metas, feats = load_sample(data_dir, analyzed=analyzed, manifest=sample)
    if irab:
        from stylometry.irab_features import irab_features, read_tagged
        keep_m, keep_f = [], []
        for m, f in zip(metas, feats):
            p = Path(data_dir) / irab / f"{m['chunk_id']}.jsonl"
            if not p.exists():
                continue
            f.update(irab_features(read_tagged(p)))
            keep_m.append(m); keep_f.append(f)
        metas, feats = keep_m, keep_f
    return metas, feats


def scores(meth, Ztr, ytr, cands, Zq):
    """Higher = more like the candidate. Rows of Zq x candidates."""
    if meth == "logreg":
        from sklearn.linear_model import LogisticRegression
        m = LogisticRegression(C=0.1, max_iter=2000).fit(Ztr, ytr)
        order = [list(m.classes_).index(c) for c in cands]
        return lambda Z: m.decision_function(Z)[:, order]
    C = centroids(Ztr, ytr, cands)
    dist = burrows_delta if meth == "delta" else cosine_delta
    return lambda Z: -dist(Z, C)


def run(metas, fams, spec, cands):
    idx = [i for i, m in enumerate(metas) if m["status"] == "secure" and m["author"] in cands]
    norm = [i for i, m in enumerate(metas) if m["status"] == "norm"]
    norm_by_genre = defaultdict(list)
    for i in norm:
        norm_by_genre[metas[i]["genre"]].append(i)
    out = {v: {meth: {} for meth in METHODS} for v in VARIANTS}
    chunks = {v: {meth: [] for meth in METHODS} for v in VARIANTS}
    for tb in sorted({metas[i]["book"] for i in idx}):
        te = [i for i in idx if metas[i]["book"] == tb]
        tr = [i for i in idx if metas[i]["book"] != tb]
        genre = metas[te[0]]["genre"]
        truth = metas[te[0]]["author"]
        X, _ = fams.select(spec, tr)
        Z = zscore(X, tr)
        ytr = [metas[i]["author"] for i in tr]
        # centred copy: subtract each outside genre mean
        Zc = Z.copy()
        for g, rows in norm_by_genre.items():
            mu = Z[rows].mean(0)
            for i, m in enumerate(metas):
                if m["genre"] == g:
                    Zc[i] -= mu
        for meth in METHODS:
            f = scores(meth, Z[tr], ytr, cands, None)
            s = f(Z[te])
            variants = {"none": s}
            fc = scores(meth, Zc[tr], ytr, cands, None)
            variants["centre"] = fc(Zc[te])
            rows = norm_by_genre.get(genre)
            if rows:
                ns = f(Z[rows])
                variants["score"] = (s - ns.mean(0)) / (ns.std(0) + 1e-9)
            else:
                variants["score"] = s
            for v, sv in variants.items():
                p = [cands[j] for j in sv.argmax(1)]
                chunks[v][meth] += [x == truth for x in p]
                out[v][meth][tb] = (truth, Counter(p).most_common(1)[0][0])
    return out, chunks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir")
    ap.add_argument("--sample", default="sample_all.tsv")
    ap.add_argument("--analyzed", default="analyzed_v9")
    ap.add_argument("--irab", default=None)
    ap.add_argument("--out", default="reports/genre_norm/evaluation.json")
    a = ap.parse_args()
    metas, feats = load(a.data_dir, a.sample, a.analyzed, a.irab)
    cands = candidates(metas)
    configs = dict(BASE_CONFIGS, **(IRAB_CONFIGS if a.irab else {}))
    fams = Families(feats, families=sorted({f for spec in configs.values() for f, _ in spec}))
    norm_g = Counter(m["genre"] for m in metas if m["status"] == "norm")
    print(f"{len(metas)} chunks, {len(cands)} candidates; outside norm chunks by genre: {dict(norm_g)}")
    # which test books are cross-genre (the author has no other secure book in that genre)
    books = defaultdict(set)
    for m in metas:
        if m["status"] == "secure" and m["author"] in cands:
            books[m["author"]].add((m["book"], m["genre"]))
    cross = {b for a_, bs in books.items() for b, g in bs
             if not any(g2 == g for b2, g2 in bs if b2 != b)}
    result = {"candidates": cands, "cross_genre_books": sorted(cross),
              "norm_chunks_by_genre": dict(norm_g), "summary": {}, "detail": {}}
    for name, spec in configs.items():
        res, ch = run(metas, fams, spec, cands)
        result["summary"][name] = {}
        result["detail"][name] = {}
        for v in VARIANTS:
            for meth in METHODS:
                bk = res[v][meth]
                same = [t == p for b, (t, p) in bk.items() if b not in cross]
                xg = [t == p for b, (t, p) in bk.items() if b in cross]
                result["summary"][name][f"{v}/{meth}"] = {
                    "chunk": round(float(np.mean(ch[v][meth])), 3),
                    "book": round(float(np.mean([t == p for t, p in bk.values()])), 3),
                    "same": [sum(same), len(same)], "cross": [sum(xg), len(xg)]}
                result["detail"][name][f"{v}/{meth}"] = bk
        line = "  ".join(f"{v}: " + " ".join(
            f"{meth} {result['summary'][name][f'{v}/{meth}']['book']:.0%}"
            f"({result['summary'][name][f'{v}/{meth}']['cross'][0]}x)" for meth in METHODS)
            for v in VARIANTS)
        print(f"{name:32} {line}", flush=True)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    json.dump(result, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

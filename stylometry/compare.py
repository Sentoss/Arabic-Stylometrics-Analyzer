"""Compare two authors (all their books) or two works, stylistically.

Answers four questions for a pair A / B:

  1. Can the system tell them apart?  Logistic regression on chunk features,
     tested on text it did not learn from: with several books per side, each
     book in turn is held out (it never sees the book it judges); with one work
     per side, each work is cut into 5 consecutive blocks and each block in
     turn is held out. Reported as balanced accuracy over chunks (chance 50%)
     and the verdict per held-out book or block. Cosine Delta alongside.
  2. Is each side consistent?  Cosine distance between the profiles of the
     units (books, or halves of a work): are a side's own units closer to each
     other than to the other side's?
  3. What separates them?  Per feature family, the features each side uses
     more (effect size d over chunks, rate per 1,000, and in how many of the
     side's units the difference holds).
  4. Profiles:  vocabulary richness (stylometry/richness.py) on lemmas, lemmas
     without names, and word forms; quoting rates (Qur'an, hadith, proverbs,
     isnads per 1,000 words).

usage:
  python -m stylometry.compare DATA_DIR --a "al-Jāḥiẓ=0255Jahiz.Bayan...,0255Jahiz.Hayawan"
         --b "al-Tawḥīdī=0414AbuHayyanTawhidi.Imtac,..." --sample sample_cmp.tsv
         --analyzed analyzed_cmp [--irab irab_cmp] --out reports/compare/NAME
Writes report.md, results.json and chunks.png (the chunks on their first two
principal components).
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from stylometry.genre_norm import load
from stylometry.methods import Families, zscore, cosine_delta, centroids, pca
from stylometry.profile import readable
from stylometry.richness import chunk_richness

FAMILIES = {"function": 150, "lemma": 300, "pos": 300, "pattern": 200,
            "nfunc": 200, "nlink": 150, "nrole": 150}
LABEL = {"function": "Function words and clitics", "lemma": "Lemmas",
         "pos": "Part-of-speech sequences (أقسام الكلم)", "pattern": "Patterns (awzān)",
         "nfunc": "iʿrāb functions", "nlink": "iʿrāb links", "nrole": "iʿrāb roles"}
SETS = {
    "function words + clitics": ["function"],
    "lemmas": ["lemma"],
    "POS 1-3-grams": ["pos"],
    "patterns": ["pattern"],
    "iʿrāb (functions, links, roles)": ["nfunc", "nlink", "nrole"],
    "lemma + function + POS + pattern": ["lemma", "function", "pos", "pattern"],
    "all of the above + iʿrāb": ["lemma", "function", "pos", "pattern", "nfunc", "nlink", "nrole"],
}
BLOCKS = 5
QUOTES = {"Q": "Qur'an, woven in", "Q-BLOCK": "Qur'an, quoted at length", "H": "hadith, woven in",
          "H-BLOCK": "hadith, quoted at length", "M": "proverbs, woven in", "M-BLOCK": "proverbs, quoted",
          "ISNAD": "isnads"}
SLOTS = ["#2a78d6", "#eb6834"]           # the project's validated categorical palette


def parse_side(s):
    name, books = s.split("=", 1)
    return name.strip(), [b.strip() for b in books.split(",") if b.strip()]


def units_of(metas, idx, by_book):
    """Unit label per chunk: its book, or (one book a side) its block / half."""
    unit, fold = {}, {}
    per_book = defaultdict(list)
    for i in idx:
        per_book[metas[i]["book"]].append(i)
    for b, rows in per_book.items():
        rows.sort(key=lambda i: metas[i]["chunk_id"])
        for k, i in enumerate(rows):
            if by_book:
                unit[i], fold[i] = b, b
            else:
                blk = k * BLOCKS // len(rows)
                fold[i] = f"block {blk + 1}"
                unit[i] = f"{b.split('.')[1]} {'1st' if k < len(rows) / 2 else '2nd'} half"
    return unit, fold


def separability(fams, metas, idx, y, fold, families):
    from sklearn.linear_model import LogisticRegression
    spec = [(f, FAMILIES[f]) for f in families]
    pred_lr, pred_cd = {}, {}
    folds = sorted(set(fold.values()))
    for fo in folds:
        te = [i for i in idx if fold[i] == fo]
        tr = [i for i in idx if fold[i] != fo]
        X, _ = fams.select(spec, tr)
        Z = zscore(X, tr)
        ytr = [y[i] for i in tr]
        m = LogisticRegression(C=0.1, max_iter=3000, class_weight="balanced").fit(Z[tr], ytr)
        for i, p in zip(te, m.predict(Z[te])):
            pred_lr[i] = p
        cls = sorted(set(ytr))
        C = centroids(Z[tr], ytr, cls)
        for i, j in zip(te, cosine_delta(Z[te], C).argmin(1)):
            pred_cd[i] = cls[j]

    def score(pred):
        sides = sorted(set(y[i] for i in idx))
        bal = float(np.mean([np.mean([pred[i] == s for i in idx if y[i] == s]) for s in sides]))
        verdicts = {}
        for fo in folds:
            rows = [i for i in idx if fold[i] == fo]
            for s in sorted(set(y[i] for i in rows)):
                r = [i for i in rows if y[i] == s]
                key = fo if len(set(y[i] for i in rows)) == 1 else f"{fo} ({s})"
                verdicts[key] = {"truth": s, "chunks": len(r),
                                 "right": int(sum(pred[i] == s for i in r)),
                                 "verdict": Counter(pred[i] for i in r).most_common(1)[0][0]}
        return bal, verdicts

    return score(pred_lr), score(pred_cd)


def consistency(fams, idx, unit, y):
    spec = [(f, n) for f, n in FAMILIES.items() if f in fams.mats]
    X, _ = fams.select(spec, idx)
    Z = zscore(X, idx)
    us = sorted(set(unit[i] for i in idx), key=lambda u: (y[next(i for i in idx if unit[i] == u)], u))
    P = np.vstack([Z[[i for i in idx if unit[i] == u]].mean(0) for u in us])
    D = cosine_delta(P, P)
    side = {u: y[next(i for i in idx if unit[i] == u)] for u in us}
    within, between = [], []
    for a in range(len(us)):
        for b in range(a + 1, len(us)):
            (within if side[us[a]] == side[us[b]] else between).append(D[a, b])
    # does every unit sit nearer its own side than the other side?
    nearer = {}
    for a, u in enumerate(us):
        own = [D[a, b] for b, v in enumerate(us) if v != u and side[v] == side[u]]
        other = [D[a, b] for b, v in enumerate(us) if side[v] != side[u]]
        if own:
            nearer[u] = bool(np.mean(own) < np.mean(other))
    return {"units": us, "side": side, "distance": np.round(D, 3).tolist(),
            "within": float(np.mean(within)) if within else None,
            "between": float(np.mean(between)), "nearer_own_side": nearer}


def distinctive(fams, idx, y, unit, sides, k=10):
    out = {}
    for fam, n in FAMILIES.items():
        if fam not in fams.mats:
            continue
        M = fams.mats[fam]
        mean = np.asarray(M[idx].mean(0)).ravel()
        cols = np.argsort(-mean)[:n]
        X = M[idx][:, cols].toarray()
        names = [fams.names[fam][j] for j in cols]
        ya = np.array([y[i] == sides[0] for i in idx])
        A, B = X[ya], X[~ya]
        sd = np.sqrt((A.var(0) * (len(A) - 1) + B.var(0) * (len(B) - 1)) / (len(A) + len(B) - 2))
        sd[sd == 0] = 1
        d = (A.mean(0) - B.mean(0)) / sd
        # agreement: share of a side's units whose mean lies beyond the other side's mean
        us = defaultdict(list)
        for r, i in enumerate(idx):
            us[unit[i]].append(r)
        rows = []
        for j, nm in enumerate(names):
            lead = sides[0] if d[j] > 0 else sides[1]
            other_mean = (B if d[j] > 0 else A)[:, j].mean()
            mine = [u for u, rr in us.items() if y[idx[rr[0]]] == lead]
            agree = np.mean([(X[rr, j].mean() > other_mean) for u, rr in us.items() if u in mine])
            rows.append({"feature": readable(fam, nm) if fam in ("function", "pattern", "pos") else nm,
                         "d": round(float(d[j]), 2), "lead": lead,
                         "rate_a": round(1000 * float(A[:, j].mean()), 2),
                         "rate_b": round(1000 * float(B[:, j].mean()), 2),
                         "units_agree": round(float(agree), 2)})
        rows.sort(key=lambda r: -abs(r["d"]))
        out[fam] = {s: [r for r in rows if r["lead"] == s][:k] for s in sides}
    return out


def profiles(metas, idx, y, data_dir, analyzed, feats, sides, unit):
    from scipy.stats import mannwhitneyu
    rich = {}
    for i in idx:
        r = chunk_richness(Path(data_dir) / analyzed / f"{metas[i]['chunk_id']}.tsv")
        if r:
            rich[i] = r
    res = {"richness": {}, "richness_by_unit": {}, "quoting": {}}
    for unit_name in ("lemma", "lemma_nn", "form"):
        for m in ("mattr", "mtld", "yule_k", "hapax"):
            vals = {s: np.array([rich[i][unit_name][m] for i in idx if i in rich and y[i] == s]) for s in sides}
            p = mannwhitneyu(vals[sides[0]], vals[sides[1]]).pvalue
            res["richness"][f"{unit_name}/{m}"] = {
                s: [round(float(v.mean()), 4), round(float(1.96 * v.std(ddof=1) / np.sqrt(len(v))), 4), len(v)]
                for s, v in vals.items()} | {"p": float(p)}
    for u in sorted(set(unit.values())):
        v = [rich[i]["lemma_nn"]["mattr"] for i in idx if unit[i] == u and i in rich]
        if v:
            res["richness_by_unit"][u] = [round(float(np.mean(v)), 4), len(v)]
    for s in sides:
        rows = [i for i in idx if y[i] == s]
        words = sum(feats[i]["quoting"].get("_words", 0) for i in rows) or 1
        res["quoting"][s] = {k: round(1000 * sum(feats[i]["quoting"].get(k, 0) for i in rows) / words, 2)
                             for k in QUOTES}
    return res


def plot(fams, idx, y, sides, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    spec = [(f, n) for f, n in FAMILIES.items() if f in fams.mats]
    X, _ = fams.select(spec, idx)
    Z = zscore(X, idx)[idx]
    P, _, var = pca(Z, 2)
    fig, ax = plt.subplots(figsize=(7, 5), dpi=150)
    for s, c in zip(sides, SLOTS):
        m = np.array([y[i] == s for i in idx])
        ax.scatter(P[m, 0], P[m, 1], s=14, color=c, alpha=0.75, linewidths=0, label=f"{s} ({m.sum()} chunks)")
    ax.set_xlabel(f"PC1 ({var[0]:.0%} of variance)"); ax.set_ylabel(f"PC2 ({var[1]:.0%})")
    ax.set_title(title, fontsize=11, loc="left")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(color="#e6e5e0", lw=0.6); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def report(R, sides):
    a, b = sides
    L = [f"# {a} vs {b}", "",
         f"{R['chunks'][a]} chunks of {a} ({', '.join(R['books'][a])}), "
         f"{R['chunks'][b]} chunks of {b} ({', '.join(R['books'][b])}); about 2,000 of the authors' own "
         "words each (quotations and isnads removed). Default pipeline: layer 1, 2a morph_v9, 2b irab_v7.", "",
         "## 1. Can the system tell them apart?", "",
         f"Held out in turn: {R['held_out']}. Balanced accuracy over chunks (chance 50%).", "",
         "| features | logistic regression | Cosine Delta |", "|---|---|---|"]
    for name, r in R["separability"].items():
        L.append(f"| {name} | {r['logreg'][0]:.1%} | {r['cosine'][0]:.1%} |")
    best = max(R["separability"], key=lambda n: R["separability"][n]["logreg"][0])
    L += ["", f"Verdicts per held-out unit ({best}, logistic regression):", "",
          "| held out | truth | chunks right | verdict |", "|---|---|---|---|"]
    for u, v in R["separability"][best]["logreg"][1].items():
        L.append(f"| {u} | {v['truth']} | {v['right']}/{v['chunks']} | {v['verdict']} |")
    C = R["consistency"]
    L += ["", "## 2. Is each side consistent?", "",
          f"Mean cosine distance between unit profiles (all feature families): within a side "
          f"{C['within']:.3f}, between the sides {C['between']:.3f}." if C["within"] is not None else "", "",
          "| unit | side | nearer its own side? |", "|---|---|---|"]
    for u in C["units"]:
        L.append(f"| {u} | {C['side'][u]} | {'yes' if C['nearer_own_side'].get(u) else 'no'} |")
    L += ["", "## 3. What separates them?", "",
          "d: difference in chunk means in standard deviations (|d| ≥ 0.8 is large); rates per 1,000 "
          "words or tokens of the family; agree: share of the leading side's units that lean the same way.", ""]
    for fam, by in R["distinctive"].items():
        L += [f"### {LABEL[fam]}", ""]
        for s in sides:
            L += [f"**Used more by {s}**", "", f"| feature | d | {a} | {b} | agree |", "|---|---|---|---|---|"]
            L += [f"| {r['feature']} | {r['d']:+.2f} | {r['rate_a']} | {r['rate_b']} | {r['units_agree']:.0%} |"
                  for r in by[s]]
            L.append("")
    P = R["profiles"]
    L += ["## 4. Profiles", "", "### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)", "",
          "MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words "
          "used once.", "", f"| unit / measure | {a} | {b} | p (Mann–Whitney) |", "|---|---|---|---|"]
    for k, v in P["richness"].items():
        fm = (lambda x: f"{x:.3f}") if v[a][0] < 10 else (lambda x: f"{x:.1f}")
        L.append(f"| {k} | {fm(v[a][0])} ± {fm(v[a][1])} | {fm(v[b][0])} ± {fm(v[b][1])} | {v['p']:.2g} |")
    L += ["", "Per unit (MATTR on lemmas without names):", "", "| unit | MATTR | pieces |", "|---|---|---|"]
    L += [f"| {u} | {v[0]:.3f} | {v[1]} |" for u, v in P["richness_by_unit"].items()]
    L += ["", "### Quoting (per 1,000 words)", "", f"| | {a} | {b} |", "|---|---|---|"]
    L += [f"| {lab} | {P['quoting'][a][k]} | {P['quoting'][b][k]} |" for k, lab in QUOTES.items()]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir")
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--sample", default="sample_cmp.tsv")
    ap.add_argument("--analyzed", default="analyzed_cmp")
    ap.add_argument("--irab", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    (na, ba), (nb, bb) = parse_side(a.a), parse_side(a.b)
    sides = [na, nb]
    metas, feats = load(a.data_dir, a.sample, a.analyzed, a.irab)
    keep = [i for i, m in enumerate(metas) if m["book"] in ba + bb]
    metas, feats = [metas[i] for i in keep], [feats[i] for i in keep]
    idx = list(range(len(metas)))
    y = {i: na if metas[i]["book"] in ba else nb for i in idx}
    by_book = len(ba) >= 2 and len(bb) >= 2
    unit, fold = units_of(metas, idx, by_book)
    fam_names = [f for f in FAMILIES if a.irab or not f.startswith("n")]
    for f in list(FAMILIES):
        if f not in fam_names:
            FAMILIES.pop(f)
    fams = Families(feats, families=fam_names)
    R = {"sides": sides, "books": {na: ba, nb: bb},
         "chunks": {s: sum(1 for i in idx if y[i] == s) for s in sides},
         "held_out": "each book" if by_book else f"each of {BLOCKS} consecutive blocks of both works",
         "separability": {}}
    for name, fs in SETS.items():
        if all(f in fams.mats for f in fs):
            lr, cd = separability(fams, metas, idx, y, fold, fs)
            R["separability"][name] = {"logreg": lr, "cosine": cd}
            print(f"{name:34} logreg {lr[0]:.1%}  cosine {cd[0]:.1%}", flush=True)
    R["consistency"] = consistency(fams, idx, unit, y)
    R["distinctive"] = distinctive(fams, idx, y, unit, sides)
    R["profiles"] = profiles(metas, idx, y, a.data_dir, a.analyzed, feats, sides, unit)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    json.dump(R, open(out / "results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    (out / "report.md").write_text(report(R, sides), encoding="utf-8")
    plot(fams, idx, y, sides, out / "chunks.png", f"{na} vs {nb}: chunks on the first two principal components")
    print("wrote", out)


if __name__ == "__main__":
    main()

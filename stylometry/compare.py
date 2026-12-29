"""What tells two sides apart: two authors, two groups of authors or two works. Used by app/measures.py.

separability   can they be told apart? Logistic regression on passages it did not learn from: each book is hidden in turn, or
               each of 5 consecutive parts of a work. Balanced accuracy over passages (chance 50%) and the verdict on
               each hidden book or part. Cosine Delta alongside.
consistency    are a side's own books (or halves of a work) nearer to each other than to the other side's? Cosine distance.
distinctive    what each side uses more: the size of the difference (d), the rate per 1,000, and in how many of the side's
               books it holds.
plot           the passages on their first two principal components.
"""
import re
from collections import Counter, defaultdict

import numpy as np

from stylometry.methods import zscore, cosine_delta, centroids, pca
from stylometry.profile import readable
from stylometry.irab_features import irab_readable

FAMILIES = {"function": 150, "lemma": 300, "pos": 300, "pattern": 200,
            "nfunc": 200, "nlink": 150, "nrole": 150}
SETS = {
    "function words + clitics": ["function"],
    "lemmas": ["lemma"],
    "POS 1-3-grams": ["pos"],
    "awzān": ["pattern"],
    "iʿrāb (functions, links, roles)": ["nfunc", "nlink", "nrole"],
    "lemma + function + POS + awzān": ["lemma", "function", "pos", "pattern"],
    "all of the above + iʿrāb": ["lemma", "function", "pos", "pattern", "nfunc", "nlink", "nrole"],
}
BLOCKS = 5
SLOTS = ["#2a78d6", "#eb6834"]           # the project's validated categorical palette
LABEL = {"function": "Function words and clitics", "lemma": "Lemmas",
         "pos": "Part-of-speech sequences (أقسام الكلم)", "pattern": "Awzān",
         "nfunc": "Constructions: iʿrāb functions (one word, or two neighbouring words)",
         "nlink": "Constructions: links (what attaches to what)", "nrole": "iʿrāb roles"}


def example_word(t):
    """The word as it stands in the text (قيل، أصحاب، أحسنهم), without و / ف and ال before it."""
    from stylometry.features import bare
    w, d = bare(t["restored"]), t["diac"] or ""
    if len(w) > 3 and w[0] in "وف" and d[:2] in ("وَ", "فَ") and not re.match("[وف]", bare(t["lemma"] or "")):
        w = w[1:]
    if re.match("[بك]ال|لل", w) and len(w) > 4 and not bare(t["lemma"] or "").startswith(w[0]):
        w = "ال" + (w[2:] if w.startswith("لل") else w[3:])         # بالفارسية، للناس
    return w[2:] if len(w) > 4 and w.startswith("ال") and not (t["lemma"] or "").startswith("ال") else w


def separability(fams, metas, idx, y, fold, families, weight=None, units=None, sizes=FAMILIES):
    """weight: how much each chunk counts ({i: w}; without it, all the same). units: what gets a verdict
    of its own, when several of them are hidden in one fold."""
    units = units or fold
    from sklearn.linear_model import LogisticRegression
    spec = [(f, sizes[f]) for f in families]
    pred_lr, pred_cd = {}, {}
    folds = sorted(set(fold.values()))
    for fo in folds:
        te = [i for i in idx if fold[i] == fo]
        tr = [i for i in idx if fold[i] != fo]
        X, _ = fams.select(spec, tr)
        Z = zscore(X, tr)
        ytr = [y[i] for i in tr]
        m = LogisticRegression(C=0.1, max_iter=3000, class_weight="balanced").fit(
            Z[tr], ytr, sample_weight=[weight[i] for i in tr] if weight else None)
        for i, p in zip(te, m.predict(Z[te])):
            pred_lr[i] = p
        cls = sorted(set(ytr))
        C = centroids(Z[tr], ytr, cls)
        for i, j in zip(te, cosine_delta(Z[te], C).argmin(1)):
            pred_cd[i] = cls[j]

    def score(pred):
        sides = sorted(set(y[i] for i in idx))
        bal = float(np.mean([np.average([pred[i] == s for i in idx if y[i] == s],
                                               weights=[weight[i] for i in idx if y[i] == s] if weight else None) for s in sides]))
        verdicts = {}
        for fo in sorted(set(units.values())):
            rows = [i for i in idx if units[i] == fo]
            for s in sorted(set(y[i] for i in rows)):
                r = [i for i in rows if y[i] == s]
                key = fo if len(set(y[i] for i in rows)) == 1 else f"{fo} ({s})"
                verdicts[key] = {"truth": s, "chunks": len(r),
                                 "right": int(sum(pred[i] == s for i in r)),
                                 "verdict": Counter(pred[i] for i in r).most_common(1)[0][0]}
        return bal, verdicts

    return score(pred_lr), score(pred_cd)


def consistency(fams, idx, unit, y, sizes=FAMILIES):
    spec = [(f, n) for f, n in sizes.items() if f in fams.mats]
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


def distinctive(fams, idx, y, unit, sides, k=10, weight=None, sizes=FAMILIES):
    """weight: how much each chunk counts in the means ({i: w}; without it, all the same)."""
    out = {}
    w = np.array([weight[i] if weight else 1.0 for i in idx])
    for fam, n in sizes.items():
        if fam not in fams.mats:
            continue
        M = fams.mats[fam]
        mean = np.asarray(M[idx].T @ w).ravel() / w.sum() if weight else np.asarray(M[idx].mean(0)).ravel()
        cols = np.argsort(-mean)[:n]
        X = M[idx][:, cols].toarray()
        names = [fams.names[fam][j] for j in cols]
        ya = np.array([y[i] == sides[0] for i in idx])
        A, B = X[ya], X[~ya]
        ma, mb = np.average(A, axis=0, weights=w[ya]), np.average(B, axis=0, weights=w[~ya])
        # pooled standard deviation: the squares about each side's mean over the degrees of freedom, n - 1 a side
        # (with weights, their sum less the sum of their squares over it, which is n - 1 when all weigh 1)
        wa, wb = w[ya], w[~ya]
        free = wa.sum() - (wa ** 2).sum() / wa.sum() + wb.sum() - (wb ** 2).sum() / wb.sum()
        sd = np.sqrt((wa @ (A - ma) ** 2 + wb @ (B - mb) ** 2) / max(free, 1e-9))
        sd[sd == 0] = 1
        d = (ma - mb) / sd
        # agreement: share of a side's units whose mean lies beyond the other side's mean
        us = defaultdict(list)
        for r, i in enumerate(idx):
            us[y[i], unit[i]].append(r)
        means = {u: X[rr].mean(0) for u, rr in us.items()}
        rows = []
        for j, nm in enumerate(names):
            lead = sides[0] if d[j] > 0 else sides[1]
            other_mean = (mb if d[j] > 0 else ma)[j]
            mine = [u for u in us if u[0] == lead]
            over = sum(means[u][j] > other_mean for u in mine)
            agree = over / len(mine)
            much = {u: means[u][j] for u in mine}
            first = max(much, key=much.get)
            rows.append({"key": nm,
                         "feature": readable(fam, nm) if fam in ("function", "pattern", "pos")
                         else irab_readable(fam, nm) if fam.startswith("n") else nm,
                         "d": round(float(d[j]), 2), "lead": lead,
                         "rate_a": round(1000 * float(ma[j]), 2),
                         "rate_b": round(1000 * float(mb[j]), 2),
                         "units_agree": round(float(agree), 2), "units": [int(over), len(mine)],
                         "seen": int(((A if d[j] > 0 else B)[:, j] > 0).sum()),       # chunks of its side that have it
                         # the unit that uses it most, and its part when every unit weighs the same
                         "first": [first[1], round(float(much[first] / (sum(much.values()) or 1)), 2)]})
        rows.sort(key=lambda r: -abs(r["d"]))
        out[fam] = {s: [r for r in rows if r["lead"] == s][:k] for s in sides}
    return out


def plot(fams, idx, y, sides, path, title, sizes=FAMILIES):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    spec = [(f, n) for f, n in sizes.items() if f in fams.mats]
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

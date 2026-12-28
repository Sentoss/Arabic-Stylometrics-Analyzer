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
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from stylometry.genre_norm import load
from stylometry.methods import Families, zscore, cosine_delta, centroids, pca
from stylometry.profile import readable
from stylometry.irab_features import irab_readable
from stylometry.richness import chunk_richness

# How the awzan are written (user, 23-24 Dec 2026): "traditional" = the grammarians' wazn of the
# word itself, weighed on its full root (layer2/resources/full_roots.tsv), without person, number
# and gender endings, proper names and الله; "word" = the older CAMeL notation of the whole word.
AWZAN = "traditional"
FAMILIES = {"function": 150, "lemma": 300, "pos": 300, "pattern": 200,
            "nfunc": 200, "nlink": 150, "nrole": 150}
LABEL = {"function": "Function words and clitics", "lemma": "Lemmas",
         "pos": "Part-of-speech sequences (أقسام الكلم)", "pattern": "Awzān",
         "nfunc": "Constructions: iʿrāb functions (one word, or two neighbouring words)",
         "nlink": "Constructions: links (what attaches to what)", "nrole": "iʿrāb roles"}
# families shown in section 3 of the report. With iʿrāb (user, 23 Dec 2026) the
# constructions take the place of the part-of-speech sequences, which are sliding
# windows that often cross phrase boundaries; those stay in the analysis (section 1)
# and in results.json.
SHOWN_IRAB = ["function", "lemma", "nfunc", "nlink", "pattern"]
SHOWN_PLAIN = ["function", "lemma", "pos", "pattern"]
IRAB_NOTE = ("> **Note on the constructions:** they come from layer 2b (irab_v7). On Qur'an verses it was not "
             "trained on, 92% of the functions are right (97% of the verbs); on 374 words of modern "
             "literature, about 93%. It has not been measured on Classical prose. Check each one against "
             "its examples.")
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
QUOTES = {"Q": "Qur'an, woven in", "Q-BLOCK": "Qur'an, quoted at length", "H": "hadith, woven in",
          "H-BLOCK": "hadith, quoted at length", "M": "proverbs, woven in", "M-BLOCK": "proverbs, quoted",
          "ISNAD": "isnads"}
SLOTS = ["#2a78d6", "#eb6834"]           # the project's validated categorical palette


def parse_side(s):
    name, books = s.split("=", 1)
    return name.strip(), [b.strip() for b in books.split(",") if b.strip()]


def traditional_awzan(metas, feats, data_dir, analyzed):
    """Replace each chunk's `pattern` counts by traditional stem awzan. Returns, per chunk,
    the counts of (wazn, lemma, word as written) for the examples, and how many words got a wazn."""
    from stylometry import stem_wazn as sw
    from stylometry.features import read_tokens, core_pattern, bare, CLOSED_POS, UNWEIGHED
    sw.TRADITIONAL = sw.IMPERFECT_PREFIX = True
    cache, pairs, n, none = {}, [], 0, 0
    for m, f in zip(metas, feats):
        c, seen = Counter(), Counter()
        for t in read_tokens(Path(data_dir) / analyzed / f"{m['chunk_id']}.tsv"):
            lem = bare(t["lemma"]) if t["lemma"] else bare(t["restored"])
            pos = t["pos"] or "UNK"
            if (not core_pattern(t["pattern"], t.get("root", "")) or pos in CLOSED_POS or lem in UNWEIGHED
                    or pos == "noun_prop" or lem == "الله"):
                continue
            n += 1
            w = sw.stem_wazn_of(t, cache)
            if w is None:
                none += 1
                continue
            k = pos[:4] + ":" + re.sub("ل[\u064e]?[اى]$", "لَى", re.sub("\u0652$", "", w))
            # (كَتَبْتُ goes with كَتَبَ; دُنْيا and عُقْباه, written with ا, go with أُنْثَى: فُعْلَى)
            c[k] += 1
            seen[k, lem, example_word(t)] += 1
        f["pattern"] = c
        pairs.append(seen)
    return pairs, {"words": n, "no_wazn": none}


def example_word(t):
    """The word as it stands in the text (قيل، أصحاب، أحسنهم), without و / ف and ال before it."""
    from stylometry.features import bare
    w, d = bare(t["restored"]), t["diac"] or ""
    if len(w) > 3 and w[0] in "وف" and d[:2] in ("وَ", "فَ") and not re.match("[وف]", bare(t["lemma"] or "")):
        w = w[1:]
    if re.match("[بك]ال|لل", w) and len(w) > 4 and not bare(t["lemma"] or "").startswith(w[0]):
        w = "ال" + (w[2:] if w.startswith("لل") else w[3:])         # بالفارسية، للناس
    return w[2:] if len(w) > 4 and w.startswith("ال") and not (t["lemma"] or "").startswith("ال") else w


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


def separability(fams, metas, idx, y, fold, families, weight=None, units=None):
    """weight: how much each chunk counts ({i: w}; without it, all the same). units: what gets a verdict
    of its own, when several of them are hidden in one fold."""
    units = units or fold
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


def distinctive(fams, idx, y, unit, sides, k=10, weight=None):
    """weight: how much each chunk counts in the means ({i: w}; without it, all the same)."""
    out = {}
    w = np.array([weight[i] if weight else 1.0 for i in idx])
    for fam, n in FAMILIES.items():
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


def _snippet(seg, pos):
    """The words around an occurrence, its own words in bold; two windows if far apart."""
    words = [w.get("word", "") for w in seg]
    lo, hi = min(pos), max(pos)

    def window(a, b):
        return " ".join(f"**{words[k]}**" if k in pos else words[k]
                        for k in range(max(0, a), min(len(words), b)))
    if hi - lo > 8:
        return "… " + window(lo - 2, lo + 3) + " … " + window(hi - 2, hi + 3) + " …"
    return "… " + window(lo - 3, hi + 4) + " …"


def examples(metas, idx, y, sides, data_dir, analyzed, irab, wanted, per_side=2, lemmas=4,
             pairs=None):
    """Examples from the texts for the features shown in section 3:
    awzan: the commonest lemmas of each side in the wazn (by number of chunks);
    iʿrāb constructions: short passages, from different chunks, with the words in bold."""
    import random
    from stylometry.features import read_tokens, core_pattern, bare, CLOSED_POS, UNWEIGHED
    out = {f: {n: {s: [] for s in sides} for n in names} for f, names in wanted.items()}
    order = list(idx)
    random.Random(0).shuffle(order)                  # spread the examples over the books
    if "pattern" in wanted:
        lem = defaultdict(Counter)
        for i in idx:
            seen = {p[:2] for p in pairs[i] if p[0] in wanted["pattern"]} if pairs else set()
            for t in () if pairs else read_tokens(Path(data_dir) / analyzed / f"{metas[i]['chunk_id']}.tsv"):
                surf = bare(t["restored"])
                l = bare(t["lemma"]) if t["lemma"] else surf
                pos = t["pos"] or "UNK"
                cp = core_pattern(t["pattern"], t.get("root", ""))
                if cp and pos not in CLOSED_POS and l not in UNWEIGHED:
                    k = pos[:4] + ":" + cp
                    if k in wanted["pattern"]:
                        seen.add((k, l))
            for k, l in seen:
                lem[(y[i], k)][l] += 1
        words = defaultdict(Counter)                 # the commonest written word of each lemma
        for i in idx if pairs else ():
            for (k, l, w), n in pairs[i].items():
                if k in wanted["pattern"]:
                    words[y[i], k, l][w] += n
        for (side, k), c in lem.items():
            top = [words[side, k, l].most_common(1)[0][0] if pairs else l for l, _ in c.most_common(lemmas)]
            out["pattern"][k][side] = list(dict.fromkeys(top))
    fams = [f for f in wanted if f.startswith("n")]
    if fams and irab:
        from stylometry.irab_features import occurrences, read_tagged
        need = {(f, n, s) for f in fams for n in wanted[f] for s in sides}
        for i in order:
            if not need:
                break
            p = Path(data_dir) / irab / f"{metas[i]['chunk_id']}.jsonl"
            if not p.exists():
                continue
            side, done = y[i], set()
            for fam, name, seg, pos in occurrences(read_tagged(p)):
                key = (fam, name, side)
                if key in need and key not in done:
                    out[fam][name][side].append(_snippet(seg, pos))
                    done.add(key)                    # one example per chunk
                    if len(out[fam][name][side]) >= per_side:
                        need.discard(key)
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
         "words each (quotations and isnads removed). Pipeline of release 0.1: layer 1, 2a morph_v9, 2b irab_v7 "
         "with 2a's verb rule (`layer2b/morph_rules.py`), in their small copies.", "",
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
          "words or tokens of the family; agree: share of the leading side's units that lean the same way.", "",
          "The tables show the ten features of each kind that separate the sides most. The test uses many more: the "
          + ", ".join(f"{n} commonest {w}" for f, n, w in (("lemma", FAMILIES["lemma"], "lemmas"),
                                                          ("pattern", FAMILIES["pattern"], "awzān"),
                                                          ("function", FAMILIES["function"], "function words")))
          + " and so on.", ""]
    irab = any(f.startswith("n") for f in R["distinctive"])
    if irab:
        L += [IRAB_NOTE, ""]
    EX = R.get("examples", {})
    for fam in (SHOWN_IRAB if irab else SHOWN_PLAIN):
        if fam not in R["distinctive"]:
            continue
        by = R["distinctive"][fam]
        ex = EX.get(fam)
        L += [f"### {LABEL[fam]}", ""]
        if fam == "pattern" and ex:
            z = R.get("awzan", {})
            if z.get("kind") == "traditional":
                L += ["The grammarians' awzān, from each word's full root: قال → فَعَل, يقول → يَفْعُل, شَدَّ → فَعَل, "
                      "قُلْتُ → فُل. Person, number and gender endings and the final vowel are left off, and the "
                      "imperfect is always written with ي. Proper names and الله are not counted; "
                      f"{1 - z['no_wazn'] / z['words']:.1%} of the other content words have a wazn.", ""]
            L += ["Examples: the commonest words of each side in the wazn, as they stand in the texts "
                  "(قيل is فُعِل: the passive of قال, from قُوِلَ)." if z.get("kind") == "traditional" else
                  "Examples: the commonest lemmas of each side in the wazn.", ""]
        for s in sides:
            head = f"| feature | d | {a} | {b} | agree |" + (" examples |" if ex else "")
            L += [f"**Used more by {s}**", "", head, "|---|---|---|---|---|" + ("---|" if ex else "")]
            for r in by[s]:
                row = f"| {r['feature']} | {r['d']:+.2f} | {r['rate_a']} | {r['rate_b']} | {r['units_agree']:.0%} |"
                if ex:
                    e = ex.get(r["key"], {})
                    if fam == "pattern":
                        row += " " + "; ".join(f"{side}: {'، '.join(e.get(side, [])) or '–'}" for side in sides) + " |"
                    else:
                        other = b if s == a else a
                        row += " " + (" / ".join(e.get(s) or e.get(other, [])[:1]) or "–") + " |"
                L.append(row)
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
    ap.add_argument("--awzan", choices=("traditional", "word"), default=AWZAN)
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
    pairs = cover = None
    if a.awzan == "traditional":
        pairs, cover = traditional_awzan(metas, feats, a.data_dir, a.analyzed)
        print("awzan:", cover, flush=True)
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
    shown = SHOWN_IRAB if a.irab else SHOWN_PLAIN
    wanted = {f: {r["key"] for s in sides for r in R["distinctive"][f][s]}
              for f in shown if f in R["distinctive"] and (f == "pattern" or f.startswith("n"))}
    R["examples"] = examples(metas, idx, y, sides, a.data_dir, a.analyzed, a.irab, wanted, pairs=pairs)
    R["awzan"] = {"kind": a.awzan, **(cover or {})}
    R["profiles"] = profiles(metas, idx, y, a.data_dir, a.analyzed, feats, sides, unit)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    json.dump(R, open(out / "results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    (out / "report.md").write_text(report(R, sides), encoding="utf-8")
    plot(fams, idx, y, sides, out / "chunks.png", f"{na} vs {nb}: chunks on the first two principal components")
    print("wrote", out)


if __name__ == "__main__":
    main()

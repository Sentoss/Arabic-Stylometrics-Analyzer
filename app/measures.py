"""The four functions: portrait, comparison, search, attribution. They return plain data
(app/report.py writes it in Arabic). The statistics are those of stylometry/, unchanged."""
import re
from collections import Counter, defaultdict
from math import comb

import numpy as np

from app import quotes
from app.arabic import bare, fold, spell, n_passages
from app.library import THIN
from app.scheme import GROUPS, PARTS, SIZES, SPEC, TEST, WEAK, grouped, occurrences, pronouns
from stylometry import compare as C
from stylometry.methods import Families, cosine_delta, impostors_score, zscore

MIN_SIDE = 4                    # passages a side needs before a statistic is worth showing
MAX_PER_BOOK = 40               # attribution: at most so many passages of one book, spread evenly


DOUBT = ("الحوار بالعامية يرفع هذه النسبة كثيرًا، والبرنامج لا يحلل إلا الفصحى، فلا تعتمد على صرفه وإعرابه في ذلك الحوار. "
         "وإن لم يكن في النص حوار عامي فقد تكون فيه أخطاء مسح ضوئي أو كلمات ملتصقة، فراجعه قبل أن تبني على نتائجه.")


class NotReady(ValueError):
    """What is missing, in Arabic; `args[0]` is a list of sentences."""


def load(lib, books):
    """(metas, feats) of the books' analysed passages; refuses unfinished books."""
    info = {b["id"]: b for b in lib.books()}
    from app.review import of_book
    for b in books:                                  # what the user's own reviewing says of each book
        if b in info:
            info[b]["review"] = of_book(lib, b)[0]
    wait = [info[b]["title"] for b in books if b in info and info[b]["done"] < info[b]["passages"]]
    if wait:
        raise NotReady([f"لم يكتمل تحليل: {'، '.join('«' + w + '»' for w in wait)}. انتظر حتى ينتهي ثم أعد المحاولة."])
    metas, feats = [], []
    for b in books:
        for n, f in lib.feats(b):
            metas.append({"book": b, "n": n, "chunk_id": f"{b:06d}.{n:05d}", "title": info[b]["title"],
                          "author": info[b]["author"], "genre": info[b]["genre"]})
            feats.append(grouped(f))
    return metas, feats, info


def warnings(infos):
    out = []
    thin = [b for b in infos if b["words"] < THIN]
    if thin:
        out.append("نصوص قصيرة لا تكفي للحكم على أسلوب صاحبها (أقل من "
                   f"{THIN:,} كلمة): {'، '.join('«' + b['title'] + '»' for b in thin)}. خذ نتائجها على أنها إشارات فقط.")
    for b in infos:
        if b["doubtful"]:
            out.append(f"في «{b['title']}» كلمات كثيرة لم يعرفها البرنامج ({100 * b['unknown']:.0f}٪، والمعتاد دون 5٪). {DOUBT}")
    dis = [b for b in infos if b["disputed"]]
    if dis:
        out.append(f"كتب نسبتها موضع خلاف: {'، '.join('«' + b['title'] + '»' for b in dis)}.")
    return out


# ------------------------------------------------------------------ examples from the texts
def snippet(words, pos, before=3, after=4):
    lo, hi = min(pos), max(pos)
    if hi - lo > 8:
        a = _marked(words, pos, lo - 2, lo + 3)
        return a + [("…", False)] + _marked(words, pos, hi - 2, hi + 3)
    return _marked(words, pos, lo - before, hi + after)


def _marked(words, pos, a, b):
    return [(words[k], k in pos) for k in range(max(0, a), min(len(words), b))]


def find_examples(lib, metas, y, sides, wanted, per_side=2, max_passages=60):
    """{(group, feature, side): [snippet, …]} for functions and constructions, from different passages."""
    import random
    out, need = defaultdict(list), {(f, n, s) for f, ns in wanted.items() for n in ns for s in sides}
    order = list(range(len(metas)))
    random.Random(0).shuffle(order)
    for i in order[:max_passages * len(sides)]:
        if not need:
            break
        _, segs, _, _ = lib.analysed(metas[i]["book"], metas[i]["n"])
        done = set()
        for fam, name, seg, pos in occurrences(segs):
            k = (fam, name, y[i])
            if k in need and k not in done:
                out[k].append({"words": snippet([w["word"] for w in seg], pos), "title": metas[i]["title"]})
                done.add(k)
                if len(out[k]) >= per_side:
                    need.discard(k)
    return out


def wazn_words(feats, idx, keys, k=4):
    """The commonest written words of each wazn, over the passages idx."""
    c = defaultdict(Counter)
    for i in idx:
        for (w, word), n in feats[i]["wazn_words"].items():
            if w in keys:
                c[w][word] += 1                  # by passages, so that one text's topic does not lead
    return {w: [x for x, _ in v.most_common(k)] for w, v in c.items()}


FULL_VOICE = 10                 # passages from which an author in a group counts as much as any other


def writer(m):
    return m["author"] or f"«{m['title']}»"


def voices(metas, y, sides):
    """For a side with several authors every author weighs the same, however much of him there is (one with
    fewer than FULL_VOICE passages weighs by his length: a few pages are not a style). A side with one
    author stays as it is. Returns ({passage: weight}, {side: [its authors]})."""
    w, who = {}, {}
    for s in sides:
        rows = [i for i in y if y[i] == s]
        n = Counter(writer(metas[i]) for i in rows)
        who[s] = sorted(n)
        total = sum(min(c, FULL_VOICE) for c in n.values())
        for i in rows:
            c = n[writer(metas[i])]
            w[i] = min(c, FULL_VOICE) / c * len(rows) / total if len(n) > 1 else 1.0
    return w, who


def contrast(lib, metas, feats, y, unit, sides, k=10, examples=True, weight=None):
    """What separates two sides, per family, with examples."""
    fams = Families(feats, families=GROUPS)
    idx = list(range(len(feats)))
    whole = C.distinctive(fams, idx, y, unit, sides, k=10**6, weight=weight, sizes=SIZES)      # every feature that was measured
    # On the page: only what recurs. A word met two or three times in a whole book tells of a scene, not a style
    # (it stays in the full lists). Five passages, or half of a side that is shorter than ten.
    least = {s: min(5, (sum(y[i] == s for i in idx) + 1) // 2) for s in sides}
    often = {f: {s: [r for r in rows if r["seen"] >= least[s]] for s, rows in by.items()} for f, by in whole.items()}
    d = {f: {s: rows[:k] for s, rows in by.items()} for f, by in often.items()}
    out = {}
    wanted = {f: {r["key"] for s in sides for r in d[f][s]} for f in ("role", "frame")}
    ex = find_examples(lib, metas, y, sides, wanted) if examples else {}
    ww = {s: wazn_words(feats, [i for i in idx if y[i] == s], {r["key"] for t in sides for r in d["pattern"][t]})
          for s in sides}
    for f in GROUPS:
        out[f] = {}
        for s in sides:
            rows = []
            for r in d[f][s]:
                if abs(r["d"]) < 0.2:
                    continue
                r = dict(r, family=f)
                if f == "pattern":
                    r["words"] = {t: ww[t].get(r["key"], []) for t in sides}
                elif f in ("role", "frame"):
                    r["examples"] = ex.get((f, r["key"], s)) or ex.get((f, r["key"], next(t for t in sides if t != s)), [])[:1]
                rows.append(r)
            out[f][s] = rows
    return out, fams, whole


def richness(feats, idx):
    """{unit/measure: [values]} over the passages long enough to be measured."""
    rows = [feats[i]["rich"] for i in idx if feats[i]["rich"]]
    return {m: np.array([r["lemma_nn"][m] for r in rows]) for m in ("mattr", "mtld", "yule_k", "hapax")} if rows else {}


def by_unit(feats, idx, unit):
    """richness(), with one value for each unit (an author): the mean of his passages."""
    rows = defaultdict(list)
    for i in idx:
        rows[unit(i)].append(i)
    each = [r for r in (richness(feats, ii) for ii in rows.values()) if r]
    return {m: np.array([r[m].mean() for r in each]) for m in each[0]} if each else {}


# How much richness varies without any difference to speak of: the spread (standard deviation) of the books
# of one author, and of one author from another. From 60 books by 19 authors, 26 Dec 2026; mtld and yule_k in
# logarithms. A test over passages called 41% of the pairs of books by one author different (mattr): passages of a
# book are alike, so it tells books apart, not authors. With these spreads, learnt without the author in
# question, about 5 to 10% of such pairs are.
USUAL = {"mattr": (0.032, 0.048), "hapax": (0.029, 0.042), "mtld": (0.228, 0.390), "yule_k": (0.190, 0.333)}


def interval(v):
    return (float(v.mean()), float(1.96 * v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else None)


# ------------------------------------------------------------------ 1. portrait
def numbers(metas, feats, idx, weight, group):
    """The figures of a style over the passages idx, for the portrait and for writers set side by side.
    group: several authors, each weighing the same (weight: voices())."""
    words = sum(feats[i]["words"] * weight[i] for i in idx)
    out = {"richness": {m: interval(v) for m, v in (by_unit(feats, idx, lambda i: writer(metas[i])) if group else richness(feats, idx)).items()}}
    tot = {f: Counter() for f in (*GROUPS, "parts", "nfunc", "nlink")}
    raw = {f: Counter() for f in tot}                # as many times as it stands in the texts
    for i in idx:
        for fam in tot:
            for w, n in feats[i][fam].items():
                raw[fam][w] += n
                tot[fam][w] += n * weight[i] if group else n            # so that every author weighs the same
    single = Counter({n: c for n, c in tot["nfunc"].items() if n.startswith("F:")})
    ns = sum(single.values()) or 1
    verbs = {t: single["F:" + t] for t in ("فعل ماض", "فعل مضارع", "فعل أمر")}
    out["tenses"] = {t: n / (sum(verbs.values()) or 1) for t, n in verbs.items()}
    out["verbs"] = sum(verbs.values()) / ns
    full = max(0, sum(verbs.values()) - sum(tot["parts"]["verb:" + w] for w in WEAK))
    out["naat"] = full / single["F:صفة"] if single["F:صفة"] else None       # after Busemann: see the note in the report
    hid = tot["nlink"]["hidden:yes"] + tot["nlink"]["hidden:no"]
    out["hidden"] = tot["nlink"]["hidden:yes"] / hid if hid else None
    return out, words, tot, raw


ENOUGH = 4000                   # words: a shorter book says little of how far a writer ranges


PIECE = 1500                    # words: a shorter remainder of a book is not set beside its passages of about 2,000


def pieces(metas, feats, idx, group):
    """What the range of a side is taken over: ("writers" | "books" | "passages", [rows of each]). A group's writers,
    a writer's books, or, when there is one book only, its passages."""
    parts = defaultdict(list)
    for i in idx:
        parts[writer(metas[i]) if group else metas[i]["book"]].append(i)
    parts = [ii for ii in parts.values() if sum(feats[i]["words"] for i in ii) >= ENOUGH]
    if len(parts) > 1:
        return ("writers" if group else "books"), parts
    return "passages", [[i] for i in idx if feats[i]["words"] >= PIECE]


def verbs_per_naat(metas, feats, idx, weight, group):
    """{"value", "low", "high", "of"}: the ratio of a side, and its lowest and highest over its pieces()."""
    of, parts = pieces(metas, feats, idx, group)
    each = [numbers(metas, feats, ii, dict.fromkeys(ii, 1.0), False)[0]["naat"] for ii in parts]
    each = [x for x in each if x is not None]
    low, high = (min(each), max(each)) if len(each) > 1 else (None, None)
    return {"value": numbers(metas, feats, idx, weight, group)[0]["naat"], "low": low, "high": high, "of": of}


def describe(lib, books, k=15):
    """The style of one book or of several books together."""
    metas, feats, info = load(lib, books)
    if not feats:
        raise NotReady(["اختر كتابًا واحدًا على الأقل."])
    idx = list(range(len(feats)))
    weight, who = voices(metas, {i: "x" for i in idx}, ["x"])
    who = who["x"]
    group = len(who) > 1
    figures, words, tot, raw = numbers(metas, feats, idx, weight, group)
    size = {fam: sum(c.values()) or 1 for fam, c in tot.items()}
    out = {"books": [info[b] for b in books], "words": sum(f["words"] for f in feats), "passages": len(feats),
           "authors": who, "quotes": quotes.measure(lib, books),
           "warnings": warnings([info[b] for b in books]), **figures}
    out["ratio"] = verbs_per_naat(metas, feats, idx, weight, group)
    out["lemmas"] = [(w, 1000 * n / words) for w, n in tot["content"].most_common(k * 2)]
    out["parts"] = {}                                 # the vocabulary by part of speech: all together, and each word
    for p in PARTS:
        rows = [(w, n) for w, n in tot["parts"].most_common() if w.startswith(p)]
        out["parts"][p] = {"all": 1000 * sum(n for _, n in rows) / words, "rows": [(w, raw["parts"][w], 1000 * n / words) for w, n in rows]}
    out["tools"] = [(w, 1000 * n / words) for w, n in tot["function"].most_common(k * 2)]
    out["rates"] = {f: {w: 1000 * n / size[f] for w, n in tot[f].items()} for f in tot}
    out["counts"] = {f: (sum(raw[f].values()) or 1, [(w, raw[f][w]) for w, _ in tot[f].most_common()] if group else raw[f].most_common()) for f in GROUPS if f != "content"}
    ww = wazn_words(feats, idx, {w for w, _ in tot["pattern"].most_common(200)}, 5)
    out["awzan"] = {}
    for pos in ("verb", "noun", "adj"):
        rows = [(w, n) for w, n in tot["pattern"].most_common() if w.startswith(pos)]
        t = sum(n for _, n in rows) or 1
        out["awzan"][pos] = [(w.split(":", 1)[1], n / t, ww.get(w, [])) for w, n in rows[:k]]
    frames = tot["frame"].most_common(k)
    ex = find_examples(lib, metas, {i: "x" for i in idx}, ["x"], {"frame": {n for n, _ in frames}}, per_side=2)
    out["frames"] = [(n, 1000 * c / words, ex.get(("frame", n, "x"), [])) for n, c in frames]
    out["roles"] = [(n, 1000 * c / words) for n, c in tot["role"].most_common()]
    return out


def cohesion(fams, metas, mine, rounds=2000):
    """Is a side of a comparison a group? mine: the rows of its passages; the others are the other side's. Each
    author is hidden and set against the others of the group and against the other side's authors; and the group
    is set against as many authors drawn by chance from the two sides. None: too few authors for chance to be
    ruled out (three of six can be drawn in 20 ways only)."""
    group = sorted({writer(metas[i]) for i in mine})
    out = sorted({writer(m) for i, m in enumerate(metas) if i not in mine} - set(group))
    if len(group) < 3 or len(out) < 3 or comb(len(group) + len(out), len(group)) < 30:
        return None
    names = group + out
    X, _ = fams.select(SPEC, list(range(len(metas))))
    rows = defaultdict(list)
    for i, m in enumerate(metas):                    # an author of the group is judged by his books in it
        if i in mine or writer(m) not in group:
            rows[writer(m)].append(i)
    P = np.vstack([X[rows[a]].mean(0) for a in names])
    Z = zscore(P, list(range(len(names))))
    k = len(group)
    near = {}
    for i, a in enumerate(group):
        mates, others = Z[[j for j in range(k) if j != i]], Z[k:]
        d = cosine_delta(Z[i:i + 1], np.vstack([mates.mean(0), others.mean(0)]))[0]
        near[a] = bool(d[0] < d[1])
    D = cosine_delta(Z, Z)
    inside = lambda g: D[np.ix_(g, g)].sum() / (len(g) * (len(g) - 1))
    rng = np.random.default_rng(0)
    own = inside(np.arange(k))
    p = (1 + sum(inside(rng.choice(len(names), k, replace=False)) <= own + 1e-12 for _ in range(rounds))) / (rounds + 1)
    return {"near": near, "p": float(p), "others": len(out)}


# ------------------------------------------------------------------ 2. comparison
def compare(lib, a, b, name_a, name_b, progress=lambda done, total: None):
    """Two sides, each one author's books or a group of several authors'."""
    if set(a) & set(b):
        raise NotReady(["الكتاب الواحد لا يكون في الطرفين معًا."])
    if name_a == name_b:
        name_a, name_b = name_a + " (1)", name_b + " (2)"
    metas, feats, info = load(lib, list(a) + list(b))
    sides = [name_a, name_b]
    idx = list(range(len(feats)))
    y = {i: name_a if metas[i]["book"] in a else name_b for i in idx}
    n = {s: sum(y[i] == s for i in idx) for s in sides}
    if min(n.values(), default=0) < 1:
        raise NotReady(["ضع كتابًا واحدًا على الأقل في كل طرف."])
    if len(idx) < 3:
        raise NotReady(["النصان قصيران: كل منهما مقطع واحد، فلا يُعرف أيرجع الفرق إلى الكاتبين أم إلى المصادفة. "
                        "أضف نصوصًا أخرى إلى أحد الطرفين."])
    weight, authors = voices(metas, y, sides)
    groups = [s for s in sides if len(authors[s]) > 1]
    out = {"sides": sides, "books": {name_a: [info[x] for x in a], name_b: [info[x] for x in b]}, "passages": n,
           "words": {s: sum(feats[i]["words"] for i in idx if y[i] == s) for s in sides},
           "warnings": warnings([info[x] for x in list(a) + list(b)]), "separability": None,
           "tested": min(n.values()) >= MIN_SIDE, "groups": groups, "authors": authors}
    ga, gb = {info[x]["genre"] for x in a}, {info[x]["genre"] for x in b}
    if ga != gb and authors[name_a] == authors[name_b] and len(authors[name_a]) == 1:
        out["warnings"].append("الكاتب واحد في الطرفين ونوع الكتب مختلف، فالفروق هنا فروق بين النوعين، أو بين أزمنة الكتابة، عند كاتب واحد.")
    elif ga != gb:
        only = [", ".join(sorted(x or "بلا نوع" for x in g)).replace(", ", "، ") for g in (ga, gb)]
        out["warnings"].append(f"نوع الكتب مختلف في الطرفين ({name_a}: {only[0]}؛ {name_b}: {only[1]})، فبعض الفروق يرجع إلى النوع "
                               + ("لا إلى الكاتبين." if len(authors[name_a]) == len(authors[name_b]) == 1 else "لا إلى ما جمعتَ عليه كل طرف."))
    if len(a) == 1 and len(b) == 1:
        out["warnings"].append("هذه مقارنة بين كتابين، والفرق بين كتابين قد يكون كبيرًا وإن كانا لمؤلف واحد. "
                               "إن أردت المقارنة بين كاتبين فضع لكل منهما كتابين أو أكثر.")
    if min(n.values()) < MIN_SIDE:
        out["warnings"].append(f"أحد الطرفين صغير جدًّا ({n_passages(min(n.values()))}). الفروق أدناه وصف لهذين النصين فقط، "
                               "ولم نختبر قوتها.")
    by_book = len(a) >= 2 and len(b) >= 2
    fold_ = {i: metas[i]["book"] for i in idx}
    c, fams, out["all"] = contrast(lib, metas, feats, y, {i: writer(metas[i]) if y[i] in groups else metas[i]["book"] for i in idx} if by_book or groups else
                       {i: (metas[i]["book"], metas[i]["n"] * 2 // max(1, n[y[i]])) for i in idx}, sides, weight=weight)
    out["features"] = c
    if groups:
        out["separability"] = apart(fams, metas, idx, y, sides, groups, weight, n)
        out["cohesion"] = {s: c for s in groups if (c := cohesion(fams, metas, {i for i in idx if y[i] == s}))}
    if not groups and min(n.values()) >= (MIN_SIDE if by_book else 10):
        if not by_book:                            # consecutive blocks of each side
            fold_ = {}
            for s in sides:
                rows = [i for i in idx if y[i] == s]
                for k, i in enumerate(rows):
                    fold_[i] = k * C.BLOCKS // len(rows)
        (bal, verdicts), _ = C.separability(fams, metas, idx, y, fold_, list(GROUPS), sizes=TEST)
        out["separability"] = {"accuracy": bal, "by_book": by_book, "folds": [
            {**v, "title": info[k]["title"] if by_book else None} for k, v in verdicts.items()]}
    out["quotes"] = {name_a: quotes.measure(lib, a, examples=1), name_b: quotes.measure(lib, b, examples=1)}
    out["naat"] = {s: verbs_per_naat(metas, feats, [i for i in idx if y[i] == s], weight, s in groups) for s in sides}
    rich = {s: richness(feats, [i for i in idx if y[i] == s]) for s in sides}
    if groups:                                     # one value for an author (or for a book, on a side with one author)
        rich = {s: by_unit(feats, [i for i in idx if y[i] == s], lambda i, s=s: writer(metas[i]) if s in groups else metas[i]["book"]) for s in sides}
    if all(rich.values()):
        out["richness"] = {}
        books = {s: len({metas[i]["book"] for i in idx if y[i] == s and feats[i]["rich"]}) for s in sides}
        long = all(sum(y[i] == s and bool(feats[i]["rich"]) for i in idx) >= MIN_SIDE for s in sides)
        for m in rich[name_a]:
            u, v = (float(rich[s][m].mean()) for s in sides)
            var = sum(USUAL[m][1] ** 2 / len(rich[s][m]) if s in groups else USUAL[m][0] ** 2 / books[s] for s in sides)
            usual = 1.96 * var ** 0.5
            if m in ("mtld", "yule_k"):              # these two are compared as proportions
                usual = min(u, v) * (np.exp(usual) - 1)
            out["richness"][m] = {name_a: interval(rich[name_a][m]), name_b: interval(rich[name_b][m]),
                                  "usual": float(usual), "beyond": bool(abs(u - v) > usual) if long else None}
    return out


def apart(fams, metas, idx, y, sides, groups, weight, n):
    """separability() when a side has several authors: each author is hidden whole, with all his books.
    On a side with one author each of his books is hidden, or a fifth of his only book."""
    units = {}
    for s in sides:
        rows = [i for i in idx if y[i] == s]
        books = {metas[i]["book"] for i in rows}
        if s not in groups and len(books) == 1 and len(rows) < 10:
            return None
        for k, i in enumerate(rows):
            units[i] = (f"a {writer(metas[i])}" if s in groups else f"b {metas[i]['book']}" if len(books) > 1
                        else f"c {k * C.BLOCKS // len(rows)}")
    if min(n.values()) < MIN_SIDE:
        return None
    # an author who stands on both sides is hidden from both at once; at most 20 rounds
    names = sorted(set(units.values()))
    turn = {u: k * min(20, len(names)) // len(names) for k, u in enumerate(np.random.default_rng(0).permutation(names))}
    fold = {i: turn[units[i]] for i in idx}
    if any(len({y[i] for i in idx if fold[i] != f}) < 2 for f in set(fold.values())):
        return None
    (bal, verdicts), _ = C.separability(fams, metas, idx, y, fold, list(GROUPS), weight=weight, units=units, sizes=TEST)
    return {"accuracy": bal, "by_book": True, "by_author": True,
            "folds": [{**v, "title": k[2:], "author": k[0] == "a"} for k, v in verdicts.items()]}


# ------------------------------------------------------------------ 3. search
KINDS = ("word", "lemma", "root", "wazn", "function")


def functions(lib=None):
    import json
    from app.engine import model_dirs
    L = json.load(open(model_dirs()[1] / "config.json", encoding="utf-8"))["labels"]
    return sorted({spell(f) for f in L["funcs"]} | {"اسم مجرور"})


def clauses():
    """The functions a clause can have, as the model names them."""
    import json
    from app.engine import model_dirs
    L = json.load(open(model_dirs()[1] / "config.json", encoding="utf-8"))["labels"]
    return [spell(c) for c in L.get("clause", []) if c != "none"]


def matcher(kind, q):
    q = q.strip()
    if not q:
        raise NotReady(["اكتب ما تبحث عنه."])
    if kind == "word":
        w = fold(q)
        return lambda t, g: fold(t["restored"]) == w or fold(t["raw"]) == w
    if kind == "lemma":
        w, voc = fold(q), re.sub("[ـ]", "", q)
        exact = bare(q) != q                       # the user wrote vowels: they must agree
        return lambda t, g: fold(re.sub(r"_\d+$", "", t["lemma"])) == w and (not exact or _vowels(voc, t["lemma"]))
    if kind == "root":
        r = re.sub(r"[\s.\-ـ،,]+", "", q)
        r = re.sub("[أإؤئآ]", "ء", bare(r))
        return lambda t, g: t.get("full_root", "").replace(".", "") == r or bare(t["root"]).replace(".", "") == r
    if kind == "wazn":
        w, exact = fold(q), bare(q) != q
        return lambda t, g: bool(t.get("wazn")) and fold(t["wazn"]) == w and (not exact or _vowels(q, t["wazn"]))
    if kind == "function":
        q = spell(q)                               # the word itself, or a pronoun attached to it
        return lambda t, g: g is not None and (spell(g.get("func")) == q or q in map(spell, pronouns(g)))
    raise NotReady(["نوع البحث غير معروف."])


def _vowels(q, x):
    """Every vowel the user wrote stands in x too; what he left out is free, and so are the last
    letter's vowel (iʿrāb or the verb's ending) and the fatḥa before an alif."""
    def units(s):
        s = re.sub("\u064e(?=[\u0651]?[اآى])", "", s)
        return [(m[0][0], set(m[0][1:]) - {"\u0652"}) for m in re.finditer("[^ً-ْٰ][ً-ْٰ]*", s)]
    a, b = units(q), units(x)
    return len(a) == len(b) and all(u <= v for (_, u), (_, v) in zip(a[:-1], b))


def search(lib, kind, query, books=None, also=None, limit=200, offset=0):
    """also: a second condition on the same word, (kind, query)."""
    tests = [matcher(kind, query)] + ([matcher(*also)] if also and also[1].strip() else [])
    info = {b["id"]: b for b in lib.books() if b["done"] and (not books or b["id"] in books)}
    hits, per, total = [], {}, 0
    for b in info.values():
        n_book = words = 0
        for r in lib.q("select n from passages where book=? and feats is not null order by n", b["id"]):
            tokens, segs, _, _ = lib.analysed(b["id"], r["n"])
            tag = {w["i"]: w for s in segs for w in s}
            for i, t in enumerate(tokens):
                if t["status"] == "not_word":
                    continue
                words += 1
                g = tag.get(i)
                if all(f(t, g) for f in tests):
                    n_book += 1
                    if offset <= total < offset + limit:
                        hits.append({"book": b["id"], "page": t.get("page", ""), "passage": r["n"] + 1,
                                     "before": text_of(tokens[max(0, i - 9):i]).lstrip("،؛:.؟!)»] "), "word": t["raw"],
                                     "after": text_of(tokens[i + 1:i + 10]), "diac": t["diac"], "lemma": t["lemma"],
                                     "root": t.get("full_root", ""), "wazn": t.get("wazn", ""),
                                     "function": spell((g or {}).get("func", ""))})
                    total += 1
        if n_book:
            per[b["id"]] = {"title": b["title"], "author": b["author"], "n": n_book, "rate": 1000 * n_book / max(1, words)}
    return {"kind": kind, "query": query, "total": total, "hits": hits, "offset": offset, "searched": len(info),
            "books": sorted(per.values(), key=lambda x: -x["rate"]), "titles": {k: v["title"] for k, v in info.items()}}


def text_of(tokens):
    out = ""
    for t in tokens:
        out += t["raw"] if t["raw"] in "،؛:.؟!)»]" and out else (" " if out else "") + t["raw"]
    return out


# ------------------------------------------------------------------ 4. who wrote it?
ROLES = ("candidate", "compare", "out")      # may be the answer; a rival only; takes no part
FAR = 300                                     # years between a writer and the text, beyond which he is left out at first


def _year(b):
    """The book's year, or its author's death (CE); None when neither is known."""
    n, era = (b["written"], b["era"]) if b["written"] else (b["death"], b["death_era"])
    return None if n is None else n if era == "م" else round(622 + 0.97 * (n - 1))


def roles(lib, book, chosen=None):
    """[{author, books, same, can, role}]: the library's writers and the part each takes in asking who
    wrote `book`. can: he may be a candidate, having two books, so that the program can hide one and
    see whether it knows him by the other. chosen: {author: role}, the user's choice."""
    target, by = lib.book(book), defaultdict(list)
    for b in lib.books():
        if (b["id"] != book and b["passages"] and b["done"] == b["passages"] and not b["disputed"] and b["author"]
                and b["words"] >= THIN):
            by[b["author"]].append(b)
    when, out = _year(target), []
    for a, bs in by.items():
        years = [y for y in map(_year, bs) if y is not None]
        same = sum(b["genre"] == target["genre"] != "" for b in bs)
        # undated novels, say, beside a dated text of old adab
        far = when is not None and (min(abs(y - when) for y in years) > FAR if years else not same)
        role = "out" if far else "candidate" if len(bs) >= 2 else "compare"
        mine = (chosen or {}).get(a)
        if mine in ROLES and (mine != "candidate" or len(bs) >= 2):
            role = mine
        out.append({"author": a, "books": len(bs), "same": same,
                    "can": len(bs) >= 2, "role": role})
    return sorted(out, key=lambda w: (ROLES.index(w["role"]), w["author"]))


def outsiders(writers):
    """Writers of the text's genre who are not candidates: two of them show what belongs to the genre."""
    return [w["author"] for w in writers if w["role"] == "compare" and w["same"]]


def genre_note(writers):
    """What to say when there are not two outsiders. In our tests (67 books) the correction helped when the
    writer was known from other genres only (1 → 7 of 12), and not when he had a book in the genre (39 → 35 of 55)."""
    if len(outsiders(writers)) >= 2:
        return ""
    s = "لا يُصحَّح أثر النوع، إذ ليس في المكتبة كاتبان من خارج المرشحين لهما كتب من نوع هذا النص. "
    if all(w["same"] for w in writers if w["role"] == "candidate"):
        return s + "وضرر ذلك يسير هنا، لأن لكل مرشح كتابًا من هذا النوع."
    return s + "وبعض المرشحين ليس له كتاب من هذا النوع، فالجواب هنا أضعف كثيرًا."


def requirements(lib, book, chosen=None):
    """(ok, [(met, sentence)], the writers and their parts, a note or "") for asking who wrote `book`."""
    target, writers = lib.book(book), roles(lib, book, chosen)
    cands = [w for w in writers if w["role"] == "candidate"]
    n = sum(w["role"] != "out" for w in writers)
    checks = [
        (target["done"] == target["passages"], "اكتمل تحليل النص المسؤول عنه."),
        (target["words"] >= THIN, f"النص المسؤول عنه لا يقل عن {THIN:,} كلمة (فيه {target['words']:,})."),
        (len(cands) >= 2, "مرشحان أو أكثر (عندك الآن: "
                          f"{'، '.join(w['author'] for w in cands) or 'لا أحد'}). ولا يُرشَّح إلا من له في المكتبة كتابان، "
                          f"لا يقل كل منهما عن {THIN:,} كلمة، ونسبتهما إليه غير مختلف فيها."),
        (n >= 6, f"ستة كتّاب على الأقل غير المستبعدين (عندك {n}). بهم يعرف البرنامج متى يقول: ليس واحدًا من هؤلاء."),
    ]
    return all(ok for ok, _ in checks), checks, writers, genre_note(writers) if len(cands) >= 2 else ""


def who(lib, book, progress=lambda done, total: None, seed=0, chosen=None):
    ok, checks, writers, note = requirements(lib, book, chosen)
    if not ok:
        raise NotReady([s for met, s in checks if not met])
    part = {w["author"]: w["role"] for w in writers}
    cands = sorted(a for a, r in part.items() if r == "candidate")
    info = {b["id"]: b for b in lib.books()}
    use = [b["id"] for b in info.values() if b["id"] != book and b["passages"] and b["done"] == b["passages"]
           and not b["disputed"] and b["words"] >= THIN and part.get(b["author"], "out") != "out"]
    metas, feats, _ = load(lib, [book] + use)
    keep = []                                       # at most MAX_PER_BOOK passages a book
    rows = defaultdict(list)
    for i, m in enumerate(metas):
        rows[m["book"]].append(i)
    for b, r in rows.items():
        keep += r if len(r) <= MAX_PER_BOOK else [r[int(k * len(r) / MAX_PER_BOOK)] for k in range(MAX_PER_BOOK)]
    metas, feats = [metas[i] for i in keep], [feats[i] for i in keep]
    fams = Families(feats, families=GROUPS)
    known = [b for b in use if info[b]["author"] in cands]
    folds = known if len(known) <= 40 else [known[int(k * len(known) / 40)] for k in range(40)]
    rng = np.random.default_rng(seed)
    right, genuine, strangers, refused, total = [], [], [], [], len(folds) + 1

    def judge(test_book, exclude_author=None, rivals=None):
        """Scores of one book against the candidates, learnt from the other books."""
        te = [i for i, m in enumerate(metas) if m["book"] == test_book]
        out = [i for i, m in enumerate(metas) if m["book"] != test_book and m["book"] != book
               and m["author"] != exclude_author]
        cs = [c for c in cands if c != exclude_author]
        tr = [i for i in out if metas[i]["author"] in cs]
        cs = [c for c in cs if any(metas[i]["author"] == c for i in tr)]
        X, _ = fams.select(SPEC, tr)
        Z = zscore(X, out)
        votes = Counter()
        if len(cs) >= 2:
            from sklearn.linear_model import LogisticRegression
            ytr = [metas[i]["author"] for i in tr]
            m = LogisticRegression(C=0.1, max_iter=2000, class_weight="balanced").fit(Z[tr], ytr)
            dec = lambda R: (lambda s: np.stack([-s, s], 1) if s.ndim == 1 else s)(m.decision_function(R))
            s = dec(Z[te])
            same = [i for i in out if metas[i]["author"] not in cs
                    and metas[i]["genre"] == info[test_book]["genre"] != ""]
            if len({metas[i]["author"] for i in same}) >= 2:   # how these candidates score strangers of the genre
                ref = dec(Z[same])
                s = (s - ref.mean(0)) / (ref.std(0) + 1e-9)
            for j in s.argmax(1):
                votes[m.classes_[j]] += 1
        prof = {a: Z[[i for i in out if metas[i]["author"] == a]].mean(0) for a in sorted({metas[i]["author"] for i in out})}
        like = {c: impostors_score(Z[te], prof[c], {a: p for a, p in prof.items() if a != c}, iters=100, rng=rng)
                for c in cs}
        # how much closer the text is to each candidate than to the other writers on average
        names = list(prof)
        d = cosine_delta(Z[te].mean(0, keepdims=True), np.vstack([prof[a] for a in names]))[0]
        near = {c: float(np.delete(d, names.index(c)).mean() - d[names.index(c)]) for c in cs}
        # is a writer who is no candidate nearer than all of them? Then none of them is named
        beaten = min((x for a, x in zip(names, d) if a not in cs), default=np.inf) < min(d[names.index(c)] for c in cs)
        if rivals is not None:                            # the asked text only: how the other writers do, by the same measures
            for i, a in enumerate(names):
                if a not in cs:
                    rivals.append({"author": a, "near": float(np.delete(d, i).mean() - d[i]), "likeness": float(impostors_score(
                        Z[te], prof[a], {x: p for x, p in prof.items() if x != a}, iters=100, rng=np.random.default_rng(seed + 1)))})
        return votes, like, near, len(te), bool(beaten)

    def best(votes, like, near, n, beaten):
        """The candidate with most passages and rounds; the nearness breaks a tie."""
        return max(like, key=lambda c: (votes[c] / n + like[c], near[c]))

    for k, b in enumerate(folds):
        progress(k, total)
        a = info[b]["author"]
        r = judge(b)
        w = best(*r)
        right.append({"title": info[b]["title"], "truth": a, "answer": w, "ok": w == a})
        genuine.append(r[2][w] if w == a and not r[4] else -9.0)
        r = judge(b, exclude_author=a)                 # the same book when its author is not in the library
        strangers.append(r[2][best(*r)])
        refused.append(r[4])
    progress(total - 1, total)

    def limit_of(xs):
        """The nearness that nine strangers' books in ten do not pass (all of them, when they are few)."""
        return float(np.quantile(xs, 0.9)) if len(xs) >= 10 else max(xs)
    limit = limit_of(strangers)
    wrong = np.mean([x > limit_of(strangers[:i] + strangers[i + 1:]) and not refused[i] for i, x in enumerate(strangers)])
    others = []
    v, l, near, n, beaten = judge(book, rivals=others)
    w = best(v, l, near, n, beaten)
    first = max(others, key=lambda o: (o["likeness"], o["near"]), default=None)
    closer = first["author"] if first and first["likeness"] > max(l.values()) else max(others, key=lambda o: o["near"])["author"] if beaten else None
    accepted = near[w] > limit and not closer
    return {"book": info[book], "warnings": warnings([info[book]]), "note": note,
            "rivals": sorted(({**o, "books": sum(info[b]["author"] == o["author"] for b in use)} for o in others),
                             key=lambda o: (-o["likeness"], -o["near"])),
            "compared": [a for a in part if part[a] == "compare"], "left_out": [a for a in part if part[a] == "out"],
            "candidates": sorted(
                [{"author": c, "books": sum(info[b]["author"] == c for b in use), "share": v[c] / n, "likeness": float(l[c]),
                  "near": near[c]} for c in l], key=lambda r: (-r["share"] - r["likeness"], -r["near"])),
            "closer": closer, "answer": w if accepted else None, "nearest": w, "limit": limit, "tests": right,
            "right": sum(r["ok"] for r in right), "accepted_genuine": float(np.mean([g > limit for g in genuine])),
            "accepted_strangers": float(wrong),
            "same_genre": all(any(info[b]["genre"] == info[book]["genre"] for b in use if info[b]["author"] == c) for c in l)}

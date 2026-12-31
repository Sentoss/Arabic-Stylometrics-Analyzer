"""Several writers side by side (مقارنة وصفية): the same rows for all of them, and no verdict. A figure is the
portrait's own (measures.numbers); under it stands how far the writer's books, or the group's writers, range."""
from app import quotes
from app.scheme import GROUPS, PARTS
from app.measures import NotReady, load, matcher, numbers, voices, warnings, writer

MOST = 5                        # columns that can still be read next to each other
ENOUGH = 4000                   # words: a shorter book says little of how far a writer ranges
POS = ("verb", "noun", "adj")


def scan(lib, tests, book):
    """{passage: [how often each of the user's own rows is met]}, over the whole text."""
    out = {}
    for r in lib.q("select n from passages where book=? and feats is not null order by n", book):
        tokens, segs, _, _ = lib.analysed(book, r["n"])
        tag = {w["i"]: w for s in segs for w in s}
        c = out[r["n"]] = [0] * len(tests)
        for i, t in enumerate(tokens):
            if t["status"] != "not_word":
                g = tag.get(i)
                for j, f in enumerate(tests):
                    c[j] += bool(f(t, g))
    return out


def values(got, metas, feats, idx, weight, found, n_own):
    """{row: figure} of one column, or of one book in it."""
    fig, words, tot, _ = got
    out = {("rich", m): v[0] for m, v in fig["richness"].items()}
    out |= {("verb", "all"): fig["verbs"], ("verb", "hidden"): fig["hidden"], ("verb", "naat"): fig["naat"], **{("verb", t): x for t, x in fig["tenses"].items()}}
    out |= {("function", w): 1000 * n / words for w, n in tot["function"].items()}
    out |= {("parts", w): 1000 * n / words for w, n in tot["parts"].items()}
    out |= {("total", p): 1000 * sum(n for w, n in tot["parts"].items() if w.startswith(p)) / words for p in PARTS}
    out |= {(f, w): 1000 * n / words for f in ("role", "frame") for w, n in tot[f].items()}
    for p in POS:
        rows = {w: n for w, n in tot["pattern"].items() if w.startswith(p)}
        out |= {("pattern", w): n / sum(rows.values()) for w, n in rows.items()}
    for j in range(n_own):
        out["own", j] = 1000 * sum(weight[i] * found[metas[i]["book"]][metas[i]["n"]][j] for i in idx) / words
    return out


ZERO = (*GROUPS, "parts", "total", "own", "quote")      # here a missing figure means: not once


def beside(lib, sides, names, own=(), progress=lambda d, t: None):
    """sides: lists of books; a book may stand in more than one. own: [(kind, query)], rows the user asked for."""
    if len(sides) < 2:
        raise NotReady(["ضع كتابًا أو مؤلفًا في عمودين على الأقل."])
    if len(sides) > MOST:
        raise NotReady([f"أكثر ما يتسع له الجدول {MOST} أعمدة."])
    tests = [matcher(*x) for x in own]
    every = list(dict.fromkeys(b for s in sides for b in s))
    metas, feats, info = load(lib, every)
    where = {}
    for i, m in enumerate(metas):
        where.setdefault(m["book"], []).append(i)
    found, quoted = {}, {}
    for k, b in enumerate(every):
        progress(k, len(every))
        found[b] = scan(lib, tests, b) if tests else {}
        quoted[b] = quotes.measure(lib, [b], examples=0)

    def quoting(books):
        """The rate of each kind, as in the portrait: None where a book of poetry counts its verse as text."""
        words = sum(info[b]["words"] for b in books) or 1
        out = {("quote", k): 1000 * sum(quoted[b]["kinds"][k]["n"] for b in books) / words for k in quotes.KINDS}
        if all(quoted[b]["verse"]["in_text"] for b in books):
            out["quote", "V"] = None
        return out

    cols = []
    for books, name in zip(sides, names):
        idx = [i for b in books for i in where.get(b, [])]
        if not idx:
            raise NotReady([f"لا كتاب اكتمل تحليله في «{name}»."])
        weight, who = voices(metas, dict.fromkeys(idx, "x"), ["x"])
        group = len(who["x"]) > 1
        got = numbers(metas, feats, idx, weight, group)
        col = {"name": name, "books": [info[b] for b in books], "authors": who["x"], "group": group,
               "v": values(got, metas, feats, idx, weight, found, len(own)) | quoting(books), "raw": got[3],
               "own": [sum(c[j] for b in books for c in found[b].values()) for j in range(len(own))],
               "words": sum(feats[i]["words"] for i in idx)}
        parts = {}                                   # what the range is taken over: a group's writers, a writer's books
        for i in idx:
            parts.setdefault(writer(metas[i]) if group else metas[i]["book"], []).append(i)
        parts = [ii for ii in parts.values() if sum(feats[i]["words"] for i in ii) >= ENOUGH]
        col["parts"] = len(parts)
        col["each"] = []
        if len(parts) > 1:
            one = dict.fromkeys(idx, 1.0)
            col["each"] = [values(numbers(metas, feats, ii, one, False), metas, feats, ii, one, found, len(own))
                           | quoting(list(dict.fromkeys(metas[i]["book"] for i in ii))) for ii in parts]
        cols.append(col)

    def row(key):
        """The figures of a row: [(value, lowest, highest)] over the columns."""
        out = []
        for c in cols:
            v = c["v"].get(key, 0.0 if key[0] in ZERO else None)
            each = [x for x in (u.get(key, 0.0 if key[0] in ZERO else None) for u in c["each"]) if x is not None]
            out.append((v, min(each), max(each)) if len(each) > 1 and v is not None else (v, None, None))
        return out

    def commonest(fam, k, start=""):
        """The k commonest of every column, together, the commonest of all first."""
        keys = set()
        for c in cols:
            mine = [(x, w) for (f, w), x in c["v"].items() if f == fam and w.startswith(start)]
            keys |= {w for _, w in sorted(mine, key=lambda t: (-t[0], t[1]))[:k]}
        mean = lambda w: sum(c["v"].get((fam, w), 0) for c in cols)
        return [((fam, w), row((fam, w))) for w in sorted(keys, key=lambda w: (-mean(w), w))]

    fixed = lambda fam, ks: [((fam, k), row((fam, k))) for k in ks]
    ws = warnings([info[b] for b in every])
    kinds = [{b["genre"] for b in c["books"]} for c in cols]
    if any(g != kinds[0] for g in kinds):
        ws.append("نوع الكتب ليس واحدًا في الأعمدة كلها ("
                  + "؛ ".join(f"{c['name']}: {'، '.join(sorted(x or 'بلا نوع' for x in g))}" for c, g in zip(cols, kinds)) + "). فبعض ما تراه من فروق يرجع إلى النوع.")
    return {"cols": [{k: v for k, v in c.items() if k not in ("v", "each", "raw")} for c in cols], "warnings": ws,
            "shared": sum(sum(b in s for s in sides) > 1 for b in every),
            "own": [(x, row(("own", j)), [c["own"][j] for c in cols]) for j, x in enumerate(own)],
            "richness": fixed("rich", ("mattr", "mtld", "yule_k", "hapax")),
            "verbs": fixed("verb", ("all", "فعل ماض", "فعل مضارع", "فعل أمر", "hidden", "naat")),
            "function": commonest("function", 15), "awzan": {p: commonest("pattern", 7, p) for p in POS},
            "role": commonest("role", 10 ** 6), "frame": commonest("frame", 12), "quotes": fixed("quote", quotes.KINDS), "parts": {p: fixed("total", (p,)) + commonest("parts", 10, p) for p in PARTS},
            "all": {f: commonest(f, 10 ** 6) for f in GROUPS if f != "content"} | {p: commonest("parts", 10 ** 6, p) for p in PARTS},
            "raw": [{f: c["raw"][f] for f in (*GROUPS, "parts")} for c in cols]}

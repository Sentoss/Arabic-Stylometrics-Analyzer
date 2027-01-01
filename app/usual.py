"""«المعتاد من الفرق»: how far apart two sides may stand in richness of vocabulary without it telling of the writers.

It is Fisher's least significant difference: t × √(s² × (1/a + 1/b)). s is how much the books of one writer differ:
the spread of books about their own writer's average, pooled over the writers; a and b are the books of each side.
Where a side is a group of several writers, s is the spread of writers about each other, and a their number.
mtld and yule_k are measured in logarithms, and compared as proportions.

s is the program's own (OURS), or comes from books that the user chose in the settings, as an equation (app/groups.py).
Tried on 57 modern books by 15 writers (1 Jan 2027), each time learnt from some writers and tried on the rest: learnt
from two writers or from ten it calls 8 to 9% of the pairs of books by one writer different, and 28% of the pairs by two
(mattr). OURS: none, and 8%. From few books the limit itself is unsteady: with 3 writers from 3.7 to 8.7 points, with
10 from 4.8 to 6.4. Hence LEAST."""
import numpy as np

from app import groups, settings

# (the books of a writer, the writers) in 60 books by 19 authors, most of them of the third and fourth centuries and
# Mahfouz's, 26 Dec 2026. A test over passages called 41% of the pairs of books by one author different (mattr):
# passages of a book are alike, so it tells books apart, not authors.
OURS = {"mattr": (0.032, 0.048), "hapax": (0.029, 0.042), "mtld": (0.228, 0.390), "yule_k": (0.190, 0.333)}
LEAST = 10                     # books beyond the first of each writer; and writers beyond the first
LOG = ("mtld", "yule_k")
_kept = {}                     # {(library, book): (what it was made from, {measure: average})}


def work(b):
    """What counts as one book: the volumes of a work are one."""
    return b["work"] or b["id"]


def _averages(lib, book):
    """({measure: average of the book's passages}, passages measured), remembered until the book's analysis changes."""
    made = tuple(lib.q("select count(*), sum(length(feats)), max(made) from passages where book=? and feats is not null", book)[0])
    k = (str(lib.path), book)
    if _kept.get(k, (None,))[0] != made:
        rich = [f["rich"]["lemma_nn"] for _, f in lib.feats(book) if f["rich"]]
        _kept[k] = made, ({m: float(np.mean([r[m] for r in rich])) for m in OURS} if rich else {}, len(rich))
    return _kept[k][1]


def learn(lib, expr):
    """s from the books of an equation → {"s": {measure: (books, writers or None)}, "df": (…, …), "writers", "books",
    "titles", "formula"}. Only writers of two books or more tell how a writer differs from himself."""
    r = groups.resolve(lib, expr)
    info, by = {b["id"]: b for b in lib.books()}, {}
    for i in r["ids"]:
        v, n = _averages(lib, i)
        if n and info[i]["author"]:
            by.setdefault(info[i]["author"], {}).setdefault(work(info[i]), []).append((v, n))
    value = lambda parts, m: (np.log if m in LOG else float)(sum(v[m] * n for v, n in parts) / sum(n for _, n in parts))
    several = {a: w for a, w in by.items() if len(w) > 1}
    books = sum(map(len, several.values()))
    df = books - len(several), len(by) - 1
    if df[0] < LEAST:
        raise groups.Wrong(f"هذه الكتب لا تكفي. يلزم {LEAST} كتب على الأقل بعد الكتاب الأول لكل كاتب، مثل خمسة كتّاب لكل منهم ثلاثة كتب، "
                           f"وفيما اخترتَ {df[0]}. ولا يُحسب من ليس له إلا كتاب واحد، ولا كتاب بلا مؤلف، ولا ما لم يكتمل تحليله.")
    s = {}
    for m in OURS:
        x = {a: [value(p, m) for p in w.values()] for a, w in by.items()}
        within = (sum(float(np.var(x[a])) * len(x[a]) for a in several) / df[0]) ** 0.5
        s[m] = within, float(np.std([np.mean(v) for v in x.values()], ddof=1)) if df[1] >= LEAST else None
    titles = sorted((a, info[i]["title"]) for i in r["ids"] if (a := info[i]["author"]) in several)
    return {"s": s, "df": df, "writers": len(several), "books": books, "titles": titles, "formula": r["formula"]}


def current(lib):
    """The figure in force. {"ours": True} is the program's; "why": the chosen books could not be used."""
    ours = {"ours": True, "s": OURS, "df": (None, None)}
    expr = settings.load()["usual"]
    if not expr:
        return ours
    try:
        return learn(lib, expr) | {"ours": False}
    except groups.Wrong as e:
        return ours | {"why": str(e)}


def limit(figure, m, sides):
    """sides: [(0 one writer's books | 1 a group of writers, the sum of the squares of its parts' shares)]: for a books
    of equal length that sum is 1/a; a long book beside short ones counts for more, so there are fewer in effect."""
    from scipy.stats import t
    var, loose = [0.0, 0.0], 0.0
    for kind, share in sides:
        s = figure["s"][m][kind]
        var[kind] += (OURS[m][kind] if s is None else s) ** 2 * share
    for kind, v in enumerate(var):
        known = figure["df"][kind] and figure["s"][m][kind] is not None
        loose += v * v / figure["df"][kind] if known else 0.0
    return float((t.ppf(0.975, sum(var) ** 2 / loose) if loose else 1.96) * sum(var) ** 0.5)


def pair(figure, m="mattr"):
    """The limit between two single books."""
    return limit(figure, m, [(0, 1.0), (0, 1.0)])

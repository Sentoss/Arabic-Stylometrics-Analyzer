"""مجموعات: books chosen by an equation, (وفيات القرن الثالث ∪ وفيات القرن الرابع) − التوحيدي.

An expression is a tree. A leaf names a set of books:
  {"kind": "book", "v": 12}      {"kind": "author", "v": "الجاحظ"}   {"kind": "genre", "v": "رواية"}
  {"kind": "death", "v": "هـ3"}  {"kind": "written", "v": "د1950"}  {"kind": "group", "v": 2}   {"kind": "all"}
and a branch joins its parts by one sign: {"op": "∪" | "∩" | "−", "of": [ … ]}. One sign to a
branch, so mixed signs always have brackets. − takes away the second, third … from the first.
Groups are saved as recipes: a book that is added later and matches is in the group.

The periods: a hijri century (هـ3), or from 1800 on a CE century (م20) and its decades (د1950).
"""
import json
import re

from app.arabic import fold

SIGNS = "∪∩−"
ORD = ["", "الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن", "التاسع", "العاشر", "الحادي عشر",
       "الثاني عشر", "الثالث عشر", "الرابع عشر", "الخامس عشر", "السادس عشر", "السابع عشر", "الثامن عشر", "التاسع عشر",
       "العشرون", "الحادي والعشرون"]
GEN = {20: "العشرين", 21: "الحادي والعشرين"}
TENS = {0: "العقد الأول", 10: "العقد الثاني", 20: "عشرينيات", 30: "ثلاثينيات", 40: "أربعينيات", 50: "خمسينيات", 60: "ستينيات", 70: "سبعينيات",
        80: "ثمانينيات", 90: "تسعينيات"}
MODERN = 1800
DEEP = 40


class Wrong(ValueError):
    """What is wrong with an expression, in Arabic."""


# ------------------------------------------------------------------ periods
def to_ce(n, era):
    return n if era == "م" else round(622 + 0.97 * (n - 1))


def periods(a, b, era):
    """The periods that a year, or the years a–b, touch: «هـ3», or «م20» and «د1950»."""
    b = b or a
    if not a or not 1 <= a <= b <= (2100 if era == "م" else 1500):        # no year, or one that cannot be: 1937هـ
        return []
    if to_ce(a, era) < MODERN <= to_ce(b, era):                 # 1790–1810: hijri up to 1800, and from there on CE
        last = MODERN - 1 if era == "م" else max(y for y in range(a, b) if to_ce(y, era) < MODERN)
        return periods(a, last, era) + periods(MODERN, to_ce(b, era), "م")
    if to_ce(a, era) >= MODERN:
        a, b = to_ce(a, era), to_ce(b, era)
        return [f"م{c}" for c in range((a - 1) // 100 + 1, (b - 1) // 100 + 2)] + [f"د{d}" for d in range(a // 10 * 10, b + 1, 10)]
    if era == "م":
        a, b = (max(1, round((x - 622) / 0.97 + 1)) for x in (a, b))
    return [f"هـ{c}" for c in range((a - 1) // 100 + 1, (b - 1) // 100 + 2)]


def period_name(v):
    if v.startswith("هـ"):
        return f"القرن {ORD[int(v[2:])]} الهجري"
    n = int(v[1:])
    if v[0] == "م":
        return f"القرن {GEN.get(n, ORD[n])}"
    c = n // 100 + 1
    ten = TENS[n % 100]
    return f"{ten} {'من ' if n % 100 < 20 else ''}القرن {GEN.get(c, ORD[c])}"


def label(leaf, books, groups):
    k, v = leaf["kind"], leaf.get("v")
    if k == "book":
        return next((b["title"] for b in books if b["id"] == v), "كتاب محذوف")
    if k == "group":
        return next((g["name"] for g in groups if g["id"] == v), "مجموعة محذوفة")
    if k == "author":
        return v or "مؤلف غير مذكور"
    if k == "genre":
        return v or "بلا نوع"
    if k == "all":
        return "المكتبة كلها"
    if k == "disputed":
        return "مختلف في نسبته"
    if v == "":
        return "بلا تاريخ وفاة" if k == "death" else "بلا تاريخ تأليف"
    return ("وفيات " if k == "death" else "كُتبت في ") + period_name(v)


# ------------------------------------------------------------------ what the library offers
def tags(b):
    """The leaves that a book belongs to by itself."""
    out = [("book", b["id"]), ("author", b["author"]), ("genre", b["genre"]), ("all", None)]
    out += [("disputed", "1")] if b["disputed"] else []
    out += [("death", p) for p in periods(b["death"], None, b["death_era"]) or [""]]
    out += [("written", p) for p in periods(b["written"], b["written_to"], b["era"]) or [""]]
    return out


def saved(lib):
    return [{"id": r["id"], "name": r["name"], "expr": json.loads(r["expr"])} for r in lib.q("select * from groups order by name")]


def offer(lib):
    """Everything that can be put in an equation: [{kind, v, name, books, find}]."""
    books, groups = lib.books(), saved(lib)
    count = {}
    for b in books:
        for t in tags(b):
            count[t] = count.get(t, 0) + 1

    def row(kind, v, n):
        leaf = {"kind": kind, "v": v}
        name = label(leaf, books, groups)
        more = ""
        if kind in ("death", "written") and v:
            n0 = int(re.sub(r"\D", "", v))
            more = f"{n0} {n0}{'هـ' if v.startswith('هـ') else 'م'}" + (f" ال{name}" if v[0] == "د" else "")
        return {**leaf, "name": name, "books": n, "find": fold(name + " " + more)}

    def order(t):
        v = t[1] or ""
        if t[0] in ("death", "written"):
            return (v == "", {"ه": 0, "م": 1, "د": 2}.get(v[:1], 3), int(re.sub(r"\D", "", v) or 0))
        return (0, 0, str(v))
    out = [row("group", g["id"], len(books_of(g["expr"], books, groups))) for g in groups]
    for kind in ("all", "death", "written", "disputed", "genre", "author", "book"):
        out += [row(*t, count[t]) for t in sorted((t for t in count if t[0] == kind), key=order)]
    return out


# ------------------------------------------------------------------ evaluation
def check(x, deep=0):
    if deep > DEEP or not isinstance(x, dict):
        raise Wrong("المعادلة غير مفهومة.")
    if "op" in x:
        if x["op"] not in SIGNS or not isinstance(x.get("of"), list) or not x["of"]:
            raise Wrong("المعادلة ناقصة.")
        return {"op": x["op"], "of": [check(y, deep + 1) for y in x["of"]]}
    if x.get("kind") not in ("book", "author", "genre", "death", "written", "disputed", "group", "all"):
        raise Wrong("المعادلة غير مفهومة.")
    v = x.get("v")
    return {"kind": x["kind"], "v": int(v) if x["kind"] in ("book", "group") else None if x["kind"] == "all" else "1" if x["kind"] == "disputed" else str(v or "")}


def books_of(x, books, groups, inside=()):
    """The ids of an expression's books."""
    if "op" in x:
        parts = [books_of(y, books, groups, inside) for y in x["of"]]
        out = set(parts[0])
        for p in parts[1:]:
            out = out | p if x["op"] == "∪" else out & p if x["op"] == "∩" else out - p
        return out
    if x["kind"] == "group":
        if x["v"] in inside:
            raise Wrong("المجموعة لا تكون جزءًا من نفسها.")
        g = next((g for g in groups if g["id"] == x["v"]), None)
        return books_of(g["expr"], books, groups, (*inside, x["v"])) if g else set()
    t = (x["kind"], x["v"])
    return {b["id"] for b in books if t in tags(b)}


def write(x, books, groups, top=True):
    """«(القرن الثالث ∪ القرن الرابع) − التوحيدي»"""
    if "op" not in x:
        return label(x, books, groups)
    s = f" {x['op']} ".join(write(y, books, groups, False) for y in x["of"])
    return s if top or len(x["of"]) == 1 else f"({s})"


def leaves(x):
    return [y for z in x["of"] for y in leaves(z)] if "op" in x else [x]


def resolve(lib, x):
    """{ids, waiting, name, formula}: the books of an expression whose analysis is complete; `waiting`
    are the titles of those left out because it is not. name: what to call it in a report."""
    x = check(x)
    books, groups = lib.books(), saved(lib)
    ids = books_of(x, books, groups)
    on = [b for b in books if b["id"] in ids]
    text = write(x, books, groups)
    authors = {b["author"] for b in on}
    if "op" not in x:
        name = text
    elif all(y["kind"] == "book" for y in leaves(x)) and x["op"] == "∪":       # books one by one
        name = next(iter(authors)) if len(authors) == 1 and "" not in authors else ""
    elif x["op"] == "−" and "op" not in x["of"][0] and all(y.get("kind") == "disputed" for y in x["of"][1:]):
        name = label(x["of"][0], books, groups)                                 # «الجاحظ − مختلف في نسبته» is still الجاحظ
    else:
        name = text
    return {"ids": [b["id"] for b in on if b["done"] == b["passages"]], "waiting": [b["title"] for b in on if b["done"] < b["passages"]],
            "titles": [[b["title"], b["author"]] for b in on if b["done"] == b["passages"]], "disputed": sum(b["disputed"] for b in on),
            "authors": len({b["author"] or b["title"] for b in on}),
            "name": name if "op" not in x or len(name) <= 30 else "", "formula": text, "recipe": "op" in x or x["kind"] != "book",
            "missing": [y for y in leaves(x) if not books_of(y, books, groups)]}


# ------------------------------------------------------------------ the user's own groups
def save(lib, name, x, i=None):
    name = re.sub(r"\s+", " ", str(name or "")).strip()
    if not name:
        raise Wrong("اكتب اسم المجموعة.")
    if re.search(r"[∪∩−()]", name):
        raise Wrong("لا تضع في الاسم علامة من علامات المعادلة.")
    x, groups = check(x), saved(lib)
    if any(g["name"] == name and g["id"] != i for g in groups):
        raise Wrong(f"عندك مجموعة باسم «{name}». اختر اسمًا آخر.")
    if i is not None:                              # a changed group must not contain itself
        books_of(x, [], [{**g, "expr": x} if g["id"] == i else g for g in groups], (i,))
        lib.run("update groups set name=?, expr=? where id=?", name, json.dumps(x, ensure_ascii=False), i)
        return i
    return lib.run("insert into groups(name, expr) values(?,?)", name, json.dumps(x, ensure_ascii=False)).lastrowid


def remove(lib, i):
    users = [g["name"] for g in saved(lib) if g["id"] != i and any(y == {"kind": "group", "v": i} for y in leaves(g["expr"]))]
    if users:
        raise Wrong(f"هذه المجموعة مستعملة في: {'، '.join('«' + u + '»' for u in users)}. احذفها منها أولًا.")
    lib.run("delete from groups where id=?", i)


# ------------------------------------------------------------------ equations typed at the command line
def read(lib, text):
    """«(وفيات القرن الثالث الهجري ∪ 12) − الجاحظ» → an expression. A number is a book's number."""
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    rows = offer(lib)
    own = sorted({r["name"] for r in rows if re.search(r"[∪∩−()]", r["name"])}, key=len, reverse=True)
    for i, name in enumerate(own):                 # «أدب قديم (أخبار ونوادر)»: these brackets are the name's
        text = text.replace(name, f"\x00{i}\x00")
    parts = [p.strip() for p in re.split(r"([∪∩−()])", text) if p.strip()]

    def leaf(s):
        s = re.sub("\x00(\\d+)\x00", lambda m: own[int(m[1])], s)
        if s.isdigit():
            return {"kind": "book", "v": int(s)}
        hit = [r for r in rows if fold(r["name"]) == fold(s)]
        hit = [r for r in hit if r["kind"] != "book"] or hit
        if len(hit) != 1:
            raise Wrong(f"لا نعرف «{s}»." if not hit else f"«{s}» اسم لأكثر من شيء. استعمل رقم الكتاب.")
        return {"kind": hit[0]["kind"], "v": hit[0]["v"]}

    def branch(i):
        of, op = [], None
        while True:
            if i >= len(parts) or parts[i] in "∪∩−)":
                raise Wrong("المعادلة ناقصة.")
            if parts[i] == "(":
                x, i = branch(i + 1)
                if i >= len(parts):
                    raise Wrong("أغلق القوس.")
                i += 1
            else:
                x, i = leaf(parts[i]), i + 1
            of.append(x)
            if i >= len(parts) or parts[i] == ")":
                return (of[0] if len(of) == 1 else {"op": op, "of": of}), i
            if parts[i] not in SIGNS:
                raise Wrong("ضع علامة بين كل اسمين.")
            if op and parts[i] != op:
                raise Wrong("إذا اجتمعت علامتان مختلفتان فاستعمل الأقواس.")
            op, i = parts[i], i + 1
    x, i = branch(0)
    if i < len(parts):
        raise Wrong("في المعادلة قوس زائد.")
    return x

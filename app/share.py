"""Books from another library file (library.db), with their analysis: «أضف مكتبة».

The file may come from a stranger, so nothing in it is trusted. It is opened for reading only; its
values are unpacked by a reader that knows plain data and nothing else (library.unpack: no code can
run); and every value is checked before it enters this library. The words of an analysis must be those
of the text, and what is counted in them (all that the comparisons use) is counted again here, never taken
from the file. An analysis that is not as it should be is left behind and the book is analysed here; a
text that is not is refused. Groups and reviewed samples stay behind: they are the other user's.
"""
import json
import math
import sqlite3
import time
import zlib

from app.library import ANALYSIS, AR, FEATS_VERSION, GENRES, SHORT, now_called, pack, unknown, unpack

MANY = 3_000_000                     # values in one part of a passage; a real one has some 50,000
NEED = {"books": {"id", "title", "author", "genre", "death"}, "passages": {"book", "n", "text"}}
TOKEN = ("raw", "restored", "status", "lemma", "pos", "root", "pattern", "diac", "morph")


class NotALibrary(ValueError):
    """What is wrong with the file, in Arabic."""


class Bad(ValueError):
    """A value that is not what it should be."""


def _open(path):
    try:
        db = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro&immutable=1", uri=True)
        db.row_factory = sqlite3.Row
        db.execute("pragma trusted_schema=off")
        tables = {r["name"] for r in db.execute("select name from sqlite_master where type='table'")}
        cols = {t: {r["name"] for r in db.execute(f"pragma table_info({t})")} for t in NEED if t in tables}
    except (sqlite3.Error, ValueError):
        raise NotALibrary("هذا الملف ليس مكتبة من مكتبات القائف، أو أنه تالف.")
    if set(cols) != set(NEED) or any(NEED[t] - cols[t] for t in NEED):
        db.close()
        raise NotALibrary("هذا الملف ليس مكتبة من مكتبات القائف.")
    return db, cols


def _some(db, cols, table, want, where="", *args):
    """The columns that the file has; an older version had fewer."""
    have = [c for c in want if c in cols[table]]
    return [dict.fromkeys(want) | dict(r) for r in db.execute(f"select {', '.join(have)} from {table} {where}", args)]


# ------------------------------------------------------------------ checks
def _line(x, most=300):
    if x is None:
        return ""
    if not isinstance(x, str):
        raise Bad("not text")
    return " ".join("".join(c for c in x if c.isprintable() or c == " ").split())[:most]


def _whole(x, lo, hi):
    return x if type(x) is int and lo <= x <= hi else None


def plain(x):
    """Raise Bad unless x holds plain values only, and not too many."""
    todo, n = [x], 0
    while todo:
        y = todo.pop()
        n += 1
        if n > MANY:
            raise Bad("too much")
        if type(y) is dict:
            for k in y:
                if not (type(k) in (str, int) or type(k) is tuple and all(type(z) in (str, int) for z in k)):
                    raise Bad("key")
            todo.extend(y.values())
        elif type(y) in (list, tuple):
            todo.extend(y)
        elif type(y) is float:
            if not math.isfinite(y):
                raise Bad("number")
        elif not (y is None or type(y) in (str, int, bool)):
            raise Bad(type(y).__name__)
    return x


def _parts(x):
    """The text of a passage: [(page, text)]."""
    if type(plain(x)) is not list or not all(type(p) in (tuple, list) and len(p) == 2 for p in x):
        raise Bad("parts")
    if not all(type(t) is str and (g is None or type(g) in (str, int)) for g, t in x):
        raise Bad("parts")
    return [(None if g is None else _line(str(g), 40), t) for g, t in x]


def _verse(x):
    if x is None:
        return None
    if type(plain(x)) is not list or not all(type(v) in (tuple, list) and len(v) == 3 and type(v[0]) is int and type(v[2]) is str
                                             and (v[1] is None or type(v[1]) in (str, int)) for v in x):
        raise Bad("verse")
    return [(a, None if g is None else _line(str(g), 40), t) for a, g, t in x]


def _analysis(tokens, segs, parts):
    """Raise Bad unless the two have the shape that this version writes, and are the analysis of this text."""
    for x in (tokens, segs):
        plain(x)
    if type(tokens) is not list or type(segs) is not list:
        raise Bad("shape")
    for t in tokens:
        if type(t) is not dict or any(k not in t for k in TOKEN) or type(t["raw"]) is not str or type(t["status"]) is not str:
            raise Bad("token")
        if any(not (v is None or type(v) is str) for k, v in t.items() if k != "page"):
            raise Bad("token")
    for s in segs:
        if type(s) is not list or any(type(w) is not dict or not (w.get("i") is None or type(w["i"]) is int and 0 <= w["i"] < len(tokens)) for w in s):
            raise Bad("segment")
        if any(not (v is None or type(v) in (str, int, float, bool)) for w in s for v in w.values()):
            raise Bad("segment")
    text = [w for _, t in parts for w in AR.findall(t)]
    # letter by letter, in the text's order (before 0.3.2 a word could be split in two); a few words may be left out
    letters, mine = "".join(text), "".join(w for t in tokens for w in AR.findall(t["raw"]))
    here = iter(letters)
    if len(letters) - len(mine) > 50 + len(letters) // 50 or not all(c in here for c in mine):
        raise Bad("the words of another text")
    if not 0.8 * len(text) <= sum(t["status"] != "not_word" for t in tokens) <= 1.25 * len(text) + 5:
        raise Bad("words")


def _counted(tokens, segs, old):
    """The counts of a passage, made here. old: its awzan are from before 0.3.1; the worker puts them right from
    the dictionary, and until then the file's own count serves, where the words do not have theirs."""
    from app.engine import features, saved_awzan
    words = [t for t in tokens if t["status"] != "not_word"]
    if all("wazn" in t for t in words):
        return features(tokens, segs, saved_awzan)
    awzan = [old.get(k) if type(plain(old)) is dict else None for k in ("pattern", "wazn_words")]
    if any(type(x) is not dict or any(type(v) is not int or not 0 < v <= len(words) for v in x.values()) for x in awzan):
        raise Bad("awzan")
    if any(type(k) is not str for k in awzan[0]) or any(type(k) is not tuple or len(k) != 2 for k in awzan[1]):
        raise Bad("awzan")
    return features(tokens, segs, lambda _: awzan)


# ------------------------------------------------------------------ the two steps
def contents(lib, path):
    """What the file holds: [{id, title, author, genre, words, here, analysed}]."""
    db, cols = _open(path)
    try:
        prints = {r["fingerprint"] for r in lib.q("select fingerprint from books")}
        names = {(b["title"], b["author"]) for b in lib.books()}
        out = []
        ready = "sum(p.feats is not null and p.version=?)" if {"feats", "version"} <= cols["passages"] else "0 * ?"
        done = {r["book"]: (r["n"], r["k"]) for r in db.execute(f"select book, count(*) n, {ready} k from passages p group by book", (FEATS_VERSION,))}
        for b in _some(db, cols, "books", ("id", "title", "author", "genre", "words", "fingerprint"), "order by author, title"):
            if type(b["id"]) is not int or b["id"] not in done:
                continue
            n, k = done[b["id"]]
            t, a = _line(b["title"]) or "بلا عنوان", _line(b["author"], 120)
            out.append({"id": b["id"], "title": t, "author": a, "genre": _genre(b["genre"]), "words": _whole(b["words"], 0, 10**9) or 0,
                        "here": b["fingerprint"] in prints, "name": (t, a) in names, "analysed": bool(k) and k == n})
        return out
    except (sqlite3.Error, Bad, OverflowError):
        raise NotALibrary("بيانات الكتب في هذا الملف تالفة.")
    finally:
        db.close()


def _genre(g):
    g = now_called(_line(g, 60))
    return g if g in GENRES else "نوع آخر"


def bring(lib, path, ids, tell=lambda done, total: None):
    """Add these books of the file. → {added, here, refused: [title], anew: [title]} (anew: without a usable analysis)."""
    db, cols = _open(path)
    out = {"added": 0, "here": 0, "refused": [], "anew": []}
    try:
        for k, i in enumerate(ids):
            tell(k, len(ids))
            b = _some(db, cols, "books", ("id", "title", "author", "genre", "death", "death_era", "disputed", "source", "verses", "left_out",
                                          "written", "written_to", "era", "about"), "where id=?", i)
            if not b:
                continue
            try:
                how = _book(lib, db, cols, b[0])
            except (Bad, ValueError, TypeError, KeyError, AttributeError, EOFError, IndexError, OverflowError, RecursionError, MemoryError, zlib.error, sqlite3.Error) as e:
                print(f"a book of the other library was refused: {type(e).__name__}: {e}", flush=True)
                try:
                    out["refused"].append(_line(b[0]["title"]) or "بلا عنوان")
                except Bad:
                    out["refused"].append("بلا عنوان")
                continue
            if how == "here":
                out["here"] += 1
                continue
            out["added"] += 1
            if how == "anew":
                out["anew"].append(_line(b[0]["title"]))
        tell(len(ids), len(ids))
        return out
    finally:
        db.close()


def _year(x, era, least=1):
    """A year of its calendar, or None: 0.1 kept every year of death as hijri, 1937 too."""
    return _whole(x, least, 2100 if era == "م" else 1500)


def _book(lib, db, cols, b):
    era = b["death_era"] if b["death_era"] in ("هـ", "م") else "هـ"
    y = b["era"] if b["era"] in ("هـ", "م") else ""
    written = _year(b["written"], y) if y else None
    try:
        left = {k: v for k, v in json.loads(b["left_out"] or "{}").items() if k in ("footnotes", "verses", "headings") and type(v) is int and 0 <= v < 10**7}
    except (ValueError, AttributeError, TypeError, RecursionError):
        left = {}
    meta = {"title": _line(b["title"]) or "بلا عنوان", "author": _line(b["author"], 120), "genre": _genre(b["genre"]),
            "death": _year(b["death"], era), "death_era": era, "disputed": int(b["disputed"] == 1), "source": _line(b["source"]),
            "verses": b["verses"] if b["verses"] in ("auto", "yes", "no") else "auto", "left_out": json.dumps(left), "written": written,
            "written_to": _year(b["written_to"], y, written) if written else None, "era": y if written else "", "about": int(b["about"] == 1)}
    rows, words, crc, anew, first = [], 0, 0, False, True
    ns = [r["n"] for r in db.execute("select n from passages where book=? order by n", (b["id"],))]
    for n, old in enumerate(ns):
        p = _some(db, cols, "passages", ("page_from", "page_to", "text", "tokens", "irab", "feats", "version", "verse", "awzan", "made"),
                  "where book=? and n=?", b["id"], old)[0]
        parts = _parts(unpack(p["text"]))
        for _, t in parts:                         # the same sum as Library.add makes of the whole text
            crc = zlib.crc32((t if first else " " + t).encode(), crc)
            first = False
        k = sum(len(AR.findall(t)) for _, t in parts)
        words += k
        done = (None,) * 7
        if p["version"] == FEATS_VERSION and p["feats"] is not None:
            try:
                tokens, segs = unpack(p["tokens"]), unpack(p["irab"])
                _analysis(tokens, segs, parts)
                feats = _counted(tokens, segs, unpack(p["feats"]))
                own = p["awzan"] == 1 and all("wazn" in t for t in tokens if t["status"] != "not_word")
                done = (*map(pack, (tokens, segs, feats)), FEATS_VERSION, unknown(tokens), 1 if own else None, _whole(p["made"], 1, ANALYSIS))
            except (Bad, ValueError, TypeError, KeyError, AttributeError, EOFError, IndexError, ArithmeticError, zlib.error):
                pass
        anew |= done[0] is None
        verse = _verse(unpack(p["verse"]))
        rows.append((n, _line(p["page_from"], 40) if type(p["page_from"]) is str else None, _line(p["page_to"], 40) if type(p["page_to"]) is str else None,
                     k, pack(parts), None if verse is None else pack(verse), *done))
    if words < SHORT:
        raise Bad("short")
    with lib.lock, lib.db:
        if lib.has(str(crc)) is not None:
            return "here"
        c = lib.db.execute(f"insert into books({', '.join(meta)}, added, words, fingerprint) values({', '.join('?' * (len(meta) + 3))})",
                           (*meta.values(), time.time(), words, str(crc)))
        lib.db.executemany("insert into passages(book, n, page_from, page_to, words, text, verse, tokens, irab, feats, version, unknown, awzan, made) "
                           "values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [(c.lastrowid, *r) for r in rows])
    return "anew" if anew else "added"

"""Books that go from one library to another: «أرسلها» (send) and «أضف مكتبة» (contents, bring).

The file is one of three, told apart by the tables in it: a library.db (texts, details, analyses); an originals.db
(the books' files, with their details); or a file made by «أرسلها», which has either or both. What arrives goes to
its own place: files to originals.db, the rest to library.db.

The file may come from a stranger, so nothing in it is trusted. It is opened for reading only; its
values are unpacked by a reader that knows plain data and nothing else (library.unpack: no code can
run); and every value is checked before it enters this library. The words of an analysis must be those
of the text, and what is counted in them (all that the comparisons use) is counted again here, never taken
from the file. An analysis that is not as it should be is left behind and the book is analysed here; a
text that is not is refused. Groups and reviewed samples stay behind: they are the other user's.
"""
import json
import math
import re
import sqlite3
import tempfile
import time
import zlib
from collections import Counter
from pathlib import Path

from app import originals
from corpus.openiti import words_in
from app.plays import PLAY
from app.library import AR, FEATS_VERSION, GENRES, SHORT, now_called, pack, unknown, unpack

MANY = 3_000_000                     # values in one part of a passage; a real one has some 50,000
NEED = {"books": {"id", "title", "author", "genre", "death"}, "passages": {"book", "n", "text"}}
FILES = {"print", "words", "name", "data"}                # an originals table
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
        cols = {t: {r["name"] for r in db.execute(f"pragma table_info({t})")} for t in (*NEED, "originals") if t in tables}
    except (sqlite3.Error, ValueError):
        raise NotALibrary("هذا الملف ليس مكتبة من مكتبات القائف، أو أنه تالف.")
    if set(NEED) - set(cols) or any(NEED[t] - cols[t] for t in NEED):
        for t in NEED:                                  # no library in it: files alone, perhaps
            cols.pop(t, None)
    if FILES - cols.get("originals", set()):
        cols.pop("originals", None)
    else:
        cols["originals"].add("rowid")
    if not cols:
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
    # letter by letter, in the text's order (before 0.4.0 a word could be split in two); a few words may be left out
    letters, mine = "".join(text), "".join(w for t in tokens for w in AR.findall(t["raw"]))
    here = iter(letters)
    if len(letters) - len(mine) > 50 + len(letters) // 50 or not all(c in here for c in mine):
        raise Bad("the words of another text")
    n = sum(len(words_in(t)) for _, t in parts)
    if not 0.8 * n <= sum(t["status"] != "not_word" for t in tokens) <= 1.25 * n + 5:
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
    """What the file holds: [{id, title, author, genre, words, here, analysed}]. A book that is there as a file
    alone has a number below zero. update: for a text that is here, why its analysis is better than mine (better)."""
    db, cols = _open(path)
    try:
        prints = {r["fingerprint"]: r["id"] for r in lib.q("select id, fingerprint from books")}
        names = {(b["title"], b["author"]) for b in lib.books()}
        out, keys = [], set()
        if "books" not in cols:
            return _files(db, cols, prints, names, keys)
        ready = "sum(p.feats is not null and p.version=?)" if {"feats", "version"} <= cols["passages"] else "0 * ?"
        rules = "min(case when p.feats is not null then ifnull(p.made, 1) end)" if {"feats", "made"} <= cols["passages"] else "1"
        done = {r["book"]: (r["n"], r["k"], _whole(r["r"], 1, 999) or 1) for r in
                db.execute(f"select book, count(*) n, {ready} k, {rules} r from passages p group by book", (FEATS_VERSION,))}
        for b in _some(db, cols, "books", ("id", "title", "author", "genre", "words", "fingerprint"), "order by author, title"):
            keys.add((b["fingerprint"], b["words"]))
            if type(b["id"]) is not int or b["id"] < 0 or b["id"] not in done:
                continue
            n, k, rule = done[b["id"]]
            here = prints.get(b["fingerprint"])
            t, a = _line(b["title"]) or "بلا عنوان", _line(b["author"], 120)
            out.append({"id": b["id"], "title": t, "author": a, "genre": _genre(b["genre"]), "words": _whole(b["words"], 0, 10**9) or 0,
                        "here": here is not None, "update": None if here is None else better(_mine(lib, here), (n, k or 0, rule, 0)),
                        "name": (t, a) in names, "analysed": bool(k) and k == n, "part": bool(k) and k < n})
        return out + _files(db, cols, prints, names, keys)
    except (sqlite3.Error, Bad, OverflowError):
        raise NotALibrary("بيانات الكتب في هذا الملف تالفة.")
    finally:
        db.close()


def _files(db, cols, prints, names, but):
    """The books that are in the originals table alone."""
    out = []
    if "originals" in cols:
        for r in _some(db, cols, "originals", ("rowid", "print", "words", "name", "details"), "order by rowid"):
            if type(r["rowid"]) is not int or r["rowid"] < 1 or (r["print"], r["words"]) in but:
                continue
            d = _details(r["details"])
            t, a = _line(d.get("title")) or _stem(r["name"]), _line(d.get("author"), 120)
            out.append({"id": -r["rowid"], "title": t, "author": a, "genre": _genre(d.get("genre")), "words": _whole(r["words"], 0, 10**9) or 0,
                        "here": r["print"] in prints, "update": None, "name": (t, a) in names, "analysed": False})
    return sorted(out, key=lambda b: (b["author"], b["title"]))


def _stem(name):
    return _line(re.sub("_+", " ", Path(_line(name)).stem)) or "بلا عنوان"


def _details(x):
    try:
        d = json.loads(x) if type(x) is str and len(x) < 20_000 else {}
    except (ValueError, RecursionError):
        d = {}
    return d if type(d) is dict else {}


def _genre(g):
    g = now_called(_line(g, 60))
    return g if g in GENRES or g == PLAY else "نوع آخر"


def bring(lib, path, ids, tell=lambda done, total: None, update=False):
    """Add these books of the file. → {added, updated, here, waiting, refused: [title], anew: [title], unused: [title]}.
    update: a text that is here gets the file's analysis, where that is better; unused: it was damaged, and mine stays.
    waiting: how many came without an analysis, or with part of one; anew: those whose analysis is of no use."""
    db, cols = _open(path)
    out = {"added": 0, "updated": 0, "here": 0, "waiting": 0, "refused": [], "anew": [], "unused": []}
    try:
        for k, i in enumerate(ids):
            tell(k, len(ids))
            if i < 0:
                title, how = _alone(lib, db, cols, -i)
                out["added"] += how == "raw"
                out["waiting"] += how == "raw"
                out["here"] += how == "here"
                if how == "refused":
                    out["refused"].append(title)
                continue
            if "books" not in cols:
                continue
            b = _some(db, cols, "books", ("id", "title", "author", "genre", "death", "death_era", "disputed", "source", "verses", "left_out",
                                          "written", "written_to", "era", "about", "fingerprint", "words"), "where id=?", i)
            if not b:
                continue
            try:
                how = _book(lib, db, cols, b[0], update)
            except (Bad, ValueError, TypeError, KeyError, AttributeError, EOFError, IndexError, OverflowError, RecursionError, MemoryError, zlib.error, sqlite3.Error) as e:
                print(f"a book of the other library was refused: {type(e).__name__}: {e}", flush=True)
                try:
                    out["refused"].append(_line(b[0]["title"]) or "بلا عنوان")
                except Bad:
                    out["refused"].append("بلا عنوان")
                continue
            if how in ("here", "updated"):
                out[how] += 1
                continue
            if how == "unused":
                out["unused"].append(_line(b[0]["title"]))
                continue
            out["added"] += 1
            out["waiting"] += how == "raw"
            if how == "anew":
                out["anew"].append(_line(b[0]["title"]))
        tell(len(ids), len(ids))
        return out
    finally:
        lib.name_plays()                       # an older version had one genre for plays
        db.close()


def _year(x, era, least=1):
    """A year of its calendar, or None: 0.1 kept every year of death as hijri, 1937 too."""
    return _whole(x, least, 2100 if era == "م" else 1500)


def _file(db, cols, where, *args):
    """A row of the originals table; its file unpacked into `bytes`, within limits."""
    if "originals" not in cols:
        return None
    r = _some(db, cols, "originals", ("rowid", "print", "words", "name", "reader", "details"), where, *args)
    if not r:
        return None
    size = db.execute("select length(data), typeof(data) from originals where rowid=?", (r[0]["rowid"],)).fetchone()
    if size[1] != "blob" or size[0] > originals.LARGEST:
        raise Bad("size")
    data = db.execute("select data from originals where rowid=?", (r[0]["rowid"],)).fetchone()[0]
    return r[0] | {"bytes": originals.unpacked(data)}


def _write(r, folder):
    """The file in this folder, under a name made here; OpenITI's names say who wrote the book, and are kept."""
    from app.readers import KINDS, OPENITI_NAME
    name = r["name"] if type(r["name"]) is str else ""
    if not (OPENITI_NAME.match(name) and re.fullmatch(r"[A-Za-z0-9.\-]{1,150}", name) and not name.endswith(".")):
        s = Path(name).suffix.lower()
        name = "book" + (s if s in KINDS else "")
    p = Path(folder) / name
    p.write_bytes(r["bytes"])
    return p


def _alone(lib, db, cols, i):
    """A book that is in the file as its original alone: read here, and analysed here. → (title, what became of it)"""
    from app import readers
    from app.library import Here
    title = "بلا عنوان"
    try:
        r = _file(db, cols, "where rowid=?", i)
        if r is None:
            return title, "none"
        d = _details(r["details"])
        title = _line(d.get("title")) or _stem(r["name"])
        if lib.has(r["print"]) is not None:
            return title, "here"
        with tempfile.TemporaryDirectory() as folder:
            p = _write(r, folder)
            b = readers.read(p)
            meta = _meta({**dict.fromkeys(originals.DETAILS), **d}) if d else {"title": title, "genre": b.genre or "نوع آخر"}
            n, how = lib.add(b, file=p, **meta)
        if how != "new":
            return title, "here"
        if d:
            lib.update(n, **meta)                      # what the sender left empty stays empty, whatever the file says
        return title, "raw"
    except Here:
        return title, "here"
    except Exception as e:                             # a file made by anyone can be wrong in any way
        print(f"a file of the other library was refused: {type(e).__name__}: {e}", flush=True)
        return title, "refused"


def _keep(lib, db, cols, b, i):
    """The file of a book that has just come, kept for later readings, if it is really the file of this text."""
    from app import readers
    try:
        r = _file(db, cols, "where print=? and words=?", b["fingerprint"], b["words"])
        if r is None:
            return
        with tempfile.TemporaryDirectory() as folder:
            p = _write(r, folder)
            mine = lib.book(i)
            rows, _, _, print_ = lib._rows(readers.read(p), mine["genre"], mine["verses"])
            if print_ != originals.key(lib, i)[0]:     # another version's reader may differ a little
                count = lambda parts: Counter(w for ps in parts for _, t in ps for w in words_in(t))
                x, y = count(r[3] for r in rows), count(unpack(q["text"]) for q in lib.q("select text from passages where book=?", i))
                if (x & y).total() < 0.9 * max(x.total(), y.total()):
                    raise Bad("the file of another text")
            originals.put(lib, i, p, _whole(r["reader"], 1, readers.READER))
    except Exception as e:                             # the book is there without it
        print(f"a file that came with a book was left out: {type(e).__name__}: {e}", flush=True)


def _meta(b):
    """The details of a book, each what it should be."""
    era = b["death_era"] if b["death_era"] in ("هـ", "م") else "هـ"
    y = b["era"] if b["era"] in ("هـ", "م") else ""
    written = _year(b["written"], y) if y else None
    return {"title": _line(b["title"]) or "بلا عنوان", "author": _line(b["author"], 120), "genre": _genre(b["genre"]),
            "death": _year(b["death"], era), "death_era": era, "disputed": int(b["disputed"] == 1), "source": _line(b["source"]),
            "verses": b["verses"] if b["verses"] in ("auto", "yes", "no") else "auto", "written": written,
            "written_to": _year(b["written_to"], y, written) if written else None, "era": y if written else "", "about": int(b["about"] == 1)}


def _read(db, cols, b):
    """A book of the file, every value checked → (what was left out, its passages as they are saved here, words,
    the sum of its text, was an analysis of no use, is one missing)."""
    try:
        left = {k: v for k, v in json.loads(b["left_out"] or "{}").items() if k in ("footnotes", "verses", "headings") and type(v) is int and 0 <= v < 10**7}
    except (ValueError, AttributeError, TypeError, RecursionError):
        left = {}
    rows, words, crc, anew, missing, first = [], 0, 0, False, False, True
    ns = [r["n"] for r in db.execute("select n from passages where book=? order by n", (b["id"],))]
    for n, old in enumerate(ns):
        p = _some(db, cols, "passages", ("page_from", "page_to", "text", "tokens", "irab", "feats", "version", "verse", "awzan", "made"),
                  "where book=? and n=?", b["id"], old)[0]
        parts = _parts(unpack(p["text"]))
        for _, t in parts:                         # the same sum as Library.add makes of the whole text
            crc = zlib.crc32((t if first else " " + t).encode(), crc)
            first = False
        k = sum(len(words_in(t)) for _, t in parts)
        words += k
        done = (None,) * 7
        if p["version"] == FEATS_VERSION and p["feats"] is not None:
            try:
                tokens, segs = unpack(p["tokens"]), unpack(p["irab"])
                _analysis(tokens, segs, parts)
                feats = _counted(tokens, segs, unpack(p["feats"]))
                own = p["awzan"] == 1 and all("wazn" in t for t in tokens if t["status"] != "not_word")
                done = (*map(pack, (tokens, segs, feats)), FEATS_VERSION, unknown(tokens), 1 if own else None, _whole(p["made"], 1, 999))      # a later version may have made it
            except (Bad, ValueError, TypeError, KeyError, AttributeError, EOFError, IndexError, ArithmeticError, zlib.error):
                pass
        missing |= done[0] is None
        anew |= done[0] is None and p["feats"] is not None        # it had one, and it is of no use here
        verse = _verse(unpack(p["verse"]))
        rows.append((n, _line(p["page_from"], 40) if type(p["page_from"]) is str else None, _line(p["page_to"], 40) if type(p["page_to"]) is str else None,
                     k, pack(parts), None if verse is None else pack(verse), *done))
    if words < SHORT:
        raise Bad("short")
    return json.dumps(left), rows, words, str(crc), anew, missing


def _book(lib, db, cols, b, update):
    left, rows, words, print_, anew, missing = _read(db, cols, b)
    if lib.has(print_) is not None:
        return _update(lib, db, cols, b, left, rows, print_, anew or missing) if update else "here"
    meta = _meta(b) | {"left_out": left}
    with lib.lock, lib.db:
        if lib.has(print_) is not None:
            return "here"
        c = lib.db.execute(f"insert into books({', '.join(meta)}, added, words, fingerprint) values({', '.join('?' * (len(meta) + 3))})",
                           (*meta.values(), time.time(), words, print_))
        lib.db.executemany(PASSAGE, [(c.lastrowid, *r) for r in rows])
    _keep(lib, db, cols, b, c.lastrowid)
    return "anew" if anew else "raw" if missing else "added"


PASSAGE = ("insert into passages(book, n, page_from, page_to, words, text, verse, tokens, irab, feats, version, unknown, awzan, made) "
           "values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)")


def _update(lib, db, cols, b, left, rows, print_, broken):
    """Put the file's analysis in place of mine, for a text that is here. The book keeps its details, groups and samples."""
    if broken:                                         # mine stays, whole
        return "unused"
    with lib.lock, lib.db:
        i = lib.q("select id from books where fingerprint=?", print_)[0]["id"]
        if not better(_mine(lib, i), (len(rows), len(rows), min(r[-1] or 1 for r in rows), 0)):
            return "here"
        old = lib.q("select text, verse, feats is not null k from passages where book=? order by n", i)
        if any(r[5] is None for r in rows) and all(r["verse"] is not None for r in old):      # its verse was not kept there, and is here
            text = lambda x: [t for _, t in unpack(x)]
            if [text(r["text"]) for r in old] != [text(r[4]) for r in rows]:
                return "here"
            rows, left = [(*r[:5], o["verse"], *r[6:]) for r, o in zip(rows, old)], None
        lib.db.execute("delete from passages where book=?", (i,))
        lib.db.executemany(PASSAGE, [(i, *r) for r in rows])
        if left:
            lib.db.execute("update books set left_out=? where id=?", (left, i))
        if any(r["k"] for r in old):
            lib.db.execute("update reviews set version=0 where book=?", (i,))      # they judged the analysis that went
    if originals.key(lib, i) not in originals.kept(lib):
        _keep(lib, db, cols, b, i)
    return "updated"


def _mine(lib, i):
    """How far a book of this library is analysed: (passages, how many are done, their oldest rules, their newest)."""
    r = lib.q("select count(*) n, sum(feats is not null and version=?) k, min(case when feats is not null and version=? then ifnull(made, 1) end) a, "
              "max(case when feats is not null and version=? then ifnull(made, 1) end) z from passages where book=?", *[FEATS_VERSION] * 3, i)[0]
    return r["n"], r["k"] or 0, r["a"] or 0, r["z"] or 0


def better(mine, theirs):
    """Is their analysis worth taking? "newer": made by newer rules; "whole": finished, and mine is not. Never one that
    is unfinished itself, or older than a part of mine."""
    n, done, oldest, newest = mine
    if theirs[1] < theirs[0] or theirs[2] < newest:
        return None
    return "whole" if done < n else "newer" if theirs[2] > oldest else None


# ------------------------------------------------------------------ sending
ANALYSED = ("tokens", "irab", "feats", "version", "unknown", "awzan", "made")


def weigh(lib, ids):
    """What a file of these books would take: {texts, full: bytes, bare: how many have no file of their own}."""
    marks, kept = ",".join("?" * len(ids)), originals.kept(lib)
    keys = {r["id"]: (r["fingerprint"], r["words"]) for r in lib.q(f"select id, fingerprint, words from books where id in ({marks})", *ids)}
    own = originals.sizes(lib)
    texts = full = 0
    for r in lib.q("select book, sum(length(text) + ifnull(length(verse), 0)) t, sum(ifnull(length(tokens), 0) + ifnull(length(irab), 0) + ifnull(length(feats), 0)) a "
                   f"from passages where book in ({marks}) group by book", *ids):
        file = own.get(keys[r["book"]], 0)
        texts += file or r["t"]
        full += file + r["t"] + r["a"]
    return {"texts": texts, "full": full, "bare": sum(k not in kept for k in keys.values())}


def send(lib, ids, path, analysis, tell=lambda done, total: None):
    """Write these books to a new file: the file each came from, with its details; and with analysis the texts and
    analyses too. A book that has no file goes with its text. No groups, samples, or other books. → how many"""
    path = Path(path)
    path.unlink(missing_ok=True)
    out = sqlite3.connect(path)
    sent = 0
    try:
        out.executescript("pragma journal_mode=off; pragma user_version=1; " + originals.TABLE)
        out.execute("attach ? as lib", (str(lib.path),))
        want = {t: [r[1] for r in out.execute(f"pragma lib.table_info({t})")] for t in NEED}
        for t in NEED:
            out.execute(out.execute("select sql from lib.sqlite_master where type='table' and name=?", (t,)).fetchone()[0])
        skip = {"quotes", "again", *(() if analysis else ANALYSED)}
        for k, i in enumerate(ids):
            tell(k, len(ids))
            b = lib.q("select * from books where id=?", i)
            if not b:
                continue
            b = b[0]
            r = originals.get(lib, (b["fingerprint"], b["words"]))
            if r:
                out.execute("insert or replace into originals(print, words, name, reader, data, details) values(?,?,?,?,?,?)",
                            (b["fingerprint"], b["words"], _plain_name(r[0]), r[1], originals.cleaned(r[2]), originals.details(b)))
            if analysis or not r:
                for t, whose in (("books", "id"), ("passages", "book")):
                    cols = ", ".join(c for c in want[t] if t == "books" or c not in skip)
                    out.execute(f"insert into main.{t}({cols}) select {cols} from lib.{t} where {whose}=?", (i,))
            out.commit()
            sent += 1
        if not out.execute("select 1 from main.books").fetchone():
            out.execute("drop table main.passages")
            out.execute("drop table main.books")
        out.commit()
        tell(len(ids), len(ids))
        return sent
    finally:
        out.close()


def _plain_name(name):
    """A file's name can say more than its sender means to: only OpenITI's, and the ending, are of use."""
    from app.readers import OPENITI_NAME
    return name if OPENITI_NAME.match(name) else "book" + Path(name).suffix

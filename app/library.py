"""مكتبتي: the user's books, cut into passages, with their analysis. One SQLite file.

books      what the user sees: title, author, genre, death date, attribution, source
passages   about 2,000 words each: the text, layers 1–2a's words and 2b's iʿrāb (packed),
           and the counts the statistics need (`feats`), so that a comparison reads no text
Analysis is saved passage by passage: it can stop at any moment and go on later.
"""
import json
import io
import pickle
import re
import shutil
import sqlite3
import sys
import threading
import time
import zlib

from app import originals
from app.settings import data_dir
from corpus.editorial import clean_editorial
from corpus.openiti import words_in
from app.plays import PLAY, PROSE as PROSE_PLAY, VERSE as VERSE_PLAY, kind as play_kind
from corpus.paragraphs import split_long

AR = re.compile("[ء-ي]+")
PASSAGE = 2000                # words in a passage
SHORT = 200                   # a text below this is refused
THIN = 2000                   # below this the program warns: measures are unsteady
GENRES = ["رواية", "قصة قصيرة", "شعر", VERSE_PLAY, PROSE_PLAY, "مجموع مقالات", "خطبة", "رسائل", "مقامات",
          "أدب قديم (أخبار ونوادر)", "سيرة ذاتية", "رحلات", "تاريخ", "تراجم وسير", "نقد", "فكر", "فلسفة", "نوع آخر"]
RENAMED = {"مقالة أدبية": "مجموع مقالات", "تاريخ وتراجم": "تاريخ"}      # 0.3.0 and before → 0.3.1
VERSE_GENRES = {"شعر", VERSE_PLAY}
LARGEST = 256 * 2**20          # bytes of one unpacked value; real ones have less than half a megabyte


def now_called(genre):
    return RENAMED.get(genre, genre)


SCHEMA = """
create table if not exists books(
  id integer primary key, title text not null, author text not null default '', genre text not null default '',
  death integer, disputed integer not null default 0, source text not null default '', added real,
  words integer, verses text not null default 'auto', left_out text not null default '{}', fingerprint text);
create table if not exists passages(
  book integer not null references books(id) on delete cascade, n integer not null,
  page_from text, page_to text, words integer, text blob, tokens blob, irab blob, feats blob, version integer,
  primary key(book, n));
create table if not exists reviews(
  id integer primary key, book integer not null references books(id) on delete cascade,
  what text not null, created real not null, version integer not null, data blob not null);
create table if not exists groups(id integer primary key, name text not null unique, expr text not null);
"""
# 0.4.0. What the list of books needs of each passage, kept apart: in the table itself these stand after the
# saved analysis, and reading them means passing over all of it. SQLite keeps them right by itself, and an
# older version of the program can still open the library.
INDEXES = """
create index if not exists p_words on passages(book, unknown, words);
create index if not exists p_done on passages(book, version) where feats is not null;
create index if not exists p_todo on passages(book, n) where feats is null;
create index if not exists p_verse on passages(book) where verse is not null;
create index if not exists p_state on passages(book, version, made, n) where feats is not null;
create index if not exists p_again on passages(book, n) where again is not null;
create index if not exists p_awzan on passages(book, n, version) where awzan is null and feats is not null;
"""
# columns added after 0.1.0: a library made by an older version gets them when it is opened
ADDED = {"books": {"written": "integer", "written_to": "integer", "era": "text not null default ''",
                   "about": "integer not null default 0",
                   "death_era": "text not null default 'هـ'"},          # 0.2.0 and before: always hijri
         # 0.3.0. verse: the lines left out of the counts, [(they stand before this part, page, text)];
         # null = added by an older version, which did not keep them. quotes: see app/quotes.py
         "passages": {"unknown": "integer", "verse": "blob", "quotes": "blob",
                      "awzan": "integer",      # 0.3.1: null = counted by an older version (engine.repair)
                      # 0.4.0. made: the rules that made the analysis (ANALYSIS; null = 0.3.1 or before).
                      # again: 1 = to be analysed again; until then its old analysis stays in use
                      "made": "integer", "again": "integer"}}
DOUBTFUL = 0.08               # share of unknown words above which the text itself is in doubt
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def year(text, era="", about=False):
    """«1926م», «نحو 255 هـ», «1920-1935» → the columns written, written_to, era, about."""
    s = str(text or "").strip().translate(DIGITS)
    none = {"written": None, "written_to": None, "era": "", "about": 0}
    if not s:
        return none
    m = re.fullmatch(r"(نحو|حوالي|about|c\.)?\s*(\d{1,4})\s*(?:[-–—]|إلى)?\s*(\d{1,4})?\s*(هـ|ه|م|AH|CE)?", s, re.I)
    e = {"هـ": "هـ", "ه": "هـ", "AH": "هـ", "م": "م", "CE": "م"}.get((m and m[4] or era or "").upper())
    if not m or not e:
        raise ValueError("سنة التأليف سنة واحدة مثل 1926، أو مدة مثل 1920-1935، ومعها هـ أو م.")
    a, b = int(m[2]), int(m[3]) if m[3] else None
    lo, hi = (1, 1500) if e == "هـ" else (500, 2100)
    if not lo <= a <= hi or b is not None and not a <= b <= hi:
        raise ValueError(f"راجع سنة التأليف: «{text}» لا تصلح سنة بالتقويم {'الهجري' if e == 'هـ' else 'الميلادي'}.")
    return {"written": a, "written_to": b if b != a else None, "era": e, "about": int(bool(about or m[1]))}


def death(text, era=""):
    """«255», «911هـ», «2006م» → the columns death, death_era."""
    if not str(text or "").strip():
        return {"death": None, "death_era": "هـ"}
    try:
        y = year(text, era)
        if y["written_to"] or y["about"]:
            raise ValueError
    except ValueError:
        raise ValueError("سنة الوفاة سنة واحدة، ومعها هـ أو م، مثل 255هـ أو 2006م. اتركها فارغة إن كنت لا تعرفها.")
    return {"death": y["written"], "death_era": y["era"]}


def before_death(b):
    """False when the book is dated after its author's death (hijri years turned to CE, give or take one)."""
    ce = lambda n, era: n if era == "م" else 622 + 0.97 * (n - 1)
    if not b["written"] or not b["death"]:
        return True
    slack = 0 if b["era"] == b["death_era"] else 1.5
    return ce(b["written"], b["era"]) <= ce(b["death"], b["death_era"]) + slack


def died(b):
    """«ت 255هـ»"""
    return f"ت {b['death']}{b['death_era']}" if b["death"] else ""


def period(b):
    """«كُتب نحو 1926م»"""
    if not b["written"]:
        return ""
    return ("كُتب " + ("نحو " if b["about"] else "") + ("بين " if b["written_to"] else "") + str(b["written"])
            + (f" و{b['written_to']}" if b["written_to"] else "") + b["era"])


def unknown(tokens):
    """Words that the dictionary does not have, in any spelling the program tried."""
    return sum(t["status"] in ("oov", "no_compatible") and not t["lemma"] for t in tokens)


def pack(x):
    return zlib.compress(pickle.dumps(x, 5), 3)


class Plain(pickle.Unpickler):
    """Reads numbers, texts, lists and dictionaries, and nothing that could run code: a library
    file may have been made by somebody else."""

    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"not plain data: {module}.{name}")

    def persistent_load(self, pid):
        raise pickle.UnpicklingError("not plain data")


def unpack(b):
    if b is None:
        return None
    d = zlib.decompressobj()
    x = d.decompress(b, LARGEST)
    if d.unconsumed_tail:
        raise ValueError("a value of the library is too large")
    try:
        return Plain(io.BytesIO(x)).load()
    except pickle.UnpicklingError as e:
        raise ValueError(f"a value of the library cannot be read: {e}")


class Here(ValueError):
    """The text is in the library already."""


class TooShort(ValueError):
    pass


def passages_of(paras, size=PASSAGE, verses=False):
    """Yield (page_from, page_to, words, [(page, text), …], verse). verses: count the lines of verse too
    (poetry is treated like prose; each line then ends like a sentence). Otherwise they are kept
    apart in `verse`, each with the number of the part it stands before."""
    keep = []
    for p in paras:
        if p["type"] == "heading":
            continue
        t = p["text"]
        if p["type"] == "poetry" and not verses:
            keep.append({"type": "verse", "page": p["page"], "text": t})
            continue
        if p["type"] == "poetry":
            t = re.sub(r"\s*(?:\.\.\.|…)\s*", " ", t).strip()
            if t[-1:] not in ".؟!":
                t += " ."
        keep.append({"type": "prose", "page": p["page"], "text": t})
    out, cur, n, verse = [], [], 0, []
    for p in split_long(keep, size // 4):
        if p["type"] == "verse":
            verse.append((len(cur), p["page"], p["text"]))
            continue
        w = len(words_in(p["text"]))
        if w:
            cur.append((p["page"], p["text"]))
            n += w
            if n >= size:
                out.append((cur, n, verse))
                cur, n, verse = [], 0, []
    if cur or verse:
        if out and n < size // 2:              # a short tail joins the passage before it
            a, m, v = out[-1]
            out[-1] = (a + cur, m + n, v + [(len(a) + i, g, t) for i, g, t in verse])
        elif cur:
            out.append((cur, n, verse))
    for parts, n, verse in out:
        yield parts[0][0], parts[-1][0], n, parts, verse


ROOM = 4 * 2**20                # empty bytes in a file that are worth writing it anew for, if they are 1 in 20 or more; or half of it


def shrink(db, path):
    """Write the file anew without its empty room, when there is much of it; and once in any case: until 0.4.0
    deleted texts stayed readable in it. → was it done"""
    try:
        size, pages, free, clean = (db.execute(f"pragma {x}").fetchone()[0] for x in ("page_size", "page_count", "freelist_count", "user_version"))
        if clean & 1 and 2 * free < pages and (size * free < ROOM or 20 * free < pages):
            return False
        if shutil.disk_usage(path.parent).free < 2 * size * (pages - free) + 50 * 2**20:
            return False                             # it needs room for a copy; another time
        db.execute("vacuum")
        db.execute(f"pragma user_version={clean | 1}")
        return True
    except (sqlite3.Error, OSError) as e:            # in use by another window, say: the books are there all the same
        print(f"{path.name}: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        return False


class Library:
    def __init__(self, path=None):
        self.path = path or data_dir() / "library.db"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.db = sqlite3.connect(self.path, check_same_thread=False, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma foreign_keys=on")
        self.db.execute("pragma journal_mode=wal")
        self.db.execute("pragma secure_delete=on")          # what is deleted is overwritten: the file may be sent to others
        if not self.db.execute("select 1 from sqlite_master").fetchone():
            self.db.execute("pragma user_version=3")       # a new file: 1, nothing was ever deleted from it (see shrink); 2, its words are counted right (recount)
        with self.lock, self.db:
            self.db.executescript(SCHEMA)
            for table, cols in ADDED.items():
                has = {r["name"] for r in self.db.execute(f"pragma table_info({table})")}
                for c, kind in cols.items():
                    if c not in has:
                        self.db.execute(f"alter table {table} add column {c} {kind}")
            self.db.executescript(INDEXES)
            # until 0.4.0 the page's books got the number of their verse lines here, so that poems and plays lost their verse
            self.db.execute("update books set verses='auto' where verses not in ('auto', 'yes', 'no')")
            for old, new in RENAMED.items():
                self.db.execute("update books set genre=? where genre=?", (new, old))
                self.db.execute("update groups set expr=replace(expr, ?, ?) where expr like '%\"genre\"%'",
                                (json.dumps(old, ensure_ascii=False), json.dumps(new, ensure_ascii=False)))

        self.name_plays()

    def name_plays(self):
        """«مسرحية» was one genre until 0.5.0. Each such book becomes a play in verse or in prose, by its text, and an
        equation that had the old genre gets both. Their analysis stays as it is."""
        plays = self.q("select id from books where genre=?", PLAY)
        for b in plays:
            lines = [t for r in self.q("select text, verse from passages where book=? order by n", b["id"])
                     for t in [x[1] for x in unpack(r["text"]) or []] + [x[2] for x in unpack(r["verse"]) or []]]
            self.update(b["id"], genre=play_kind(lines))
        old = json.dumps({"kind": "genre", "v": PLAY}, ensure_ascii=False)
        both = json.dumps({"op": "∪", "of": [{"kind": "genre", "v": VERSE_PLAY}, {"kind": "genre", "v": PROSE_PLAY}]}, ensure_ascii=False)
        for g in self.q("select id, expr from groups where instr(expr, ?)", old):
            self.run("update groups set expr=? where id=?", g["expr"].replace(old, both), g["id"])

    def q(self, sql, *args):
        with self.lock:
            return self.db.execute(sql, args).fetchall()

    def run(self, sql, *args):
        with self.lock, self.db:
            return self.db.execute(sql, args)

    # -------------------------------------------------------------- books
    def add(self, book, **meta):
        """book: readers.Book; meta overrides its details. → (the book's id, what became of it): "new";
        "same", the text is here already, and got only what an older version did not keep (its verse, its
        file); "replaced". file: where the book was read from, kept in originals.db.
        replace: the id of an older copy, which gets this text; its place in the groups and its reviewed samples stay."""
        m = {**{k: getattr(book, k) for k in ("title", "author", "genre", "death", "source")},
             **{k: v for k, v in meta.items() if v is not None}}
        file, old = meta.get("file"), meta.get("replace")
        if m.get("genre") == PLAY:
            m["genre"] = play_kind([p["text"] for p in book.paras if p["type"] != "heading"])
        rows, stats, words, print_ = self._rows(book, m.get("genre"), m.get("verses", "auto"))
        same = self.q("select id, title from books where fingerprint=?", print_)
        if old and self.book(old) and (not same or same[0]["id"] == old):
            how = self.put_text(old, book, file, m.get("genre"))
            self.update(old, title=m["title"].strip(), author=(m["author"] or "").strip(), genre=m["genre"] or "", death=m["death"],
                        disputed=int(bool(m.get("disputed"))), source=m["source"] or "", **{k: m[k] for k in ADDED["books"] if m.get(k) is not None})
            return old, how
        if same:
            i = same[0]["id"]
            verse = self.keep_verse(i, rows, stats)
            if verse or file and originals.key(self, i) not in originals.kept(self):
                if file:
                    originals.put(self, i, file)
                self.again([i], old_only=True)
                return i, "same"
            raise Here(f"هذا النص موجود في مكتبتك بعنوان «{same[0]['title']}».")
        with self.lock, self.db:
            if self.has(print_):                       # added by another request since we looked
                raise Here(f"هذا النص موجود في مكتبتك بعنوان «{self.has(print_)}».")
            i = self.db.execute(
                "insert into books(title,author,genre,death,disputed,source,added,words,verses,left_out,fingerprint)"
                " values(?,?,?,?,?,?,?,?,?,?,?)",
                (m["title"].strip(), (m["author"] or "").strip(), m["genre"] or "", m["death"],
                 int(bool(m.get("disputed"))), m["source"] or "", time.time(), words, m.get("verses", "auto"),
                 json.dumps(stats), print_)).lastrowid
            self._passages(i, rows)
        self.update(i, **{k: m[k] for k in ADDED["books"] if m.get(k) is not None})
        if file:
            originals.put(self, i, file)
        return i, "new"

    def has(self, print_):
        """The title of the book with this text, or None. Asked under the lock by whoever then inserts."""
        r = self.q("select title from books where fingerprint=?", print_)
        return r[0]["title"] if r else None

    def _passages(self, book, rows):
        self.db.executemany("insert into passages(book,n,page_from,page_to,words,text,verse) values(?,?,?,?,?,?,?)",
                            [(book, i, r[0], r[1], r[2], pack(r[3]), pack(r[4])) for i, r in enumerate(rows)])

    def _rows(self, book, genre, verses):
        """A read file → (its passages, what was left out, words, the sum of its text)."""
        paras = []
        from collections import Counter
        c = Counter()
        for p in book.paras:
            t = p["text"] if p["type"] == "heading" or book.cleaned else clean_editorial(p["text"], c)[0]
            if AR.search(t):
                paras.append({**p, "text": t})
        stats = {"footnotes": book.notes, "verses": sum(p["type"] == "poetry" for p in paras),
                 "headings": sum(p["type"] == "heading" for p in paras)}
        rows = list(passages_of(paras, verses=self.count_verses(genre, verses)))
        words = sum(r[2] for r in rows)
        if words < SHORT:
            raise TooShort(f"النص قصير جدًّا: {words} كلمة. يحتاج البرنامج إلى {SHORT} كلمة على الأقل.")
        return rows, stats, words, str(zlib.crc32(" ".join(t for r in rows for _, t in r[3]).encode()))

    def put_text(self, i, book, file=None, genre=None):
        """Give a book of the library a text read anew. → "same": nothing in it had changed, and only an old
        analysis is done again; "replaced": all of it is to be analysed. Its groups and samples stay."""
        b, was = self.book(i), originals.key(self, i)
        rows, stats, words, print_ = self._rows(book, genre or b["genre"], b["verses"])
        here = self.q("select words, text from passages where book=? order by n", i)
        same = print_ == was[0] and [r["words"] for r in here] == [r[2] for r in rows] and all(
            [t for _, t in unpack(h["text"])] == [t for _, t in r[3]] for h, r in zip(here, rows))      # and divided as it was
        if same:
            self.keep_verse(i, rows, stats)
            self.again([i], old_only=True)
        else:
            with self.lock, self.db:
                self.db.execute("delete from passages where book=?", (i,))
                self._passages(i, rows)
                self.db.execute("update books set words=?, left_out=?, fingerprint=? where id=?", (words, json.dumps(stats), print_, i))
                self.db.execute("update reviews set version=0 where book=?", (i,))
            self.settle()
        if file:
            originals.drop(self, was)
            originals.put(self, i, file)
        else:
            originals.move(self, was, originals.key(self, i))
        return "same" if same else "replaced"

    def again(self, books, old_only=False):
        """Ask for these books to be analysed again, from their saved text."""
        for i in books:
            self.run("update passages set again=1 where book=? and feats is not null" + (" and ifnull(made, 1)<?" if old_only else " and ?"),
                     i, ANALYSIS if old_only else 1)

    def recount(self):
        """Once, for a library from before 0.4.0: a vowelled word was counted as several. The numbers alone are put
        right; the passages, which came out short, are divided anew when the book is analysed again."""
        with self.lock:
            v = self.db.execute("pragma user_version").fetchone()[0]
        if v & 2:
            return
        for b in self.q("select id from books"):
            i = b["id"]
            with self.lock:
                was, ws = originals.key(self, i), []
                if was is None:
                    continue
                for r in self.q("select n, words, text from passages where book=? order by n", i):
                    k = sum(len(words_in(t)) for _, t in unpack(r["text"]))
                    ws.append((k, i, r["n"], r["words"]))
                if any(w[0] != w[3] for w in ws):
                    with self.db:
                        self.db.executemany("update passages set words=? where book=? and n=?", [w[:3] for w in ws])
                        self.db.execute("update books set words=? where id=?", (sum(w[0] for w in ws), i))
                    originals.move(self, was, originals.key(self, i), read=False)
        with self.lock:
            v = self.db.execute("pragma user_version").fetchone()[0]
            self.db.execute(f"pragma user_version={v | 2}")

    def saved(self, book):
        """The text that library.db has of a book, as if read from a file: its prose, and between it the verse that was
        set apart. None: an older version did not keep the verse, so the text as it stands is all there is."""
        from app.readers import Book
        b, paras = self.book(book), []
        for r in self.q("select text, verse from passages where book=? order by n", book):
            if r["verse"] is None:
                return None
            verse = unpack(r["verse"])
            for j, (page, t) in enumerate(unpack(r["text"])):
                paras += [{"type": "poetry", "page": g, "text": v} for at, g, v in verse if at == j]
                paras.append({"type": "prose", "page": page, "text": t})
            paras += [{"type": "poetry", "page": g, "text": v} for at, g, v in verse if at > j]
        return Book(title=b["title"], paras=paras, cleaned=True), b["left_out"]

    def refresh(self, books, tell=lambda done, total: None):
        """«أعد التحليل»: from the book's own file where it is kept, read as this version reads (a second for some
        300,000 words), and otherwise from the saved text. The books are marked first, then their files are read."""
        self.again(books)
        kept = originals.kept(self)
        for k, i in enumerate(books):
            tell(k, len(books))
            try:
                if originals.key(self, i) in kept:
                    originals.read_again(self, i)
                elif self.book(i) and (s := self.saved(i)):      # divided anew, with its verse if it is counted now
                    self.put_text(i, s[0])
                    self.run("update books set left_out=? where id=?", json.dumps(s[1]), i)
            except Exception as e:                       # its saved text is there all the same
                print(f"a text could not be read again: {type(e).__name__}", file=sys.stderr, flush=True)

    def keep_verse(self, book, rows, stats):
        """Give a book its verse, when it was added by a version that did not keep it."""
        have = self.q("select n, words from passages where book=? and verse is null order by n", book)
        if [(r["n"], r["words"]) for r in have] != [(i, r[2]) for i, r in enumerate(rows)]:
            return False
        with self.lock, self.db:
            self.db.executemany("update passages set verse=? where book=? and n=?",
                                [(pack(r[4]), book, i) for i, r in enumerate(rows)])
            self.db.execute("update books set left_out=? where id=?", (json.dumps(stats), book))
        return True

    @staticmethod
    def count_verses(genre, choice):
        return genre in VERSE_GENRES | {PLAY} if choice == "auto" else choice == "yes"

    def update(self, book, **changes):
        self.update_all({book: changes})

    def update_all(self, changes):
        """{book: {detail: value}}. The copy of the details in originals.db follows."""
        ok = {"title", "author", "genre", "death", "disputed", "source", *ADDED["books"]}
        with self.lock, self.db:
            for i, c in changes.items():
                for k, v in c.items():
                    if k in ok:
                        self.db.execute(f"update books set {k}=? where id=?", (v, i))
        originals.note(self, set(changes))

    def remove(self, book):
        """Delete a book: its text, analyses, quotations and samples, and its file in originals.db."""
        k = originals.key(self, book)
        self.run("delete from books where id=?", book)
        originals.drop(self, k)
        self.settle()

    def settle(self):
        """Move what was written lately into library.db itself: until then a deleted text is still in it."""
        try:
            with self.lock:
                self.db.execute("pragma wal_checkpoint(truncate)").fetchall()
        except sqlite3.Error as e:
            print(f"library.db: {type(e).__name__}: {e}", file=sys.stderr, flush=True)

    def tidy(self):
        """Give the room of deleted books back to the disk, in library.db and in originals.db. SQLite keeps it for
        later books otherwise. Not during an analysis: the library waits meanwhile."""
        with self.lock:
            if shrink(self.db, self.path):
                self.settle()
        originals.tidy(self)

    def books(self):
        rows = self.q("select b.*, coalesce(p.n, 0) as passages, d.n as done, v.n as kept, a.n as again, o.n as old, p.bad, p.seen from books b "
                      "left join (select book, count(*) as n, sum(unknown) as bad, sum(case when unknown is not null then words end) as seen "
                      "from passages group by book) p on p.book=b.id "
                      "left join (select book, count(*) as n from passages where feats is not null and version=? group by book) d on d.book=b.id "
                      "left join (select book, count(*) as n from passages where verse is not null group by book) v on v.book=b.id "
                      "left join (select book, count(*) as n from passages where again is not null group by book) a on a.book=b.id "
                      "left join (select book, count(*) as n from passages where feats is not null and ifnull(made, 1)<? group by book) o on o.book=b.id "
                      "order by b.author, b.title", FEATS_VERSION, ANALYSIS)
        return [{**{k: r[k] for k in r.keys() if k not in ("fingerprint", "bad", "seen", "kept")}, "done": r["done"] or 0,
                 "again": r["again"] or 0, "old": r["old"] or 0,          # passages: to be done again; made by older rules
                 "verse_saved": (r["kept"] or 0) == r["passages"],
                 "unknown": r["bad"] / r["seen"] if r["seen"] else None,
                 "doubtful": bool(r["seen"] and r["seen"] >= SHORT / 2 and r["bad"] / r["seen"] > DOUBTFUL),
                 "left_out": json.loads(r["left_out"]), "thin": r["words"] < THIN} for r in rows]

    def book(self, i):
        return next((b for b in self.books() if b["id"] == i), None)

    # -------------------------------------------------------------- analysis
    def waiting(self, books=None):
        """(book, n) of the passages still to analyse, shortest books first."""
        # one index each: joined in one statement SQLite passes over the texts and analyses themselves
        rows = {(r["book"], r["n"]) for r in [*self.q("select book, n from passages where feats is null"),
                                              *self.q("select book, n from passages where feats is not null and version<>?", FEATS_VERSION),
                                              *self.q("select book, n from passages where again is not null")]}
        size = {r["id"]: r["words"] for r in self.q("select id, words from books")} if rows else {}
        return sorted((k for k in rows if k[0] in size and (books is None or k[0] in books)), key=lambda k: (size[k[0]], *k))

    def text(self, book, n):
        r = self.q("select text from passages where book=? and n=?", book, n)
        return unpack(r[0]["text"]) if r else None

    def save(self, book, n, tokens, irab, feats):
        new = pack(tokens), pack(irab), pack(feats), FEATS_VERSION, unknown(tokens), ANALYSIS
        with self.lock, self.db:
            if self.db.execute("select 1 from passages where book=? and n=? and feats is not null", (book, n)).fetchone():
                # a sample judged the analysis that goes now: it stays to be seen, and no longer speaks for the book
                self.db.execute("update reviews set version=0 where book=?", (book,))
            self.db.execute("update passages set tokens=?, irab=?, feats=?, version=?, unknown=?, made=?, awzan=1, again=null where book=? and n=?",
                            (*new, book, n))

    def old_awzan(self):
        """(book, n) of the passages whose awzan an older version counted."""
        return [(r["book"], r["n"]) for r in self.q("select book, n from passages where awzan is null and feats is not null "
                                                    "and version=? order by book, n", FEATS_VERSION)]

    def correct(self, book, n, awzan):
        """Work the awzan of a passage out again. Returns how many words had another one."""
        r = self.q("select tokens, feats from passages where book=? and n=? and feats is not null", book, n)
        if not r:                                    # deleted, or given a new text, since the list was made
            return 0
        tokens, feats = unpack(r[0]["tokens"]), unpack(r[0]["feats"])
        words = [t for t in tokens if t["status"] != "not_word"]
        was = [t.get("wazn") for t in words]
        feats["pattern"], feats["wazn_words"] = awzan.count(words)
        k = sum(a != t["wazn"] for a, t in zip(was, words))
        if k:
            self.run("update passages set tokens=?, feats=?, awzan=1 where book=? and n=? and awzan is null and feats is not null", pack(tokens), pack(feats), book, n)
        else:
            self.run("update passages set awzan=1 where book=? and n=?", book, n)
        return k

    def count_unknown(self):
        """For passages analysed by 0.1.0, which did not count them."""
        for r in self.q("select book, n from passages where tokens is not null and unknown is null"):
            a = self.analysed(r["book"], r["n"])
            if a and a[0] is not None:
                self.run("update passages set unknown=? where book=? and n=?", unknown(a[0]), r["book"], r["n"])

    def feats(self, book):
        """[(n, feats)] of a book's analysed passages."""
        out = []
        for r in self.q("select n, feats from passages where book=? and feats is not null order by n", book):
            f = unpack(r["feats"])
            out.append((r["n"], f if "parts" in f else self._complete(book, r["n"])))
        return [x for x in out if x[1]]

    def _complete(self, book, n):
        """The counts that analyses made before 0.5.0 lack (app/scheme.py), from the words and iʿrāb that are saved."""
        from app.engine import known
        from app.scheme import extra, parts
        with self.lock, self.db:                     # so that nothing else writes its counts in between
            r = self.db.execute("select tokens, irab, feats from passages where book=? and n=? and feats is not null", (book, n)).fetchone()
            if not r:
                return None
            f = unpack(r["feats"])
            if "parts" not in f:
                words = [t for t in unpack(r["tokens"]) if t["status"] != "not_word"]
                f |= extra([known(t) for t in words], unpack(r["irab"])) | {"parts": parts(words)}
                self.db.execute("update passages set feats=? where book=? and n=?", (pack(f), book, n))
        return f

    def complete(self):
        """_complete() for the whole library, once, when the program starts."""
        with self.lock:
            v = self.db.execute("pragma user_version").fetchone()[0]
        if v & 8:
            return
        for r in self.q("select id from books"):
            self.feats(r["id"])
        with self.lock:
            v = self.db.execute("pragma user_version").fetchone()[0]
            self.db.execute(f"pragma user_version={v | 8}")

    def analysed(self, book, n):
        r = self.q("select tokens, irab, page_from, page_to from passages where book=? and n=?", book, n)
        return (unpack(r[0]["tokens"]), unpack(r[0]["irab"]), r[0]["page_from"], r[0]["page_to"]) if r else None


FEATS_VERSION = 2             # raise it when an old analysis can no longer be read or counted: books are analysed anew, without asking
# Raise it when the models or the rules get better: the user is told, and «أعد التحليل» does it when he likes.
# 1: 0.1.0 to 0.3.1. 2: the spelling rules of 0.4.0.
ANALYSIS = 2                  # and «أضف مكتبة» offers a book again when its analysis there has a higher number

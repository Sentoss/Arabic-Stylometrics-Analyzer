"""The files the books came from, kept so that a better reader can read them again without asking for them.

In originals.db beside library.db. Pictures and fonts are left out of Word and EPUB files, and so is what a
Word file says of the people who wrote in it. A book is known by the sum of its text and its length, not by its
number, which another library.db in the same folder would give to another book.
With each file go the details that the user typed (title, author, years…), so that originals.db can be moved
alone and lose nothing. library.db is where they are changed; here they are a copy (note).
"""
import bz2
import io
import json
import re
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

LARGEST = 64 * 2**20                  # bytes of what is kept of one file, before it is compressed
DETAILS = ("title", "author", "genre", "death", "death_era", "written", "written_to", "era", "about", "disputed", "source", "verses")
PRIVATE = re.compile(r"docProps/|customXml/|word/(comments|people)", re.I)      # who wrote the file, and who wrote in its margins
SIGNED = re.compile(rb'(\bw(?:14|15|16\w*)?:(?:author|initials|userId|providerId)=")[^"]*(")')
NEEDED = (".xml", ".rels", ".html", ".xhtml", ".htm", ".opf", ".ncx", "mimetype")


HIDDEN = re.compile(rb"(<w:delText(?: [^>]*)?>)[^<]*(</w:delText>)")            # what was struck out under «track changes»


def clean(data):
    """A part of a Word file without the names of those who changed it, and without what they struck out."""
    return HIDDEN.sub(rb"\1\2", SIGNED.sub(rb"\1\2", data))


def lean(path):
    """The bytes of the file; of a zip (Word, EPUB) the members that hold text, stored plain."""
    path = Path(path)
    with open(path, "rb") as f:
        zipped = f.read(4) == b"PK\x03\x04"
    if not zipped:
        return path.read_bytes() if path.stat().st_size <= LARGEST else None
    out = io.BytesIO()
    with zipfile.ZipFile(path) as z, zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as new:
        word = "word/document.xml" in z.namelist()
        keep = [i for i in z.infolist() if i.filename.lower().endswith(NEEDED) and not (word and PRIVATE.match(i.filename))]
        if sum(i.file_size for i in keep) > LARGEST:
            return None
        for i in keep:
            new.writestr(i.filename, clean(z.read(i)) if word else z.read(i))
    return out.getvalue()


TABLE = ("create table if not exists originals(print text not null, words integer not null, name text not null, "
         "reader integer not null, data blob not null, details text not null default '', primary key(print, words))")


def _open(lib):
    db = sqlite3.connect(lib.path.with_name("originals.db"), timeout=30)
    db.execute("pragma secure_delete=on")            # as in library.db
    if not db.execute("select 1 from sqlite_master").fetchone():
        db.execute("pragma user_version=1")
    db.execute(TABLE)
    if "details" not in {r[1] for r in db.execute("pragma table_info(originals)")}:
        db.execute("alter table originals add column details text not null default ''")
    return db


def _do(lib, what, *args):
    """One step in the file. It is an extra: when it fails the book is there all the same."""
    try:
        with lib.lock:
            db = _open(lib)
            try:
                with db:
                    return what(db, *args)
            finally:
                db.close()
    except (sqlite3.Error, OSError) as e:
        print(f"originals.db: {type(e).__name__}: {e}", file=sys.stderr, flush=True)


def key(lib, book):
    r = lib.q("select fingerprint, words from books where id=?", book)
    return (r[0]["fingerprint"], r[0]["words"]) if r else None


def details(row):
    return json.dumps({k: row[k] for k in DETAILS}, ensure_ascii=False)


def put(lib, book, path, reader=None):
    from app.readers import READER
    try:
        data = lean(path)
    except (OSError, zipfile.BadZipFile, NotImplementedError, RuntimeError):
        return
    if data is not None:
        _do(lib, lambda db: db.execute("insert or replace into originals(print, words, name, reader, data, details) values(?,?,?,?,?,?)",
                                       (*key(lib, book), Path(path).name, reader or READER, bz2.compress(data),
                                        details(lib.q("select * from books where id=?", book)[0]))))


def note(lib, books=None):
    """Copy the books' details beside their files, where they have changed. None: of all the books."""
    if not lib.path.with_name("originals.db").exists():
        return
    now = {(b["fingerprint"], b["words"]): details(b) for b in lib.q("select * from books") if books is None or b["id"] in books}

    def copy(db):
        old = {(p, w): d for p, w, d in db.execute("select print, words, details from originals")}
        db.executemany("update originals set details=? where print=? and words=?", [(d, *k) for k, d in now.items() if k in old and old[k] != d])
    _do(lib, copy)


def kept(lib):
    """{(sum, words)} of the books whose file is here."""
    if not lib.path.with_name("originals.db").exists():
        return set()
    return set(_do(lib, lambda db: db.execute("select print, words from originals").fetchall()) or ())


def sizes(lib):
    """{(sum, words): bytes}"""
    if not lib.path.with_name("originals.db").exists():
        return {}
    return {(p, w): n for p, w, n in _do(lib, lambda db: db.execute("select print, words, length(data) from originals").fetchall()) or ()}


def cleaned(data):
    """A kept file, ready to go to someone else: a Word file kept before 0.3.2 was finished may still name people."""
    raw = unpacked(data)
    if raw[:4] != b"PK\x03\x04" or b"word/document.xml" not in raw:
        return data
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "book.docx"
        p.write_bytes(raw)
        new = lean(p)
    return data if new == raw else bz2.compress(new)


def move(lib, was, now, read=True):
    """The same file under the key that its text has now. read: today's reader has just read it."""
    from app.readers import READER

    def go(db):
        if was != now:
            db.execute("delete from originals where print=? and words=?", now)
        db.execute("update originals set print=?, words=?, reader=case when ? then ? else reader end where print=? and words=?", (*now, read, READER, *was))
    if lib.path.with_name("originals.db").exists():
        _do(lib, go)


def unpacked(data, most=LARGEST):
    """The bytes of a kept file. It may have come from a stranger: never more than `most`, nor a zip that swells to more."""
    d = bz2.BZ2Decompressor()
    out = d.decompress(data, most + 1)
    if len(out) > most or not d.eof:
        raise ValueError("too large, or cut short")
    if out[:4] == b"PK\x03\x04":
        with zipfile.ZipFile(io.BytesIO(out)) as z:
            if len(z.infolist()) > 50_000 or sum(i.file_size for i in z.infolist()) > most:
                raise ValueError("a zip that is too large")
    return out


def drop(lib, k):
    if k and lib.path.with_name("originals.db").exists():
        _do(lib, lambda db: db.execute("delete from originals where print=? and words=?", k))


def tidy(lib):
    """Give the room of deleted files back to the disk."""
    from app.library import shrink
    p = lib.path.with_name("originals.db")
    if p.exists():
        try:
            with lib.lock:
                db = _open(lib)
                try:
                    shrink(db, p)
                finally:
                    db.close()
        except sqlite3.Error as e:
            print(f"originals.db: {type(e).__name__}: {e}", file=sys.stderr, flush=True)


def get(lib, k):
    """(name, reader, data as it is kept, details) of a book's file, by its key; or None."""
    if not lib.path.with_name("originals.db").exists():
        return None
    return _do(lib, lambda db: db.execute("select name, reader, data, details from originals where print=? and words=?", k).fetchone())


def write(lib, book, folder):
    """Its file, written to this folder under its own name → the path."""
    r = _do(lib, lambda db: db.execute("select name, data from originals where print=? and words=?", key(lib, book)).fetchone())
    if not r:
        return None
    p = Path(folder) / (Path(r[0]).name or "file")
    p.write_bytes(unpacked(r[1]))
    return p


def read_again(lib, book):
    """Read the book's file anew with today's reader. → what became of it (Library.put_text), or None."""
    from app import readers
    with tempfile.TemporaryDirectory() as d:
        p = write(lib, book, d)
        if p is None:
            return None
        b = readers.read(p)
        return lib.put_text(book, b)

"""The files the books came from, kept so that a better reader can read them again without asking for them.

In originals.db beside library.db, and not in it: library.db is the file that users send to one another.
Pictures and fonts are left out of Word and EPUB files. A book is known by the sum of its text and its
length, not by its number, which another library.db in the same folder would give to another book.
"""
import bz2
import io
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

LARGEST = 64 * 2**20                  # bytes of what is kept of one file, before it is compressed
NEEDED = (".xml", ".rels", ".html", ".xhtml", ".htm", ".opf", ".ncx", "mimetype")


def lean(path):
    """The bytes of the file; of a zip (Word, EPUB) the members that hold text, stored plain."""
    path = Path(path)
    with open(path, "rb") as f:
        zipped = f.read(4) == b"PK\x03\x04"
    if not zipped:
        return path.read_bytes() if path.stat().st_size <= LARGEST else None
    out = io.BytesIO()
    with zipfile.ZipFile(path) as z, zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as new:
        keep = [i for i in z.infolist() if i.filename.lower().endswith(NEEDED)]
        if sum(i.file_size for i in keep) > LARGEST:
            return None
        for i in keep:
            new.writestr(i.filename, z.read(i))
    return out.getvalue()


def _open(lib):
    db = sqlite3.connect(lib.path.with_name("originals.db"), timeout=30)
    db.execute("pragma secure_delete=on")            # as in library.db
    if not db.execute("select 1 from sqlite_master").fetchone():
        db.execute("pragma user_version=1")
    db.execute("create table if not exists originals(print text not null, words integer not null, name text not null, "
               "reader integer not null, data blob not null, primary key(print, words))")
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


def put(lib, book, path):
    from app.readers import READER
    try:
        data = lean(path)
    except (OSError, zipfile.BadZipFile, NotImplementedError, RuntimeError):
        return
    if data is not None:
        _do(lib, lambda db: db.execute("insert or replace into originals values(?,?,?,?,?)",
                                       (*key(lib, book), Path(path).name, READER, bz2.compress(data))))


def kept(lib):
    """{(sum, words)} of the books whose file is here."""
    if not lib.path.with_name("originals.db").exists():
        return set()
    return set(_do(lib, lambda db: db.execute("select print, words from originals").fetchall()) or ())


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


def outdated(lib, book):
    """Was its file read by an older reader than this one?"""
    from app.readers import READER
    k = key(lib, book)
    if not k or not lib.path.with_name("originals.db").exists():
        return False
    r = _do(lib, lambda db: db.execute("select reader from originals where print=? and words=?", k).fetchone())
    return bool(r) and r[0] < READER


def write(lib, book, folder):
    """Its file, written to this folder under its own name → the path."""
    r = _do(lib, lambda db: db.execute("select name, data from originals where print=? and words=?", key(lib, book)).fetchone())
    if not r:
        return None
    p = Path(folder) / (Path(r[0]).name or "file")
    p.write_bytes(bz2.decompress(r[1]))
    return p


def read_again(lib, book):
    """Read the book's file anew with today's reader. → what became of it (Library.put_text), or None."""
    from app import readers
    with tempfile.TemporaryDirectory() as d:
        p = write(lib, book, d)
        if p is None:
            return None
        b = readers.read(p)
        return lib.put_text(book, b, p)

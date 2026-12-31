"""Command line. Without a command the program opens in the browser.

  alqaif                              open the program
  alqaif serve [--no-browser] [--port N]
  alqaif import FILE_OR_FOLDER… [--genre G] [--author A] [--title T] [--death 255AH] [--disputed] [--written 1926CE]
  alqaif books                        the library, with each book's number
  alqaif analyse                      analyse what is waiting (Ctrl-C stops; run again to go on)
  alqaif analyse --again BOOK…|old    analyse these books again, or those that older rules analysed
  alqaif describe BOOK…               one style, from one book or several
  alqaif compare --a BOOK… --b BOOK…
  alqaif beside BOOK_OR_EQUATION…     two to five writers side by side, the same rows for all, without a verdict
      --row root:"ع ل م"              a row of your own (word, lemma, root, wazn or function); may be repeated
  alqaif search (word|lemma|root|wazn|function) QUERY [--books BOOK…]
  alqaif who BOOK                     which of the library's authors wrote it?
      --candidates "الجاحظ" "المبرد"  only these can be the answer; the others are compared
      --leave-out "نجيب محفوظ"        these take no part at all
  alqaif send BOOK… [-o books.db]     write these books to a file for another library
      --with-analysis                 with their analysis too (a larger file, ready at once)
  alqaif import books.db              the books of such a file, of a library.db, or of an originals.db
      --update                        and a better analysis for books that are here already
  alqaif groups                       the ready-made groups (periods, genres, authors) and your own
  alqaif groups --save NAME EQUATION | --delete NAME
  alqaif remove BOOK…
  alqaif memory [MB|auto]             show or set the memory limit

Instead of book numbers, describe, compare, beside and search take an equation of names and numbers with
∪ (together), ∩ (only what they share), − (except): alqaif describe "(وفيات القرن الثالث الهجري ∪ 12) − الجاحظ"
A book on both sides of a comparison: --keep a, --keep b or --keep none

describe, compare, beside, search and who write a report: -o report.html (default) or -o figures.csv
"""
import argparse
import re
import sys
import time
from pathlib import Path


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    for s in (sys.stdout, sys.stderr):
        if s and hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    P = argparse.ArgumentParser(prog="alqaif", usage=__doc__, add_help=False)
    P.add_argument("-h", "--help", action="store_true")
    P.add_argument("--version", action="store_true")
    S = P.add_subparsers(dest="cmd")
    p = S.add_parser("serve"); p.add_argument("--no-browser", action="store_true"); p.add_argument("--port", type=int, default=0)
    p = S.add_parser("import"); p.add_argument("paths", nargs="+")
    for x in ("genre", "author", "title", "source"):
        p.add_argument("--" + x)
    p.add_argument("--death"); p.add_argument("--disputed", action="store_true"); p.add_argument("--written"); p.add_argument("--update", action="store_true")
    S.add_parser("books"); p = S.add_parser("analyse"); p.add_argument("--again", nargs="+")
    p = S.add_parser("describe"); p.add_argument("books", nargs="+"); p.add_argument("-o")
    p = S.add_parser("compare"); p.add_argument("--a", nargs="+", required=True); p.add_argument("--keep", choices=("a", "b", "none"))
    p.add_argument("--b", nargs="+", required=True); p.add_argument("--name-a"); p.add_argument("--name-b"); p.add_argument("-o")
    p = S.add_parser("beside"); p.add_argument("sides", nargs="+"); p.add_argument("--row", action="append", default=[]); p.add_argument("-o")
    p = S.add_parser("search"); p.add_argument("by", choices=("word", "lemma", "root", "wazn", "function")); p.add_argument("query")
    p.add_argument("--books", nargs="+"); p.add_argument("-o")
    p = S.add_parser("groups"); p.add_argument("--save", nargs=2); p.add_argument("--delete")
    p = S.add_parser("who"); p.add_argument("book", type=int); p.add_argument("--candidates", nargs="+"); p.add_argument("--leave-out", nargs="+"); p.add_argument("-o")
    p = S.add_parser("send"); p.add_argument("books", nargs="+", type=int); p.add_argument("--with-analysis", action="store_true"); p.add_argument("-o", default="books.db")
    p = S.add_parser("remove"); p.add_argument("books", nargs="+", type=int)
    p = S.add_parser("memory"); p.add_argument("mb", nargs="?")
    a = P.parse_args(argv)
    if a.help:
        print(__doc__)
        return 0
    if a.version:
        from app import __version__
        print(__version__)
        return 0
    if a.cmd in (None, "serve"):
        from app.server import serve
        serve(getattr(a, "port", 0), not getattr(a, "no_browser", False))
        return 0
    if a.cmd == "memory":
        from app import settings
        return settings.main(["memory", a.mb] if a.mb else [])
    from app.library import GENRES, Library
    lib = Library()
    if a.cmd == "import":
        return import_(lib, a, GENRES)
    if a.cmd == "books":
        for b in lib.books():
            print(f"{b['id']:4}  {b['title']}  |  {b['author']}  |  {b['genre']}  |  {b['words']:,} words"
                  + ("" if b["done"] == b["passages"] else f"  |  analysed {b['done']} of {b['passages']} passages")
                  + (f"  |  {b['again']} passages to be analysed again" if b["again"] else "  |  analysed by older rules" if b["old"] else ""))
        return 0
    if a.cmd == "send":
        from app import share
        out, have = Path(a.o), {b["id"] for b in lib.books()}
        if wrong := [str(b) for b in a.books if b not in have]:
            print("no such book: " + ", ".join(wrong), file=sys.stderr)
            return 1
        if out.exists():
            print(f"{out} exists already; give another name with -o", file=sys.stderr)
            return 1
        print(f"{share.send(lib, list(dict.fromkeys(a.books)), out, a.with_analysis)} books written to {out}")
        return 0
    if a.cmd == "remove":
        for b in a.books:
            lib.remove(b)
        lib.tidy()
        return 0
    if a.cmd == "analyse":
        if a.again:
            books = {b["id"]: b for b in lib.books()}
            if a.again != ["old"] and (wrong := [x for x in a.again if not x.isdigit() or int(x) not in books]):
                print("no such book: " + ", ".join(wrong), file=sys.stderr)
                return 1
            lib.refresh([i for i, b in books.items() if b["old"]] if a.again == ["old"] else [int(x) for x in a.again])
        return analyse(lib)
    from app import groups, report
    if a.cmd == "groups":
        try:
            if a.save:
                groups.save(lib, a.save[0], groups.read(lib, a.save[1]))
            for g in groups.saved(lib):
                if g["name"] == a.delete:
                    groups.remove(lib, g["id"])
        except groups.Wrong as e:
            print(e, file=sys.stderr)
            return 1
        for r in groups.offer(lib):
            if r["kind"] != "book":
                print(f"{r['books']:4}  {r['name']}")
        return 0
    from app.measures import NotReady
    from app.server import Problem, calculate, css
    q = {"kind": a.cmd, **{k: v for k, v in vars(a).items() if k not in ("cmd", "o", "help", "version")}, "limit": 100000}
    if a.cmd == "who" and (a.candidates or a.leave_out):
        from app.measures import roles
        names = {w["author"] for w in roles(lib, a.book)}
        if wrong := [x for x in (a.candidates or []) + (a.leave_out or []) if x not in names]:
            print("no such writer among those who can take part: " + ", ".join(wrong) + "\nthey are: " + ", ".join(sorted(names)), file=sys.stderr)
            return 1
        q["roles"] = {w["author"]: "compare" for w in roles(lib, a.book) if w["role"] == "candidate"} if a.candidates else {}
        q["roles"] |= dict.fromkeys(a.candidates or [], "candidate") | dict.fromkeys(a.leave_out or [], "out")
    try:
        for k in ("books", "a", "b"):                  # 3 5 8, or an equation
            if q.get(k):
                q[k] = [int(x) for x in q[k]] if all(x.isdigit() for x in q[k]) else groups.read(lib, " ".join(q[k]))
        if a.cmd == "beside":                          # each argument is a column: a book's number, or an equation in quotes
            q["sides"] = [[int(x)] if x.isdigit() else groups.read(lib, x) for x in a.sides]
            q["own"] = [dict(zip(("by", "query"), x.split(":", 1))) for x in a.row]
            if any(len(x) < 2 for x in q["own"]):
                raise Problem('--row: word, lemma, root, wazn or function, then a colon: --row root:"ع ل م"')
        r, title = calculate(lib, q, lambda d, t: print(f"\r{d}/{t}", end="", file=sys.stderr, flush=True))
    except (NotReady, Problem, groups.Wrong) as e:
        print(*(e.args[0] if isinstance(e.args[0], list) else e.args), sep="\n", file=sys.stderr)
        return 1
    out = Path(a.o or re.sub(r'[\\/<>:"|?*«»]', "", title) + ".html")
    if out.suffix == ".csv":
        out.write_text(report.to_csv(a.cmd, r), encoding="utf-8", newline="")
    else:
        out.write_text(report.page(title, report.VIEWS[a.cmd](r), css()), encoding="utf-8")
    print(f"\n{out}")
    return 0


def import_library(lib, path, update=False):
    from app import share
    try:
        books = share.contents(lib, path)
        ids, more = [b["id"] for b in books], sum(bool(b["update"]) for b in books)
        r = share.bring(lib, path, ids, lambda d, t: print(f"\r{d} of {t} books   ", end="", file=sys.stderr, flush=True), update)
    except (share.NotALibrary, OSError) as e:
        print(f"\nnot imported: {path}: {e}", file=sys.stderr)
        return 1
    print(f"\n{r['added']} books added, {r['updated']} updated, {r['here']} were here already", file=sys.stderr)
    if more and not update:
        print(f"the file has a better analysis for {more} of those: import it again with --update")
    if r["unused"]:
        print("not updated, their analysis in the file is damaged:", *r["unused"], sep="\n  ")
    if r["waiting"]:
        print(f"{r['waiting']} still to be analysed, wholly or in part: alqaif analyse")
    if r["anew"]:
        print("to be analysed (alqaif analyse):", *r["anew"], sep="\n  ")
    if r["refused"]:
        print("refused, damaged:", *r["refused"], sep="\n  ")
    return int(bool(r["refused"]))


def import_(lib, a, genres):
    if len(a.paths) == 1 and a.paths[0].lower().endswith(".db"):
        return import_library(lib, Path(a.paths[0]), a.update)
    from app.library import now_called
    a.genre = now_called(a.genre) if a.genre else None        # or what the file's tags say
    from app import readers
    from app.library import death, year
    if a.genre and a.genre not in genres and a.genre != "مسرحية":        # that one is settled by the text
        print("--genre must be one of:", *genres, sep="\n  ", file=sys.stderr)
        return 1
    try:
        when = year(a.written)
    except ValueError:
        print("--written: a year or a span with its calendar: 1926CE, 255AH, 1920-1935CE, 'about 255AH'", file=sys.stderr)
        return 1
    try:
        died = death(a.death, "هـ")
    except ValueError:
        print("--death: a year with its calendar: 255AH or 2006CE (a bare number is AH)", file=sys.stderr)
        return 1
    files = [f for p in map(Path, a.paths) for f in (readers.files_in(p) if p.is_dir() else [p])]
    bad = 0
    for f in files:
        try:
            b = readers.read(f)
            if not (a.genre or b.genre):
                raise ValueError("no genre: give --genre, or write it in the file's tags")
            i, _ = lib.add(b, file=f, genre=a.genre, author=a.author, disputed=a.disputed, source=a.source,
                        **(when if a.written else year(b.written, b.era, b.about)), **(died if a.death else {"death_era": b.death_era}),
                        title=a.title if len(files) == 1 else None)
            print(f"{i:4}  {b.title}  ({lib.book(i)['words']:,} words)")
        except (readers.Unreadable, ValueError) as e:
            bad += 1
            print(f"not imported: {f}: {e}", file=sys.stderr)
    return int(bad > 0)


def analyse(lib):
    from app.engine import Worker
    w = Worker(lib)
    w.start()
    try:
        while w.thread.is_alive():
            w.thread.join(1)
            s = w.state
            print(f"\r{'loading the models…' if s['loading'] else str(s['done']) + ' of ' + str(s['total']) + ' passages'}   ",
                  end="", file=sys.stderr, flush=True)
    except KeyboardInterrupt:
        print("\nfinishing this passage…", file=sys.stderr)
        w.stop(wait=True)
    print(file=sys.stderr)
    if w.state["error"]:
        print(w.state["error"], file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

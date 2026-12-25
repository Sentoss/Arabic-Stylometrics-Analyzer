"""Command line. Without a command the program opens in the browser.

  alqaif                              open the program
  alqaif serve [--no-browser] [--port N]
  alqaif import FILE_OR_FOLDER… --genre G [--author A] [--title T] [--death 255AH] [--disputed] [--written 1926CE]
  alqaif books                        the library, with each book's number
  alqaif analyse                      analyse what is waiting (Ctrl-C stops; run again to go on)
  alqaif describe BOOK…               one style, from one book or several
  alqaif compare --a BOOK… --b BOOK…
  alqaif search (word|lemma|root|wazn|function) QUERY [--books BOOK…]
  alqaif who BOOK                     which of the library's authors wrote it?
  alqaif remove BOOK…
  alqaif memory [MB|auto]             show or set the memory limit

describe, compare, search and who write a report: -o report.html (default) or -o figures.csv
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
    p.add_argument("--death"); p.add_argument("--disputed", action="store_true"); p.add_argument("--written")
    S.add_parser("books"); S.add_parser("analyse")
    p = S.add_parser("describe"); p.add_argument("books", nargs="+", type=int); p.add_argument("-o")
    p = S.add_parser("compare"); p.add_argument("--a", nargs="+", type=int, required=True)
    p.add_argument("--b", nargs="+", type=int, required=True); p.add_argument("--name-a"); p.add_argument("--name-b"); p.add_argument("-o")
    p = S.add_parser("search"); p.add_argument("by", choices=("word", "lemma", "root", "wazn", "function")); p.add_argument("query")
    p.add_argument("--books", nargs="+", type=int); p.add_argument("-o")
    p = S.add_parser("who"); p.add_argument("book", type=int); p.add_argument("-o")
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
                  + ("" if b["done"] == b["passages"] else f"  |  analysed {b['done']} of {b['passages']} passages"))
        return 0
    if a.cmd == "remove":
        for b in a.books:
            lib.remove(b)
        return 0
    if a.cmd == "analyse":
        return analyse(lib)
    from app import report
    from app.measures import NotReady
    from app.server import calculate, css
    q = {"kind": a.cmd, **{k: v for k, v in vars(a).items() if k not in ("cmd", "o", "help", "version")}, "limit": 100000}
    try:
        r, title = calculate(lib, q, lambda d, t: print(f"\r{d}/{t}", end="", file=sys.stderr, flush=True))
    except NotReady as e:
        print(*(e.args[0] if isinstance(e.args[0], list) else e.args), sep="\n", file=sys.stderr)
        return 1
    out = Path(a.o or re.sub(r'[\\/<>:"|?*«»]', "", title) + ".html")
    if out.suffix == ".csv":
        out.write_text(report.to_csv(a.cmd, r), encoding="utf-8", newline="")
    else:
        out.write_text(report.page(title, report.VIEWS[a.cmd](r), css()), encoding="utf-8")
    print(f"\n{out}")
    return 0


def import_(lib, a, genres):
    from app import readers
    from app.library import death, year
    if a.genre not in genres:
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
            i = lib.add(b, genre=a.genre, author=a.author, disputed=a.disputed, source=a.source, **when, **{k: v for k, v in died.items() if a.death},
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

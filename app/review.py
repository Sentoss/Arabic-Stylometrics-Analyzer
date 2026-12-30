"""راجع عيّنة: how right is the program on this book?

A sample is eight short pieces drawn at random, one from each eighth of the book, about 130 words
in all. The user marks what the program got wrong; the score and its margin follow. The marks
measure the analysis, they do not change it. Every sample holds the reading, the function and the clause; what
the user did not look at he takes out of the score. Of clauses, what is judged is each place where the program,
or the user, sees one begin. All samples of a book add up to one score (`of_book`). A finished sample can be saved as one readable page
(its data is inside the page too), with the sentences or without them.
"""
import json
import random
import time
from collections import Counter
from html import escape as e
from math import sqrt

from app.arabic import n_words, spell
from app.library import FEATS_VERSION, died, pack, period, unpack
from stylometry.profile import POS_AR

PIECES, WORDS, LONGEST = 8, 12, 18       # pieces in a sample; words judged in each: at least, at most
ENOUGH = 50                             # judged words below which no percentage is shown in the reports
EMAIL = "mustafamohmd42@gmail.com"
KINDS = {"reading": "القراءة", "irab": "الإعراب", "clause": "إعراب الجمل"}
WHAT = {"both": ("reading", "irab"), "reading": ("reading",), "irab": ("irab",), "clause": ("clause",)}      # samples drawn before all three went together
NO_CLAUSE = "لا تبدأ بها جملة لها وظيفة"


def shown(what):
    """The kinds that a sample holds. A new sample is "all", or "all-clause-irab" when some are left out of the score."""
    return WHAT.get(what) or tuple(KINDS)


def counted(what):
    """The kinds of a sample that enter the score."""
    return WHAT.get(what) or tuple(k for k in KINDS if k not in what.split("-")[1:])


def pos_ar(pos):
    return POS_AR.get(pos, pos or "").split(" (")[0]


def draw(lib, book, seed=None):
    """A new sample of the book, saved in the library → its id."""
    rng = random.Random(seed)
    ns = [r["n"] for r in lib.q("select n from passages where book=? and tokens is not null and version=? order by n",
                                book, FEATS_VERSION)]
    seen = {(p["passage"], w["i"]) for r in rows(lib, book) if r["version"] == FEATS_VERSION for p in unpack(r["data"]) for w in p["words"] if w.get("judge")}
    pieces, cache = [], {}
    for z in range(PIECES):
        for _ in range(40):                      # a place that no sample has touched, if there is one
            x = (z + rng.random()) / PIECES * len(ns)
            n = ns[int(x)]
            if n not in cache:
                cache = {n: lib.analysed(book, n)}
            tokens, segs = cache[n][:2]
            p = piece(tokens, segs, (x % 1), rng, {i for k, i in seen if k == n})
            if p:
                p["passage"] = n
                seen |= {(n, w["i"]) for w in p["words"] if w.get("judge")}
                pieces.append(p)
                break
    if not pieces:
        raise ValueError("راجعت كلمات هذا النص كلها.")
    return lib.run("insert into reviews(book,what,created,version,data) values(?,?,?,?,?)",
                   book, "all", time.time(), FEATS_VERSION, pack(pieces)).lastrowid


def piece(tokens, segs, at, rng, used):
    """Whole sentences around a place in the passage; of a very long one only some words are judged."""
    least, most = WORDS, LONGEST
    segs = [s for s in segs if s]
    total, k = sum(map(len, segs)), 0
    if not total:
        return None
    left = at * total
    while k < len(segs) - 1 and left >= len(segs[k]):
        left -= len(segs[k])
        k += 1
    a = b = k
    size = len(segs[k])
    while size < least and b + 1 < len(segs) and size + len(segs[b + 1]) <= 2 * most:
        b += 1
        size += len(segs[b])
    while size < least and a and size + len(segs[a - 1]) <= 2 * most:
        a -= 1
        size += len(segs[a])
    irab = {w["i"]: w for s in segs[a:b + 1] for w in s}
    where = sorted(irab)
    first = rng.randrange(size - most + 1) if size > most else 0
    judge = set(where[first:first + most])
    if judge & used:
        return None
    lo, hi = where[0], where[-1]
    if hi - lo > 160:                            # far more signs than words: not a sentence
        return None
    while hi + 1 < len(tokens) and tokens[hi + 1]["status"] == "not_word" and hi - where[-1] < 3 and tokens[hi + 1]["raw"] not in "([{«":
        hi += 1
    out = []
    for i in range(lo, hi + 1):
        t = tokens[i]
        w = {"i": i, "t": t["raw"]}
        if i in judge:
            w.update(judge=1, diac=t["diac"], lemma=(t["lemma"] or "").replace("ٱ", "ا"), pos=t["pos"] or "",
                     root=t.get("full_root") or "", wazn=t.get("wazn") or "", func=spell(irab[i]["func"]))
            opens = irab[i].get("clause")
            w["says"] = spell(opens) if opens and opens != "none" else ""       # the function of the clause that begins here
        out.append(w)
    return {"page": tokens[lo].get("page"), "words": out, "done": False}


# ------------------------------------------------------------------ the marks
def rows(lib, book):
    return lib.q("select * from reviews where book=? order by created", book)


def get(lib, i):
    r = lib.q("select * from reviews where id=?", i)
    if not r:
        raise ValueError("هذه العيّنة لم تعد في مكتبتك.")
    return r[0]


def mark(lib, i, n, marks, done, functions, clauses=()):
    """The user's marks on one piece. marks: {position: {reading|irab: "x"|"?", reading_right, irab_right}}"""
    r = get(lib, i)
    pieces = unpack(r["data"])
    p = pieces[n]
    for k, w in enumerate(p["words"]):
        for kind in KINDS:
            w.pop(kind, None)
            w.pop(kind + "_right", None)
        m = marks.get(str(k))
        if not m or not w.get("judge"):
            continue
        for kind in shown(r["what"]):
            if m.get(kind) not in ("x", "?"):
                continue
            w[kind] = m[kind]
            right = str(m.get(kind + "_right") or "").strip()[:60]
            if m[kind] == "x" and right and (kind == "reading" or right in (clauses if kind == "clause" else functions) or right == "غير ذلك"
                                              or kind == "clause" and right == NO_CLAUSE):
                w[kind + "_right"] = right
    p["done"] = bool(done)
    lib.run("update reviews set data=? where id=?", pack(pieces), i)
    return result(lib, r, pieces)


def count(lib, i, kinds):
    """What the user says he looked at. The rest leaves the score; its marks stay, in case he puts it back."""
    r = get(lib, i)
    if r["what"] in WHAT or not set(kinds) & set(KINDS):
        raise ValueError("اترك شيئًا واحدًا على الأقل.")
    what = "-".join(["all", *(k for k in KINDS if k not in kinds)])
    lib.run("update reviews set what=? where id=?", what, i)
    return result(lib, get(lib, i), unpack(r["data"]))


def result(lib, r, pieces):
    """The score of a sample, and of all the book's samples together with their number."""
    total, n = of_book(lib, r["book"])
    return {"kinds": counted(r["what"]), "score": score(pieces, r["what"]), "total": total, "count": n}


def verdict(w, kind):
    """1 right, 0 wrong, None: not judged. A word that the program could not read is not right."""
    if not w.get("judge") or w.get(kind) == "?":
        return None
    if kind == "reading" and not w["diac"]:
        return 0
    if kind == "clause" and not w.get("says") and w.get(kind) != "x":
        return None                              # no clause here, and the user agrees
    return 0 if w.get(kind) == "x" else 1


def score(pieces, what):
    """{kind: {right, n, unsure, rate, low, high}} over the pieces that the user has finished."""
    out = {}
    for kind in counted(what):
        by = [[verdict(w, kind) for w in p["words"]] for p in pieces if p["done"]]
        unsure = sum(w.get(kind) == "?" for p in pieces if p["done"] for w in p["words"])
        out[kind] = margin([(sum(v == 1 for v in x), sum(v is not None for v in x)) for x in by]) | {"unsure": unsure}
    return out


def margin(by):
    """The share right, and the range that holds the whole book's in 95 of 100 samples (Wilson's
    interval). Words of one piece resemble each other, so the sample counts for fewer words when
    the errors are heaped in some pieces (the design effect)."""
    by = [(r, n) for r, n in by if n]
    N, R = sum(n for _, n in by), sum(r for r, _ in by)
    if not N:
        return {"right": 0, "n": 0, "rate": None, "low": None, "high": None, "pieces": by}
    p, k = R / N, len(by)
    n = N
    if 0 < p < 1 and k > 1:
        between = k / (k - 1) * sum((r - p * m) ** 2 for r, m in by) / N ** 2
        n = N / max(1, between / (p * (1 - p) / N))
    z = 1.96
    mid, half = (p + z * z / (2 * n)) / (1 + z * z / n), z / (1 + z * z / n) * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return {"right": R, "n": N, "rate": p, "low": max(0.0, mid - half), "high": min(1.0, mid + half), "pieces": by}


def of_book(lib, book):
    """The score of all the book's samples together (those of the analysis it has now), and how many they are."""
    by, n = {k: [] for k in KINDS}, 0
    for r in rows(lib, book):
        if r["version"] == FEATS_VERSION:
            pieces = unpack(r["data"])
            n += any(p["done"] for p in pieces)
            for kind, s in score(pieces, r["what"]).items():
                by[kind] += s["pieces"]
    return {k: margin(v) for k, v in by.items() if v}, n


def screen(lib, book):
    """What the review screen shows of a book: its score so far and its samples."""
    out = []
    for r in rows(lib, book):
        ps = unpack(r["data"])
        out.append({"id": r["id"], "kinds": counted(r["what"]), "created": r["created"], "old": r["version"] != FEATS_VERSION,
                    "done": sum(p["done"] for p in ps), "pieces": len(ps), "score": score(ps, r["what"])})
    total, n = of_book(lib, book)
    return {"samples": out, "score": total, "count": n}


def progress(lib):
    """{book: the sample that still waits for the user, or 0 when all he drew are finished}. For the button
    in مكتبتي. Samples of an older analysis do not count: the book as it is now was not reviewed."""
    out = {}
    for r in lib.q("select id, book, data from reviews where version=? order by created", FEATS_VERSION):
        left = not all(p["done"] for p in unpack(r["data"]))
        out[r["book"]] = r["id"] if left else out.get(r["book"], 0)
    return out


def sample(lib, i):
    r = get(lib, i)
    ps = unpack(r["data"])
    return {"id": i, "book": r["book"], "shown": shown(r["what"]), "old": r["version"] != FEATS_VERSION, "pieces": ps} | result(lib, r, ps)


# ------------------------------------------------------------------ in words
def p100(x):
    return f"{100 * x:.0f}٪"


def say(kind, s):
    """«الإعراب 93٪ (بين 87٪ و96٪)»"""
    return f"{KINDS[kind]} {p100(s['rate'])} (بين {p100(s['low'])} و{p100(s['high'])})"


def line(scores):
    """For the reports: what the user's own reviewing says of this book."""
    good = [(k, s) for k, s in (scores or {}).items() if s["n"] >= ENOUGH and k != "clause"]      # clauses are in no report
    if not good:
        return ""
    return f"راجعت منه {n_words(max(s['n'] for _, s in good))}: " + "، و".join(say(k, s) for k, s in good)


MISSED = "لم يذكر جملة"
USE = ("نستعمل هذا الملف في اختبار القائف وتحسينه، ولا ننشره.")


def view(lib, i, sentences=True):
    """(title, html, data) of a sample's page. Without the sentences it holds no word of the book."""
    from app import __version__
    r = get(lib, i)
    b = lib.book(r["book"])
    ps = [p for p in unpack(r["data"]) if p["done"]]
    if not ps:
        raise ValueError("لم تنتهِ من مراجعة أي قطعة بعد.")
    kinds, sc = counted(r["what"]), score(ps, r["what"])
    judged = [w for p in ps for w in p["words"] if w.get("judge")]
    wrong = {k: [w for w in judged if verdict(w, k) == 0] for k in kinds}
    data = {"program": "alqaif", "version": __version__, "analysis": r["version"], "date": time.strftime("%Y-%m-%d", time.localtime(r["created"])),
            "book": {k: b[k] for k in ("title", "author", "genre", "death", "death_era", "written", "written_to", "era", "about", "source", "words", "unknown")},
            "what": list(kinds), "with_sentences": sentences,
            "score": {k: {x: y for x, y in s.items() if x != "pieces"} for k, s in sc.items()},
            "irab_errors": [[*k, n] for k, n in Counter((w["func"], w.get("irab_right", "")) for w in wrong.get("irab", [])).most_common()],
            "clause_errors": [[*k, n] for k, n in Counter((w.get("says", ""), w.get("clause_right", "")) for w in wrong.get("clause", [])).most_common()],
            "reading_errors": [[k, n] for k, n in Counter(pos_ar(w["pos"]) if w["diac"] else "كلمة لم يعرفها البرنامج"
                                                          for w in wrong.get("reading", [])).most_common()]}
    if sentences:
        data["pieces"] = ps
    title = ("مراجعة عيّنة من " if sentences else "دقة القائف في ") + b["title"]
    out = [f"<h2>{'مراجعة عيّنة من' if sentences else 'دقة القائف في'} «{e(b['title'])}»</h2><p class='note'>"
           + e("، ".join(x for x in (b["author"], b["genre"], died(b), period(b), b["source"]) if x))
           + f". راجعها إنسان في {data['date']}، والتحليل من القائف، الإصدار {__version__}.</p>", facts(sc)]
    if sentences:
        out.append(f"<p class='warn'>في هذا الملف جمل من الكتاب. {USE}</p>")
    else:
        out.append("<p class='note'>ليس في هذا الملف شيء من نص الكتاب، فيمكن نشره.</p>")
    from app.report import table
    if wrong.get("irab"):
        out.append("<section><h3>أخطاء الإعراب</h3>" + (table(["الكلمة", "قال البرنامج", "الصواب"],
                   [[f"<b>{e(w['t'])}</b>", e(w["func"]), e(w.get("irab_right") or "لم يُذكر")] for w in wrong["irab"]]) if sentences else
                   table(["قال البرنامج", "الصواب", "العدد"], [[e(a), e(c or "لم يُذكر"), n] for a, c, n in data["irab_errors"]])) + "</section>")
    if wrong.get("clause"):
        out.append("<section><h3>أخطاء إعراب الجمل</h3>" + (table(["أول الجملة", "قال البرنامج", "الصواب"],
                   [[f"<b>{e(w['t'])}</b>", e(w["says"] or MISSED), e(w.get("clause_right") or "لم يُذكر")] for w in wrong["clause"]]) if sentences else
                   table(["قال البرنامج", "الصواب", "العدد"], [[e(a or MISSED), e(c or "لم يُذكر"), n] for a, c, n in data["clause_errors"]])) + "</section>")
    if wrong.get("reading"):
        out.append("<section><h3>أخطاء القراءة</h3>" + (table(["الكلمة", "قرأها البرنامج", "الصواب"],
                   [[f"<b>{e(w['t'])}</b>", e(f"{w['diac']} ({pos_ar(w['pos'])})" if w["diac"] else "لم يعرفها"), e(w.get("reading_right") or "لم يُذكر")]
                    for w in wrong["reading"]]) if sentences else
                   table(["نوع الكلمة", "العدد"], [[e(a), n] for a, n in data["reading_errors"]])) + "</section>")
    if sentences:
        out.append("<section><h3>العيّنة كلها</h3><p class='note'>تحت كل كلمة جواب البرنامج. الأحمر خطأ وتحته الصواب، والأصفر لم يجزم به المراجع، والرمادي لم يدخل في المراجعة.</p>"
                   + "".join(piece_html(p, kinds) for p in ps) + "</section>")
    return title, "".join(out), data


def facts(sc):
    return '<div class="facts">' + "".join(
        f"<div><strong>{p100(s['rate'])}</strong><span>{KINDS[k]}: أصاب في {s['right']} من {s['n']}" + ("، مما ذكره من الجمل وما فاته" if k == "clause" else "")
        + (f" (والمستبعد {n_words(s['unsure'])})" if s["unsure"] else "")
        + f". والأرجح أن دقته في الكتاب كله بين {p100(s['low'])} و{p100(s['high'])}.</span></div>" for k, s in sc.items() if s["n"]) + "</div>"


def piece_html(p, kinds):
    out = []
    for w in p["words"]:
        if not w.get("judge"):
            out.append(f'<span class="w off">{e(w["t"])}</span>')
            continue
        bad = any(verdict(w, k) == 0 for k in kinds)
        cls = "bad" if bad else "ask" if any(w.get(k) == "?" for k in kinds) else ""
        says = [e((w["diac"] or "لم يعرفها") if k == "reading" else w["func"] if k == "irab" else "الجملة: " + w["says"] if w.get("says") else "") for k in kinds]
        fix = [e(("الجملة: " if k == "clause" else "") + w[k + "_right"]) for k in kinds if w.get(k + "_right")]
        out.append(f'<span class="w {cls}"><b>{e(w["t"])}</b>' + "".join(f"<small>{x}</small>" for x in says if x)
                   + "".join(f"<ins>{x}</ins>" for x in fix) + "</span>")
    page = f"<cite>ص {e(str(p['page']))}</cite>" if p.get("page") else ""
    return f'<div class="piece">{"".join(out)}{page}</div>'


def file(lib, i, sentences, css):
    from app.report import page
    title, body, data = view(lib, i, sentences)
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return title, page(title, body, css).replace("</body>", f'<script type="application/json" id="alqaif-review">{blob}</script></body>')

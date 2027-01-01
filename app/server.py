"""The program's own small web server: the screens open in the user's browser, everything else
happens here. It answers this computer only (127.0.0.1), and only the page it opened itself:
the address carries a key that is new at every start, and other sites' requests are refused.
"""
import errno
import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import sys
import threading
import time
import traceback
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app import __version__, beside, groups, measures, quotes, report, review, settings, usual
from app.arabic import n_books
from app.library import GENRES, Library, SHORT, TooShort, before_death, death, year

WEB = Path(__file__).resolve().parent / "web"
MAX_UPLOAD = 200 * 2**20
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".woff2": "font/woff2", ".svg": "image/svg+xml", ".ico": "image/x-icon", ".png": "image/png", ".txt": "text/plain; charset=utf-8"}
CSP = ("default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; "
       "base-uri 'none'; form-action 'self'")


class Problem(Exception):
    """Something to tell the user, in Arabic."""


class Program:
    def __init__(self, library=None):
        from app.engine import Worker
        self.lib = library or Library()
        self.worker = Worker(self.lib)
        self.key = secrets.token_urlsafe(24)
        self.tidying = threading.Lock()
        self.staged, self.jobs, self.libraries = {}, {}, {}
        self.reading, self.rereading, self.parcel = None, threading.Lock(), None
        self.stage = settings.data_dir() / "incoming"
        shutil.rmtree(self.stage, ignore_errors=True)
        self.stage.mkdir(parents=True, exist_ok=True)
        self.server = None

    # ------------------------------------------------------------- what the page asks for
    def state(self, q):
        """The books and the work going on. have: the stamp of the list that the page holds; if it is still
        right the list stays out, and only the books under analysis are given: {id: what moves in them}."""
        w = dict(self.worker.state)
        w["stopping"] = w["running"] and self.worker.stop_flag.is_set()
        w["reading"] = self.reading
        w["elapsed"] = time.time() - w["started"] if w["running"] else 0
        speed = settings.load()["speed"]
        seen = review.progress(self.lib)
        books = [{k: v for k, v in b.items() if k != "added"} | {"review": seen.get(b["id"])} for b in self.lib.books()]
        out = {"worker": w, "speed": speed, "waiting": sum(b["passages"] - b["done"] + b["again"] for b in books)}
        moves = ("done", "again", "old", "unknown", "doubtful")
        busy = lambda b: b["done"] < b["passages"] or b["again"]
        still = [b if not busy(b) else {k: v for k, v in b.items() if k not in moves} for b in books]
        out["stamp"] = hashlib.sha1(json.dumps(still, ensure_ascii=False, default=float).encode()).hexdigest()[:16]
        if q.get("have") == out["stamp"]:
            return out | {"moving": {b["id"]: {k: b[k] for k in moves} for b in books if busy(b)}}
        return out | {"books": books}

    def about(self, _):
        import psutil
        s = settings.load()
        return {"version": __version__, "genres": GENRES, "memory_mb": s["memory_mb"],
                "memory_limit": settings.memory_limit(), "memory_min": settings.MIN_MEMORY_MB,
                "memory_total": int(psutil.virtual_memory().total / 2**20), "folder": str(settings.data_dir()),
                "functions": measures.functions(), "clauses": measures.clauses(), "short": SHORT, "usual": s["usual"], "email": review.EMAIL, "doubt": measures.DOUBT, "pos": {k: review.pos_ar(k) for k in review.POS_AR}}

    def upload(self, name, data):
        """One file from the page → its details, for the user to confirm. A book's text waits here
        until then."""
        from app import readers
        name = Path(name.replace("\\", "/")).name or "file"
        i = secrets.token_hex(8)
        p = self.stage / i / re.sub(r'[<>:"|?*\x00-\x1f]', "_", name)
        p.parent.mkdir()
        p.write_bytes(data)
        b = None
        try:
            b = readers.read(p)
        except readers.Unreadable as e:
            return {"name": name, "error": str(e)}
        except Exception:
            traceback.print_exc()
            return {"name": name, "error": "تعذرت قراءة هذا الملف. قد يكون تالفًا أو محميًّا بكلمة سر."}
        finally:
            if b is None or b.words < SHORT:
                shutil.rmtree(p.parent, ignore_errors=True)
        if b.words < SHORT:
            return {"name": name, "error": f"فيه {b.words} كلمة عربية فقط، والبرنامج يحتاج إلى {SHORT} على الأقل."}
        self.staged[i], b.path = b, p                  # the file waits too: it is kept with the book
        return {"id": i, "name": name, "title": b.title, "author": b.author, "death": b.death, "death_era": b.death_era if b.death else "",
                "genre": b.genre, "written": b.written, "era": b.era, "about": bool(b.about),
                "source": b.source, "words": b.words, "verses": sum(p["type"] == "poetry" for p in b.paras), "notes": b.notes}

    def add(self, q):
        out = []
        for m in q["books"]:
            b = self.staged.get(m["id"])
            if b is None:
                out.append({"id": m["id"], "error": "انتهت صلاحية هذا الملف. أضفه مرة أخرى."})
                continue
            try:
                meta = self._meta(m)
                n, how = self.lib.add(b, **meta, file=b.path, replace=int(m["replace"]) if m.get("replace") else None)
                self._unstage(m["id"])
                now = self.lib.book(n)
                out.append({"id": m["id"], "book": n, "how": how, "title": now["title"], "again": bool(now["again"])})
            except (TooShort, ValueError, Problem) as e:
                out.append({"id": m["id"], "error": str(e)})
        if any("book" in x for x in out):
            self.worker.start()
            threading.Thread(target=quotes.fill, args=(self.lib,), daemon=True).start()
        return {"added": out}

    def _unstage(self, i):
        b = self.staged.pop(i, None)
        if b is not None:
            shutil.rmtree(b.path.parent, ignore_errors=True)

    def reanalyse(self, q):
        """«أعد التحليل»: the books keep their details, groups and present results until the new ones are ready."""
        ids = [int(b) for b in q["books"]]

        def go():
            with self.rereading:                       # one request after another
                try:
                    self.lib.refresh(ids, lambda d, t: setattr(self, "reading", [d, t]))
                except Exception:
                    traceback.print_exc()
                finally:
                    self.reading = None
            self.worker.start()
        self.reading = [0, len(ids)]
        threading.Thread(target=go, daemon=True).start()
        return {"books": len(ids)}

    def weigh(self, q):
        from app import share
        return share.weigh(self.lib, [int(b) for b in q["books"]])

    def send_books(self, q):
        """«أرسلها»: a new file with these books, made in the background; the page then downloads it."""
        from app import share
        ids, full = [int(b) for b in q["books"]], bool(q.get("analysis"))
        w = share.weigh(self.lib, ids)
        if w["full" if full else "texts"] * 1.1 > shutil.disk_usage(self.stage).free - 200 * 2**20:
            raise Problem("لا توجد مساحة كافية على القرص لهذا الملف.")
        self._drop_parcel()
        i = secrets.token_hex(8)
        only = self.lib.book(ids[0])["title"] if len(ids) == 1 and self.lib.book(ids[0]) else "كتب من القائف"
        job = self.jobs[i] = {"kind": "send", "done": False, "progress": None, "error": None, "html": None, "result": None, "title": only}
        self.parcel = (i, self.stage / (i + "-out.db"))
        threading.Thread(target=self._send, args=(job, self.parcel[1], ids, full), daemon=True).start()
        return {"job": i}

    def _send(self, job, path, ids, full):
        from app import share
        try:
            if not share.send(self.lib, ids, path, full, lambda d, t: job.update(progress=[d, t])):
                job["error"] = ["لم تعد هذه الكتب في مكتبتك."]
        except Exception as e:
            traceback.print_exc()
            path.unlink(missing_ok=True)
            job["error"] = ["لا توجد مساحة كافية على القرص لهذا الملف." if "full" in str(e) or getattr(e, "errno", 0) == errno.ENOSPC else
                            "حدث خطأ في البرنامج. نص الخطأ محفوظ في الملف log.txt في مجلد البرنامج (انظر الإعدادات)."]
        finally:
            job["done"] = True

    def _drop_parcel(self):
        if self.parcel:
            if not self.jobs[self.parcel[0]]["done"]:
                raise Problem("يكتب البرنامج ملفًا آخر الآن. انتظر حتى ينتهي.")
            try:
                self.parcel[1].unlink(missing_ok=True)
            except OSError:                            # still being downloaded; it goes when the program opens next
                pass
            self.parcel = None

    def parcel_file(self, i):
        if not self.parcel or self.parcel[0] != i or not self.jobs[i]["done"] or not self.parcel[1].exists():
            raise Problem("هذا الملف لم يعد محفوظًا. أعد الطلب.")
        return filename(self.jobs[i]["title"]) + ".db", self.parcel[1]

    def library_file(self, name, stream, size):
        """A library from the page, written to the disk as it comes → its books."""
        from app import share
        def no_room(left):
            while left > 0 and (x := stream.read(min(left, 2**20))):      # the page hears the answer after it has sent all
                left -= len(x)
            raise Problem("لا توجد مساحة كافية على القرص لهذه المكتبة.")
        if size > shutil.disk_usage(self.stage).free - 200 * 2**20:
            no_room(size)
        for old in self.libraries.values():                # one at a time
            old.unlink(missing_ok=True)
        self.libraries.clear()
        i = secrets.token_hex(8)
        p = self.stage / (i + ".db")
        left = size
        try:
            with open(p, "wb") as f:
                while left and (x := stream.read(min(left, 2**20))):
                    left -= len(x)
                    f.write(x)
        except OSError as e:                               # the disk filled up meanwhile, or the page went away
            p.unlink(missing_ok=True)
            if e.errno != errno.ENOSPC:
                raise
            no_room(left)
        try:
            books = share.contents(self.lib, p)
            if left or not books:
                raise share.NotALibrary("لا كتب في هذا الملف، أو أنه لم يصل كاملًا.")
        except share.NotALibrary as e:
            p.unlink(missing_ok=True)
            raise Problem(str(e))
        self.libraries[i] = p
        return {"id": i, "name": Path(name.replace("\\", "/")).name, "books": books}

    def bring(self, q):
        """Add the chosen books of that library, in the background; the page asks for the job."""
        p = self.libraries.pop(q["id"], None)
        if p is None:
            raise Problem("انتهت صلاحية هذا الملف. اختره مرة أخرى.")
        i = secrets.token_hex(8)
        job = self.jobs[i] = {"kind": "library", "done": False, "progress": None, "error": None, "html": None, "result": None, "title": ""}
        threading.Thread(target=self._bring, args=(job, p, [int(b) for b in q["books"]]), daemon=True).start()
        return {"job": i}

    def _bring(self, job, p, ids):
        from app import share
        try:
            job["brought"] = share.bring(self.lib, p, ids, lambda d, t: job.update(progress=[d, t]), update=True)      # those here already were ticked for it
            if job["brought"]["added"] or job["brought"]["updated"]:
                self.worker.start()                        # what has no analysis, and old awzan
                threading.Thread(target=quotes.fill, args=(self.lib,), daemon=True).start()
        except share.NotALibrary as e:
            job["error"] = [str(e)]
        except Exception:
            traceback.print_exc()
            job["error"] = ["حدث خطأ في البرنامج. نص الخطأ محفوظ في الملف log.txt في مجلد البرنامج (انظر الإعدادات)."]
        finally:
            p.unlink(missing_ok=True)
            job["done"] = True

    def forget_library(self, q):
        p = self.libraries.pop(q["id"], None)
        if p:
            p.unlink(missing_ok=True)
        return {}

    def discard(self, q):
        for i in q["ids"]:
            self._unstage(i)
        return {}

    @staticmethod
    def _meta(m):
        title = str(m.get("title") or "").strip()
        if not title:
            raise Problem("اكتب عنوان الكتاب.")
        if m.get("genre") not in GENRES:
            raise Problem("اختر النوع.")
        try:
            when = year(m.get("written"), m.get("era"), m.get("about")) | death(m.get("death"), m.get("death_era") or "هـ")
        except ValueError as e:
            raise Problem(str(e))
        if not before_death(when):
            raise Problem(f"سنة التأليف ({when['written']}{when['era']}) بعد سنة وفاة المؤلف ({when['death']}{when['death_era']}). "
                          "وهي سنة كتابته لا سنة نشره: فإن نُشر الكتاب بعد وفاة مؤلفه فاكتب السنة التي كتبه فيها، أو اتركها فارغة.")
        return {**when, "title": title, "author": str(m.get("author") or "").strip(), "genre": m["genre"],
                "disputed": int(bool(m.get("disputed"))),
                "source": str(m.get("source") or "").strip(), "work": str(m.get("work") or "").strip()}

    def update(self, q):
        self.lib.update(int(q["book"]), **self._meta(q))
        return {}

    def update_many(self, q):
        """The same details for many books: only those in `set` change. All of them, or none."""
        ids, new = {int(b) for b in q["books"]}, q["set"]
        if not new or not set(new) <= {"author", "genre", "death", "death_era", "written", "era", "about", "source", "disputed", "work"}:
            raise Problem("املأ خانة واحدة على الأقل.")
        ready, wrong = [], []
        for b in self.lib.books():
            if b["id"] in ids:
                span = f"{b['written'] or ''}" + (f"-{b['written_to']}" if b["written_to"] else "")
                try:
                    ready.append((b["id"], self._meta({**b, "written": span, **new})))
                except Problem as e:
                    wrong.append(f"«{b['title']}»: {e}")
        if wrong:
            raise Problem("لم يتغير شيء. " + " ".join(wrong[:3]) + (f" وكتب أخرى ({len(wrong) - 3})." if len(wrong) > 3 else ""))
        self.lib.update_all({i: {k: v for k, v in meta.items() if k != "title"} for i, meta in ready})
        return {"changed": len(ready)}

    def remove_many(self, q):
        for b in q["books"]:
            self.lib.remove(int(b))
        self.tidy()
        return {}

    def remove(self, q):
        self.lib.remove(int(q["book"]))
        self.tidy()
        return {}

    def tidy(self):
        """Give the room of deleted books back to the disk, in the background, once no analysis is running."""
        def go():
            if self.tidying.acquire(blocking=False):
                try:
                    while self.worker.state["running"]:
                        time.sleep(3)
                    self.lib.tidy()
                finally:
                    self.tidying.release()
        threading.Thread(target=go, daemon=True).start()

    # ------------------------------------------------------------- groups
    def sets(self, _):
        books, own = self.lib.books(), groups.saved(self.lib)
        return {"sets": groups.offer(self.lib), "groups": [
            {**g, "formula": groups.write(g["expr"], books, own), "books": len(groups.books_of(g["expr"], books, own))} for g in own]}

    def resolve(self, q):
        return self._tell(groups.resolve, self.lib, q["expr"])

    def save_group(self, q):
        return {"id": self._tell(groups.save, self.lib, q["name"], q["expr"], int(q["id"]) if q.get("id") else None)}

    def drop_group(self, q):
        self._tell(groups.remove, self.lib, int(q["id"]))
        return {}

    def work(self, q):
        self.worker.start() if q["run"] else self.worker.stop()
        return {}

    def problem(self, q):
        """The report the user reads and sends himself."""
        from app import problem
        return {"text": problem.report(self, q)}

    def save_settings(self, q):
        try:
            settings.save(memory_mb=int(q["memory_mb"]))
        except ValueError:
            raise Problem(f"لا يستطيع البرنامج أن يعمل بأقل من {settings.MIN_MEMORY_MB} ميغابايت.")
        return self.about(q)

    def usual(self, q):
        """What the chosen books give (expr: null = the program's own figure); save: use it from now on."""
        r = self._tell(usual.learn, self.lib, q["expr"]) if q["expr"] else {"s": usual.OURS, "df": (None, None)}
        if q.get("save"):
            settings.save(usual=groups.check(q["expr"]) if q["expr"] else None)
        return {"text": report.usual_line(r | {"ours": not q["expr"]}), "expr": settings.load()["usual"]}

    # ------------------------------------------------------------- reviewing a sample
    def review(self, q):
        return review.screen(self.lib, int(q["book"]))

    def sample(self, q):
        return self._tell(review.sample, self.lib, int(q["id"]))

    def draw(self, q):
        b = self.lib.book(int(q["book"]))
        if not b or b["done"] < b["passages"]:
            raise Problem("لم يكتمل تحليل هذا الكتاب بعد.")
        return self._tell(lambda: review.sample(self.lib, review.draw(self.lib, b["id"])))

    def mark(self, q):
        return self._tell(review.mark, self.lib, int(q["id"]), int(q["piece"]), q["marks"], q["done"], set(measures.functions()), set(measures.clauses()))

    def count(self, q):
        return self._tell(review.count, self.lib, int(q["id"]), q["kinds"])

    def forget(self, q):
        self.lib.run("delete from reviews where id=?", int(q["id"]))
        return {}

    @staticmethod
    def _tell(f, *a):
        try:
            return f(*a)
        except ValueError as e:
            raise Problem(str(e))

    def review_file(self, i, sentences):
        title, html = self._tell(review.file, self.lib, int(i), sentences, css())
        return filename(title) + ".html", "text/html; charset=utf-8", html.encode()

    def ready(self, q):
        ok, checks, writers, note = measures.requirements(self.lib, int(q["book"]), q.get("roles"))
        return {"ok": ok, "checks": checks, "writers": writers, "note": note}

    # ------------------------------------------------------------- the four functions, in the background
    def run(self, q):
        kind = q["kind"]
        if kind not in report.VIEWS:
            raise Problem("طلب غير معروف.")
        for i in [i for i, j in self.jobs.items() if j["done"]][:-20]:
            self.jobs.pop(i, None)
        i = secrets.token_hex(8)
        job = self.jobs[i] = {"kind": kind, "done": False, "progress": None, "error": None, "html": None, "result": None, "title": ""}
        threading.Thread(target=self._job, args=(job, q), daemon=True).start()
        return {"job": i}

    def _job(self, job, q):
        try:
            r, job["title"] = calculate(self.lib, q, lambda d, t: job.update(progress=[d, t]))
            job["result"], job["html"], job["request"] = r, report.VIEWS[job["kind"]](r), q
        except (measures.NotReady, groups.Wrong, Problem) as e:
            a = e.args[0]
            job["error"] = a if isinstance(a, list) else [a]
        except Exception:
            traceback.print_exc()
            job["error"] = ["حدث خطأ في البرنامج. نص الخطأ محفوظ في الملف log.txt في مجلد البرنامج (انظر الإعدادات)."]
        finally:
            job["done"] = True

    def job(self, q):
        j = self.jobs.get(q["job"])
        if not j:
            raise Problem("هذه النتيجة لم تعد محفوظة. أعد الطلب.")
        return {k: j[k] for k in ("kind", "done", "progress", "error", "html", "title")} | {"brought": j.get("brought")}

    def export(self, i, form):
        j = self.jobs.get(i)
        if not j or not j["result"]:
            raise Problem("هذه النتيجة لم تعد محفوظة. أعد الطلب.")
        name = filename(j["title"])
        if form == "csv":
            r = j["result"]
            if j["kind"] == "search":                   # the page shows 200; the file has them all
                r = calculate(self.lib, {**j["request"], "limit": 100000, "offset": 0})[0]
            return name + ".csv", "text/csv; charset=utf-8", report.to_csv(j["kind"], r).encode()
        html = j["html"]
        if j["kind"] == "search" and j["result"]["total"] > len(j["result"]["hits"]):      # up to 5,000 in a page
            html = report.search(calculate(self.lib, {**j["request"], "limit": 5000, "offset": 0})[0])
        return name + ".html", "text/html; charset=utf-8", report.page(j["title"], html, css()).encode()

    def quit(self, _):
        def end():
            time.sleep(0.4)                            # let the answer reach the page
            self.worker.stop(wait=True)
            if self.parcel:
                self.parcel[1].unlink(missing_ok=True)
            self.server.shutdown()
        threading.Thread(target=end, daemon=True).start()
        return {}


def filename(title):
    return re.sub(r'[\\/<>:"|?*«»\x00-\x1f]', "", title).strip()[:80] or "نتيجة"


def calculate(lib, q, progress=lambda d, t: None):
    """(result, title) of a request from the screens or the command line."""
    k = q["kind"]
    info = {x["id"]: x for x in lib.books()}

    waiting, used = [], set()

    def side(x):
        """A list of books' numbers, or an equation → (ids, name, formula)."""
        if isinstance(x, list):
            used.update(int(b) for b in x)
            return [int(b) for b in x], "", ""
        r = groups.resolve(lib, x)
        waiting.extend(r["waiting"])
        used.update(r["ids"])
        if not r["ids"]:
            raise Problem("لا كتاب في هذه المجموعة" + (" اكتمل تحليله." if r["waiting"] else ": " + r["formula"] + "."))
        return r["ids"], r["name"] if r["recipe"] else "", r["formula"] if r["recipe"] else ""

    def late(r):
        if waiting:
            r["warnings"].insert(0, "لم يدخل في هذا التقرير ما لم يكتمل تحليله: " + "، ".join(f"«{t}»" for t in waiting) + ".")
        half = [f"«{b['title']}»" for b in info.values() if b["id"] in used and 0 < b["again"] < b["passages"]]
        if half:
            r["warnings"].insert(0, "تُعاد الآن كتب من هذا التقرير، فبعض مقاطعها بالتحليل الجديد وبعضها بالقديم: " + "، ".join(half) + ". أعد التقرير بعد أن تكتمل.")

    def name(side):
        authors = {info[i]["author"] for i in side if i in info}
        if len(authors) == 1 and "" not in authors:
            return authors.pop()
        return "، ".join(info[i]["title"] for i in side[:3]) if len(side) <= 3 else ""
    if k == "describe":
        ids, label, formula = side(q["books"])
        r = measures.describe(lib, ids)
        late(r)
        r["name"], r["formula"] = label, formula
        titles = [b["title"] for b in r["books"]]
        if not label and len(titles) > 3:
            r["name"] = f"مجموعة من {n_books(len(titles))}"
        return r, "وصف أسلوب " + (r["name"] or "، ".join(titles))
    if k == "compare":
        (a, la, fa), (b, lb, fb) = side(q["a"]), side(q["b"])
        both = set(a) & set(b)
        if both:                                       # the user said which side keeps them, or neither
            if q.get("keep") not in ("a", "b", "none"):
                raise Problem("في الطرفين معًا: " + "، ".join(f"«{info[i]['title']}»" for i in sorted(both)) + ". اختر الطرف الذي تبقى فيه.")
            a = a if q["keep"] == "a" else [i for i in a if i not in both]
            b = b if q["keep"] == "b" else [i for i in b if i not in both]
            if not a or not b:
                raise Problem("لم يبق في أحد الطرفين كتاب.")
            if q["keep"] != "a":                       # the side is not what its equation says any more
                la = ""
            if q["keep"] != "b":
                lb = ""

        na, nb = (q.get("name_a") or la or name(a) or "الطرف الأول").strip(), (q.get("name_b") or lb or name(b) or "الطرف الثاني").strip()
        if na == nb:                                   # two books of one author: call them by their titles
            na, nb = ("، ".join(info[i]["title"] for i in s[:3]) for s in (a, b))
        r = measures.compare(lib, a, b, na, nb)
        late(r)
        r["formulas"] = [fa, fb]
        if both:
            r["warnings"].insert(0, "كان في الطرفين معًا: " + "، ".join(f"«{info[i]['title']}»" for i in sorted(both))
                                 + {"a": ". أبقيناه في الطرف الأول وحده.", "b": ". أبقيناه في الطرف الثاني وحده.", "none": ". أخرجناه من الطرفين."}[q["keep"]])
        return r, f"{na} و{nb}"
    if k == "beside":
        cols = [side(x) for x in q["sides"]]
        names = [(label or name(ids)).strip() for ids, label, _ in cols]
        twice = {n for n in names if names.count(n) > 1}
        for i, (ids, _, _) in enumerate(cols):         # two columns of one author: call them by their titles
            if not names[i] or names[i] in twice:
                t = "، ".join(info[b]["title"] for b in ids[:3])
                names[i] = t if len(ids) <= 3 and names.count(t) == 0 else f"العمود {('الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس')[min(i, 4)]}"
        r = beside.beside(lib, [ids for ids, _, _ in cols], names, [(x["by"], x["query"]) for x in q.get("own") or [] if x["query"].strip()], progress)
        late(r)
        for c, (_, _, formula) in zip(r["cols"], cols):
            c["formula"] = formula
        return r, "مقارنة وصفية: " + "، ".join(names)
    if k == "search":
        r = measures.search(lib, q["by"], q["query"], books=side(q["books"])[0] if q.get("books") else None,
                            also=(q["also_by"], q["also"]) if q.get("also") else None,
                            limit=int(q.get("limit", 200)), offset=int(q.get("offset", 0)))
        return r, f"بحث عن {q['query']}"
    r = measures.who(lib, int(q["book"]), progress, chosen=q.get("roles"))
    return r, f"من كاتب {r['book']['title']}؟"


def css():
    """The report's own style, with the program's fonts inside: the saved file stands alone."""
    import base64

    def face(name, file, weight, chars):
        data = base64.b64encode((WEB / "fonts" / file).read_bytes()).decode()
        return (f'@font-face{{font-family:"{name}";font-weight:{weight};unicode-range:{chars};'
                f'src:url(data:font/woff2;base64,{data}) format("woff2")}}')
    ar, la = "U+0600-08FF,U+FB50-FEFF,U+200C-200E", "U+0000-00FF,U+2000-200B,U+2010-206F"
    fonts = [face("Amiri", "amiri-arabic-400-normal.woff2", 400, ar), face("Amiri", "amiri-arabic-700-normal.woff2", 700, ar)]
    for w in (400, 600):
        fonts += [face("Plex Arabic", f"ibm-plex-sans-arabic-arabic-{w}-normal.woff2", w, ar),
                  face("Plex Arabic", f"ibm-plex-sans-arabic-latin-{w}-normal.woff2", w, la)]
    return "".join(fonts) + (WEB / "report.css").read_text(encoding="utf-8")


def handler(prog):
    get = {"state": prog.state, "about": prog.about, "job": prog.job, "review": prog.review, "sample": prog.sample, "sets": prog.sets}
    post = {"add": prog.add, "weigh": prog.weigh, "send": prog.send_books, "ready": prog.ready, "bring": prog.bring, "forget_library": prog.forget_library, "discard": prog.discard, "update": prog.update, "remove": prog.remove, "reanalyse": prog.reanalyse, "work": prog.work,
            "settings": prog.save_settings, "usual": prog.usual, "problem": prog.problem, "run": prog.run, "quit": prog.quit, "draw": prog.draw, "mark": prog.mark, "count": prog.count, "forget": prog.forget,
            "update_many": prog.update_many, "remove_many": prog.remove_many, "resolve": prog.resolve, "save_group": prog.save_group, "drop_group": prog.drop_group}

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        server_version, sys_version = "AlQaif", ""

        def log_message(self, *a):
            pass

        def send(self, code, data=b"", kind="application/json; charset=utf-8", **head):
            if not isinstance(data, bytes):
                data = json.dumps(data, ensure_ascii=False, default=float).encode()
            self.head(code, len(data), kind, head)
            self.wfile.write(data)

        def send_file(self, path, kind, **head):
            """A file as large as it may be, a piece at a time."""
            with open(path, "rb") as f:
                self.head(200, path.stat().st_size, kind, head)
                shutil.copyfileobj(f, self.wfile, 2**20)

        def head(self, code, size, kind, head):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(size))
            for k, v in {"Content-Security-Policy": CSP, "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
                         "Cache-Control": "no-store", **{k.replace("_", "-"): v for k, v in head.items()}}.items():
                self.send_header(k, v)
            self.end_headers()

        def allowed(self):
            port = self.server.server_address[1]
            if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                return False                          # a site that pretends to be this address
            origin = self.headers.get("Origin")
            if origin and origin not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
                return False
            m = re.search(r"(?:^|;\s*)stylo_key=([\w-]+)", self.headers.get("Cookie") or "")
            return bool(m) and hmac.compare_digest(m[1], prog.key)

        def answer(self, f, *a):
            try:
                self.send(200, f(*a))
            except Problem as e:
                self.send(400, {"error": str(e)})
            except (KeyError, ValueError, TypeError):
                traceback.print_exc()
                self.send(400, {"error": "طلب غير صحيح."})
            except (BrokenPipeError, ConnectionError):
                pass
            except Exception:
                traceback.print_exc()
                self.send(500, {"error": "حدث خطأ في البرنامج."})

        def do_GET(self):
            u = urllib.parse.urlsplit(self.path)
            q = dict(urllib.parse.parse_qsl(u.query))
            if u.path == "/" and "key" in q and hmac.compare_digest(q["key"].encode(), prog.key.encode()):
                return self.send(303, Location="/", Set_Cookie=f"stylo_key={prog.key}; Path=/; HttpOnly; SameSite=Strict")
            if u.path == "/alive":
                return self.send(200, {"program": "alqaif", "version": __version__})
            if not self.allowed():
                return self.send(403, "<!DOCTYPE html><html lang=ar dir=rtl><meta charset=utf-8><p style='font:20px sans-serif;margin:3em'>"
                                 "افتح البرنامج من أيقونته. هذه الصفحة تعمل فقط إذا فتحها البرنامج نفسه.".encode(), TYPES[".html"])
            if u.path == "/export" and q.get("parcel"):
                try:
                    name, p = prog.parcel_file(q["parcel"])
                except Problem as e:
                    return self.send(404, {"error": str(e)})
                return self.send_file(p, "application/octet-stream", Content_Disposition="attachment; filename*=UTF-8''" + urllib.parse.quote(name))
            if u.path == "/export":
                try:
                    name, kind, data = (prog.review_file(q["review"], q.get("as") != "light") if q.get("review", "").isdigit() else
                                        prog.export(q.get("job", ""), q.get("as", "html")))
                except Problem as e:
                    return self.send(404, {"error": str(e)})
                return self.send(200, data, kind, Content_Disposition="attachment; filename*=UTF-8''" + urllib.parse.quote(name))
            if u.path.startswith("/api/"):
                f = get.get(u.path[5:])
                return self.answer(f, q) if f else self.send(404, {"error": "?"})
            p = (WEB / ("index.html" if u.path == "/" else u.path.lstrip("/"))).resolve()
            if WEB.resolve() in p.parents and p.is_file() and p.suffix in TYPES:
                return self.send(200, p.read_bytes(), TYPES[p.suffix])
            self.send(404, {"error": "?"})

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            if self.allowed() and self.path == "/api/library":        # it can be large: not held in memory
                self.close_connection = True
                return self.answer(prog.library_file, urllib.parse.unquote(self.headers.get("X-Name", "library.db")), self.rfile, n)
            if not self.allowed() or n > MAX_UPLOAD:
                self.close_connection = True
                return self.send(403 if n <= MAX_UPLOAD else 413, {"error": "الملف أكبر من 200 ميغابايت." if n > MAX_UPLOAD else "?"})
            data = self.rfile.read(n)
            path = urllib.parse.urlsplit(self.path).path
            if path == "/api/upload":
                return self.answer(prog.upload, urllib.parse.unquote(self.headers.get("X-Name", "file")), data)
            f = post.get(path[5:]) if path.startswith("/api/") else None
            if not f:
                return self.send(404, {"error": "?"})
            self.answer(lambda: f(json.loads(data or b"{}")))

    return H


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"


def running():
    """The address of a copy that already runs, or None."""
    try:
        r = json.loads((settings.data_dir() / "running.json").read_text())
        with urllib.request.urlopen(f"http://127.0.0.1:{r['port']}/alive", timeout=2) as f:
            if json.load(f)["program"] == "alqaif":
                return f"http://127.0.0.1:{r['port']}/?key={r['key']}"
    except Exception:
        return None


class Log:
    """What goes wrong is written to log.txt in the program's folder (and to the terminal, if any)."""

    def __init__(self, terminal):
        path = settings.data_dir() / "log.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        big = path.exists() and path.stat().st_size > 2**20
        self.file, self.terminal = open(path, "w" if big else "a", encoding="utf-8", errors="replace"), terminal

    def write(self, s):
        if s.startswith("Traceback (most recent call last):"):          # when, and by which version (app/problem.py)
            self.file.write(f"[{time.strftime('%Y-%m-%d %H:%M')}, {__version__}]\n")
        self.file.write(s)
        self.file.flush()
        return self.terminal.write(s) if self.terminal else len(s)

    def flush(self):
        if self.terminal:
            self.terminal.flush()

    def isatty(self):
        return False


def serve(port=0, browser=True):
    sys.stderr = Log(sys.stderr)
    sys.stdout = sys.stdout or sys.stderr              # a program without a console has neither
    url = running()
    if url:                                            # opened twice: show the one that runs
        print(url)
        if browser:
            webbrowser.open(url)
        return
    prog = Program()
    for p in ([port] if port else [8737, 0]):
        try:
            prog.server = Server(("127.0.0.1", p), handler(prog))
            break
        except OSError:
            if p == port or p == 0:
                raise
    port = prog.server.server_address[1]
    mark = settings.data_dir() / "running.json"
    fd = os.open(mark, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"port": port, "key": prog.key}, f)
    url = f"http://127.0.0.1:{port}/?key={prog.key}"
    print(f"Open in the browser: {url}", flush=True)
    if browser:
        threading.Timer(0.3, webbrowser.open, [url]).start()
    threading.Thread(target=lambda: (quotes.fill(prog.lib), prog.tidy()), daemon=True).start()
    if prog.lib.waiting():
        prog.worker.start()                            # go on where the last session stopped
    try:
        prog.server.serve_forever()
    except KeyboardInterrupt:
        prog.worker.stop(wait=True)
    finally:
        mark.unlink(missing_ok=True)
        prog.server.server_close()


if __name__ == "__main__":
    serve(browser="--no-browser" not in sys.argv)

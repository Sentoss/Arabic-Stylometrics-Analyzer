"""The analysis of one passage, and the worker that goes through the library.

Per passage: layer 1 (spelling) → 2a (morphology) → 2b (iʿrāb, with 2a's verb rule) → the counts
of layer 3. Tokens keep the page they stand on, for the search and the examples.
"""
import os
import re
import sys
import threading
import time
from collections import Counter, deque
from pathlib import Path

from app import settings
from app.memory import MemoryGuard
from app.power import full_speed

ROOT = Path(__file__).resolve().parent.parent
VOCATIVE = {"يا", "أيا", "هيا", "وا"}
COLS = ("raw", "restored", "status", "lemma", "pos", "root", "pattern", "diac", "morph")


def model_dirs():
    return (Path(os.environ.get("MORPH_MODEL", ROOT / "models" / "morph_model")),
            Path(os.environ.get("IRAB_MODEL", ROOT / "models" / "irab_model")))


def offline():
    # camel-tools downloads a list of its data packages when it is first loaded; the program
    # brings its own dictionary, so an empty list spares the download (it works offline)
    if (ROOT / "models" / "dictionary.db").exists():
        os.environ.setdefault("CAMELTOOLS_DATA", str(ROOT / "resources" / "camel"))


class Awzan:
    """The wazn and the full root of every word, from the readings already chosen."""

    def __init__(self, dictionary=None):
        """dictionary: the pipeline's own; without it the dictionary is loaded alone, without the models."""
        offline()
        from camel_tools.morphology.analyzer import Analyzer
        from stylometry import stem_wazn as sw
        if dictionary is None:
            from layer2.lane.lexicon_db import lane_db
            from layer2.supplement import ClassicalAnalyzer
            dictionary = ClassicalAnalyzer(analyzer=Analyzer(lane_db(small=True), backoff="ADD_PROP"), keep_backoff=True, mode="text")
        sw._can = dictionary
        sw._an = Analyzer(dictionary.an._db, backoff="NONE")
        sw.TRADITIONAL = sw.IMPERFECT_PREFIX = True
        self.sw, self.seen = sw, {}

    def clear(self):
        self.seen.clear()

    def count(self, words):
        """Write each word's wazn and full root into it → (awzan, the written words of each)."""
        from layer2.wazn import full_root_of
        from stylometry.compare import example_word
        from stylometry.features import CLOSED_POS, UNWEIGHED, bare, core_pattern
        awzan, written = Counter(), Counter()
        if len(self.seen) > 60000:
            self.clear()
        for t in words:
            lem, pos = bare(t["lemma"]) if t["lemma"] else bare(t["restored"]), t["pos"] or "UNK"
            r = full_root_of(t["lemma"], pos, t["root"])
            t["full_root"] = r if r and r != "-" and "#" not in r else ""
            t["wazn"] = ""
            if (not core_pattern(t["pattern"], t["root"]) or pos in CLOSED_POS or lem in UNWEIGHED
                    or pos == "noun_prop" or lem == "الله"):
                continue
            w = self.sw.stem_wazn_of(t, self.seen)
            if w is None:
                continue
            w = tidy_wazn(w)
            t["wazn"] = w
            awzan[pos[:4] + ":" + w] += 1
            written[pos[:4] + ":" + w, example_word(t)] += 1
        return dict(awzan), dict(written)


class Pipeline:
    """The models, loaded once."""

    def __init__(self):
        morph, irab = model_dirs()
        for d in (morph, irab):
            if not (d / "config.json").exists():
                raise FileNotFoundError(f"model not found: {d}")
        offline()
        from restorer import Restorer
        from layer2b.irab import IrabTagger
        self.R = Restorer(morph_model=morph, irab_model=None, small=True)
        self.T = IrabTagger(irab)
        self.awzan = Awzan(self.R.dis._analyzer)      # one dictionary for everything

    def clear(self):
        self.R.clear_caches()
        self.awzan.clear()

    def use_threads(self, n):
        for m in (self.R.dis.model, self.T.model):
            getattr(m, "use_threads", lambda n: None)(n)

    def analyse(self, parts, habits=None):
        """parts: [(page, text)] → (tokens, segments, feats). habits: how the whole book is spelled."""
        from app.arabic import bare
        from layer2b.irab import segments_from_tokens
        text = "\n".join(t for _, t in parts)
        _, _, res = self.R.run(text, book=habits)
        tokens = [{c: getattr(t, c) for c in COLS} for t in res]
        self._pages(tokens, parts)
        words, hints, where = segments_from_tokens(tokens, hints=True, positions=True)
        segs = self.T.tag_many(words, hints)
        for s, w in zip(segs, where):
            for x, i in zip(s, w):
                x["i"] = i                        # its token
                # the vocative particle is a particle; 2b gives it the function of the word it calls
                if x.get("role") == "VOC_PART" and bare(tokens[i]["lemma"] or "") in VOCATIVE:
                    x["func"] = "حرف لا محل له"
        return tokens, segs, self.features(tokens, segs)

    @staticmethod
    def _pages(tokens, parts):
        """Give every token its page: tokens and the parts' own words are in the same order."""
        import re
        if not any(p for p, _ in parts):
            return
        k, need = 0, len(re.findall("[ء-ي]", parts[0][1]))
        seen = 0
        for t in tokens:
            while seen >= need and k + 1 < len(parts):
                k += 1
                need += len(re.findall("[ء-ي]", parts[k][1]))
            t["page"] = parts[k][0]
            seen += len(re.findall("[ء-ي]", t["raw"]))

    def features(self, tokens, segs):
        return features(tokens, segs, self.awzan.count)


def features(tokens, segs, count):
    """What is counted in a passage, from its words and constructions. count: Awzan.count, or saved_awzan."""
    from stylometry.features import bare, chunk_features
    from stylometry.irab_features import irab_features
    from stylometry.richness import MEASURES, PIECE, units
    words = [t for t in tokens if t["status"] != "not_word"]
    from app.scheme import extra, parts
    seen = [known(t) for t in words]
    f = chunk_features(seen)
    out = {k: dict(f[k]) for k in ("lemma", "function", "pos")}
    out["pattern"], out["wazn_words"] = count(words)
    out.update({k: dict(v) for k, v in irab_features(segs).items()})
    out |= extra(seen, segs)
    out["words"] = len(words)
    u = units(words)
    out["rich"] = {n: {m: g(s[:PIECE]) for m, g in MEASURES.items()} for n, s in u.items()} \
        if min(len(s) for s in u.values()) >= PIECE else None
    out["content"] = dict(Counter(
        bare(t["lemma"]) for t in words if t["lemma"] and t["pos"] in ("noun", "verb", "adj")))
    out["parts"] = parts(words)
    out["sentences"] = []            # not measured since 0.5.0 (punctuation is the editor's); version 0.4.0 looks for it
    return out


def saved_awzan(words):
    """Awzan.count from the awzan that are saved with the words, without the dictionary."""
    from stylometry.compare import example_word
    awzan, written = Counter(), Counter()
    for t in words:
        if t["wazn"]:
            k = (t["pos"] or "UNK")[:4] + ":" + t["wazn"]
            awzan[k] += 1
            written[k, example_word(t)] += 1
    return dict(awzan), dict(written)


def tidy_wazn(w):
    """فَعَلْ (كَتَبْتُ) with فَعَل; فُعْلا (دُنْيا) with فُعْلَى."""
    import re
    return re.sub("ل[\u064e]?[اى]$", "لَى", re.sub("\u0652$", "", w))


def function_words():
    if not FW:
        from app.arabic import fold
        for w in (Path(__file__).parent / "function_words.txt").read_text(encoding="utf-8").split("\n")[1:]:
            if w:
                FW.setdefault(fold(w), set()).add(w)
        FW["لان"] = {"أن"}                          # لأن
        FW.pop("اني", None)                         # أنّي، إنّي، أنّى: cannot be told apart
    return FW


FW = {}


def known(t):
    """The word as the counts see it. A function word that the dictionary did not find is mostly
    an edition's spelling (الى، فى، التى) or a slip of the print, and must not pass for the author's
    style: it counts as the word it stands for when only one fits, and otherwise not as a function
    word at all. Letters standing alone (ق، ط، هـ) are signs, not words."""
    from app.arabic import bare, fold
    from stylometry.features import CLOSED_POS
    lem = bare(t["lemma"] or "").replace("ٱ", "ا")
    if t["pos"] == "abbrev":
        return {**t, "restored": ""}
    if lem:
        lem = "ابن" if lem == "بن" and t["pos"] not in ("noun_prop",) else lem
        return {**t, "lemma": lem} if lem != t["lemma"] else t
    if t["pos"] not in CLOSED_POS:
        return t
    w, table = fold(t["restored"]), function_words()
    tries = [w, re.sub("^[وف]", "", w)]
    tries += [re.sub("^[بكل](?=ال|ذ|كذ)", "", x) for x in tries]
    tries += [re.sub("(ه|ها|هم|هما|نا|ك|كم)$", "", x) for x in tries if len(x) > 3]
    for x in tries:
        hit = table.get(x) or (table.get("الذي") if x in ("التي", "الذين") else None)
        if hit and len(hit) == 1:
            return {**t, "lemma": next(iter(hit))}
    return {**t, "pos": "UNK"}


def repair(lib, awzan, stop=lambda: False, tell=lambda done, total: None):
    """Books analysed before 0.3.1: a word that is both noun and verb (رَدّ) could be counted under the wazn
    of the other. Their awzan are worked out again from the readings that are saved; once for each passage."""
    todo = lib.old_awzan()
    changed = 0
    for i, (book, n) in enumerate(todo):
        if stop():
            break
        tell(i, len(todo))
        changed += lib.correct(book, n, awzan)
    return changed


class Second:
    """A second analyser in a process of its own, for another passage at the same time. (Threads
    would not do: Python runs one thread at a time, and half of the work is Python.)"""

    def __init__(self, threads):
        import multiprocessing as mp
        c = mp.get_context("spawn")
        self.pipe, theirs = c.Pipe()
        self.p = c.Process(target=second, args=(theirs, threads), daemon=True)
        self.p.start()
        theirs.close()
        self.empty = False                    # asked to empty its caches

    def analyse(self, parts, habits=None):
        """None: it is gone (the system may have ended it for want of memory)."""
        try:
            self.pipe.send((parts, habits, self.empty))
            self.empty = False
            kind, x = self.pipe.recv()
        except (EOFError, OSError):
            return None
        if kind == "error":
            raise RuntimeError(x)
        return x

    def close(self):
        try:
            self.pipe.send(None)
        except OSError:
            pass
        self.p.join(5)
        if self.p.is_alive():
            self.p.terminate()
            self.p.join(5)
        self.pipe.close()


def second(pipe, threads):
    """What the second process does: analyse what it is sent, until it is told to stop or the program ends."""
    import signal
    signal.signal(signal.SIGINT, signal.SIG_IGN)      # Ctrl+C is the first process's affair
    full_speed(True)
    p = None
    try:
        while (job := pipe.recv()) is not None:
            parts, habits, empty = job
            try:
                if p is None:
                    p = Pipeline()
                    p.use_threads(threads)
                if empty:
                    import gc

                    from app.memory import give_back
                    p.clear()
                    gc.collect()
                    give_back()
                out = ("done", p.analyse(parts, habits))
            except MemoryError:
                return                                  # the first process goes on alone
            except Exception as e:
                import traceback
                out = ("error", f"{type(e).__name__}: {e}\n{traceback.format_exc()}")
            pipe.send(out)
    except (EOFError, OSError):
        pass


# two analysers together: about 1.4 GB, with room for the words they remember; the computer must have it free
SECOND_LIMIT_MB, SECOND_FREE_MB, SECOND_PASSAGES = 1700, 1200, 4


def cores():
    import psutil
    return psutil.cpu_count(logical=False) or max(1, (os.cpu_count() or 2) // 2)


def numpy_threads():
    """The threads that numpy really has, for the log: 1, unless the limit in app/__init__.py did not reach it."""
    try:
        from threadpoolctl import threadpool_info
        return max((x["num_threads"] for x in threadpool_info() if x["user_api"] == "blas"), default=0)
    except Exception:
        return "?"


def why_alone(passages):
    """Why there is no second process: None when there can be one, else what the user is told ("" for a
    text so short that it makes no difference)."""
    import psutil
    told = os.environ.get("ALQAIF_PROCESSES")         # for tests: 1 or 2
    if told in ("1", "2"):
        return None if told == "2" else ""
    if passages < SECOND_PASSAGES:
        return ""
    if cores() < 2:
        return "لأن في معالج جهازك نواة واحدة"
    limit, free = settings.memory_limit(), int(psutil.virtual_memory().available / 2**20)
    if limit < SECOND_LIMIT_MB:
        return f"لأن حد الذاكرة في الإعدادات {limit:,} ميغابايت، والتحليل الأسرع يحتاج إلى {SECOND_LIMIT_MB:,}"
    if free < SECOND_FREE_MB:
        return (f"لأن المتاح من ذاكرة جهازك كان {free:,} ميغابايت حين بدأ، والتحليل الأسرع يحتاج إلى {SECOND_FREE_MB:,}. "
                "أغلق ما لا تحتاج إليه من البرامج، ثم أوقف التحليل وتابعه")
    return None


class Worker:
    """Analyses the waiting passages in the background; can be paused, stopped and resumed."""

    def __init__(self, library, on_change=None):
        self.lib, self.on_change = library, on_change or (lambda: None)
        self.pipe = None
        self.thread, self.stop_flag = None, threading.Event()
        self.state = {"running": False, "loading": False, "repairing": False, "book": None, "done": 0, "total": 0,
                      "words_per_second": 0, "error": "", "started": 0, "finished": None, "at_once": 0, "alone": ""}

    def start(self, books=None):
        if self.thread and self.thread.is_alive():
            return
        self.stop_flag.clear()
        self.state.update(running=True, error="", started=time.time(), finished=None, at_once=0, alone="", words_per_second=settings.load()["speed"])
        self.thread = threading.Thread(target=self._run, args=(books,), daemon=True)
        self.thread.start()

    def stop(self, wait=False):
        self.stop_flag.set()
        if wait and self.thread:
            self.thread.join()

    def _run(self, books):
        full, helper = full_speed(True), None
        try:
            self._repair()
            todo = self.lib.waiting(books)
            if self.stop_flag.is_set() or not todo:
                return
            import psutil
            alone, room = why_alone(len(todo)), int(psutil.virtual_memory().available / 2**20)
            two = alone is None
            self.state.update(at_once=2 if two else 1, alone=alone or "")
            from layer2.small_model import threads
            each = max(1, cores() // 2) if two else threads()
            if self.pipe is None:
                self.state["loading"] = True
                if two:
                    helper = Second(each)               # it loads its models while this one loads its own
                self.pipe = Pipeline()
                self.state["loading"] = False
            elif two:
                helper = Second(each)
            self.pipe.use_threads(each)
            guard = MemoryGuard(caches=[self.pipe.clear])
            self.taken, self.lk, self.habits = set(), threading.Lock(), {}
            self.state["done"], self.t0, self.words, self.failed = 0, time.time(), 0, None
            self.last = deque([(self.t0, 0)], maxlen=12)     # (when, words): the speed shown is that of the latest passages
            if helper:
                other = threading.Thread(target=self._go, args=(books, helper.analyse, guard, helper), daemon=True)
                other.start()
                self._go(books, self.pipe.analyse, guard, helper)
                other.join()
                helper.close()
                helper = None
            if not self.failed:
                self._go(books, self.pipe.analyse, guard)     # alone, or what a second one that died left behind
            if self.failed:
                raise self.failed
            if self.words:
                s = time.time() - self.t0
                if self.state["done"] >= 5:
                    settings.save(speed=round(self.words / s, 1))
                if not self.stop_flag.is_set():
                    self.state["finished"] = {"words": self.words, "seconds": s}
                print(f"analysed {self.words:,} words in {s / 60:.1f} minutes ({self.words / s:.0f} a second); "
                      f"{'two processes' if two else 'one process'} (limit {settings.memory_limit()} MB, {room} MB free at the start), at most {guard.peak:.0f} MB, "
                      f"memory emptied {guard.freed} times; full speed asked: {full}; numpy threads: {numpy_threads()}", file=sys.stderr, flush=True)
        except Exception as e:                      # shown to the user; the rest of the program lives on
            import traceback
            traceback.print_exc()
            self.state["error"] = f"{type(e).__name__}: {e}".split("\n")[0]
        finally:
            if helper:
                helper.close()
            full_speed(False)
            self.state.update(running=False, loading=False, repairing=False, book=None)
            self.on_change()

    def _repair(self):
        if not self.lib.old_awzan():
            return
        self.state["repairing"] = True
        tell = lambda i, n: self.state.update(done=i, total=n)
        n = repair(self.lib, self.pipe.awzan if self.pipe else Awzan(), self.stop_flag.is_set, tell)
        self.state.update(repairing=False, done=0, total=0)
        print(f"awzan corrected in {n} words of books analysed by an older version", file=sys.stderr, flush=True)

    def _next(self, books):
        """The next passage that nobody works on, with its text."""
        with self.lk:
            todo = [k for k in self.lib.waiting(books) if k not in self.taken]     # asked anew each time: books come and go
            self.state["total"] = self.state["done"] + len(self.taken) + len(todo)
            for k in todo:
                self.taken.add(k)
                parts = self.lib.text(*k)
                if parts is not None:
                    self.state["book"] = k[0]
                    return k, parts, self._habits(k[0])
        return None, None, None

    def _habits(self, book):
        """How the whole book is spelled (one passage may show it too seldom); looked at once in a run."""
        if book not in self.habits:
            from restorer.profile import book_habits
            passages = (self.lib.text(book, r["n"]) for r in self.lib.q("select n from passages where book=? order by n", book))
            self.habits[book] = book_habits("\n".join(t for _, t in p) for p in passages if p)
        return self.habits[book]

    def _go(self, books, analyse, guard, helper=None):
        """Take passages one after another until none is left or the work is stopped."""
        try:
            while not self.stop_flag.is_set() and not self.failed:
                k, parts, habits = self._next(books)
                if k is None:
                    return
                out = analyse(parts, habits)
                if out is None:                       # the second process died: its passage is free again
                    print("the second process ended; going on with one", file=sys.stderr, flush=True)
                    with self.lk:
                        self.taken.discard(k)
                    self.state.update(at_once=1, alone="لأن نظام التشغيل أغلق التحليل الثاني، ولعل الذاكرة لم تكفه")
                    return
                if self.lib.text(*k) != parts:            # the book got another text meanwhile, or was deleted
                    with self.lk:
                        self.taken.discard(k)
                        self.habits.pop(k[0], None)
                    continue
                self.lib.save(*k, *out)
                with self.lk:
                    self.taken.discard(k)
                    self.words += out[2]["words"]
                    self.last.append((time.time(), out[2]["words"]))
                    self.state["done"] += 1
                    span = self.last[-1][0] - self.last[0][0]
                    self.state["words_per_second"] = round(sum(w for _, w in list(self.last)[1:]) / max(1e-6, span), 1)
                if helper is None or analyse != helper.analyse:      # the first process looks after the memory of both
                    freed = guard.freed
                    guard.check()
                    if helper and guard.freed > freed:
                        helper.empty = True
                self.on_change()
        except Exception as e:
            self.failed = e

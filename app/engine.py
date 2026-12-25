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
FAMILIES = ("lemma", "function", "pos", "pattern", "nfunc", "nlink", "nrole")
VOCATIVE = {"يا", "أيا", "هيا", "وا"}
COLS = ("raw", "restored", "status", "lemma", "pos", "root", "pattern", "diac", "morph")


def model_dirs():
    return (Path(os.environ.get("MORPH_MODEL", ROOT / "models" / "morph_model")),
            Path(os.environ.get("IRAB_MODEL", ROOT / "models" / "irab_model")))


class Pipeline:
    """The models, loaded once."""

    def __init__(self):
        morph, irab = model_dirs()
        for d in (morph, irab):
            if not (d / "config.json").exists():
                raise FileNotFoundError(f"model not found: {d}")
        # camel-tools downloads a list of its data packages when it is first loaded; the program
        # brings its own dictionary, so an empty list spares the download (it works offline)
        if (ROOT / "models" / "dictionary.db").exists():
            os.environ.setdefault("CAMELTOOLS_DATA", str(ROOT / "resources" / "camel"))
        from restorer import Restorer
        from layer2b.irab import IrabTagger
        from stylometry import stem_wazn as sw
        self.R = Restorer(morph_model=morph, irab_model=None)
        self.T = IrabTagger(irab)
        # one dictionary for everything: the awzan look words up in the pipeline's own
        from camel_tools.morphology.analyzer import Analyzer
        dis = self.R.dis._analyzer
        sw._can = dis
        sw._an = Analyzer(dis.an._db, backoff="NONE")
        sw.TRADITIONAL = sw.IMPERFECT_PREFIX = True
        self.sw, self.wazn = sw, {}

    def clear(self):
        self.R.clear_caches()
        self.wazn.clear()

    def analyse(self, parts):
        """parts: [(page, text)] → (tokens, segments, feats)."""
        from app.arabic import bare
        from layer2b.irab import segments_from_tokens
        text = "\n".join(t for _, t in parts)
        _, _, res = self.R.run(text)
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
        from layer2.wazn import full_root_of
        from stylometry.compare import example_word
        from stylometry.features import CLOSED_POS, UNWEIGHED, bare, chunk_features, core_pattern
        from stylometry.irab_features import irab_features
        from stylometry.richness import MEASURES, PIECE, units
        words = [t for t in tokens if t["status"] != "not_word"]
        f = chunk_features([known(t) for t in words])
        out = {k: dict(f[k]) for k in ("lemma", "function", "pos")}
        awzan, seen = Counter(), Counter()
        if len(self.wazn) > 60000:
            self.wazn.clear()
        for t in words:
            lem, pos = bare(t["lemma"]) if t["lemma"] else bare(t["restored"]), t["pos"] or "UNK"
            r = full_root_of(t["lemma"], pos, t["root"])
            t["full_root"] = r if r and r != "-" and "#" not in r else ""
            t["wazn"] = ""
            if (not core_pattern(t["pattern"], t["root"]) or pos in CLOSED_POS or lem in UNWEIGHED
                    or pos == "noun_prop" or lem == "الله"):
                continue
            w = self.sw.stem_wazn_of(t, self.wazn)
            if w is None:
                continue
            w = tidy_wazn(w)
            t["wazn"] = w
            awzan[pos[:4] + ":" + w] += 1
            seen[pos[:4] + ":" + w, example_word(t)] += 1
        out["pattern"] = dict(awzan)
        out["wazn_words"] = dict(seen)
        out.update({k: dict(v) for k, v in irab_features(segs).items()})
        out["words"] = len(words)
        u = units(words)
        out["rich"] = {n: {m: g(s[:PIECE]) for m, g in MEASURES.items()} for n, s in u.items()} \
            if min(len(s) for s in u.values()) >= PIECE else None
        out["content"] = dict(Counter(
            bare(t["lemma"]) for t in words if t["lemma"] and t["pos"] in ("noun", "verb", "adj")))
        n, sent = 0, []
        for t in tokens:                            # sentence lengths, by the text's own punctuation
            if t["status"] != "not_word":
                n += 1
            elif t["raw"] in ".؟!?" and n:
                sent.append(n)
                n = 0
        out["sentences"] = sent
        return out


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


class Worker:
    """Analyses the waiting passages in the background; can be paused, stopped and resumed."""

    def __init__(self, library, on_change=None):
        self.lib, self.on_change = library, on_change or (lambda: None)
        self.pipe = None
        self.lock = threading.Lock()              # the models serve one passage at a time
        self.thread, self.stop_flag = None, threading.Event()
        self.state = {"running": False, "loading": False, "book": None, "done": 0, "total": 0,
                      "words_per_second": 0, "error": "", "started": 0, "finished": None}

    def start(self, books=None):
        if self.thread and self.thread.is_alive():
            return
        self.stop_flag.clear()
        self.state.update(running=True, error="", started=time.time(), finished=None, words_per_second=settings.load()["speed"])
        self.thread = threading.Thread(target=self._run, args=(books,), daemon=True)
        self.thread.start()

    def stop(self, wait=False):
        self.stop_flag.set()
        if wait and self.thread:
            self.thread.join()

    def _run(self, books):
        full = full_speed(True)
        try:
            if self.pipe is None:
                self.state["loading"] = True
                self.pipe = Pipeline()
                self.state["loading"] = False
            guard = MemoryGuard(caches=[self.pipe.clear])
            self.state["done"], t0, words, left = 0, time.time(), 0, True
            last = deque(maxlen=10)             # (words, seconds): the speed shown is that of the latest passages
            while not self.stop_flag.is_set():
                todo = self.lib.waiting(books)      # asked anew each time: books come and go
                self.state["total"] = self.state["done"] + len(todo)
                if not todo:
                    left = False
                    break
                book, n = todo[0]
                self.state["book"] = book
                parts = self.lib.text(book, n)
                if parts is None:
                    continue
                t1 = time.time()
                with self.lock:
                    tokens, segs, feats = self.pipe.analyse(parts)
                self.lib.save(book, n, tokens, segs, feats)
                words += feats["words"]
                last.append((feats["words"], time.time() - t1))
                self.state["done"] += 1
                self.state["words_per_second"] = round(sum(w for w, _ in last) / max(1e-6, sum(t for _, t in last)), 1)
                guard.check()
                self.on_change()
            if words:
                s = time.time() - t0
                if self.state["done"] >= 5:
                    settings.save(speed=round(words / s, 1))
                if not left:
                    self.state["finished"] = {"words": words, "seconds": s}
                print(f"analysed {words:,} words in {s / 60:.1f} minutes ({words / s:.0f} a second); "
                      f"memory emptied {guard.freed} times; full speed asked: {full}", file=sys.stderr, flush=True)
        except Exception as e:                      # shown to the user; the rest of the program lives on
            import traceback
            traceback.print_exc()
            self.state["error"] = f"{type(e).__name__}: {e}"
        finally:
            full_speed(False)
            self.state.update(running=False, loading=False, book=None)
            self.on_change()

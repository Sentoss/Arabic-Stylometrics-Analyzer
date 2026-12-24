"""The analysis of one passage, and the worker that goes through the library.

Per passage: layer 1 (spelling) → 2a (morphology) → 2b (iʿrāb, with 2a's verb rule) → the counts
of layer 3. Tokens keep the page they stand on, for the search and the examples.
"""
import os
import threading
import time
from collections import Counter
from pathlib import Path

from app.memory import MemoryGuard

ROOT = Path(__file__).resolve().parent.parent
FAMILIES = ("lemma", "function", "pos", "pattern", "nfunc", "nlink", "nrole")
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
        f = chunk_features(words)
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


class Worker:
    """Analyses the waiting passages in the background; can be paused, stopped and resumed."""

    def __init__(self, library, on_change=None):
        self.lib, self.on_change = library, on_change or (lambda: None)
        self.pipe = None
        self.lock = threading.Lock()              # the models serve one passage at a time
        self.thread, self.stop_flag = None, threading.Event()
        self.state = {"running": False, "loading": False, "book": None, "done": 0, "total": 0,
                      "words_per_second": 0, "error": ""}

    def start(self, books=None):
        if self.thread and self.thread.is_alive():
            return
        self.stop_flag.clear()
        self.state.update(running=True, error="")
        self.thread = threading.Thread(target=self._run, args=(books,), daemon=True)
        self.thread.start()

    def stop(self, wait=False):
        self.stop_flag.set()
        if wait and self.thread:
            self.thread.join()

    def _run(self, books):
        try:
            if self.pipe is None:
                self.state["loading"] = True
                self.pipe = Pipeline()
                self.state["loading"] = False
            guard = MemoryGuard(caches=[self.pipe.clear])
            self.state["done"], t0, words = 0, time.time(), 0
            while not self.stop_flag.is_set():
                todo = self.lib.waiting(books)      # asked anew each time: books come and go
                self.state["total"] = self.state["done"] + len(todo)
                if not todo:
                    break
                book, n = todo[0]
                self.state["book"] = book
                parts = self.lib.text(book, n)
                if parts is None:
                    continue
                with self.lock:
                    tokens, segs, feats = self.pipe.analyse(parts)
                self.lib.save(book, n, tokens, segs, feats)
                words += feats["words"]
                self.state["done"] += 1
                self.state["words_per_second"] = round(words / (time.time() - t0), 1)
                guard.check()
                self.on_change()
        except Exception as e:                      # shown to the user; the rest of the program lives on
            import traceback
            traceback.print_exc()
            self.state["error"] = f"{type(e).__name__}: {e}"
        finally:
            self.state.update(running=False, loading=False, book=None)
            self.on_change()

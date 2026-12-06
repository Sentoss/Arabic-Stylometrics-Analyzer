"""The 10 test sentences, before vs after:
before = morph_v4 + Lane dictionary, case chosen by 2a (the current state)
after  = morph_v5 + Lane, imperatives and question readings offered, reading chosen
         ignoring case/mood, then case from the iʿrāb model (layer2/case_from_irab.py)."""
import json, re, sys
from pathlib import Path
REPO = Path("/home/claude/arabic_stylometrics")
for p in (REPO, REPO / "layer2", REPO / "layer2b"):
    sys.path.insert(0, str(p))
from restorer.restore import Restorer
from layer2.disambiguator import ClassicalDisambiguator
from layer2.supplement import ClassicalAnalyzer
from layer2.case_from_irab import pick
from camel_tools.morphology.analyzer import Analyzer
from camel_tools.disambig.common import DisambiguatedWord
from layer2.lane.lexicon_db import STEMS, lane_db
from irab import IrabTagger

VOW = re.compile(r"[ً-ْٰـ]")
LANE = Analyzer(lane_db(stems=STEMS), backoff="ADD_PROP")


def disamb(model, new):
    d = ClassicalDisambiguator(model)
    d._analyzer = ClassicalAnalyzer(analyzer=LANE, keep_backoff=True, mode="text",
                                    imperatives="always" if new else None, questions=True if new else None)
    if new:
        d.ignore = ("cas", "mod")
    return d


class WithCase:
    """2a's choice, then the same reading with 2b's case or mood."""
    def __init__(self, d, tagger):
        self.d, self.t = d, tagger
        self.seen = []                       # (word, cm) in the order 2b saw them

    def __getattr__(self, k):
        return getattr(self.d, k)

    def disambiguate(self, sentence):
        res = self.d.disambiguate(sentence)
        ib = self.t.tag([VOW.sub("", w) for w in sentence])
        out = []
        for dw, x in zip(res, ib):
            cm = x.get("cm", "none") if "role" in x else None
            if dw.analyses:
                a, changed = pick(dw.analyses, cm)
                if changed:
                    first = next(s for s in dw.analyses if s.analysis is a)
                    dw = DisambiguatedWord(dw.word, [first] + [s for s in dw.analyses if s is not first])
            out.append(dw)
            self.seen.append((dw.word, cm))
        return out


ten = json.load(open("/home/claude/review_sent10/data.json", encoding="utf-8"))
tagger = IrabTagger("/home/claude/models/irab_v4")
before = Restorer(disambiguator=disamb("/home/claude/models/morph_v4", False))
after_d = WithCase(disamb("/home/claude/models/morph_v5", True), tagger)
after = Restorer(disambiguator=after_d)
out = []
for s in ten:
    row = {k: s[k] for k in ("n", "genre", "book", "orig")}
    _, _, rb = before.run(s["orig"])
    after_d.seen = []
    _, _, ra = after.run(s["orig"])
    b = [x for x in rb if x.status != "not_word"]
    a = [x for x in ra if x.status != "not_word"]
    seen, j, ib = after_d.seen, 0, []
    for y in a:                              # the case 2b actually gave, word by word
        while j < len(seen) and VOW.sub("", seen[j][0]) != VOW.sub("", y.restored or y.raw):
            j += 1
        ib.append({"role": 1, "cm": seen[j][1]} if j < len(seen) else {})
        j += 1
    row["t"] = [{"b": x.diac or x.restored, "a": y.diac or y.restored, "pb": x.pos or "", "pa": y.pos or "",
                 "cm": (z.get("cm") or "") if "role" in z else "", "ch": (x.diac or x.restored) != (y.diac or y.restored)}
                for x, y, z in zip(b, a, ib)]
    out.append(row)
    print(s["n"], [(t["b"], t["a"]) for t in row["t"] if t["ch"]])
json.dump(out, open("data.json", "w", encoding="utf-8"), ensure_ascii=False)

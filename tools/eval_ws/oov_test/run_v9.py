"""One continuous passage of a held-out Tashkeela book (al-Rawḍ al-Unuf, lines 4803-4825):
for every word, 2a's own feature predictions (from context, no dictionary) and the reading
it chose. Flag (a) words with no dictionary reading, (b) words where the prediction and the
chosen reading disagree on part of speech or attached pieces."""
import json, re, sys, importlib.util
R = "/home/claude/arabic_stylometrics"
for p in (R, R + "/layer2"): sys.path.insert(0, p)
sp = importlib.util.spec_from_file_location("md2b", R + "/layer2b/make_dataset.py")
md = importlib.util.module_from_spec(sp); sp.loader.exec_module(md)
from camel_tools.morphology.analyzer import Analyzer
from layer2.lane.lexicon_db import STEMS, lane_db
from layer2.supplement import ClassicalAnalyzer
from layer2.disambiguator import ClassicalDisambiguator
TX = "/home/claude/data_ext/tashkeela_full/raw/Tashkeela-arabic-diacritized-text-utf8-0.3/texts.txt/الروض الأنف.txt"
L = open(TX, encoding="utf-8", errors="ignore").read().split("\n")[4803:4825]
d = ClassicalDisambiguator("/home/claude/models/morph_v9")
d._analyzer = ClassicalAnalyzer(analyzer=Analyzer(lane_db(stems=STEMS), backoff="ADD_PROP"), keep_backoff=True, mode="text")
d.ignore = ("cas", "mod")
V = re.compile("[ً-ْٰـ]")
CMP = ("pos", "prc3", "prc2", "prc1", "prc0", "enc0")
paras = []
for ln, line in enumerate(L):
    words = []
    for seg in md.segments_of(line):
        plain = [V.sub("", w) for w in seg]
        res = d.disambiguate(plain)
        lps = d.predict(plain)
        for g, p, dw, lp in zip(seg, plain, res, lps):
            pred = {}
            for f in d.feats:
                v = list(lp[f]); i = max(range(len(v)), key=lambda k: v[k]); pred[f] = d.values[f][i]
            top = dw.analyses[0].analysis if dw.analyses else None
            none = top is None or top.get("source") == "backoff"
            chosen = {f: str(top.get(f)) for f in d.feats} if top else {}
            disagree = [] if none else [f for f in CMP if str(pred[f]) != chosen.get(f)]
            words.append({"book": g, "plain": p, "ours": (top or {}).get("diac", ""), "lex": (top or {}).get("lex", ""),
                          "pred": pred, "chosen": chosen, "none": none, "disagree": disagree})
    paras.append({"line": 4803 + ln, "text": line, "words": words})
json.dump(paras, open("data_raw_v9.json", "w"), ensure_ascii=False)
n = sum(len(p["words"]) for p in paras)
print("words", n, "no reading", sum(w["none"] for p in paras for w in p["words"]),
      "disagree", sum(bool(w["disagree"]) for p in paras for w in p["words"]))
for p in paras:
    for w in p["words"]:
        if w["none"] or w["disagree"]:
            print(w["book"], w["ours"], w["disagree"] or "NONE", {k: w["pred"][k] for k in ("pos","prc1","prc0","enc0")}, {k: w["chosen"].get(k) for k in ("pos","prc1","prc0","enc0")})

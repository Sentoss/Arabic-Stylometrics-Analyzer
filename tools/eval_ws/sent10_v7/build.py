"""Ten sentences: old default (morph_v5 + irab_v5) vs new default (morph_v6 + irab_v7)."""
import json, re, sys
R = "/home/claude/arabic_stylometrics"
for p in (R, R + "/layer2", R + "/layer2b"): sys.path.insert(0, p)
from restorer.restore import Restorer
from layer2.ending_from_irab import ending
M = "/home/claude/models/"
old = Restorer(morph_model=M + "morph_v5", irab_model=M + "irab_v5")
new = Restorer()                                   # the defaults: morph_v6 + irab_v7
ten = json.load(open("/home/claude/review_sent10/data.json", encoding="utf-8"))
out = []
for s in ten:
    a = [x for x in old.run(s["orig"])[2] if x.status != "not_word"]
    b = [x for x in new.run(s["orig"])[2] if x.status != "not_word"]
    t = []
    for x, y in zip(a, b):
        wo, wn = x.diac or x.restored or x.raw, y.diac or y.restored or y.raw
        t.append({"old": wo, "new": wn, "ch": wo != wn, "end_ch": ending(wo) != ending(wn)})
    out.append({k: s[k] for k in ("n", "genre", "book", "orig")} | {"t": t})
    print(s["n"], [(w["old"], w["new"], "END" if w["end_ch"] else "") for w in t if w["ch"]], flush=True)
json.dump(out, open("/home/claude/tools_ws/sent10_v7/data.json", "w"), ensure_ascii=False)

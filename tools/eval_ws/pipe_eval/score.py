import json, re, sys, collections
sys.path.insert(0, "/home/claude/arabic_stylometrics")
from layer2.ending_from_irab import ending
D = re.compile("([ء-ي])([ً-ْٰ]*)")
def units(w): return D.findall(w.replace("ـ", "").replace("ٱ", "ا"))
def norm(m): return "".join(sorted(m))
def ok_word(g, p, skip_last=False):
    gu, pu = units(g), units(p)
    if [x for x, _ in gu] != [x for x, _ in pu]: return None
    n = len(gu) - (1 if skip_last else 0)
    for (_, gm), (_, pm) in list(zip(gu, pu))[:n]:
        gm2 = gm.replace("ْ", "")                 # books often leave sukun out
        pm2 = pm.replace("ْ", "")
        if gm2 and norm(gm2) != norm(pm2): return False
    return True
VOW = {"ضمة", "فتحة", "كسرة", "تنوين ضم", "تنوين فتح", "تنوين كسر"}
res = {}
P = {s: {json.loads(l)["id"]: json.loads(l) for l in open(f"{s}.jsonl")} for s in ("old", "new")}
c = collections.Counter(); diffs = []
for i in P["old"]:
    a, b = P["old"][i], P["new"][i]
    if not (len(a["gold"]) == len(a["pred"]) == len(b["pred"])): c["skip"] += 1; continue
    for g, po, pn in zip(a["gold"], a["pred"], b["pred"]):
        ro, rn = ok_word(g, po), ok_word(g, pn)
        if ro is None or rn is None: c["letters_differ"] += 1; continue
        c["n"] += 1; c["old_word"] += ro; c["new_word"] += rn
        c["old_inner"] += ok_word(g, po, True); c["new_inner"] += ok_word(g, pn, True)
        ge = ending(g)
        if ge in VOW:
            c["n_end"] += 1; c["old_end"] += ending(po) == ge; c["new_end"] += ending(pn) == ge
        if ro != rn: diffs.append((g, po, pn, "new better" if rn else "old better"))
print(dict(c))
for k in ("word", "inner", "end"):
    n = c["n_end"] if k == "end" else c["n"]
    print(k, f"old {100*c['old_'+k]/n:.2f}  new {100*c['new_'+k]/n:.2f}  (n={n})")
print(collections.Counter(d[3] for d in diffs))
json.dump(diffs, open("diffs.json", "w"), ensure_ascii=False)
for d in diffs[:40]: print(d)

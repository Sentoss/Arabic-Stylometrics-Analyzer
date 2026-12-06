import json, re, sys, collections, random
R = "/home/claude/arabic_stylometrics"
for p in (R, R + "/layer2"): sys.path.insert(0, p)
U = re.compile("([ء-ي])([ً-ْٰ]*)")
def units(w): return U.findall(w.replace("ـ", "").replace("ٱ", "ا"))
def clean(m): return "".join(sorted(m.replace("ْ", "")))
def inner_ok(g, p):
    gu, pu = units(g), units(p)
    if [x for x, _ in gu] != [x for x, _ in pu]: return None
    for (_, gm), (_, pm) in list(zip(gu, pu))[:-1]:
        if clean(gm) and clean(gm) != clean(pm): return False
    return True
rows = [json.loads(l) for l in open("new.jsonl")]
c = collections.Counter(); bad = []
for r in rows:
    if len(r["gold"]) != len(r["pred"]): continue
    for g, p in zip(r["gold"], r["pred"]):
        ok = inner_ok(g, p)
        if ok is None: c["letters"] += 1; continue
        c["n"] += 1; c["ok"] += ok
        if not ok: bad.append((g, p))
print(c, f"{100*c['ok']/c['n']:.2f}")
random.Random(1).shuffle(bad)
for b in bad[:60]: print(b)
json.dump(bad, open("inner_bad.json", "w"), ensure_ascii=False)

import json, re, sys, collections, random
R = "/home/claude/arabic_stylometrics"
for p in (R, R + "/layer2"): sys.path.insert(0, p)
from camel_tools.morphology.analyzer import Analyzer
from layer2.lane.lexicon_db import STEMS, lane_db
from layer2.supplement import ClassicalAnalyzer
AN = ClassicalAnalyzer(analyzer=Analyzer(lane_db(stems=STEMS), backoff="ADD_PROP"), keep_backoff=True, mode="text")
SUN = set("تثدذرزسشصضطظلن")
MK = re.compile("[ً-ْٰ]")
def units(w):
    w = w.replace("ـ", "").replace("ٱ", "ا").replace("ٰ", "")
    w = re.sub("ً([اى])$", r"\1ً", w)                    # أَيْضًا = أَيْضاً
    return re.findall("([ء-ي])([ً-ْ]*)", w)
def norm(w):
    u = [[l, m.replace("ْ", "")] for l, m in units(w)]
    for i in range(len(u) - 1):
        nl, nm = u[i + 1]
        if (nl in "اى" and u[i][1] == "َ") or (nl == "و" and u[i][1] == "ُ" and not nm) or (nl == "ي" and u[i][1] == "ِ" and not nm):
            u[i][1] = ""                                   # فَتْحة before a long alif etc.
    for i in range(len(u) - 1):                            # sun letter after ال: drop its shadda
        if i >= 1 and u[i - 1][0] == "ل" and u[i - 2 if i >= 2 else 0][0] == "ا" and u[i][0] in SUN:
            u[i][1] = u[i][1].replace("ّ", "")
    return u
def inner_ok(g, p):
    gu, pu = norm(g), norm(p)
    if [x for x, _ in gu] != [x for x, _ in pu]: return None
    for (_, gm), (_, pm) in list(zip(gu, pu))[:-1]:
        if gm and "".join(sorted(gm)) != "".join(sorted(pm)): return False
    return True
rows = [json.loads(l) for l in open("new.jsonl")]
c = collections.Counter(); ex = collections.defaultdict(list)
for r in rows:
    if len(r["gold"]) != len(r["pred"]): continue
    for g, p in zip(r["gold"], r["pred"]):
        ok = inner_ok(g, p)
        if ok is None: continue
        c["n"] += 1
        if ok: c["ok"] += 1; continue
        if not MK.search(p):
            c["left_unvowelled"] += 1; ex["left_unvowelled"].append((g, p)); continue
        bare = MK.sub("", g.replace("ٱ", "ا"))
        anas = AN.analyze(bare)
        if any(inner_ok(g, a["diac"]) for a in anas):
            k = "choice (right reading in dictionary)"
        else:
            k = "coverage (no dictionary reading fits)"
        c[k] += 1; ex[k].append((g, p))
print(dict(c)); print(f"internal vowels right: {100*c['ok']/c['n']:.2f}%")
for k, v in ex.items():
    random.Random(3).shuffle(v); print("\n##", k, len(v)); print(v[:45])
json.dump(ex, open("inner_classes.json", "w"), ensure_ascii=False)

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
    w = w.replace("ـ", "").replace("ٱ", "ا").replace("ٰ", "َ")
    w = re.sub("ً([اى])$", r"\1ً", w)                    # أَيْضًا = أَيْضاً
    return re.findall("([ء-ي])([ً-ْ]*)", w)
def norm(w):
    u = [[l, m.replace("ْ", "")] for l, m in units(w)]
    for i in range(len(u)):
        if u[i][0] in "اإ" and i < len(u) - 1:
            u[i][1] = ""                                   # alif: wasl kasra, إ's kasra
        if u[i][0] == "ل" and i + 1 < len(u) and u[i + 1][0] == "ا":
            u[i][1] = u[i][1].replace("ِ", "")             # الِاخْتِلاف = الاِخْتِلاف
    for i in range(len(u) - 1):
        nl, nm = u[i + 1]
        if nl in "اى" and not nm:
            u[i][1] = u[i][1].replace("َ", "")

    for i in range(len(u) - 1):                            # sun letter after ال: drop its shadda
        if i >= 2 and u[i - 1][0] == "ل" and u[i - 2][0] in "ال" and u[i][0] in SUN:
            u[i][1] = u[i][1].replace("ّ", "")
    return u
SUF = ("هما", "هم", "هن", "ها", "ه", "كما", "كم", "كن", "ك", "نا", "ني")
def wrong_at(g, p):
    gu, pu = norm(g), norm(p)
    if [x for x, _ in gu] != [x for x, _ in pu]: return None
    return [i for i, ((_, gm), (_, pm)) in enumerate(list(zip(gu, pu))[:-1])
            if gm and not set(gm) <= set(pm)]
def inner_ok(g, p):
    w = wrong_at(g, p)
    return None if w is None else not w
def case_before_pron(g, w):
    bare = "".join(l for l, _ in norm(g))
    for s in SUF:
        if bare.endswith(s) and len(bare) > len(s) + 1:
            return w == [len(bare) - len(s) - 1]
    return False
rows = [json.loads(l) for l in open("new.jsonl")]
c = collections.Counter(); ex = collections.defaultdict(list)
for r in rows:
    if len(r["gold"]) != len(r["pred"]): continue
    for wi, (g, p) in enumerate(zip(r["gold"], r["pred"])):
        ok = inner_ok(g, p)
        if ok is None: continue
        c["n"] += 1
        if ok: c["ok"] += 1; continue
        if not MK.search(p):
            c["left_unvowelled"] += 1; ex["left_unvowelled"].append((g, p, r["id"], wi, r["gold"], r["pred"])); continue
        if case_before_pron(g, wrong_at(g, p)):
            c["case vowel before a pronoun (2b's job)"] += 1; ex["case vowel before a pronoun (2b's job)"].append((g, p, r["id"], wi, r["gold"], r["pred"])); continue
        bare = MK.sub("", g.replace("ٱ", "ا"))
        anas = AN.analyze(bare)
        if any(inner_ok(g, a["diac"]) for a in anas):
            k = "choice (right reading in dictionary)"
        else:
            k = "coverage (no dictionary reading fits)"
        c[k] += 1; ex[k].append((g, p, r["id"], wi, r["gold"], r["pred"]))
print(dict(c)); print(f"internal vowels right: {100*c['ok']/c['n']:.2f}%")
for k, v in ex.items():
    random.Random(3).shuffle(v); print("\n##", k, len(v)); print(len(v))
json.dump(ex, open("inner_classes_ctx.json", "w"), ensure_ascii=False)

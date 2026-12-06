"""2a on Tashkeela test segments: for each word, the gold printed ending, the ending of
2a's own top reading, and the endings available among analyses of the same reading."""
import sys, json, gzip
R = "/home/claude/arabic_stylometrics"
for p in (R + "/layer2", R, R + "/layer2b"):
    sys.path.insert(0, p)
from layer2.disambiguator import ClassicalDisambiguator
from layer2.supplement import ClassicalAnalyzer
from camel_tools.morphology.analyzer import Analyzer
from layer2.lane.lexicon_db import STEMS, lane_db
from layer2.case_from_irab import SAME
import importlib.util
_sp = importlib.util.spec_from_file_location('md2b', R + '/layer2b/make_dataset.py'); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m); ending = _m.ending
N = int(sys.argv[1])
rows = [json.loads(l) for l in gzip.open("/home/claude/data_ext/datasets/irab_v5/test.jsonl.gz", "rt")]
rows = [r for r in rows if r["src"] == "tashkeela"][:N]
d = ClassicalDisambiguator("/home/claude/models/morph_v5")
d._analyzer = ClassicalAnalyzer(analyzer=Analyzer(lane_db(stems=STEMS), backoff="ADD_PROP"), keep_backoff=True, mode="text")
d.top = 100000
L = json.load(open("/home/claude/data_ext/datasets/irab_v5/labels.json"))
out = []
for k, r in enumerate(rows):
    res = d.disambiguate(r["w"])
    seg = []
    for dw, g in zip(res, r["end"]):
        gold = L["end"][g] if g >= 0 else None
        if not dw.analyses:
            seg.append([gold, None, []]); continue
        top = dw.analyses[0].analysis
        alts = []
        for sa in dw.analyses:
            a = sa.analysis
            if all(a.get(f) == top.get(f) for f in SAME):
                e = ending(a.get("diac", ""))
                if e not in [x[0] for x in alts]:
                    alts.append([e, a.get("diac")])
        seg.append([gold, ending(top.get("diac", "")), alts, top.get("diac")])
    out.append(seg)
    if k % 200 == 0:
        print(k, flush=True)
json.dump(out, open("/home/claude/tools_ws/end_eval/base2a.json", "w"), ensure_ascii=False)
print("done")

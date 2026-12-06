import json, sys
R = "/home/claude/arabic_stylometrics"
for p in (R, R + "/layer2", R + "/layer2b"): sys.path.insert(0, p)
from restorer.restore import Restorer
M = "/home/claude/models/"
ten = {s["n"]: s for s in json.load(open("/home/claude/review_sent10/data.json"))}
for mm, im in (("morph_v6", "irab_v5"), ("morph_v5", "irab_v7"), ("morph_v6", None)):
    r = Restorer(morph_model=M + mm, irab_model=(M + im) if im else None)
    for n in (4, 8):
        w = [x.diac or x.restored or x.raw for x in r.run(ten[n]["orig"])[2] if x.status != "not_word"]
        print(mm, im, n, [x for x in w if any(k in x.replace("ّ","") for k in ("شَف","شِف","عَم","غَف","غف"))], flush=True)

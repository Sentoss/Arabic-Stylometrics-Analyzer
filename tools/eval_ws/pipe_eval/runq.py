import json, gzip, sys
R = "/home/claude/arabic_stylometrics"
for p in (R, R + "/layer2", R + "/layer2b"): sys.path.insert(0, p)
from restorer.restore import Restorer
system, out = sys.argv[1:3]
M = "/home/claude/models/"
r = Restorer(morph_model=M + "morph_v5", irab_model=M + "irab_v5") if system == "old" else Restorer()
L = json.load(open("/home/claude/data_ext/datasets/irab_v7/labels.json"))["end"]
rows = [json.loads(l) for l in gzip.open("/home/claude/data_ext/datasets/irab_v7/test.jsonl.gz", "rt")]
with open(out, "w") as f:
    for row in rows:
        if row["src"] not in ("quran", "alfiyya", "shahid"): continue
        toks = [t for t in r.run(" ".join(row["w"]))[2] if t.status != "not_word"]
        f.write(json.dumps({"id": row.get("id"), "src": row["src"], "w": row["w"], "end": [L[e] if e >= 0 else None for e in row["end"]],
                            "pred": [t.diac or t.restored or t.raw for t in toks]}, ensure_ascii=False) + "\n")

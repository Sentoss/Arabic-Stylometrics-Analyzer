"""Re-run layer 1+2a on the 10 test sentences: before (current default model,
current text mode) vs after (morph_v4, imperatives + question readings offered)."""
import json, sys
from pathlib import Path
REPO = Path("/home/claude/arabic_stylometrics")
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "layer2"))
from restorer.restore import Restorer
from layer2.disambiguator import ClassicalDisambiguator
from layer2.supplement import ClassicalAnalyzer

def restorer(model, new):
    d = ClassicalDisambiguator(model)
    d._analyzer = ClassicalAnalyzer(analyzer=d._analyzer, keep_backoff=True, mode="text",
                                    imperatives="always" if new else None, questions=True if new else None)
    return Restorer(disambiguator=d)

ten = json.load(open("/home/claude/review_sent10/data.json", encoding="utf-8"))
out = []
R = {"before": restorer("/home/claude/models/morph_model/morph_model", False),
     "after": restorer("/home/claude/models/morph_v4", True)}
for s in ten:
    row = {k: s[k] for k in ("n", "genre", "book", "orig")}
    for name, r in R.items():
        text, profile, res = r.run(s["orig"])
        row[name] = [{"raw": x.raw, "diac": x.diac or x.restored, "pos": x.pos, "lemma": x.lemma, "status": x.status}
                     for x in res if x.status != "not_word"]
    out.append(row)
json.dump(out, open("/home/claude/tools_ws/sent10/data.json", "w", encoding="utf-8"), ensure_ascii=False)
for row in out:
    ch = [(a["diac"], b["diac"]) for a, b in zip(row["before"], row["after"]) if a["diac"] != b["diac"]]
    print(row["n"], len(row["before"]), len(row["after"]), ch)

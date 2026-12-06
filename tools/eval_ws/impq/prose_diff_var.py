"""Compare readings with the current text mode vs imperatives+questions offered,
on the 10 test sentences and a sample of corpus chunks."""
import json, re, sys, random, csv, collections
from pathlib import Path
REPO = Path("/home/claude/arabic_stylometrics")
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "layer2"))
from layer2.disambiguator import ClassicalDisambiguator
from layer2.supplement import ClassicalAnalyzer
WORD = re.compile(r"[ء-ي]+")
d = ClassicalDisambiguator("/home/claude/models/morph_v4", top=1)
base = d._analyzer
from camel_tools.morphology.analyzer import Analyzer
from layer2.lane.lexicon_db import lane_db
A_old = ClassicalAnalyzer(analyzer=base, keep_backoff=True, mode="text")
from layer2.lane.lexicon_db import STEMS, RARE_TRIAL
VAR = sys.argv[1]
st = STEMS + ((RARE_TRIAL,) if VAR == "C" else ())
A_new = ClassicalAnalyzer(analyzer=Analyzer(lane_db(stems=st), backoff="ADD_PROP"), keep_backoff=True, mode="text")

if "nocase" in sys.argv: d.ignore = ("cas", "mod")
def run(words):
    out = {}
    for name, an in (("old", A_old), ("new", A_new)):
        d._analyzer = an
        res = d.disambiguate(words)
        out[name] = [(r.analyses[0].analysis if r.analyses else {}) for r in res]
    return out

def sents(text):
    for s in re.split(r"[.!؟?؛:\n]+", text):
        w = WORD.findall(s)
        if w:
            yield w

rows = []
ten = json.load(open("/home/claude/review_sent10/data.json", encoding="utf-8"))
for s in ten:
    for w in sents(s["l1"]):
        o = run(w)
        for i, t in enumerate(w):
            a, b = o["old"][i], o["new"][i]
            if a.get("diac") != b.get("diac"):
                rows.append({"src": f"10sent#{s['n']}", "word": t, "old": a.get("diac"), "old_pos": a.get("pos"),
                             "new": b.get("diac"), "new_pos": b.get("pos"), "new_asp": b.get("asp"),
                             "new_q": b.get("prc3"), "context": " ".join(w[max(0, i-6):i+7])})
n10 = len(rows)
man = list(csv.DictReader(open("/home/claude/data_ext/corpus2500/manifest_authorial.tsv"), delimiter="\t"))
random.seed(7)
by = collections.defaultdict(list)
for r in man: by[r["author"]].append(r)
pick = [random.choice(v) for k, v in sorted(by.items())]          # one chunk per author
nwords = 0
for r in pick:
    text = (Path("/home/claude/data_ext/corpus2500") / r["path"]).read_text(encoding="utf-8")
    for w in sents(text):
        if len(w) > 120: w = w[:120]
        nwords += len(w)
        o = run(w)
        for i, t in enumerate(w):
            a, b = o["old"][i], o["new"][i]
            if a.get("diac") != b.get("diac"):
                rows.append({"src": r["chunk_id"], "word": t, "old": a.get("diac"), "old_pos": a.get("pos"),
                             "new": b.get("diac"), "new_pos": b.get("pos"), "new_asp": b.get("asp"),
                             "new_q": b.get("prc3"), "context": " ".join(w[max(0, i-6):i+7])})
    print(r["chunk_id"], nwords, len(rows), flush=True)
json.dump({"n10_changes": n10, "corpus_words": nwords, "rows": rows},
          open(f"/home/claude/tools_ws/impq/diff_lane_{VAR}{'_nocase' if 'nocase' in sys.argv else ''}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("done", n10, nwords, len(rows))

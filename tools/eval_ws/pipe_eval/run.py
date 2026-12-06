"""Old default (morph_v5 + irab_v5) vs new (morph_v6 + irab_v7) on held-out Tashkeela books,
scored against the books' own vowelling. A word counts as right when every vowel mark the
book gives matches ours (books are not always fully vowelled)."""
import json, gzip, random, re, sys, collections, importlib.util
R = "/home/claude/arabic_stylometrics"
for p in (R, R + "/layer2", R + "/layer2b"): sys.path.insert(0, p)
sp = importlib.util.spec_from_file_location("md2b", R + "/layer2b/make_dataset.py")
md = importlib.util.module_from_spec(sp); sp.loader.exec_module(md)
from restorer.restore import Restorer
N = int(sys.argv[1]); system = sys.argv[2]; out = sys.argv[3]
TX = "/home/claude/data_ext/tashkeela_full/raw/Tashkeela-arabic-diacritized-text-utf8-0.3/texts.txt/"
rows = [json.loads(l) for l in gzip.open("/home/claude/data_ext/datasets/irab_v7/test.jsonl.gz", "rt")]
rows = [r for r in rows if r["src"] == "tashkeela_book"]
random.Random(7).shuffle(rows); rows = rows[:N]
M = "/home/claude/models/"
r = Restorer(morph_model=M + "morph_v5", irab_model=M + "irab_v5") if system == "old" else Restorer()
lines = {}
with open(out, "w") as f:
    for k, row in enumerate(rows):
        _, book, ln, sg = row["id"].split(":")
        if book not in lines:
            lines[book] = open(TX + book, encoding="utf-8", errors="ignore").read().split("\n")
        segs = list(md.segments_of(lines[book][int(ln)]))
        gold = segs[int(sg)]
        plain = [re.sub("[ً-ْٰـ]", "", w) for w in gold]
        toks = [t for t in r.run(" ".join(plain))[2] if t.status != "not_word"]
        f.write(json.dumps({"id": row["id"], "gold": gold, "pred": [t.diac or t.restored or t.raw for t in toks]}, ensure_ascii=False) + "\n")
        if k % 50 == 0: print(k, flush=True)

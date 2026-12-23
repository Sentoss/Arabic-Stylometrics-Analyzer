"""Draw sample40 (up to 40 evenly spaced chunks per book; every chunk of a disputed
book) and sample_cmp (every chunk of the 12 comparison books) from a manifest."""
import csv, sys
from collections import defaultdict
man, out, cmp_list = sys.argv[1], sys.argv[2], sys.argv[3]
rows = list(csv.DictReader(open(man, encoding="utf-8"), delimiter="\t"))
by = defaultdict(list)
for r in rows: by[r["book"]].append(r)
cols = list(rows[0].keys())
def write(path, sel):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\t".join(cols) + "\n")
        for r in sel: f.write("\t".join(r[c] for c in cols) + "\n")
s40 = []
for b, rs in by.items():
    n = len(rs)
    if n <= 40 or rs[0]["status"] == "disputed": s40 += rs
    else: s40 += [rs[int((k + 0.5) * n / 40)] for k in range(40)]
write(out + "/sample40.tsv", s40)
books = set(open(cmp_list).read().split())
write(out + "/sample_cmp.tsv", [r for r in rows if r["book"] in books])
print(len(s40), sum(r["book"] in books for r in rows))

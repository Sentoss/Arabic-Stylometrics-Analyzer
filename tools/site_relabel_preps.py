"""Rename the preposition labels in the annotation site's pre-filled answers.

في الأرض: في «حرف لا محل له» (type حرف جر, keeps the link), الأرض «اسم مجرور»;
words holding both (بالقلم، لهم) stay «جار ومجرور» (layer2b/prep_labels.py).
Only the pre-fill ("m") changes; ids, words and context stay, and saved answers
(the Sheet's words tab) are untouched. The data column's header becomes VERSION,
so the web app uses the new data at once.

usage: python tools/site_relabel_preps.py sentences.csv OUT.csv --version "data 2026-12-04"
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from layer2b.prep_labels import relabel  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_in")
    ap.add_argument("csv_out")
    ap.add_argument("--version", required=True)
    a = ap.parse_args()
    csv.field_size_limit(10 ** 9)
    rows = list(csv.reader(open(a.csv_in, encoding="utf-8")))
    rows[0][4] = a.version
    changed = 0
    for r in rows[1:]:
        d = json.loads(r[4])
        m = d["m"]
        new = relabel(d["w"], [x.get("f") for x in m], [x.get("pt") for x in m], [x.get("enc") for x in m],
                      [x.get("p2") for x in m], [x.get("part") for x in m])
        for x, f in zip(m, new):
            if x.get("f") != f:
                x["f"] = f
                changed += 1
        r[4] = json.dumps(d, ensure_ascii=False)
    with open(a.csv_out, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"{len(rows) - 1} sentences, {changed} pre-filled labels renamed")


if __name__ == "__main__":
    main()

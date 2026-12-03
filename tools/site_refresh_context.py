"""Recompute the «السياق» context of the sentences already on the annotation site.

Until 3 Dec 2026 a sentence that was a paragraph of its own got itself as its
context. This finds every sentence again in its book's chunks and rebuilds its
context with tools/select_site.context(); everything else in the row (id, words,
model answers, split) stays exactly as it was, so the Sheet's status and words
tabs remain valid.

usage: python tools/site_refresh_context.py CORPUS_DIR sentences.csv OUT.csv [--sample sample_syn.tsv]
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from select_site import chunk_lines, context  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus")
    ap.add_argument("csv_in")
    ap.add_argument("csv_out")
    ap.add_argument("--sample", default="sample_syn.tsv")
    a = ap.parse_args()
    csv.field_size_limit(10 ** 9)
    corpus = Path(a.corpus)
    rows = list(csv.reader(open(a.csv_in, encoding="utf-8")))
    chunks = defaultdict(list)
    for m in csv.DictReader(open(corpus / a.sample, encoding="utf-8"), delimiter="\t"):
        chunks[m["book"]].append(corpus / m["path"])
    cache = {}
    found = gained = 0
    for r in rows[1:]:
        d = json.loads(r[4])
        target = d["text"].strip()
        hit = None
        for p in chunks.get(d["book"], []):
            if p not in cache:
                cache[p] = chunk_lines(p)
            lines = cache[p]
            for li, sents in enumerate(lines):
                for k, s in enumerate(sents):
                    if s.strip() == target:
                        hit = (lines, li, k)
                        break
                if hit:
                    break
            if hit:
                break
        if not hit:
            continue
        found += 1
        old = d.get("ctx") or {}
        new = context(*hit)
        had = old.get("before") or old.get("after") or old.get("para", "").strip() != target
        has = new["before"] or new["after"] or new["para"].strip() != target
        gained += bool(has and not had)
        d["ctx"] = new
        r[4] = json.dumps(d, ensure_ascii=False)
    with open(a.csv_out, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"{len(rows) - 1} sentences, {found} found in their chunks, {gained} gained a context")


if __name__ == "__main__":
    main()

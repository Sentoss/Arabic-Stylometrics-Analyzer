"""Build three versions of the same authorial chunks, for measuring what
quotation removal does to the stylometric results.

  V0  Qur'an, hadith, proverbs and isnads removed (corpus.quotations --isnads,
      the corpus before 23 Dec 2026)
  V1  Qur'an, hadith and proverbs removed, isnads kept (the default since then)
  V2  nothing removed

Long paragraphs are split first, on the raw text (as build.split_long), so the
three versions are made from the same pieces. Chunks are cut on V0's word
count (as build.chunk_paragraphs, 2,000 words by default, as the corpus was
built), and V1/V2 chunks hold exactly the pieces of their V0 chunk; they are
longer by the words V0 removed. Chunk ids follow the corpus (<book>.<nnnn>), so
a chunk is the corpus chunk of that id up to where long paragraphs were split.

usage: python -m corpus.ablation DATA_DIR REFS_DIR OUT_DIR [--chunk 2000]
  DATA_DIR holds clean/<book>.jsonl and books.tsv
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from corpus import quotations as Qm
from corpus.build import split_long, AR_WORD


def versions(text, refs, stats):
    """V0, V1, V2 texts of one prose piece."""
    quran, hadith, proverbs, ok = refs
    keep = Qm.ISNADS
    try:
        Qm.ISNADS = True          # V0: the isnad rule on (the corpus before 23 Dec 2026)
        v0 = Qm.process_paragraph(text, quran, hadith, proverbs, ok, stats["V0"])
        Qm.ISNADS = False         # V1: isnads kept
        v1 = Qm.process_paragraph(text, quran, hadith, proverbs, ok, stats["V1"])
    finally:
        Qm.ISNADS = keep
    return v0, v1, text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir")
    ap.add_argument("refs_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--chunk", type=int, default=2000)
    ap.add_argument("--max-df", type=float, default=0.10)
    a = ap.parse_args()
    root, refs_dir, out = Path(a.data_dir), Path(a.refs_dir), Path(a.out_dir)

    quran = Qm.build_quran(refs_dir)
    hadith = Qm.build_hadith(refs_dir)
    proverbs, _ = Qm.build_proverbs(refs_dir)
    books = sorted(p.stem for p in (root / "clean").glob("*.jsonl"))
    paras = {b: [json.loads(l) for l in open(root / "clean" / f"{b}.jsonl", encoding="utf-8")]
             for b in books}
    df = Counter()                       # as corpus.quotations: common hadith phrasing
    for b in books:
        seen = set()
        for p in paras[b]:
            if p["type"] == "prose":
                for _, g in Qm.shingles(Qm.words_of(p["text"]), Qm.H_N):
                    if hash(g) in hadith:
                        seen.add(hash(g))
        df.update(seen)
    common = {h for h, c in df.items() if c > a.max_df * len(books)}
    refs = (quran, hadith, proverbs, lambda h: h not in common)

    meta = {r.split("\t")[0]: r.rstrip("\n").split("\t")
            for r in open(root / "books.tsv", encoding="utf-8")}
    for v in ("V0", "V1", "V2"):
        (out / v).mkdir(parents=True, exist_ok=True)
    manifest = ["chunk_id\tbook\tauthor\tdeath_ah\tgenre\tstatus\twords_V0\twords_V1\twords_V2\tpieces"]
    totals = Counter()
    for b in books:
        _, author, death, genre, status = meta[b][:5]
        stats = {"V0": Counter(), "V1": Counter()}
        pieces = []
        for p in split_long(paras[b], a.chunk // 4):
            if p["type"] != "prose" or not AR_WORD.search(p["text"]):
                continue
            pieces.append(versions(p["text"], refs, stats))
        cur, n, i = [], 0, 0

        def flush(cur, i):
            cid = f"{b}.{i:04d}"
            words = []
            for k, v in enumerate(("V0", "V1", "V2")):
                text = "\n".join(pc[k] for pc in cur)
                d = out / v / b
                d.mkdir(exist_ok=True)
                (d / f"{i:04d}.txt").write_text(text, encoding="utf-8")
                words.append(len(AR_WORD.findall(text)))
            manifest.append(f"{cid}\t{b}\t{author}\t{death}\t{genre}\t{status}\t"
                            + "\t".join(map(str, words)) + f"\t{len(cur)}")
            for k, w in zip(("V0", "V1", "V2"), words):
                totals[k] += w

        for pc in pieces:
            w = len(AR_WORD.findall(pc[0]))
            if not w:
                continue
            cur.append(pc)
            n += w
            if n >= a.chunk:
                flush(cur, i)
                cur, n, i = [], 0, i + 1
        if n >= a.chunk // 2:
            flush(cur, i)
            i += 1
        print(f"{b:48} chunks {i:4}", flush=True)
    (out / "manifest.tsv").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    print("words in chunks:", dict(totals))


if __name__ == "__main__":
    main()

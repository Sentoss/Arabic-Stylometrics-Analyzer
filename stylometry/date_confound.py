"""Is part of "style" just period language? A test on the misattributions.

If an author's features carried only his own habits, a wrong attribution would
go to any other candidate, whatever his date. If they also carry the language
of his generation, wrong attributions go to near-contemporaries more often
than chance. For every wrongly attributed book this compares

  gap       |death date of the true author - death date of the author chosen|
            (AH, from the OpenITI author IDs)

with two baselines, each the average over the candidates the classifier could
have chosen instead:

  any       every other candidate, equally likely
  genre     only other candidates with a secure book in the test book's genre
            (wrong attributions mostly stay within a genre, and genres have
            their own periods, so this is the fair baseline)

A gap clearly below the genre baseline means the features carry period
language. p is one-sided: the share of 20,000 random draws (one wrong author
per book, from the same baseline pool) whose mean gap is as small as observed.

usage:
  python -m stylometry.date_confound EVALUATION_JSON DATA_DIR [--out reports/date_confound]

EVALUATION_JSON may be from stylometry.evaluate (detail[config][method]) or
stylometry.syntax (noise0[config]["books"]). Writes <name>.md and <name>.json.
"""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


def load_results(path):
    """{(config, method): {book: (true, predicted)}}"""
    d = json.load(open(path, encoding="utf-8"))
    out = {}
    if "detail" in d:
        for cfg, methods in d["detail"].items():
            for m, books in methods.items():
                out[(cfg, m)] = {b: tuple(v) for b, v in books.items()}
    else:
        run = d.get("noise0", d)
        for cfg, r in run.items():
            if isinstance(r, dict) and "books" in r:
                out[(cfg, "logreg")] = {b: tuple(v) for b, v in r["books"].items()}
    return out


def death(author):
    return int(author[:4])


def analyse(results, genre_of, author_genres, candidates, draws=20000, seed=7):
    rng = np.random.default_rng(seed)
    rows = []
    for (cfg, method), books in results.items():
        wrong = [(b, t, p) for b, (t, p) in books.items() if t != p]
        if not wrong:
            continue
        gaps, any_pools, genre_pools = [], [], []
        for b, t, p in wrong:
            gaps.append(abs(death(t) - death(p)))
            others = [c for c in candidates if c != t]
            same = [c for c in others if genre_of.get(b) in author_genres[c]] or others
            any_pools.append(np.array([abs(death(t) - death(c)) for c in others]))
            genre_pools.append(np.array([abs(death(t) - death(c)) for c in same]))
        obs = float(np.mean(gaps))

        def baseline(pools):
            exp = float(np.mean([p.mean() for p in pools]))
            sims = np.mean([rng.choice(p, size=draws) for p in pools], axis=0)
            return exp, float((sims <= obs).mean())

        e_any, p_any = baseline(any_pools)
        e_gen, p_gen = baseline(genre_pools)
        near = sum(g <= 50 for g in gaps) / len(gaps)
        near_gen = float(np.mean([(p <= 50).mean() for p in genre_pools]))
        rows.append({"config": cfg, "method": method, "books": len(books), "wrong": len(wrong),
                     "gap": round(obs, 1), "baseline_any": round(e_any, 1), "p_any": round(p_any, 4),
                     "baseline_genre": round(e_gen, 1), "p_genre": round(p_gen, 4),
                     "within_50y": round(near, 3), "within_50y_genre_baseline": round(near_gen, 3)})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("evaluation")
    ap.add_argument("data_dir")
    ap.add_argument("--out", default="reports/date_confound")
    a = ap.parse_args()
    books = list(csv.DictReader(open(Path(a.data_dir) / "books.tsv", encoding="utf-8"), delimiter="\t"))
    genre_of = {r["book"]: r["genre"] for r in books}
    results = load_results(a.evaluation)
    cands = sorted({t for r in results.values() for t, _ in r.values()})
    author_genres = defaultdict(set)
    for r in books:
        if r["status"] == "secure" and r["author"] in cands:
            author_genres[r["author"]].add(r["genre"])
    rows = analyse(results, genre_of, author_genres, cands)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    name = Path(a.evaluation).parent.name
    json.dump(rows, open(out / f"{name}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    span = f"{min(map(death, cands))}–{max(map(death, cands))} AH"
    lines = [f"# Date as a confound: `{a.evaluation}`", "",
             f"{len(cands)} candidates ({span}). For the wrongly attributed books: mean gap in death "
             "dates between the true and the chosen author, against two baselines (any other "
             "candidate; other candidates with a book in the same genre). p: chance of a gap this "
             "small if the wrong author were drawn from that baseline.", "",
             "| features | method | wrong / books | gap (AH) | any other: gap, p | same genre: gap, p | within 50 years (same-genre baseline) |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['config']} | {r['method']} | {r['wrong']}/{r['books']} | {r['gap']} | "
                     f"{r['baseline_any']}, {r['p_any']:.3f} | {r['baseline_genre']}, {r['p_genre']:.3f} | "
                     f"{r['within_50y']:.0%} ({r['within_50y_genre_baseline']:.0%}) |")
    (out / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

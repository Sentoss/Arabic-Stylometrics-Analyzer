"""A comparison made with the program, as an English page for reports/compare/.

    STYLOMETRY_HOME=folder python tools/compare_page.py --a "al-Jāḥiẓ=1:al-Bayān,2:al-Bukhalāʾ" \
        --b "al-Tawḥīdī=8:Akhlāq al-wazīrayn" --out reports/compare/NAME [--note "…"]

The numbers are the books' numbers in the library (`alqaif books`), each with its name for the page.
The figures are those of «مقارنة»; the page adds each kind of feature tested alone, Cosine Delta, the
distances between the books, and a picture. Writes report.md, results.json, tables.csv and chunks.png.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import __version__, measures, report  # noqa: E402
from app.arabic import feature  # noqa: E402
from app.library import Library  # noqa: E402
from app.scheme import GROUPS, TEST  # noqa: E402
from app.settings import data_dir  # noqa: E402
from stylometry import compare as C  # noqa: E402
from stylometry.methods import Families  # noqa: E402

RICH = {"mattr": "MATTR", "mtld": "MTLD", "yule_k": "Yule's K", "hapax": "words used once (share)"}
LABEL = {"function": "Particles and pronouns", "pattern": "Awzān", "role": "Syntactic functions (of words and attached pronouns)",
         "frame": "Constructions (two neighbours; what a word is linked to)", "content": "Vocabulary (nouns, verbs, adjectives)"}
ALL = "all five"
SETS = {**{LABEL[g]: [g] for g in GROUPS}, ALL: list(GROUPS)}
QUOTES = {"Q": "Qur'an", "H": "hadith", "M": "proverbs"}


def side(s):
    name, books = s.split("=", 1)
    return name.strip(), {int(b.split(":", 1)[0]): b.split(":", 1)[1].strip() for b in books.split(",")}


def snippet(e):
    return "… " + " ".join(f"**{w}**" if on else w for w, on in e["words"]).replace("|", " ") + " …"


def main():
    ap = argparse.ArgumentParser()
    for x in ("a", "b", "out"):
        ap.add_argument("--" + x, required=True)
    ap.add_argument("--note", default="")
    q = ap.parse_args()
    (a, ba), (b, bb) = side(q.a), side(q.b)
    sides, name = [a, b], {**ba, **bb}
    lib = Library(data_dir() / "library.db")
    r = measures.compare(lib, list(ba), list(bb), a, b)
    metas, feats, info = measures.load(lib, list(ba) + list(bb))
    idx = list(range(len(feats)))
    y = {i: a if metas[i]["book"] in ba else b for i in idx}
    by_book = len(ba) > 1 and len(bb) > 1
    unit, fold = {}, {}
    for s in sides:                                 # as measures.compare hides them
        rows = [i for i in idx if y[i] == s]
        for k, i in enumerate(rows):
            t = name[metas[i]["book"]]
            unit[i] = t if by_book else f"{t}, {'first' if k < len(rows) / 2 else 'second'} half"
            fold[i] = t if by_book else k * C.BLOCKS // len(rows)
    fams = Families(feats, families=GROUPS)
    alone = {n: [x[0] for x in C.separability(fams, metas, idx, y, fold, fs, sizes=TEST)] for n, fs in SETS.items()}
    assert abs(alone[ALL][0] - r["separability"]["accuracy"]) < 1e-9, "not the figure that the program gives"
    con = C.consistency(fams, idx, unit, y, sizes=TEST)

    L = [f"# {a} vs {b}", ""]
    L += [f"> {q.note}", ""] if q.note else []
    L += [f"Made with the program itself (القائف {__version__}, «مقارنة»). {r['passages'][a]} passages of {a} "
          f"({', '.join(ba.values())}) and {r['passages'][b]} of {b} ({', '.join(bb.values())}), about 2,000 words each; "
          f"{sum(r['words'].values()):,} words in all. Isnāds and quotations count as the author's words; verse is left out.", "",
          "| book | OpenITI file | words |", "|---|---|---|"]
    L += [f"| {name[x]} | `{info[x]['source'].removeprefix('OpenITI: ')}` | {info[x]['words']:,} |" for x in name]
    L += ["", "## 1. Can the program tell them apart?", "",
          f"Hidden in turn: {'each book' if by_book else 'each of 5 consecutive parts of both works'}. Share of passages given to the "
          "right side, both sides weighing the same (guessing gives 50%). The program reports the last row, by logistic regression.", "",
          "| features | logistic regression | Cosine Delta |", "|---|---|---|"]
    L += [f"| {n} | {u:.1%} | {v:.1%} |" for n, (u, v) in alone.items()]
    L += ["", "All features, logistic regression:", "", "| hidden | side | passages right | verdict |", "|---|---|---|---|"]
    seen = {}
    for f in r["separability"]["folds"]:
        k = seen[f["truth"]] = seen.get(f["truth"], 0) + 1
        t = next(name[x] for x in name if info[x]["title"] == f["title"]) if by_book else f"part {k}"
        L.append(f"| {t} | {f['truth']} | {f['right']}/{f['chunks']} | {f['verdict']} |")
    L += ["", "## 2. Is each side consistent?", "",
          f"Mean cosine distance between the {'books' if by_book else 'halves'} (all features): {con['within']:.3f} within a side, "
          f"{con['between']:.3f} between the sides.", "", "| | side | nearer its own side? |", "|---|---|---|"]
    L += [f"| {u} | {con['side'][u]} | {'yes' if con['nearer_own_side'].get(u) else 'no'} |" for u in con["units"]]
    L += ["", "## 3. What separates them?", "",
          "d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. "
          f"Agree: how many of the leading side's {'books' if by_book else 'halves'} lean the same way. The ten that separate most are shown, "
          "of those that recur in at least five passages. "
          "Every feature measured is in `tables.csv`.", "",
          "> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern "
          "prose. It has not been measured on Classical prose. Check each one against its examples.", ""]
    for f in GROUPS:
        L += [f"### {LABEL[f]}", ""]
        for s in sides:
            ex = f in ("role", "frame", "pattern")
            L += [f"**Used more by {s}**", "", f"| feature | d | {a} | {b} | agree |" + (" examples |" if ex else ""),
                  "|---|---|---|---|---|" + ("---|" if ex else "")]
            for x in r["features"][f][s]:
                row = f"| {feature(f, x['key'])} | {x['d']:+.2f} | {x['rate_a']} | {x['rate_b']} | {x['units'][0]} of {x['units'][1]} |"
                if f == "pattern":
                    row += " " + "; ".join(f"{t}: {'، '.join(x['words'][t]) or '–'}" for t in sides) + " |"
                elif ex:
                    row += " " + (" / ".join(map(snippet, x["examples"])) or "–") + " |"
                L.append(row)
            L.append("")
    L += ["## 4. Vocabulary and quotation", "", "### Vocabulary richness", "",
          "Measured on lemmas, in pieces of the same length; mean ± 95% interval. Higher is richer, except Yule's K. "
          "«Usual difference» is how far apart two sides of this size often are when nothing separates them.", "",
          f"| measure | {a} | {b} | usual difference | beyond it? |", "|---|---|---|---|---|"]
    for m, v in r["richness"].items():
        g = (lambda n: f"{n:.3f}") if v[a][0] < 10 else (lambda n: f"{n:.1f}")
        L.append(f"| {RICH[m]} | {g(v[a][0])} ± {g(v[a][1])} | {g(v[b][0])} ± {g(v[b][1])} | {g(v['usual'])} | "
                 f"{'not tested' if v['beyond'] is None else 'yes' if v['beyond'] else 'no'} |")
    L += ["", "### Quotation, per 1,000 words", "", "Near-exact wording only, so hadith are undercounted.", "", f"| | {a} | {b} |", "|---|---|---|"]
    for k, t in QUOTES.items():
        L.append(f"| {t} | " + " | ".join(f"{r['quotes'][s]['kinds'][k]['per_1000']:.2f} ({r['quotes'][s]['kinds'][k]['n']:,})" for s in sides) + " |")
    L += ["", "## 5. The passages", "", "![passages on the first two principal components](chunks.png)", ""]
    out = Path(q.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text("\n".join(L), encoding="utf-8")
    (out / "tables.csv").write_text(report.to_csv("compare", r), encoding="utf-8")
    keep = {"program": __version__, "sides": sides, "books": {s: [{"name": name[x], "source": info[x]["source"], "words": info[x]["words"]} for x in g]
                                                              for s, g in ((a, ba), (b, bb))},
            "passages": r["passages"], "words": r["words"], "by_features": alone, "separability": r["separability"], "consistency": con,
            "features": r["features"], "richness": r["richness"],
            "quotes": {s: {k: {m: r["quotes"][s]["kinds"][k][m] for m in ("n", "words", "per_1000")} for k in QUOTES} for s in sides}}
    (out / "results.json").write_text(json.dumps(keep, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    C.plot(fams, idx, y, sides, out / "chunks.png", f"{a} vs {b}", sizes=TEST)
    print("wrote", out, f"{r['separability']['accuracy']:.1%}")


if __name__ == "__main__":
    main()

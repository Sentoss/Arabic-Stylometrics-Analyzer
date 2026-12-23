"""Full roots for 2a's lemmas: the real و / ي / ء where CAMeL writes #.

CAMeL's roots write every weak or hamzated radical as # (قال: ق.#.ل), so a root
count merges ق.و.ل with ق.ي.ل, and the grammarians' wazn cannot be built. This
script gives each dictionary lemma whose root has a # its full root, from three
outside sources, matched on the unvowelled lemma and its class (verb / nominal):

  qac       the Quranic Arabic Corpus (morphology v0.4): LEM + ROOT
  arramooz  Arramooz's dictionary (nouns and verbs tables, its root column)
  lane      Lane's own roots for the Lane entries of our supplement
            (layer2/resources/lane_roots_original.tsv)

A source counts only if its root fits CAMeL's (the same strong letters, و/ي/ء
where CAMeL has #). Statuses:

  agreed       two or three sources give the same root
  one_source   one source gives it, none disagrees
  disputed     sources disagree (listed with every root they give)
  two_lemmas   one source gives two roots for the one lemma (صار: يصير / يصور);
               the word's form, not the lemma, decides
  written_hamza  no source, but every # is a hamza the lemma writes (أَمِير → ء.م.ر)
  unresolved   no source gives a root that fits

A hamza written in the lemma at a # radical is taken as the radical before the sources
are asked, so a source matched to another word (QAC's بدو for بَدَأ) no longer fits.

Frequent lemmas the sources leave open were looked up in the lexicons (mostly
لسان العرب, through Shamela). They are kept in layer2/resources/full_roots_settled.tsv,
which overrides the rows above, with the page reference in each row:

  settled_by_claude     the lexicon states the root; for review
  both_attested         the lexicon gives both (فَتُوَ / فَتِيَ); the wazn is the same
  dispute               a real dispute among the grammarians (آل, ابن, نبوّة); the row
                        gives the default and the note who holds which view
  two_roots_by_meaning  both roots exist with different meanings (صار يصير / يصور);
                        the word's own form decides
  no_wazn               a built (مبني) noun or adverb (الآن, هنا)

Rare lemmas the sources leave open stay unresolved.

Only lemmas, not word forms: the wazn comes from the word's own form
(layer2/wazn.py).

usage: python layer2/full_roots.py QAC_MORPHOLOGY.txt ARRAMOOZ.sqlite OUT.tsv

The public table (layer2/resources/full_roots.tsv) is built without QAC, which may not be
redistributed: python layer2/full_roots.py /dev/null ARRAMOOZ.sqlite OUT.tsv. QAC was
not used to settle any row of the settled file.
"""
import collections
import csv
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

DIAC = re.compile("[\u064B-\u0652\u0670\u0640\u06E1\u0653-\u0655]")
HAMZA = set("أإؤئءآ")
VERB, NOMINAL = {"verb"}, {"noun", "adj", "noun_prop", "noun_quant", "adv", "noun_num", "adj_comp", "adj_num"}
BW = {"'": "ء", "|": "آ", ">": "أ", "&": "ؤ", "<": "إ", "}": "ئ", "A": "ا", "b": "ب", "p": "ة", "t": "ت",
      "v": "ث", "j": "ج", "H": "ح", "x": "خ", "d": "د", "*": "ذ", "r": "ر", "z": "ز", "s": "س", "$": "ش",
      "S": "ص", "D": "ض", "T": "ط", "Z": "ظ", "E": "ع", "g": "غ", "f": "ف", "q": "ق", "k": "ك", "l": "ل",
      "m": "م", "n": "ن", "h": "ه", "w": "و", "Y": "ى", "y": "ي", "F": "ً", "N": "ٌ", "K": "ٍ", "a": "َ",
      "u": "ُ", "i": "ِ", "~": "ّ", "o": "ْ", "`": "ٰ", "{": "ٱ"}


def bw(s):
    return "".join(BW.get(c, "") for c in s)


def norm(s):
    return DIAC.sub("", s or "").replace("ٱ", "ا")


def loose(s):
    return re.sub("[أإآ]", "ا", norm(s)).replace("ى", "ي").replace("ة", "ه")


def pclass(pos):
    return "V" if pos in VERB else "N" if pos in NOMINAL else "F"


def dotted(letters):
    """Root letters → dotted form, hamza seats → ء, ى → ي, an initial ا → ء (اول = أول)."""
    p = ["ء" if c in HAMZA else "ي" if c == "ى" else c for c in letters]
    if p and p[0] == "ا":
        p[0] = "ء"
    return ".".join(p)


def fits(full, camel):
    a, b = full.split("."), camel.split(".")
    if len(a) != len(b):
        return False
    return all((x in "ويء") if y == "#" else x == y for x, y in zip(a, b))


def source_qac(path):
    m = collections.defaultdict(collections.Counter)
    for line in open(path, encoding="utf-8"):
        if not line.startswith("("):
            continue
        _, _, tag, feats = line.rstrip("\n").split("\t")
        f = dict(x.split(":", 1) for x in feats.split("|") if ":" in x)
        if "LEM" in f and "ROOT" in f:
            cls = "V" if tag == "V" else "N" if tag in ("N", "PN", "ADJ", "IMPN", "NUM", "LOC", "T") else "F"
            m[(norm(bw(f["LEM"])), cls)][dotted(bw(f["ROOT"]))] += 1
    return m


def source_arramooz(path):
    m = collections.defaultdict(collections.Counter)
    c = sqlite3.connect(path)
    for tab, cls in (("nouns", "N"), ("verbs", "V")):
        for voc, root in c.execute(f"select vocalized, root from {tab}"):
            root = (root or "").strip()
            if 2 <= len(root) <= 4:
                m[(norm(voc), cls)][dotted(root)] += 1
    return m


def source_lane(path):
    m = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"):
        cls = "V" if "verb" in r["file"] else "N"
        m[(norm(r["diac"]), cls)][dotted(r["root_lane"].replace(".", ""))] += 1
    return m


def key(lemma, pos_or_class, camel_root):
    """The table's key: the lemma's letters (no vowels), its class and CAMeL's root. Vowels are
    left out because the pipeline and the dictionary spell some lemmas differently (بَيْن /
    بَيْنَ); two lemmas with the same letters, class and root have the same full root."""
    cls = pos_or_class if pos_or_class in ("V", "N", "F") else pclass(pos_or_class)
    return (norm(re.sub("_(lane|arramooz|\\d+)$", "", lemma or "")), cls, camel_root)


def lemmas():
    """key → a vowelled lemma, for every dictionary lemma (CAMeL's database and the
    Lane/Arramooz database) whose root has a #."""
    from camel_tools.morphology.database import MorphologyDB
    from layer2.lane.lexicon_db import STEMS, lane_db
    out = {}
    for db in (MorphologyDB.builtin_db(), lane_db(stems=STEMS)):
        for stem, lst in db.stem_hash.items():
            for _, a in lst:
                root, pos = a.get("root", ""), a.get("pos", "")
                if "#" in root and pclass(pos) != "F":
                    out.setdefault(key(a.get("lex"), pos, root), re.sub("_(lane|arramooz|\\d+)$", "", a.get("lex", "")))
    return out


def written_hamza(lex, camel):
    """The root with ء wherever the lemma itself writes a hamza at a # radical (أَمِير:
    #.م.ر → ء.م.ر). Only hamza: a written و/ي/ا may stand for another radical (قال، ديار),
    so it is never read off the spelling. Returns the root with the other #s kept."""
    rad = camel.split(".")
    letters = norm(lex)
    if rad[0] == "#" and re.match("^أَ?[وي]ْ", lex or ""):
        # أَوْبَر, أَيْسَر: the hamza is the أَفْعَل prefix and the و / ي is ف
        letters = letters[1:]
    pat = "^.*?" + ".*?".join("([أإؤئءآ]|[اويى])?" if r == "#" else re.escape(r) for r in rad) + ".*$"
    m = re.match(pat, letters)
    if not m:
        return camel
    out, g = [], 0
    for r in rad:
        if r == "#":
            g += 1
            out.append("ء" if m.group(g) and m.group(g) in HAMZA else "#")
        else:
            out.append(r)
    return ".".join(out)


def lookup(src, lex, cls, camel):
    """The source's roots for a lemma that fit CAMeL's root: exact spelling first, then
    with hamza seats, ى/ي and ة/ه merged."""
    for f in (norm, loose):
        hits = collections.Counter()
        d = src if f is norm else LOOSE[id(src)]
        for r, n in d.get((f(lex), cls), {}).items():
            if fits(r, camel):
                hits[r] += n
        if hits:
            return sorted(hits)
    return []


LOOSE = {}


def main(qac_path, arramooz_path, out_path):
    srcs = {"qac": source_qac(qac_path), "arramooz": source_arramooz(arramooz_path),
            "lane": source_lane(HERE / "resources" / "lane_roots_original.tsv")}
    for s in srcs.values():
        lo = collections.defaultdict(collections.Counter)
        for (lem, cls), roots in s.items():
            lo[(loose(lem), cls)].update(roots)
        LOOSE[id(s)] = lo
    rows, st = [], collections.Counter()
    for (bare, cls, camel), lex in sorted(lemmas().items()):
        wh = written_hamza(lex, camel)
        found = {n: lookup(s, lex, cls, wh) for n, s in srcs.items()}   # sources must fit the written hamza
        single = {n: v[0] for n, v in found.items() if len(v) == 1}
        two = [n for n, v in found.items() if len(v) > 1]
        vals = set(single.values())
        if len(vals) == 1:
            full = vals.pop()
            status = "agreed" if len(single) > 1 else "one_source"
            if two:   # another source offers two roots, one of them this one
                status = status if all(full in found[n] for n in two) else "disputed"
        elif len(vals) > 1:
            full, status = "", "disputed"
        elif two:
            full, status = "", "two_lemmas"
        elif "#" not in wh:
            full, status = wh, "written_hamza"
        else:
            full, status = "", "unresolved"
        st[status] += 1
        rows.append({"lemma_letters": bare, "class": cls, "camel_root": camel, "lemma": lex, "full_root": full, "status": status,
                     "sources": "; ".join(f"{n}:{'/'.join(v)}" for n, v in found.items() if v),
                     "reference": ""})
    settled = {}
    with open(HERE / "resources" / "full_roots_settled.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            settled[key(r["lemma"], r["class"], r["camel_root"])] = r
    by_key = {(r["lemma_letters"], r["class"], r["camel_root"]): r for r in rows}
    for k, s in settled.items():
        r = by_key.get(k)
        if r is None:   # a lemma the dictionaries spell differently from the pipeline
            r = {"lemma_letters": k[0], "class": k[1], "camel_root": k[2], "lemma": s["lemma"], "sources": ""}
            rows.append(r)
        else:
            st[r["status"]] -= 1
        r.update(full_root=s["full_root"], status=s["status"], reference=s["reference"] + (" | " + s["note"] if s["note"] else ""))
        st[s["status"]] += 1
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "lemmas", dict(st))


if __name__ == "__main__":
    main(*sys.argv[1:4])

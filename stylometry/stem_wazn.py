"""The wazn of a word's stem, without its inflection.

`pattern` (features.core_pattern) is the wazn of the whole word without clitics,
so it keeps person, number and gender affixes: كَتَبْتُ, كَتَبُوا and كَتَبَ are three
awzan, يَكْتُبُ and نَكْتُبُ two. Here each analysed word is matched back to its CAMeL
reading (same pattern and lemma), and the wazn is taken from that reading's stem
(layer2.stem_pattern): كَتَبَ / كَتَبْتُ / كَتَبُوا → 1َ2َ3, يَكْتُبُ / نَكْتُبُ → 1ْ2ُ3,
قُلْتُ → 1ُ3. With TRADITIONAL (as in the program) the stem is weighed the grammarians' way
from 2a's full-root table (layer2.wazn): قالَ / قُلْتُ → فَعَل / فُل, يَقُول → فْعُل (the stem,
without the prefix), شَدَّ → فَعَل; a word whose root the table leaves open gets no wazn.
For nouns the feminine ending is kept as a mark (مُكاتَبَة, مُكاتَبات → مُ1ا2َ3ة), the
dual and sound plural endings go; broken plurals keep their own wazn (رِجال).

The test that led to it: reports/stem_wazn/report.md.
"""
import re


from layer2.stem_pattern import stem_pattern

MIN_LEMMAS = 5
# the ة written ت before a dual ending or a pronoun suffix: مَسْأَلَتِكَ، رِسالَتِهِ، ثَنِيَّتاهُ، اللُّغَتَيْنِ
FEM_T = re.compile("ت(ا|ي)?ن?(ي|ك|كما|كم|كن|ه|ها|هما|هم|هن|نا)?$")
TRADITIONAL = False
# with TRADITIONAL: write the imperfect with its prefix, always ي (يَقُول, نَقُول, أَقُول → يَفْعُل;
# يُكْرِم → يُفْعِل), as the grammarians do; without it يَفْعِل and يُفْعِل share the stem فْعِل
IMPERFECT_PREFIX = False
MARKS = re.compile(r"[ً-ْٰـ]")
_an = None


def analyzer():
    global _an
    if _an is None:
        from camel_tools.morphology.database import MorphologyDB
        from camel_tools.morphology.analyzer import Analyzer
        _an = Analyzer(MorphologyDB.builtin_db("calima-msa-r13"), backoff="NONE")
    return _an


_can = None
STEM_TAGS = ("PV", "IV", "CV", "NOUN", "ADJ", "ADV", "VERB", "PRON", "NUM", "FOREIGN", "ABBREV")


def classical_analyzer():
    """The pipeline's own dictionary (CAMeL + the Classical supplement + Lane/Arramooz), so
    the token's chosen reading, passives and variants included, can be found again."""
    global _can
    if _can is None:
        from camel_tools.morphology.analyzer import Analyzer
        from layer2.lane.lexicon_db import STEMS, lane_db
        from layer2.supplement import ClassicalAnalyzer
        _can = ClassicalAnalyzer(analyzer=Analyzer(lane_db(stems=STEMS), backoff="NONE"), mode="text")
    return _can


def same_vowels(a, b):
    """Two vowelled words are the same reading: final vowel, sukun, ٱ and the fatha before
    alif left aside."""
    def n(s):
        s = (s or "").replace("ٱ", "ا").replace("\u0652", "")
        s = re.sub("\u064e(?=[اى])", "", s)
        return re.sub("[\u064b-\u0650]+$", "", s)
    return n(a) == n(b)


def own_stem(a):
    """The reading's stem cut out of its own vowelled form by the affixes of its segmentation
    (the supplement's variants keep their base reading's `stem`; 8 Dec audit)."""
    segs = [s.rsplit("/", 1) for s in (a.get("bw") or "").split("+") if "/" in s]
    k = next((i for i, (_, tag) in enumerate(segs) if tag.split("_")[0] in STEM_TAGS), None)
    if k is None:
        return a.get("stem")
    txt = lambda ss: "".join(x for x, _ in ss if x != "(null)")
    pre, suf, d = txt(segs[:k]), txt(segs[k + 1:]), a.get("diac", "")
    if d.startswith(pre) and (not suf or d.endswith(suf)) and len(d) > len(pre) + len(suf):
        return d[len(pre):len(d) - len(suf)] if suf else d[len(pre):]
    return segs[k][0] if segs[k][0] != "(null)" else a.get("stem")


def imperfect_prefix(a):
    """يَ or يُ for an imperfect reading, by the vowel before its stem; "" for anything else."""
    if a.get("asp") != "i" or not a.get("pos", "").startswith("verb"):
        return ""
    segs = [s.rsplit("/", 1) for s in (a.get("bw") or "").split("+") if "/" in s]
    k = next((i for i, (_, tag) in enumerate(segs) if tag.split("_")[0] in STEM_TAGS), None)
    if k is None:
        return ""
    pre = "".join(x for x, _ in segs[:k] if x != "(null)")
    d = a.get("diac", "")
    # the reading's own vowel (a passive made by the supplement keeps its base's segmentation)
    src = d if MARKS.sub("", d).startswith(MARKS.sub("", pre)) else pre
    n = len(MARKS.sub("", pre))
    m = re.match("(?:[^\u064b-\u0652][\u064b-\u0652\u0670]*){%d}" % n, src) if n else None
    v = re.search("[\u064e\u064f\u0650]$", m.group()) if m else None
    return "ي" + v.group() if v else ""


def endless(p):
    """A pattern without its final short vowel or tanwin (chosen apart from the reading)."""
    return re.sub("[ًٌٍَُِْ]+$", "", p or "")


def dotted(root):
    """CAMeL writes some roots without dots (بعض for ب.ع.ض): add them for 3-4 letters."""
    if "." in (root or ""):
        return root
    if root and 3 <= len(root) <= 4 and re.fullmatch("[ء-ي]+", root):
        return ".".join(root)
    return ""


def stem_wazn_of(tok, cache):
    """Stem wazn for one analysed token, or None if no CAMeL reading matches.
    A reading matches on the pattern (without the final vowel) and the lemma; if
    none does, readings that match on the pattern alone are used when they all
    give the same stem wazn (CAMeL lists some readings under a wrong lemma, e.g.
    رَأَيْتُ under راوَنْد)."""
    # the part of speech too: رَدَّ is فَعَل as a verb and فَعْل as a noun, with the same vowels and lemma
    key = (tok["diac"], tok["lemma"], tok["pattern"], tok.get("root", ""), tok.get("pos", ""))
    if key in cache:
        return cache[key]
    lem = MARKS.sub("", tok["lemma"] or "")
    want = endless(tok["pattern"])
    last = max(m.start() for m in re.finditer(r"\d", tok["pattern"]))
    fem = "ة" in tok["pattern"][last + 1:] or "ات" in tok["pattern"][last + 1:]
    if TRADITIONAL and FEM_T.search(MARKS.sub("", tok["pattern"][last + 1:])) \
            and tok.get("pos", "").startswith(("noun", "adj")):
        fem = True      # ثَنِيَّتاهُ, مُصِيبَتِي: the ة written ت before a suffix

    def wazn(a):
        if TRADITIONAL:
            from layer2.wazn import weigh_reading
            # the token's own lemma first: CAMeL lists some readings under a wrong lemma
            # (رَأَى under راوَنْد)
            sp = None
            tries = [(a.get("lex", ""), a.get("root", ""))]
            if dotted(a.get("root", "")) == dotted(tok.get("root", "")):
                tries.insert(0, (tok["lemma"], tok.get("root", "")))    # same root, maybe a wrong lemma
            for lex, root in tries:
                sp = weigh_reading(a.get("stem", ""), lex, a.get("pos", ""), dotted(root),
                                   asp=a.get("asp", ""), vox=a.get("vox", ""), stem=True)
                if sp:
                    break
            if not sp or sp == "-":
                return None
            if fem and a.get("pos", "").startswith(("noun", "adj")):
                sp += "ة"
            return (imperfect_prefix(a) + sp) if IMPERFECT_PREFIX else sp
        sp = stem_pattern(a.get("stem", ""), dotted(a.get("root", "")) or dotted(tok.get("root", "")))
        if not sp or sp == "-":
            return None
        if fem and a.get("pos", "").startswith(("noun", "adj")):
            sp += "ة"
        return sp

    out = None
    if TRADITIONAL and tok.get("raw"):
        # the token's own reading, found by its vowels in the pipeline's dictionary
        cands = [a for a in classical_analyzer().analyze(MARKS.sub("", tok["raw"]))
                 if same_vowels(a.get("diac"), tok["diac"])]
        # the token's part of speech and lemma first (فَحَلَّهُ verb or noun, غَثٌّ / غَثَّ)
        # (then the longest stem: تُعْطِي, يَدْعُونِي are 3rd person more often than 2FS / 3MP)
        cands.sort(key=lambda a: (a.get("pos") != tok.get("pos"),
                                  MARKS.sub("", re.sub(r"_\d+$", "", a.get("lex", ""))) != lem,
                                  -len(own_stem(a) or "")))
        for a in cands:
            if True:
                w = wazn(dict(a, stem=own_stem(a)))
                if w:
                    cache[key] = w
                    return w
    for word in (tok["diac"], tok["raw"]):
        if not word:
            continue
        same = [a for a in analyzer().analyze(word) if endless(a.get("pattern", "")) == want]
        if TRADITIONAL:   # the longest stem first: تَغْلِي is 3FS (stem غْلِي) more often than 2FS (غْل + ِي)
            same.sort(key=lambda a: -len(a.get("stem", "")))
        exact = [w for w in (wazn(a) for a in same
                             if re.sub(r"_\d+$", "", MARKS.sub("", a.get("lex", ""))) == lem) if w]
        if exact:
            out = exact[0]
            break
        loose = {w for w in (wazn(a) for a in same) if w}
        if len(loose) == 1:
            out = loose.pop()
            break
    cache[key] = out
    return out

"""Turn analysed chunks into feature counts.

Each chunk becomes a dict of counters, one per feature family:
  surface   restored word forms (diacritics removed)
  lemma     lemmas (restored form when the word is unknown to the analyzer)
  function  closed-class lemmas (prepositions, particles, pronouns, conjunctions,
            ...) plus clitics read from the analysed pattern: PRC:و, PRC:ف,
            PRC:ب, PRC:ال ..., ENC:ه, ENC:هم ...
  pos       part-of-speech 1-, 2- and 3-grams
  pattern   morphological pattern (wazn) without clitics, e.g. 1َ2َّ3َ, 1ا2ِ3
  ptype     the same awzan counted over distinct lemmas: how many different
            lemmas of the chunk fall in each wazn. Divided by the total (as the
            methods do), it is each wazn's share of the chunk's vocabulary, so
            a few frequent lemmas (قال, كان) no longer dominate their wazn and
            overall richness is divided out. A lemma used in two awzan
            (يقول, قُل) counts once in each.
  char      character 3- and 4-grams within words of the restored text
  quoting   placeholders per chunk: <Q> <H> <M> <ISNAD> and *-BLOCK

Relative frequencies (per word, or per token for n-grams) are computed by
the methods, so the raw counts here stay reusable.
"""
import csv
import re
from collections import Counter
from pathlib import Path

MARKS = re.compile(r"[ً-ْٰـ]")
CLOSED_POS = {"prep", "conj", "conj_sub", "part", "part_neg", "part_verb", "part_det",
              "part_focus", "part_fut", "part_interrog", "part_restrict", "part_voc",
              "part_emphatic", "pron", "pron_dem", "pron_rel", "pron_interrog",
              "pron_exclam", "verb_pseudo", "adv_rel", "adv_interrog", "abbrev"}
PLACEHOLDERS = re.compile(r"<(Q|H|M|ISNAD|Q-BLOCK|H-BLOCK|M-BLOCK)>")
AR_WORD = re.compile(r"[ء-ي]+")


def bare(s):
    return MARKS.sub("", s)


def clitics(pattern):
    """'وَال1ا2ِ3ِ' -> ['PRC:و', 'PRC:ال']; '1َيْ3َهُ' -> ['ENC:ه']."""
    if not pattern or not re.search(r"\d", pattern):
        return []
    first = re.search(r"\d", pattern).start()
    last = max(m.start() for m in re.finditer(r"\d", pattern))
    pre, post = bare(pattern[:first]), bare(pattern[last + 1:])
    out = []
    # proclitics in order: conjunction, preposition/future, article
    for c in ("و", "ف"):
        if pre.startswith(c):
            out.append("PRC:" + c)
            pre = pre[1:]
    for c in ("ب", "ل", "ك", "س"):
        if pre.startswith(c) and not pre.startswith("ال"):
            out.append("PRC:" + c)
            pre = pre[1:]
    if pre.startswith("ال") or pre.startswith("ل") and out and out[-1] == "PRC:ل":
        out.append("PRC:ال")
    # enclitic pronouns. Final ي is left out: in patterns it is usually the
    # nisba ending (ال1َ2ْ3ِيّ) or a weak root letter, not the 1sg suffix.
    for e in ("هما", "هم", "هن", "كما", "كم", "كن", "نا", "ها", "ه", "ك"):
        if post.endswith(e):
            out.append("ENC:" + e)
            break
    return out


VOWELS = "[ًٌٍَُِْ]"               # short vowels, tanwīn, sukūn (not shadda)
ENCLITICS = ("هما", "هم", "هن", "كما", "كم", "كن", "نا", "ها", "ه", "ك")
# words CAMeL tags as adverbs that ṣarf treats as particles (الحروف لا توزن)
UNWEIGHED = {"رب", "ربما", "ثم", "اذ", "اذا", "اذن", "لما", "قط", "كلا", "لدى", "لدن", "منذ", "مذ"}


def core_pattern(pattern, root=""):
    """The word's wazn without its clitics, in CAMeL's notation (root slots as
    digits). Peels the proclitics (و/ف, ب/ك/ل, future سَ, the article) and the
    enclitic pronoun, and the final short vowel or tanwīn (case and mood are
    syntax, and model guesses); keeps the augment letters that belong to the
    wazn: مَ1ْ2ُو3 (مَفْعُول), أَ1ْ2َ3 (أَفْعَل), تَ1ْ2َ3 (تَفْعَل), اِسْتَ1ْ2َ3.
    Until 3 Dec 2026 the augments before the first root letter were cut too
    (مَفْعُول showed as فْعُول)."""
    if not pattern or not re.search(r"\d", pattern):
        return ""
    first = re.search(r"\d", pattern).start()
    last = max(m.start() for m in re.finditer(r"\d", pattern))
    pre, core, post = pattern[:first], pattern[first:last + 1], pattern[last + 1:]
    # a weak or hamza first radical is written as a letter just before the digits
    # (وَ2َ3 for وَعَد, أَ2َ3 for أَخَذ): it belongs to the core, not to the prefix
    slots = root.split(".") if "." in root else []
    if slots and slots[0] == "#":
        m = re.search(r"[ء-ي]" + VOWELS + "*ّ?" + VOWELS + "*$", pre)
        if m:
            pre, core = pre[:m.start()], pre[m.start():] + core
    pre = re.sub("^[وف]" + VOWELS + "?", "", pre)                  # conjunction
    pre = re.sub("^[بك]" + VOWELS + "?", "", pre)                  # preposition
    if re.match("^لِ", pre):                                       # لِ (+ article: لِل)
        pre = pre[2:]
        pre = re.sub("^ل(?=" + VOWELS + "|ّ|$)", "", pre) if not pre.startswith("ل" + "ِ") else pre
    pre = re.sub("^سَ(?=[يتنأ])", "", pre)                         # future
    article = bool(re.match("^[اٱ]ل", pre)) or pattern.startswith("لِل")
    pre = re.sub("^[اٱ]ل", "", pre)                                # article
    if article and not pre:                                      # sun letter: الشَّمْس
        core = re.sub("^1(" + VOWELS + "?)ّ", r"1\1", core)
    # enclitic pronoun, then the case / mood vowel
    for e in ENCLITICS:
        m = re.search("".join(ch + VOWELS + "*" for ch in e) + "$", post)
        if m and m.start() > 0 or m and not post[:m.start()].strip():
            post = post[:m.start()]
            break
    post = re.sub(VOWELS + "+$", "", post)
    return pre + core + post


def read_tokens(path):
    with open(path, encoding="utf-8") as f:
        return [r for r in csv.DictReader(f, delimiter="\t") if r["status"] != "not_word"]


def chunk_features(tokens, chunk_text=""):
    f = {k: Counter() for k in ("surface", "lemma", "function", "pos", "pattern", "ptype",
                                "char", "quoting")}
    pos_seq = []
    wazn_lemmas = set()
    for t in tokens:
        surf = bare(t["restored"])
        if not AR_WORD.fullmatch(surf or ""):
            continue
        f["surface"][surf] += 1
        lem = bare(t["lemma"]) if t["lemma"] else surf
        f["lemma"][lem] += 1
        pos = t["pos"] or "UNK"
        pos_seq.append(pos)
        if pos in CLOSED_POS:
            f["function"]["W:" + lem] += 1
        for c in clitics(t["pattern"]):
            f["function"][c] += 1
        cp = core_pattern(t["pattern"], t.get("root", ""))
        if cp and pos not in CLOSED_POS and lem not in UNWEIGHED:
            f["pattern"][pos[:4] + ":" + cp] += 1
            wazn_lemmas.add((pos[:4] + ":" + cp, lem))
        padded = f" {surf} "
        for n in (3, 4):
            for i in range(len(padded) - n + 1):
                f["char"][padded[i:i + n]] += 1
    for n in (1, 2, 3):
        for i in range(len(pos_seq) - n + 1):
            f["pos"][" ".join(pos_seq[i:i + n])] += 1
    for wazn, _ in wazn_lemmas:                # distinct lemmas per wazn
        f["ptype"][wazn] += 1
    for m in PLACEHOLDERS.finditer(chunk_text):
        f["quoting"][m.group(1)] += 1
    f["quoting"]["_words"] = sum(f["surface"].values())
    return f


def load_sample(data_dir, analyzed="analyzed", manifest="sample.tsv"):
    """Return (meta rows, feature dicts) for every analysed chunk."""
    root = Path(data_dir)
    rows = list(csv.DictReader(open(root / manifest, encoding="utf-8"), delimiter="\t"))
    metas, feats = [], []
    for r in rows:
        p = root / analyzed / f"{r['chunk_id']}.tsv"
        if not p.exists():
            continue
        text = (root / r["path"]).read_text(encoding="utf-8") if r.get("path") else ""
        metas.append(r)
        feats.append(chunk_features(read_tokens(p), text))
    return metas, feats

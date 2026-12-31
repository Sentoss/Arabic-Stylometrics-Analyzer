"""What is counted: five groups, the same in the tables, the full lists, the test of a comparison and «من الكاتب؟».

  function  particles, detached and attached pronouns, and the adverbs that work like them (ثم، ربما، هنا)
  pattern   awzān
  role      syntactic functions, of words and of attached pronouns; فاعل in its three forms
  frame     constructions: two neighbours (مبتدأ + خبر), and what a word is linked to (نعت لـ«فاعل»)
  content   vocabulary: nouns, verbs and adjectives

A word is in one of function and content, never in both; names are in neither. Until 0.4.0 there were seven
groups: particles were counted among the vocabulary as well, every link twice (by its distance too), and
sequences of parts of speech and MASAQ's roles repeated the functions."""
from collections import Counter

GROUPS = ("function", "pattern", "role", "frame", "content")
SIZES = {"function": 150, "pattern": 200, "role": 40, "frame": 350, "content": 300}      # in the lists: the commonest ones
# In the test and in «من الكاتب؟» fewer constructions and words, so that these, the weakest evidence of the five, do not
# outweigh the rest. Chosen on nine writers of the 3rd and 4th centuries and tried on nine others (29 Dec 2026).
TEST = {**SIZES, "frame": 100, "content": 100}
SPEC = list(TEST.items())
PARTICLE = "حرف لا محل له"           # counted as particles, not as a function; so are pairs that hold one
SUBJECT = "فاعل"
NOUN, ATTACHED, HIDDEN = "فاعل:ظاهر", "فاعل:متصل", "فاعل:مستتر"
# the functions an attached pronoun can have. «مجرور» is left out: in له and منه the whole word is already «جار ومجرور»
PRONOUN = {"فاعل", "نائب فاعل", "اسم فعل ناسخ", "مفعول به", "مفعول به أول", "مفعول به ثان", "مضاف إليه", "اسم حرف ناسخ"}
PARTS = ("verb", "noun", "adj")       # the vocabulary by part of speech, for its three lists
LISTED = 100                         # words in each of them
# كان and its sisters and the verbs of nearness, which Busemann's ratio leaves out wherever they stand: nearly always ناقصة
# (user, 31 Dec 2026), and the iʿrāb does not yet mark the few that are تامة. كرب is not here: in prose it is another verb
WEAK = ("كان", "صار", "أصبح", "أضحى", "أمسى", "ظل", "بات", "ليس", "زال", "دام", "برح", "فتئ", "انفك", "كاد", "أوشك", "عسى")
SMALL = ("adv", "interj")            # parts of speech that are neither particles nor vocabulary in the dictionary


def pronouns(w):
    """The functions of the pronouns attached to a word (رأيته: فاعل، مفعول به)."""
    return [x for x in (w.get("subj"), w.get("enc")) if x in PRONOUN]


def extra(words, segs):
    """What the five groups need beside the older counts. words: tokens after engine.known()."""
    from app.arabic import bare
    return {"attached": dict(Counter(x for s in segs for w in s for x in pronouns(w))),
            "small": dict(Counter("W:" + bare(t["lemma"]) for t in words if t["pos"] in SMALL and t["lemma"]))}


def parts(words):
    """The vocabulary («content») again, each word with its part of speech: {"verb:قال": 12}."""
    from app.arabic import bare
    return dict(Counter(f"{t['pos']}:{bare(t['lemma'])}" for t in words if t["lemma"] and t["pos"] in PARTS))


def grouped(f):
    """A passage's counts in the five groups, beside its older counts."""
    role, frame = Counter(), Counter()
    for k, n in f["nfunc"].items():
        if k.startswith("F:"):
            if k[2:] != PARTICLE:
                role[NOUN if k[2:] == SUBJECT else k[2:]] += n
        elif PARTICLE not in k.split(">"):
            frame[k] += n
    for k, n in f["attached"].items():
        role[ATTACHED if k == SUBJECT else k] += n
    if f["nlink"].get("hidden:yes"):
        role[HIDDEN] += f["nlink"]["hidden:yes"]
    for k, n in f["nlink"].items():
        if "→" in k:
            frame[k] += n
    function, content = Counter(f["function"]), Counter()
    function.update(f["small"])
    for k, n in f["content"].items():
        content[k.replace("ٱ", "ا")] += n              # ٱبن and ابن are one word for the reader
    kinds = Counter()
    for k, n in f["parts"].items():
        kinds[k.replace("ٱ", "ا")] += n
    return {**f, "function": function, "role": role, "frame": frame, "content": content, "parts": kinds}


def occurrences(segs):
    """Every occurrence of a function or a construction: (group, name, segment, places), for the examples."""
    from stylometry.irab_features import occurrences as older
    for fam, name, seg, pos in older(segs):
        if name.startswith("F:"):
            if name[2:] != PARTICLE:
                yield "role", NOUN if name[2:] == SUBJECT else name[2:], seg, pos
        elif name == "hidden:yes":
            yield "role", HIDDEN, seg, pos
        elif fam == "nfunc" and PARTICLE not in name.split(">") or fam == "nlink" and "→" in name:
            yield "frame", name, seg, pos
    for seg in segs:
        seg = [w for w in seg if "func" in w]
        for i, w in enumerate(seg):
            for x in pronouns(w):
                yield "role", ATTACHED if x == SUBJECT else x, seg, (i,)

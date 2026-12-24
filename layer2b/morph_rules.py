"""What layer 2a knows for certain, applied to layer 2b's answer (user, 24 Dec 2026).

2b chooses each word's function from context alone and sometimes contradicts the word itself:
verbs after a negation labelled like the particle (لم يكن → حرف لا محل له), verbs labelled with
their attached pronoun's function (رأيت → فاعل). The first was a fault in irab_v7's training
labels, corrected in make_dataset.py on 24 Dec; models trained after that need the rule less.
Rules, all on grammatical certainties:

  verb      2a reads the word as a verb and is sure of it (VERB_P) → فعل ماض / مضارع / أمر,
            by the reading's aspect
  hidden    a verb whose ending is its subject (كتبتُ، كتبوا، سألا، يكتبون) hides none;
            أكتب، نكتب، تكتب (أنت)، اكتب always hide it
            (not for a bare ـا or ـن: قد سلفا has ألف الإطلاق, اجعلن نون التوكيد; with a
            pronoun after them, سألاه, they can only be the subject)
  pronoun   an attached pronoun only on a word that ends like one (never on نهر، فدون)

A hint is a dict {pos, morph} per word; None (no hint) leaves the word as 2b had it, except for
the pronoun rule, which needs only the word.
"""
import re

TENSE = {"p": "فعل ماض", "i": "فعل مضارع", "c": "فعل أمر"}
VERBS = set(TENSE.values())
ROLE = {"i": "IV", "c": "CV"}                      # MASAQ's roles; it has none for the past
VERB_RELS = {"none", "عطف جملة"}
VERB_P = 0.9
PRONOUN = re.compile("(ه|ها|هما|هم|هن|ئذ|ك|كما|كم|كن|ي|نا|همو|كمو)$")


def parse(hint):
    """{pos, asp, per, gen, num, p} or None."""
    if not hint or not hint.get("morph"):
        return None
    v = (hint["morph"].split(",") + [""] * 6)[:6]
    return dict(pos=hint.get("pos", ""), asp=v[0], per=v[1], gen=v[2], num=v[3], enc=v[4],
                p=float(v[5]) if v[5] else 1.0)


def must_hide(m):
    """True: the subject is always hidden; False: never; None: depends on the sentence."""
    doubtful = m["num"] == "d" or (m["num"] == "p" and m["gen"] == "f")
    if doubtful and m["per"] != "1" and m["enc"] in ("0", "na", ""):
        return None
    if m["asp"] == "p":
        return None if m["per"] == "3" and m["num"] in ("s", "u", "-") else False
    if m["asp"] == "i":
        if m["per"] == "1":
            return True
        if m["num"] in ("p", "d"):
            return False
        if m["per"] == "2":
            return m["gen"] != "f"
        return None
    if m["asp"] == "c":
        return m["gen"] != "f" and m["num"] == "s"
    return None


def apply(word, hint, hidden_guess, verb_p=VERB_P):
    """Correct one word's 2b output in place. hidden_guess: 2b's own hidden-subject answer."""
    if "func" not in word:
        return word
    m = parse(hint)
    if m and m["pos"] == "verb" and m["asp"] in TENSE:
        if word["func"] not in VERBS and m["p"] >= verb_p:
            word["func"] = TENSE[m["asp"]]
            word["hidden"] = hidden_guess
            word["by_rule"] = True
            if m["asp"] in ROLE:
                word["role"] = ROLE[m["asp"]]
            if word["rel"] not in VERB_RELS:
                word["rel"], word["target"], word["target_word"] = "none", None, None
        if word["func"] in VERBS:
            h = must_hide(m)
            if h is not None and m["p"] >= verb_p:
                word["hidden"] = h
    if word.get("enc") and word.get("p2", "none") == "none" and word["enc"] != "مجرور" \
            and not PRONOUN.search(word["word"]):
        del word["enc"]
    return word

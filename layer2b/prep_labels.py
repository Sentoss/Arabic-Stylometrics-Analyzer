"""Labels for prepositional phrases (agreed with the user, 3–4 Dec 2026).

  separate preposition (في، إلى، على، من، عن…)   الوظيفة «حرف لا محل له», type «حرف جر»;
                                                 it keeps the link (تعلق) of the phrase:
                                                 «الجار والمجرور متعلقان بـ…»
  the noun after it                              «اسم مجرور»
  a word holding both (بالقلم، لهم، فيه، مِمّا)    «جار ومجرور», as before

The sources (QAC via MASAQ, the Alfiyya glosses) and models up to irab_v7 call all
of these «جار ومجرور». Which word is the preposition and which its noun is fixed by
the words themselves, so this is a renaming rule, not something to learn: it is
applied when the training data is built (make_dataset), to the model's output
(irab.py), to the annotation site's pre-fill and when reading tagged files.
"""
import re

OLD, PARTICLE, NOUN = "جار ومجرور", "حرف لا محل له", "اسم مجرور"
PREP_TYPE = "حرف جر"
# separate prepositions, for sources without particle types (Alfiyya, shawāhid)
PREPS = {"من", "الى", "إلى", "عن", "على", "في", "حتى", "مذ", "منذ", "رب", "خلا", "عدا", "حاشا"}
MARKS = re.compile("[ً-ْٰـ]")


def _none(v):
    return v in (None, "none", -1)


def _bare(word):
    w = MARKS.sub("", word or "")
    if len(w) > 2 and w[0] in "وف" and w[1:] in PREPS:
        w = w[1:]
    return w


def is_separate_prep(word, ptype=None, enc=None, p2=None):
    """A word that is only a preposition (no noun or pronoun attached)."""
    if not _none(enc) or not _none(p2):
        return False                                   # فيه، عليهم، مِمّا: both in one word
    if ptype == PREP_TYPE:
        return True
    return _none(ptype) and _bare(word) in PREPS       # untyped sources: by the word


def _attached_prep(word, ptype=None, enc=None, part=None):
    """A word holding a preposition and its مجرور (بالقلم، لهم، فيه)."""
    if part == "جر" or enc == "مجرور" or ptype == PREP_TYPE:
        return True
    w = _bare(word)
    if w[:1] in "وف" and len(w) > 2:
        w = w[1:]
    return _none(part) and _none(ptype) and w[:1] in "بلك" and len(w) > 2 and w not in PREPS


def relabel(words, func, ptype=None, enc=None, p2=None, part=None, drop_span=False):
    """New function list. drop_span: words after the مجرور still called «جار ومجرور»
    without a preposition of their own (the Alfiyya marks whole spans) become None
    (unlabelled), since their real function (مضاف إليه، صفة …) is not given."""
    n = len(func)
    col = lambda x: x if x is not None else [None] * n
    ptype, enc, p2, part = col(ptype), col(enc), col(p2), col(part)
    out = list(func)
    sep = [is_separate_prep(words[i], ptype[i], enc[i], p2[i]) for i in range(n)]
    for i in range(n):
        if sep[i] and func[i] == OLD:
            out[i] = PARTICLE
    for j in range(1, n):
        # the noun right after a separate preposition (whatever label the preposition
        # itself has: QAC leaves some unlabelled, or gives the زائدة من the noun's position)
        if func[j] == OLD and sep[j - 1] and not sep[j]:
            out[j] = NOUN
            k = j + 1
            while drop_span and k < n and func[k] == OLD and not sep[k] \
                    and not _attached_prep(words[k], ptype[k], enc[k], part[k]):
                out[k] = None
                k += 1
    return out


def relabel_tagged(seg):
    """The same, in place, on 2b's per-word output dicts (irab.py)."""
    words = [w.get("word") for w in seg]
    new = relabel(words, [w.get("func") for w in seg], [w.get("ptype") for w in seg],
                  [w.get("enc") for w in seg], [w.get("p2") for w in seg], [w.get("part") for w in seg])
    for w, f in zip(seg, new):
        if "func" in w:
            w["func"] = f
    return seg

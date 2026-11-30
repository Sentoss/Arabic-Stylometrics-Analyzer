"""QAC words with two stems (مِمّا = مِن + ما): the second part as a CAMeL enclitic value,
and the forms the project's grammarian chose not to use (review of 30 Nov 2026)."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (tag, lemma) of the second stem -> CAMeL enc0
SECOND = {("REL", "maA"): "mA_rel", ("REL", "man"): "man_rel", ("SUB", "maA"): "mA_sub",
          ("INTG", "maA"): "ma_interrog", ("INTG", "man"): "man_interrog", ("NEG", "laA"): "lA_neg",
          ("PRO", "laA"): "lA_proh", ("PREV", "maA"): "mA_kaffa", ("SUP", "maA"): "mA_zaid"}

# fused analyses left out (not used in writing, or QAC's split not accepted): first and second
# stem (tag, lemma). Words with these parts get no gold label in 2a and no type labels in 2b.
SKIPPED = {(("CONJ", ">am"), ("REL", "man")), (("CONJ", ">am"), ("REL", "maA")),
           (("SUB", ">an"), ("NEG", "lan")), (("N", "r~ub"), ("PREV", "maA")), (("T", "kul~amaA"), ("SUB", "maA")),
           (("N", "{bon"), ("N", ">um~")), (("P", "min"), ("PREV", "maA")), (("SUB", ">an"), ("COND", "law")),
           (("P", "min"), ("REL", "maA"), "مم")}
# the same, by place, where the written form is needed to tell (مِمَّ in 86:5, QAC: مِن + ما الموصولة)
SKIPPED_LOCS = {(86, 5, 3)}


def corrections():
    out = {}
    for line in open(HERE / "qac_corrections.tsv", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        loc, tag = line.split("\t")[:2]
        out[tuple(int(x) for x in loc.split(":"))] = tag
    return out


def correct(loc3, segs, fixes):
    """Apply corrections to one word's segments (dicts with 'tag')."""
    for i, s in enumerate(segs):
        t = fixes.get((*loc3, i + 1))
        if t:
            s["tag"] = t
    return segs


def second_part(stems, written=None, loc=None):
    """stems: [(tag, lemma), …] of one word -> CAMeL enc0 of the second part, 'skip', or None."""
    if len(stems) < 2:
        return None
    if loc in SKIPPED_LOCS:
        return "skip"
    first, second = stems[0], stems[1]
    key = (first, second)
    if key in SKIPPED or (written is not None and (first, second, written) in SKIPPED):
        return "skip"
    return SECOND.get(second)

"""Stylometric features from the layer-2b i'rab model's output (layer2b/irab.py).

Three families, counted per chunk from its .jsonl (one tagged segment per line):

  nfunc  the naḥw function of each word, and of each pair of neighbours
         ("فعل ماض>فاعل", "مبتدأ>خبر"): which constructions the author builds.
  nlink  the links: kind, direction and distance ("تعلق:-1", "نعت:+2-3"), what
         a link attaches to ("تعلق→فعل ماض", "تعلق→محذوف خبر"), and whether a
         verb's subject is hidden ("hidden:yes").
  nrole  MASAQ's i'rab roles, single and in neighbouring pairs.

Words, lemmas and particles are not used: the features describe construction.
Words the model is unsure of (function probability below MIN_P) are left out of
the function features, so guesses do not swamp them.
"""
import json
from collections import Counter

MIN_P = 0.5


def dist_bin(d):
    a = abs(d)
    b = "1" if a == 1 else "2-3" if a <= 3 else "4-7" if a <= 7 else "8+"
    return ("+" if d > 0 else "-") + b


def read_tagged(path):
    """Tagged segments; files from before 4 Dec 2026 get the preposition labels renamed
    (حرف لا محل له + اسم مجرور, layer2b/prep_labels.py; a no-op on newer files)."""
    from layer2b.prep_labels import relabel_tagged
    with open(path, encoding="utf-8") as f:
        return [relabel_tagged(json.loads(l)) for l in f if l.strip()]


def occurrences(segments, min_p=MIN_P):
    """Every feature occurrence as (family, feature, segment, word positions).
    irab_features counts these; the reports use the positions for examples."""
    for seg in segments:
        seg = [w for w in seg if "func" in w]
        funcs = [w["func"] if w.get("p_func", 1) >= min_p else None for w in seg]
        for i, w in enumerate(seg):
            f = funcs[i]
            if f:
                yield "nfunc", "F:" + f, seg, (i,)
                if i and funcs[i - 1]:
                    yield "nfunc", f"{funcs[i - 1]}>{f}", seg, (i - 1, i)
            yield "nrole", "R:" + w["role"], seg, (i,)
            if i:
                yield "nrole", f"{seg[i - 1]['role']}>{w['role']}", seg, (i - 1, i)
            if w["rel"] != "none" and w.get("target") is not None:
                t = w["target"]
                if isinstance(t, int):
                    pos = (i, t) if t < len(seg) else (i,)
                    yield "nlink", f"{w['rel']}:{dist_bin(t - i)}", seg, pos
                    tf = funcs[t] if t < len(funcs) else None
                    if tf:
                        yield "nlink", f"{w['rel']}→{tf}", seg, pos
                else:
                    yield "nlink", f"{w['rel']}→{t}", seg, (i,)
            if w.get("hidden") is not None:
                yield "nlink", "hidden:" + ("yes" if w["hidden"] else "no"), seg, (i,)


def irab_features(segments, min_p=MIN_P):
    out = {"nfunc": Counter(), "nlink": Counter(), "nrole": Counter()}
    for fam, name, _, _ in occurrences(segments, min_p):
        out[fam][name] += 1
    return out


# how a link is read aloud: نعت لـ…، تعلق بـ…، عطف على…
LINK_PREP = {"نعت": "لـ", "تعلق": "بـ", "عطف": "على ", "عطف جملة": "على ", "بدل": "من ",
             "عطف بيان": "لـ", "توكيد": "لـ", "حال": "من "}
DIST = {"1": "the word right {}", "2-3": "2–3 words {}", "4-7": "4–7 words {}", "8+": "8 or more words {}"}


def irab_readable(fam, name):
    """iʿrāb features the way a grammarian would read them."""
    if name.startswith(("F:", "R:")):
        return name[2:]
    if name == "hidden:yes":
        return "فعل فاعله ضمير مستتر"
    if name == "hidden:no":
        return "فعل فاعله ظاهر"
    if "→" in name:
        rel, tgt = name.split("→", 1)
        return f"{rel} {LINK_PREP.get(rel, '→ ')}«{tgt}»"
    if fam == "nlink" and ":" in name:
        rel, d = name.rsplit(":", 1)
        where = DIST[d[1:]].format("after" if d[0] == "+" else "before")
        return f"{rel}, linked to {where}"
    if ">" in name:
        return " + ".join(name.split(">"))
    return name

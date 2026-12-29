"""Quotations in the user's texts: Qur'an, hadith, proverbs, verse.

Found by comparing phrases with the fingerprints in app/quotes.bin (corpus/fingerprints.py), by
the rules of corpus/quotations.py. The quoted words go on counting as the author's: this only
says how much he quotes, and how. It reads the saved text, not the analysis.
"""
import re
from bisect import bisect_left
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from corpus.openiti import words_in
from corpus.quotations import H_N, Q_N, classify, fp, norm_word, shingles, tokenize

VERSION = 2                     # raise it when the rules change: the marks are made anew, in seconds
KINDS = ("Q", "H", "M", "V")
AR = re.compile("[ء-ي]+")
# four words of the Qur'an that are mostly these («في شيء إلا أن», «لا إله إلا الله») are common speech
PLAIN = frozenset(norm_word(w) for w in """الله لله بالله إله من في على إلى عن أن إن إلا لا ما لم لن قد هو هي هم أنت أنا نحن هذا هذه
ذلك تلك الذي التي الذين كان كانوا كنت يكون كل شيء شاء بعد قبل حتى ثم أو أم بل يا أيها له لها لهم لك لي لكم لنا به بها بهم فيه فيها فيهم منه منها منهم
عليه عليها عليهم إليه إليها إليهم عنه عنها عنهم ولا وما ولم ولن وهو وهي وهم ومن وفي وعلى وإن وأن وكان فلا فما فلم فإن فهو كما إذا إذ لو قال وقال يقول الناس ومنهم
ومنها منكم عليكم إليكم بين يوم غير وغير ليس أين كيف هل ألا إنما إنه إنها أنه أنها إني أني إنا أنا به وله ولهم فمن فإذا وإذا ولو مثل""".split())


class Prints:
    """A set of fingerprints in 8 bytes each (a Python set takes about 70)."""

    def __init__(self, a):
        from array import array
        self.a = array("Q", a.tobytes())

    def __contains__(self, x):
        i = bisect_left(self.a, x)
        return i < len(self.a) and self.a[i] == x


@lru_cache(1)
def prints():
    from corpus.fingerprints import unpack
    return [Prints(a) for a in unpack((Path(__file__).parent / "quotes.bin").read_bytes())]


def spans(toks):
    """[(kind, first word, last word + 1)] of one paragraph, as in corpus/quotations.py."""
    quran, hadith, whole, first = prints()
    ws = [t[0] for t in toks if t[3]]
    lab = [None] * len(ws)

    def put(kind, i, n):
        for k in range(i, i + n):
            lab[k] = lab[k] or kind
    for i, g in shingles(ws, Q_N):
        if fp(g) in quran:
            put("Q", i, Q_N)
    for i, g in shingles(ws, H_N):
        if fp(g) in hadith:
            put("H", i, H_N)
    for i, g in shingles(ws, 2):
        if fp(g) in first:
            for n in range(min(10, len(ws) - i), 2, -1):
                if fp(" ".join(ws[i:i + n])) in whole:
                    put("M", i, n)
                    break
    out, k = [], 0
    while k < len(lab):
        if lab[k] is None:
            k += 1
            continue
        kind, a = lab[k], k
        while k < len(lab) and (lab[k] == kind or lab[k] is None and k + 1 < len(lab) and lab[k + 1] == kind):
            k += 1
        out.append((kind, a, k))
    least = {"Q": Q_N, "H": H_N + 1, "M": 3}
    return [s for s in out if s[2] - s[1] >= least[s[0]]
            and not (s[0] == "Q" and s[2] - s[1] <= 5 and sum(w not in PLAIN for w in ws[s[1]:s[2]]) < 2)]


def find(parts):
    """The quotations of a passage: [(kind, block?, part, from char, to char, words)]. block (long, or
    alone in its sentence) is saved and shown nowhere: it follows the punctuation, and does not say
    whether the writer gives the words as another's (user, 27 Dec 2026)."""
    out = []
    for k, (_, text) in enumerate(parts):
        toks = tokenize(text)
        at = [t for t in toks if t[3]]
        for s in spans(toks):
            out.append((s[0], classify(s, toks) == "block", k, at[s[1]][1], at[s[2] - 1][2], s[2] - s[1]))
    return out


def of_passage(lib, book, n):
    """A passage's quotations, from the library when they were found before."""
    from app.library import pack, unpack
    r = lib.q("select quotes, text from passages where book=? and n=?", book, n)
    if not r:
        return []
    old = unpack(r[0]["quotes"])
    if old and old[0] == VERSION:
        return old[1]
    found = find(unpack(r[0]["text"]))
    # not when the book got another text meanwhile: these are not its quotations
    lib.run("update passages set quotes=? where book=? and n=? and text=?", pack((VERSION, found)), book, n, r[0]["text"])
    return found


def fill(lib):
    """In the background, for the books of the library that were never looked at."""
    for r in lib.q("select book, n from passages where quotes is null"):
        of_passage(lib, r["book"], r["n"])


def measure(lib, books, examples=2):
    """How much these books quote. {kind: {n, words, per_1000, share, books, examples}}, with
    "words" (the prose) and "verse_known" (books whose verse lines were saved, or only counted)."""
    from app.library import unpack
    info = {b["id"]: b for b in lib.books() if b["id"] in set(books)}
    n = {k: {"n": 0, "words": 0, "books": set(), "examples": []} for k in KINDS}
    total = 0
    verse = {"words": 0, "lines": 0, "saved": 0, "counted_only": 0, "in_text": 0}
    pool = defaultdict(list)
    for b in info.values():
        total += b["words"]
        saved = b["verse_saved"]
        kept = any(unpack(r["verse"]) for r in lib.q("select verse from passages where book=?", b["id"]))
        inside = lib.count_verses(b["genre"], b["verses"]) and not kept      # the genre may have been changed since
        verse["in_text" if inside else "saved" if saved else "counted_only"] += 1
        lines = 0 if inside else b["left_out"].get("verses", 0)
        for r in lib.q("select n, verse from passages where book=? order by n", b["id"]):
            for q in of_passage(lib, b["id"], r["n"]):
                c = n[q[0]]
                c["n"] += 1
                c["words"] += q[5]
                c["books"].add(b["id"])
                pool[q[0]].append((b["id"], r["n"], q))
            if saved and not inside:
                for v in unpack(r["verse"]) or []:
                    verse["words"] += len(words_in(v[2]))
                    pool["V"].append((b["id"], r["n"], v))
        if lines:
            n["V"]["n"] += lines
            n["V"]["books"].add(b["id"])
    for k in KINDS:
        c = n[k]
        c["per_1000"] = 1000 * c["n"] / total if total else 0
        c["share"] = c["words"] / total if total else 0
        c["books"] = len(c["books"])
        p = pool[k]
        want = examples if k == "V" else examples and max(2, examples)
        for i in range(min(want, len(p))):                 # spread over the books, always the same ones
            b, m, q = p[(2 * i + 1) * len(p) // (2 * want) if len(p) > want else i]
            title = info[b]["title"]
            if k == "V":
                c["examples"].append({"title": title, "page": q[1], "words": [(q[2], True)]})
            else:
                parts = lib.text(b, m) or []
                if q[2] >= len(parts) or q[4] > len(parts[q[2]][1]):      # the book got another text, or was deleted, meanwhile
                    continue
                page, text = parts[q[2]]
                c["examples"].append({"title": title, "page": page, "words": around(text, q[3], q[4])})
    if not verse["counted_only"]:
        n["V"]["words"] = verse["words"]
        n["V"]["share"] = verse["words"] / (total + verse["words"]) if total else 0
    else:
        n["V"]["share"] = None
    return {"words": total, "kinds": n, "verse": verse, "of": len(info)}


def around(text, a, b, before=5, after=4):
    """The quotation with a few words on either side; a long one is cut in the middle."""
    left, right = text[:a].split()[-before:], text[b:].split()[:after]
    q = text[a:b].split()
    if len(q) > 22:
        q = q[:13] + ["…"] + q[-6:]
    return ([(" ".join(left), False)] if left else []) + [(" ".join(q), True)] + ([(" ".join(right), False)] if right else [])

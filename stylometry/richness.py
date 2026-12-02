"""Vocabulary richness, counted on lemmas (layer 2a) or on word forms.

Plain type/token ratios fall as a text grows, so every measure here is either
length-independent or taken on equal-length pieces:

  mattr   moving-average type/token ratio: the share of different words in a
          window of W running words (default 500), averaged over every window
  mtld    measure of textual lexical diversity (McCarthy & Jarvis 2010): the
          average length of a stretch of text before its type/token ratio
          falls to 0.72; higher = the vocabulary renews itself for longer
  yule_k  Yule's K: how concentrated the text is on its frequent words
          (lower = richer); stable with length
  hapax   share of the words of a 1,500-word piece that occur only once in it

Computed per chunk, each cut to its first 1,500 words of every unit (shorter chunks
are skipped), so authors and works are compared on equal-length pieces. Units:
  lemma        the lemma 2a chose (قال، يقول، قلت = one word)
  lemma_nn     the same without proper names (noun_prop), which would otherwise
               make a historian look rich
  form         the word as written, without diacritics (و/ب/ال attached count)
"""
from collections import Counter

import numpy as np

from stylometry.features import read_tokens, bare, AR_WORD

PIECE = 1500
TTR_LIMIT = 0.72


def units(tokens):
    lem, lem_nn, form = [], [], []
    for t in tokens:
        surf = bare(t["restored"])
        if not AR_WORD.fullmatch(surf or ""):
            continue
        l = bare(t["lemma"]) if t["lemma"] else surf
        lem.append(l)
        form.append(surf)
        if t["pos"] != "noun_prop":
            lem_nn.append(l)
    return {"lemma": lem, "lemma_nn": lem_nn, "form": form}


def mattr(seq, w=500):
    if len(seq) < w:
        return float("nan")
    c = Counter(seq[:w])
    vals = [len(c)]
    for i in range(w, len(seq)):
        c[seq[i]] += 1
        old = seq[i - w]
        c[old] -= 1
        if not c[old]:
            del c[old]
        vals.append(len(c))
    return float(np.mean(vals)) / w


def _mtld_pass(seq):
    factors, types, n = 0.0, set(), 0
    for x in seq:
        n += 1
        types.add(x)
        if len(types) / n <= TTR_LIMIT:
            factors += 1
            types, n = set(), 0
    if n:
        ttr = len(types) / n
        factors += (1 - ttr) / (1 - TTR_LIMIT)
    return len(seq) / factors if factors else float("nan")


def mtld(seq):
    return (_mtld_pass(seq) + _mtld_pass(seq[::-1])) / 2


def yule_k(seq):
    n = len(seq)
    freq = Counter(Counter(seq).values())
    s2 = sum(m * m * v for m, v in freq.items())
    return 1e4 * (s2 - n) / (n * n)


def hapax(seq):
    c = Counter(seq)
    return sum(1 for v in c.values() if v == 1) / len(seq)


MEASURES = {"mattr": mattr, "mtld": mtld, "yule_k": yule_k, "hapax": hapax}


def chunk_richness(path, piece=PIECE):
    """{unit: {measure: value}} for one analysed chunk, or None if too short."""
    u = units(read_tokens(path))
    if min(len(s) for s in u.values()) < piece:
        return None
    return {name: {m: f(seq[:piece]) for m, f in MEASURES.items()} for name, seq in u.items()}

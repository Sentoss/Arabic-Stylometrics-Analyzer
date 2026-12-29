"""How long the sentences of a passage are, by the text's own punctuation and paragraphs. This is the author's
habit in a modern book, and the editor's in a classical one."""
import re

LETTER = re.compile("[ء-ي]")
STOP = ".؟!?…"
GOES_ON = "،؛:,;"                # a paragraph that ends so («قال:») is carried on by the next
CLOSING = re.compile(r"[\s»«\"”“'’)\]}﴾﴿*\u200e\u200f]+$")
CUT = 500                       # words: a paragraph as long as this may have been cut in the middle (corpus/paragraphs.py)


def ends(parts):
    """For each paragraph of a passage: does a sentence end with it? Not in a text whose paragraphs mostly end
    without a mark: its lines are not paragraphs (a file broken into short lines), or it has no punctuation."""
    last = [CLOSING.sub("", t)[-1:] for _, t in parts]
    marked = sum(x in STOP for x in last if x)
    bare = sum(x not in STOP + GOES_ON for x in last if x)
    if marked < bare:
        return [False] * len(parts)
    return [x not in GOES_ON and len(t.split()) < CUT for x, (_, t) in zip(last, parts)]


def lengths(tokens, parts):
    """The words of every sentence. parts: the passage's paragraphs, [(page, text)]."""
    size = [len(LETTER.findall(t)) for _, t in parts]
    seen = [len(LETTER.findall(t["raw"])) for t in tokens]
    stop = ends(parts) if sum(size) == sum(seen) else [False] * len(parts)
    out, n, k, at, need = [], 0, 0, 0, size[0] if size else 0
    for t, letters in zip(tokens, seen):
        while letters and k + 1 < len(parts) and at >= need:       # this word begins a new paragraph
            if stop[k] and n:
                out.append(n)
                n = 0
            k += 1
            need += size[k]
        at += letters
        if t["status"] != "not_word":
            n += 1
        elif t["raw"] in ".؟!?" and n:
            out.append(n)
            n = 0
    if n and stop and stop[-1]:
        out.append(n)
    return out

"""Dividing long paragraphs, for files that have few paragraph breaks. Used by app/library.py."""
import re

SENT_END = re.compile(r"(?<=[.؟!؛:])\s+")


def _sentences(text, limit):
    for sent in SENT_END.split(text):
        words = sent.split()
        if len(words) <= 2 * limit:
            yield sent
        else:
            for i in range(0, len(words), limit):
                yield " ".join(words[i:i + limit])


def split_long(paras, limit):
    """Some files have few paragraph breaks (al-Basa'ir is nearly one
    paragraph). Split any prose paragraph over `limit` words at sentence
    punctuation, or at the word limit if there is none. A sentence is
    whole up to twice the limit; a longer one (a scan without full stops)
    is cut at the limit."""
    for p in paras:
        words = p["text"].split()
        if p["type"] != "prose" or len(words) <= limit:
            yield p
            continue
        piece = []
        for sent in _sentences(p["text"], limit):
            piece.append(sent)
            if len(" ".join(piece).split()) >= limit:
                yield {**p, "text": " ".join(piece)}
                piece = []
        rest = " ".join(piece).split()
        for i in range(0, len(rest), limit):
            yield {**p, "text": " ".join(rest[i:i + limit])}

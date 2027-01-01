"""Plays: is one in verse or in prose, and what in it is not the characters' speech.

Who speaks («زينب:») and the stage directions («(تدخل زينب)») are left out of the counts and kept in their place, as
quoted verse is in prose. Hindawi's EPUB files mark both, and app/readers.py takes them from there. In other files
they are known by their look (staged): a name by its colon and by coming again and again, a direction by its brackets
and its place. Tried on the plain text of four of Shawqi's plays against those marks (1 Jan 2027): of the words of the
names it finds 92 in 100, of the directions 78 (the rest have no brackets), and 99.6 of the speech stays; 98 to 99 of
what it takes out is no speech. It is
done only in books whose genre is a play: in others it would take «قال:» for a speaker.

Verse or prose is asked only when a file's tags say «مسرحية» alone. In a file that does not mark its verse, the play
is judged as a whole, by its rhyme: how often a short line ends with the letter (الروي) of one of the two short lines
before it. Tried on 24 plays of Hindawi's (31 Dec 2026): 0.14 to 0.19 in those in prose; 0.30 to 0.51 in Shawqi's
seven in verse and in those that mix the two."""
import re
from collections import Counter

from app.arabic import bare
from corpus.openiti import words_in

PLAY = "مسرحية"                 # what a file's tags may say
VERSE, PROSE = "مسرحية شعرية", "مسرحية نثرية"
RHYMED = 0.25
FEWEST = 30                    # short lines; with fewer there is nothing to judge by


def rhyme(text):
    """The letter the line rhymes on: its last, but for a vowel or ha that may follow (العهدِ، عهدي، عهده)."""
    w = re.sub("[^ء-ي ]", "", bare(text)).split()
    return re.sub("(?<=..)[اهيىةو]$", "", w[-1])[-1:] if w else ""


def kind(paras):
    texts = [p["text"] for p in paras if p["type"] != "heading" and not p.get("aside")]
    if any("label" in p for p in paras):                # the file says what is verse
        return VERSE if 2 * sum(p["type"] == "poetry" for p in paras) > len(texts) / 2 else PROSE
    ends = [rhyme(t) for t in texts if 3 <= len(words_in(t)) <= 14]
    if len(ends) < FEWEST:
        return PROSE
    same = sum(ends[i] in ends[max(0, i - 2):i] for i in range(1, len(ends)))
    return VERSE if same / (len(ends) - 1) >= RHYMED else PROSE


NAMED = re.compile(r"(\W*([^:؟!.…]{1,60}?)\s*(?:\([^()]*\)\s*)?:)\s*(.*)", re.S)          # زينب: …، زينب (ضاحكة): …
DIRECTION = re.compile(r"(?:\s*\([^()]*\)[\s.:،]*)+")
AGAIN = 3                      # a name that opens fewer speeches than this is taken for speech («قولي له:»)


def _name(text):
    m = NAMED.fullmatch(text)
    return m and len(words_in(m[2])) in range(1, 6) and (bare(re.sub(r"\([^()]*\)", "", m[2])).strip(" «»\"-–،"), m[1].strip(), m[3].strip())


def _apart(text):
    """A paragraph of speech → [(is it a direction, text)]. A direction stands at its beginning or end or between two
    sentences; what is in brackets inside a sentence is the writer's own («أنعم (منازِ) مساء»)."""
    out, at = [], 0
    for m in DIRECTION.finditer(text):
        before, after = text[:m.start()].rstrip(), text[m.end():]
        if after[:1] in ("؟", "!"):
            continue
        ends, goes_on = not before or before[-1] in ".؟!…:»", bool(words_in(after))
        if len(words_in(m[0])) < 2 and goes_on and (not before or before[-1] == ":"):
            continue
        if not goes_on or ends or m[0].count("(") > 1:
            out += [(False, text[at:m.start()].strip()), (True, m[0].strip())]
            at = m.end()
    return [x for x in [*out, (False, text[at:].strip())] if words_in(x[1])]


def staged(paras):
    """The paragraphs of a play, with what is not speech set apart: {"type": "aside", "of": "name" | "direction"}."""
    if any(p["type"] == "aside" for p in paras):       # it was done before, and this is the saved text
        return paras
    out, marked = [], any("label" in p for p in paras)
    found = {} if marked else {i: n for i, p in enumerate(paras) if p["type"] != "heading" and (n := _name(p["text"]))}
    often = Counter(n[0] for n in found.values())
    aside = lambda p, of, text: out.append({"type": "aside", "of": of, "page": p["page"], "text": text})
    for i, p in enumerate(paras):
        if p["type"] == "heading":
            out.append(p)
        elif p.get("aside") or marked and p["type"] == "prose" and "label" not in p and DIRECTION.fullmatch(p["text"]):
            aside(p, "direction", p["text"])
        else:
            label, said = (p.get("label"), p["text"]) if marked else found[i][1:] if i in found and often[found[i][0]] >= AGAIN else (None, p["text"])
            if label:
                aside(p, "name", label)
                said = said.removeprefix(label).strip()
            for is_direction, t in [(False, said)] if marked else _apart(said):
                if is_direction:
                    aside(p, "direction", t)
                elif t:
                    out.append({"type": p["type"], "page": p["page"], "text": t})
    return out

"""Is a play in verse or in prose?

Its lines cannot be told one by one: in a printed play a line is a whole bayt, a hemistich or a few words that the next
speaker completes, with names and stage directions between. So the play is judged as a whole, by its rhyme: how often a
short line ends with the letter (الروي) of one of the two short lines before it. Tried on 24 plays of Hindawi's (31 Dec
2026): 0.14 to 0.19 in those in prose; 0.30 to 0.51 in Shawqi's eight in verse and in those that mix the two."""
import re

from app.arabic import bare
from corpus.openiti import words_in

PLAY = "مسرحية"                 # the one genre there was until 0.5.0; still in files' tags and in other libraries
VERSE, PROSE = "مسرحية شعرية", "مسرحية نثرية"
RHYMED = 0.25
FEWEST = 30                    # short lines; with fewer there is nothing to judge by


def rhyme(text):
    """The letter the line rhymes on: its last, but for a vowel or ha that may follow (العهدِ، عهدي، عهده)."""
    w = re.sub("[^ء-ي ]", "", bare(text)).split()
    return re.sub("(?<=..)[اهيىةو]$", "", w[-1])[-1:] if w else ""


def kind(texts):
    ends = [rhyme(t) for t in texts if 3 <= len(words_in(t)) <= 14]
    if len(ends) < FEWEST:
        return PROSE
    same = sum(ends[i] in ends[max(0, i - 2):i] for i in range(1, len(ends)))
    return VERSE if same / (len(ends) - 1) >= RHYMED else PROSE

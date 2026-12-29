# From seven kinds of features to five (version 0.5.0)

Until 0.4.0 a comparison was tested on seven kinds of features. Some repeated each other: particles were counted among the lemmas as well, every link twice (by what it attaches to and by its distance), and MASAQ's roles were the functions under another scheme. Functions were counted for whole words only, so that the هاء of رأيته was no مفعول به.

**The five kinds:** particles and pronouns; awzān; syntactic functions, of words and attached pronouns; constructions; vocabulary (nouns, verbs, adjectives). They are the same in the tables, the test and the attribution ([`app/scheme.py`](../../app/scheme.py)). Sequences of parts of speech, MASAQ's roles, the distance of links and proper names are no longer used.

## What it costs
Share of passages given to the right writer, each book hidden in turn, both sides weighing the same; the mean over pairs of writers. "As first agreed" takes the 350 commonest constructions and 300 commonest words; "as released" takes 100 of each.

| | Pairs | Seven kinds | Five, as first agreed | Five, as released | As released, with parts of speech |
|---|---|---|---|---|---|
| Classical writers, half A | 36 | 68.7 | 66.7 | 68.6 | |
| Classical writers, half B | 35 | 69.4 | 67.8 | 68.2 | |
| Modern novels | 45 | 96.0 | 94.6 | 95.1 | 95.3 |
| Modern essays and thought | 15 | 95.4 | 95.9 | 96.0 | 95.1 |

- **The five kinds were agreed on before any figure was seen,** to end the repetition and to test what the reader is shown.
- **The number of constructions and words was then chosen on half A** of 18 classical writers, among 13 settings. Half B, used once, shows a smaller gain: 68.2 against 67.8. al-Jāḥiẓ against al-Tawḥīdī was left out of the choice, but its figure had been seen.
- **The modern writers were a check fixed beforehand** ([plan](plan-modern.md)): keep the scheme if it loses no more than 2 points. It loses 0.6 over the 60 pairs (standard error 0.5). 57 books by 16 writers, all but Maḥfūẓ from OpenITI's Hindawi texts, at most 15 passages a book. Most of the loss is in pairs with Haykal, who has two books here.
- **On all 152 classical pairs** the scheme as first agreed lost 1.6 points. Taking MASAQ's roles out of the old scheme cost nothing (+0.2); taking parts of speech out cost 0.6, so these do hold something that the other kinds lack.
- Pairs that share a writer are not independent, so the standard errors are too small.

Single comparisons can move more than the mean: al-Jāḥiẓ and al-Tawḥīdī went from 87.4% to 83.5% (10 of 10 books both times). Attribution did not change to speak of ([report](../attribution/report.md)).

Figures of every pair: [`classical-pairs.json`](classical-pairs.json), [`classical-halves.json`](classical-halves.json), [`modern-pairs.json`](modern-pairs.json).

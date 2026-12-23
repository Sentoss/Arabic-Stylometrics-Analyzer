# Awzan without inflection: the stem's wazn (23 Dec 2026)

`pattern` (`features.core_pattern`) is the wazn of the whole word without its clitics, so it keeps person, number and gender affixes (كَتَبْتُ، كَتَبُوا، كَتَبَ are three awzan; يَكْتُبُ، نَكْتُبُ two). Here each analysed word is matched back to its CAMeL reading (same pattern without the final vowel, same lemma; pattern alone when every such reading gives the same answer) and the wazn is taken from that reading's **stem** (`layer2/stem_pattern.py`): كَتَبَ / كَتَبْتُ / كَتَبُوا → 1َ2َ3; يَكْتُبُ / نَكْتُبُ → 1ْ2ُ3; قُلْتُ → 1ُ3 (hollow verbs keep CAMeL's surface form until 2a's full-root table). Nouns keep the feminine ending as a mark (مُكاتَبَة، مُكاتَبات → مُ1ا2َ3ة); dual and sound plural endings go; broken plurals keep their own wazn. Proper nouns and الله are left out. Script: `stylometry/stem_wazn.py`.

Coverage (benchmark): 2,477,679 words with a wazn, 54,662 (2.2%) without a matching CAMeL reading (mostly rare names and Lane/Arramooz words), left out of the stem families. 3,328 stem awzan, 866 with ≥ 5 distinct lemmas (only these count in the "over lemmas" version).

Families: **pattern** (current, per word); **stem wazn** per word; **stem wazn over lemmas** (each wazn's share of the chunk's distinct lemma–wazn pairs, awzan with ≥ 5 lemmas only: the fairer version of the 7 Dec test); **old awzan over lemmas** (the 7 Dec `ptype`).

Old corpus (isnads removed) and analyses from before 3960e17: provisional, like all layer-3 results until the rerun.

## Attribution (19 authors, 1,664 chunks, leave-one-book-out over 67 books)

| features | logistic regression: chunks / books | Cosine Delta: chunks / books |
|---|---|---|
| lemmas (300) | 38.7% / 35 | 34.0% / 32 |
| pattern per word (200) | 32.2% / 32 | 27.3% / 30 |
| stem wazn per word (200) | 29.9% / 28 | 29.8% / 30 |
| stem wazn over lemmas (200) | 26.1% / 25 | 29.0% / 33 |
| old awzan over lemmas (200) | 26.3% / 28 | 27.8% / 23 |
| lemmas + pattern | 39.4% / 35 | 32.6% / 33 |
| lemmas + stem wazn | 40.4% / 36 | 34.3% / 34 |
| lemmas + stem wazn over lemmas | 40.6% / 35 | 34.5% / 33 |
| combined, pattern | 44.0% / 38 | 33.7% / 30 |
| combined, stem wazn | 44.5% / 40 | 34.0% / 31 |
| combined, stem wazn over lemmas | 43.9% / 36 | 34.9% / 34 |

Paired over the same chunks, logistic regression (exact McNemar):

| change | only right before / after | p | books gained / lost |
|---|---|---|---|
| pattern per word (200) → stem wazn per word (200) | 127 / 88 | 0.0094 | 0 / 4 |
| pattern per word (200) → stem wazn over lemmas (200) | 234 / 133 | 1.5e-07 | 3 / 10 |
| old awzan over lemmas (200) → stem wazn over lemmas (200) | 138 / 135 | 0.9 | 3 / 6 |
| lemmas (300) → lemmas + stem wazn | 55 / 83 | 0.021 | 2 / 1 |
| lemmas (300) → lemmas + stem wazn over lemmas | 62 / 93 | 0.016 | 1 / 1 |
| lemmas + pattern → lemmas + stem wazn | 42 / 59 | 0.11 | 1 / 0 |
| lemmas + pattern → lemmas + stem wazn over lemmas | 70 / 90 | 0.13 | 2 / 2 |
| combined, pattern → combined, stem wazn | 27 / 36 | 0.31 | 2 / 0 |
| combined, pattern → combined, stem wazn over lemmas | 47 / 46 | 1 | 1 / 3 |

## Two-way comparisons (held-out balanced accuracy, logistic regression / Cosine Delta)

| pair | pattern | stem wazn | stem wazn over lemmas | lemmas + pattern | lemmas + stem wazn | lemmas + stem wazn over lemmas |
|---|---|---|---|---|---|---|
| al-Jāḥiẓ vs al-Tawḥīdī | 76.4% / 80.6% | 75.6% / 77.6% | 69.7% / 76.5% | 83.2% / 85.9% | 82.1% / 86.1% | 79.9% / 86.8% |
| al-Kāmil vs ʿUyūn | 98.0% / 96.7% | 95.2% / 94.0% | 89.2% / 88.2% | 100.0% / 97.2% | 99.3% / 96.4% | 100.0% / 97.2% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | 89.4% / 90.0% | 87.8% / 88.9% | 86.7% / 90.9% | 92.7% / 91.6% | 93.5% / 90.8% | 92.7% / 93.2% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | 87.0% / 78.7% | 82.4% / 78.4% | 79.0% / 80.1% | 86.4% / 83.7% | 86.1% / 84.0% | 86.7% / 84.8% |

## al-Jāḥiẓ (A) vs al-Tawḥīdī (B): stem awzan over lemmas that separate them most

| wazn | d | A ‰ | B ‰ |
|---|---|---|---|
| فِعّ (فعل) | -0.73 | 2.7 | 4.4 |
| فَعاء (اسم) | -0.62 | 3.1 | 4.6 |
| فاعِية (اسم) | -0.6 | 1.9 | 3.0 |
| فاعِل (صفة) | -0.57 | 6.9 | 9.1 |
| فائِلة (اسم) | -0.56 | 1.3 | 2.2 |
| فاعِي (صفة) | -0.48 | 1.1 | 1.8 |
| فَعا (فعل) | -0.47 | 3.4 | 4.6 |
| فَعّ (اسم) | -0.47 | 12.6 | 14.6 |
| أَفْعَل (اسم) | 0.81 | 13.7 | 9.5 |
| أَفْعَل (صفة) | 0.67 | 3.4 | 2.3 |
| أَفْعال (اسم) | 0.65 | 14.9 | 11.5 |
| فَعْلة (اسم) | 0.65 | 7.7 | 5.6 |
| فِعال (اسم) | 0.6 | 19.4 | 16.4 |
| فْعُل (فعل) | 0.59 | 15.7 | 12.8 |
| مَوْعِل (اسم) | 0.56 | 2.0 | 1.3 |
| فَعَّى (فعل) | 0.54 | 2.7 | 1.9 |

## Reading
- **Alone, the stem wazn is a little weaker than the whole-word pattern** (29.9% vs 32.2% of chunks, p ≈ 0.01): the person/number/gender affixes carried some author signal (e.g. al-Tawḥīdī's first-person verbs).
- **Over lemmas it is as weak as the 7 Dec version** (26.1% vs 26.3%, p ≈ 0.9), but the richness artefacts are gone: الله and ليس no longer separate the authors, and the distinctive awzan are now derivational (al-Jāḥiẓ: أَفْعَل, أَفْعال, فِعال, فَعْلة; al-Tawḥīdī: فاعِل adjectives, فَعاء, فاعِية).
- **Added to lemmas, the stem wazn is the first wazn family that helps significantly:** lemmas 38.7% → 40.4% (per word, p ≈ 0.02) or 40.6% (over lemmas, p ≈ 0.02); the whole-word pattern gave 39.4% (not significant). Against lemmas + pattern the gain (+1.0 / +1.2 points) is not significant.
- **In the combined set nothing changes** (44.0% → 44.5% / 43.9%, n.s.). In the comparisons the stem wazn alone separates every pair a little less, the same-author controls included (Imtāʿ/Baṣāʾir 87.0% → 82.4%, al-Jāḥiẓ/al-Tawḥīdī 76.4% → 75.6%); with lemmas the pairs stay within about 1–3 points.
- So the stem wazn is the cleaner measure (inflection and the one-word awzan are out, and what it shows is derivation), at no cost when combined; the inflection it drops carried a little signal of its own, which could be kept as a separate small family (verb person/number/aspect counts).

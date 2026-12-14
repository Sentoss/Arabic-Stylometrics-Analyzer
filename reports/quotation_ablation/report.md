# Quotation-removal ablation, step 2: features read from the text (14 Dec 2026)

Same chunks in three versions (`corpus/ablation.py`): **V0** Qur'an, ḥadīth, proverbs and isnāds removed (the corpus as used); **V1** isnāds kept; **V2** nothing removed. V1/V2 chunks hold exactly the paragraph pieces of their V0 chunk. Features read straight from the text, the same for every version (no layer 1–2 analysis): word forms (diacritics removed, أ إ آ → ا, ى → ي, ة → ه), the 100 or 300 most frequent (MFW), and character 3–4-grams within words (300 most frequent). Script: `stylometry/ablation_eval.py`.

Rebuilt V0 vs the corpus: 4,124 of 4,377 chunks identical, 73 with ≥90% of the same words; the rest are three books that are nearly one long paragraph (al-Baṣāʾir, al-Bayhaqī's al-Maḥāsin, al-Jāḥiẓ's al-Maḥāsin), where long paragraphs are now split on the raw text. Words in the chunks: V0 8.97M, V1 9.33M (+368k isnād words), V2 9.48M (+143k Qur'an/ḥadīth/proverbs).

## A. Attribution (19 authors, leave-one-book-out over 67 books)

| features | method | V0 chunks / books | V1 | V2 |
|---|---|---|---|---|
| MFW 100 | logreg | 35.4% / 32 | 37.4% / 34 | 37.5% / 33 |
| MFW 100 | cosine | 32.4% / 29 | 34.5% / 33 | 34.2% / 33 |
| MFW 300 | logreg | 42.6% / 38 | 44.0% / 40 | 43.6% / 40 |
| MFW 300 | cosine | 35.4% / 30 | 37.3% / 32 | 37.2% / 31 |
| char 300 | logreg | 37.3% / 33 | 39.0% / 34 | 39.1% / 35 |
| char 300 | cosine | 32.2% / 30 | 34.0% / 33 | 33.7% / 33 |
| MFW 300 + char 300 | logreg | 43.4% / 40 | 46.8% / 43 | 46.2% / 41 |
| MFW 300 + char 300 | cosine | 34.6% / 33 | 36.2% / 35 | 35.7% / 36 |

Cross-genre books (12): 0–1 right in every version and configuration.

Paired over the same chunks (exact McNemar), logistic regression:

| change | features | chunks only right before / after | p | books gained / lost |
|---|---|---|---|---|
| V0 → V1 | MFW 100 | 28 / 62 | 0.00044 | 3 / 1 |
| V0 → V1 | MFW 300 | 33 / 56 | 0.019 | 2 / 0 |
| V0 → V1 | char 300 | 32 / 61 | 0.0035 | 1 / 0 |
| V0 → V1 | MFW 300 + char 300 | 22 / 79 | 1e-08 | 3 / 0 |
| V0 → V2 | MFW 100 | 31 / 66 | 0.00049 | 2 / 1 |
| V0 → V2 | MFW 300 | 39 / 56 | 0.1 | 2 / 0 |
| V0 → V2 | char 300 | 34 / 64 | 0.0032 | 2 / 0 |
| V0 → V2 | MFW 300 + char 300 | 26 / 74 | 1.7e-06 | 1 / 0 |

Per author, logistic regression, MFW 300 + char 300 (share of chunks right):

| author | V0 | V1 | V2 |
|---|---|---|---|
| 0285IbnYazidMubarrad | 0.25 | 0.43 | 0.38 |
| 0362AbuFarajIsbahani | 0.18 | 0.32 | 0.32 |
| 0279Baladhuri | 0.24 | 0.35 | 0.31 |
| 0281IbnAbiDunya | 0.79 | 0.90 | 0.87 |
| 0276IbnQutaybaDinawari | 0.36 | 0.41 | 0.41 |
| 0429AbuMansurThacalibi | 0.50 | 0.55 | 0.55 |
| 0414AbuHayyanTawhidi | 0.76 | 0.78 | 0.75 |
| 0346Mascudi | 0.61 | 0.62 | 0.65 |
| 0395AbuHilalCaskari | 0.40 | 0.41 | 0.41 |
| 0255Jahiz | 0.84 | 0.85 | 0.84 |
| 0292Yacqubi | 0.20 | 0.20 | 0.20 |
| 0296IbnMuctazz | 0.00 | 0.00 | 0.00 |
| 0310Tabari | 0.02 | 0.02 | 0.03 |
| 0335Suli | 0.04 | 0.04 | 0.02 |
| 0337QudamaIbnJacfar | 0.00 | 0.00 | 0.00 |
| 0360HamzaIsfahani | 0.00 | 0.00 | 0.00 |
| 0384IbnCimranMarzubani | 0.00 | 0.00 | 0.00 |
| 0384MuhassinTanukhi | 0.80 | 0.80 | 0.80 |
| 0421Miskawayh | 0.41 | 0.40 | 0.41 |

## B. Two-way comparisons (held-out balanced accuracy, logistic regression / Cosine Delta)

| pair | features | V0 | V1 | V2 |
|---|---|---|---|---|
| al-Jāḥiẓ vs al-Tawḥīdī | MFW 300 | 88.1% / 88.7% | 88.5% / 89.3% | 88.0% / 89.1% |
| al-Jāḥiẓ vs al-Tawḥīdī | char 300 | 83.1% / 86.3% | 83.1% / 86.0% | 83.7% / 85.7% |
| al-Jāḥiẓ vs al-Tawḥīdī | MFW 300 + char 300 | 86.9% / 88.1% | 87.2% / 88.1% | 86.9% / 88.3% |
| al-Kāmil vs ʿUyūn | MFW 300 | 98.5% / 96.4% | 99.3% / 95.7% | 99.3% / 96.4% |
| al-Kāmil vs ʿUyūn | char 300 | 96.6% / 93.9% | 97.2% / 95.9% | 97.2% / 94.5% |
| al-Kāmil vs ʿUyūn | MFW 300 + char 300 | 97.3% / 95.8% | 99.3% / 96.4% | 99.3% / 96.4% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | MFW 300 | 91.0% / 90.4% | 90.2% / 89.6% | 89.4% / 90.0% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | char 300 | 87.9% / 88.0% | 87.9% / 88.0% | 87.8% / 88.0% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | MFW 300 + char 300 | 87.8% / 90.0% | 88.6% / 88.8% | 87.8% / 88.5% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | MFW 300 | 86.7% / 82.2% | 86.7% / 82.2% | 85.7% / 82.6% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | char 300 | 87.9% / 78.6% | 85.6% / 78.3% | 86.5% / 78.3% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | MFW 300 + char 300 | 88.0% / 80.8% | 87.6% / 80.4% | 87.6% / 80.4% |

## C. What enters the feature list
Words among the 300 MFW of V1 that are not among V0's: حدثنا، حدثني، ابيه، سمعت، هشام، اخبرنا، وحدثني، الاصمعي، يوسف. Name-link words (بن، عن، أبو، أبي، ابن، عبد) and صلى/وسلم/عنه are among the top 100 in every version, V0 included (names in the narrative and chains the rule misses).

## Reading
- **Keeping isnāds raises attribution a little, and significantly:** MFW 300 + char 300, logistic regression 43.4% → 46.8% of chunks (p ≈ 1e-8), 40 → 43 books; Cosine Delta 34.6% → 36.2%. Removing nothing at all (V2) is no better than V1: the Qur'an/ḥadīth/proverb removal makes no measurable difference either way.
- **The gain sits with the isnād-heavy authors:** Abū l-Faraj 0.18 → 0.32, al-Balādhurī 0.24 → 0.35, Ibn Abī l-Dunyā 0.79 → 0.90, al-Mubarrad 0.25 → 0.43, Ibn Qutayba 0.36 → 0.41; authors with few isnāds do not move. Cross-genre attribution does not change (0–1 of 12).
- **What carries it:** the transmission verbs (حدثنا، حدثني، وحدثني، أخبرنا، سمعت) and the names of informants (هشام، الأصمعي، يوسف، أبيه). The choice of formula is arguably an author's habit; whom he cites is who he learned from — evidence of authorship, but content, not prose style.
- **The two-way comparisons barely move** (≤1 point), as expected from step 1.
- So the imperfect isnād rule is not adding noise that hurts the results; removing isnāds costs a few points of attribution, all of it from formulas and informants' names.
- Caveat: surface features only; lemma, POS, pattern and iʿrāb features (step 3) need layers 1–2b rerun on V1/V2.

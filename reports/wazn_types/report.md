# Awzan counted over distinct lemmas (7 Dec 2026)

> **Pipeline note (8 Dec 2026):** the analyses behind this report were made between 2 and 7 Dec, when 2a used الحالة الإعرابية and mood in choosing a reading, against the decision of 30 Nov (fixed in commit 3960e17). Measured on 50 of the comparison chunks: lemma, POS or pattern differ for 0.27% of words; about half of that is أنا, which commit 28665ea returns to the reading these analyses already had, so the remaining difference is about 0.1–0.15% of words (mostly names now read as names). Not rerun for so small a change; everything is rerun once after the next 2a model (morph_v10).

Suggestion from the layer-2a conversation: counted per word, a wazn mostly repeats the frequencies of the few lemmas that fill it (1ا3 ≈ قال + كان). Tested here: `ptype`, each wazn's share of a chunk's distinct lemmas (distinct lemma–wazn pairs in the wazn / all such pairs in the chunk), against `pattern` (per word) and lemmas. Script: `stylometry/wazn_types.py`. CAMeL stem patterns as in `core_pattern` (after the 3 Dec fix).

## A. Attribution benchmark (19 authors, 1664 chunks, 67 test books, leave-one-book-out, no genre normalisation)

| features | logistic regression: chunks / books | Cosine Delta: chunks / books |
|---|---|---|
| lemmas (300) | 38.7% / 35 | 34.0% / 32 |
| awzan per word (200) | 32.2% / 32 | 27.3% / 30 |
| awzan over lemmas (200) | 26.3% / 28 | 27.8% / 23 |
| lemmas + awzan per word | 39.4% / 35 | 32.6% / 33 |
| lemmas + awzan over lemmas | 39.6% / 35 | 34.1% / 32 |
| combined, awzan per word | 44.0% / 38 | 33.7% / 30 |
| combined, awzan over lemmas | 43.8% / 37 | 34.3% / 31 |

Paired over the same chunks (exact McNemar):

| change | method | chunks only right before / after | p | books gained / lost |
|---|---|---|---|---|
| awzan per word (200) → awzan over lemmas (200) | logreg | 197 / 99 | 1.28e-08 | 2 / 6 |
| awzan per word (200) → awzan over lemmas (200) | cosine | 115 / 122 | 0.697 | 1 / 8 |
| lemmas (300) → lemmas + awzan per word | logreg | 66 / 77 | 0.403 | 1 / 1 |
| lemmas (300) → lemmas + awzan per word | cosine | 62 / 40 | 0.0371 | 4 / 3 |
| lemmas (300) → lemmas + awzan over lemmas | logreg | 70 / 85 | 0.261 | 2 / 2 |
| lemmas (300) → lemmas + awzan over lemmas | cosine | 54 / 57 | 0.85 | 4 / 4 |
| lemmas + awzan per word → lemmas + awzan over lemmas | logreg | 62 / 66 | 0.791 | 1 / 1 |
| lemmas + awzan per word → lemmas + awzan over lemmas | cosine | 32 / 57 | 0.0105 | 2 / 3 |
| combined, awzan per word → combined, awzan over lemmas | logreg | 50 / 47 | 0.839 | 1 / 2 |
| combined, awzan per word → combined, awzan over lemmas | cosine | 20 / 31 | 0.161 | 1 / 0 |

## B. Two-way comparisons (held-out balanced accuracy over chunks)

| pair | features | logistic regression | Cosine Delta |
|---|---|---|---|
| al-Jāḥiẓ vs al-Tawḥīdī | lemmas (300) | 81.6% (9/10 books) | 87.3% |
| al-Jāḥiẓ vs al-Tawḥīdī | awzan per word (200) | 76.4% (9/10 books) | 80.6% |
| al-Jāḥiẓ vs al-Tawḥīdī | awzan over lemmas (200) | 76.7% (10/10 books) | 82.3% |
| al-Jāḥiẓ vs al-Tawḥīdī | lemmas + awzan per word | 83.2% (9/10 books) | 85.9% |
| al-Jāḥiẓ vs al-Tawḥīdī | lemmas + awzan over lemmas | 82.2% (9/10 books) | 86.2% |
| al-Kāmil vs ʿUyūn | lemmas (300) | 99.3% | 95.8% |
| al-Kāmil vs ʿUyūn | awzan per word (200) | 98.0% | 96.7% |
| al-Kāmil vs ʿUyūn | awzan over lemmas (200) | 87.1% | 84.4% |
| al-Kāmil vs ʿUyūn | lemmas + awzan per word | 100.0% | 97.2% |
| al-Kāmil vs ʿUyūn | lemmas + awzan over lemmas | 99.3% | 96.6% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | lemmas (300) | 93.9% | 91.6% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | awzan per word (200) | 89.4% | 90.0% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | awzan over lemmas (200) | 89.5% | 89.7% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | lemmas + awzan per word | 92.7% | 91.6% |
| control: Bayān vs Ḥayawān (al-Jāḥiẓ) | lemmas + awzan over lemmas | 93.5% | 92.8% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | lemmas (300) | 85.4% | 82.0% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | awzan per word (200) | 87.0% | 78.7% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | awzan over lemmas (200) | 77.8% | 78.8% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | lemmas + awzan per word | 86.4% | 83.7% |
| control: Imtāʿ vs Baṣāʾir (al-Tawḥīdī) | lemmas + awzan over lemmas | 87.0% | 84.9% |

## C. Does richness leak in? (1922 benchmark chunks)

How well 200 features of each family predict the chunk's MATTR (lemmas without names, window 500): ridge regression, 5 folds grouped by book.

| family | R² | mean abs r per feature | features with abs r > 0.3 |
|---|---|---|---|
| lemma | 0.603 | 0.097 | 7 |
| pattern | 0.375 | 0.09 | 0 |
| ptype | 0.506 | 0.096 | 8 |

## D. al-Jāḥiẓ (A) vs al-Tawḥīdī (B): awzan over lemmas that separate them most

Share = per mille of the chunk's distinct lemmas; per chunk = distinct lemmas in the wazn per chunk.

| wazn | d | share A ‰ | share B ‰ | per chunk A | per chunk B | commonest lemmas A | commonest lemmas B |
|---|---|---|---|---|---|---|---|
| فَعْلِي (اسم) | -0.98 | 0.9 | 2.4 | 0.7 | 2.3 | نفس، قلب، بعد، صدر، حسب | نفس، قلب، صدر، بعد، عقل |
| فَعِلْت (فعل) | -0.78 | 1.5 | 2.7 | 1.24 | 2.49 | سمع، علم، شهد، عجب، قدم | سمع، علم، حفظ، شرب، عمل |
| فَعَلْت (فعل) | -0.78 | 4.4 | 7.4 | 3.51 | 6.99 | جعل، ترك، ذكر، دخل، عرف | جعل، عرف، فعل، دخل، ذكر |
| فَعَّلْت (فعل) | -0.72 | 0.5 | 1.5 | 0.43 | 1.4 | قدم، خصص، كذب، كلم، صدق | قدم، سلم، قصر، كلم، ردد |
| فَعاء (اسم) | -0.65 | 2.4 | 3.7 | 1.95 | 3.53 | سماء، بلاء، قضاء، بقاء، عطاء | سماء، قضاء، رجاء، عطاء، بلاء |
| أَفْعَلْت (فعل) | -0.65 | 1.3 | 2.4 | 1.06 | 2.26 | أصبح، أحب، أحسن، أنشد، أخرج | أصبح، أحب، أنشد، أحسن، أنكر |
| فاعِيَة (اسم) | -0.64 | 1.5 | 2.4 | 1.18 | 2.26 | جارية، ناحية، بادية، عافية، داعي | جارية، عافية، ناحية، بادية، عالية |
| فاعِل (صفة) | -0.63 | 3.9 | 5.5 | 3.11 | 5.21 | ثابت، جاهل، عاقل، ثالث، كامل | كامل، جاهل، عاقل، صالح، ثالث |
| اعلّٰل (اسم) | 1.1 | 1.3 | 1.1 | 0.99 | 0.99 | الله | الله |
| فالُوا (فعل) | 1.01 | 2.6 | 1.3 | 2.0 | 1.26 | قال، كان، صار، قام، زال | قال، كان، صار، نال، قام |
| فَيْع (فعل) | 0.94 | 1.2 | 1.1 | 0.98 | 0.98 | ليس | ليس |
| فُعَيْل (اسم) | 0.77 | 3.3 | 1.6 | 2.53 | 1.51 | عبيد، قريش، زبير، زهير، كميت | عبيد، حسين، زبير، قريش، حميد |
| أَفْعَل (اسم) | 0.75 | 9.7 | 6.9 | 7.68 | 6.52 | أعظم، أحسن، أعلم، أعجب، أسرع | أحسن، أحمد، أعلم، أقرب، أعظم |
| فَعَلُوا (فعل) | 0.72 | 2.9 | 1.5 | 2.28 | 1.41 | زعم، ذكر، جعل، ترك، ذهب | زعم، ذكر، جعل، دخل، خرج |
| فِعال (اسم) | 0.66 | 15.5 | 12.8 | 12.37 | 12.04 | كتاب، لسان، رجل، خلاف، خطاب | كتاب، لسان، رجل، خطاب، عباد |
| أَفْعَل (صفة) | 0.64 | 2.6 | 1.8 | 2.05 | 1.68 | أكثر، أبعد، أفضل، أكبر، أربع | أكثر، أفضل، أبعد، أربع، أكبر |

## Reading

- **Alone, awzan over lemmas are weaker than awzan per word** (attribution, logistic regression: 26.3% vs 32.2% of chunks, p ≈ 1e-8; 28 vs 32 books). Added to lemmas, neither way of counting awzan changes attribution significantly with logistic regression; the combined sets are equal (43.8% vs 44.0%).
- **Richness still leaks in, by construction.** A wazn filled by one lemma that nearly every chunk has (الله; ليس) gets a share of about 1 / (the chunk's distinct lemmas): an inverse richness measure. In D, الله and ليس appear in 99% and 98% of both authors' chunks, yet they separate them (d 1.1, 0.94) only because al-Tawḥīdī's chunks have more distinct lemmas. ptype predicts MATTR better than pattern does (R² 0.51 vs 0.38).
- **Inflection, not wazn:** the pattern keeps verb person/number suffixes (فَعَلْتُ، فَعَلُوا), so several of the strongest differences are al-Tawḥīdī's first-person verbs (فَعَلْتُ 7.0 vs 3.5 distinct lemmas per chunk), a real stylistic difference but one of person, not of wazn.
- **Proper names** (noun_prop) are counted under اسم (فُعَيْل: عبيد، قريش، زبير), in `pattern` as well.
- A fairer test of the idea: drop proper names; strip verb inflection to the stem's wazn; keep only awzan filled by enough different lemmas in the training text (e.g. ≥ 5) so that single-lemma slots don't turn into 1 / richness.

# al-Bayān vs al-Ḥayawān

> **Pipeline note (8 Dec 2026):** the analyses behind this report were made between 2 and 7 Dec, when 2a used الحالة الإعرابية and mood in choosing a reading, against the decision of 30 Nov (fixed in commit 3960e17). Measured on 50 of the comparison chunks: lemma, POS or pattern differ for 0.27% of words; about half of that is أنا, which commit 28665ea returns to the reading these analyses already had, so the remaining difference is about 0.1–0.15% of words (mostly names now read as names). Not rerun for so small a change; everything is rerun once after the next 2a model (morph_v10).

61 chunks of al-Bayān (0255Jahiz.BayanWaTabyin), 127 chunks of al-Ḥayawān (0255Jahiz.Hayawan); about 2,000 of the authors' own words each (quotations and isnads removed). Default pipeline: layer 1, 2a morph_v9, 2b irab_v7.

## 1. Can the system tell them apart?

Held out in turn: each of 5 consecutive blocks of both works. Balanced accuracy over chunks (chance 50%).

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 88.3% | 86.7% |
| lemmas | 93.9% | 91.6% |
| POS 1-3-grams | 89.9% | 88.5% |
| patterns | 89.4% | 90.0% |
| iʿrāb (functions, links, roles) | 88.7% | 88.8% |
| lemma + function + POS + pattern | 91.4% | 90.0% |
| all of the above + iʿrāb | 92.3% | 90.4% |

Verdicts per held-out unit (lemmas, logistic regression):

| held out | truth | chunks right | verdict |
|---|---|---|---|
| block 1 (al-Bayān) | al-Bayān | 9/13 | al-Bayān |
| block 1 (al-Ḥayawān) | al-Ḥayawān | 25/26 | al-Ḥayawān |
| block 2 (al-Bayān) | al-Bayān | 12/12 | al-Bayān |
| block 2 (al-Ḥayawān) | al-Ḥayawān | 24/25 | al-Ḥayawān |
| block 3 (al-Bayān) | al-Bayān | 12/12 | al-Bayān |
| block 3 (al-Ḥayawān) | al-Ḥayawān | 26/26 | al-Ḥayawān |
| block 4 (al-Bayān) | al-Bayān | 10/12 | al-Bayān |
| block 4 (al-Ḥayawān) | al-Ḥayawān | 24/25 | al-Ḥayawān |
| block 5 (al-Bayān) | al-Bayān | 12/12 | al-Bayān |
| block 5 (al-Ḥayawān) | al-Ḥayawān | 25/25 | al-Ḥayawān |

## 2. Is each side consistent?

Mean cosine distance between unit profiles (all feature families): within a side 0.447, between the sides 1.775.

| unit | side | nearer its own side? |
|---|---|---|
| BayanWaTabyin 1st half | al-Bayān | yes |
| BayanWaTabyin 2nd half | al-Bayān | yes |
| Hayawan 1st half | al-Ḥayawān | yes |
| Hayawan 2nd half | al-Ḥayawān | yes |

## 3. What separates them?

d: difference in chunk means in standard deviations (|d| ≥ 0.8 is large); rates per 1,000 words or tokens of the family; agree: share of the leading side's units that lean the same way.

### Function words and clitics

**Used more by al-Bayān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| يا | +1.72 | 3.78 | 0.72 | 100% |
| لما | +1.22 | 3.82 | 1.64 | 100% |
| ل | +1.19 | 15.86 | 10.6 | 100% |
| إيا | +1.19 | 0.87 | 0.18 | 100% |
| إن | +1.15 | 16.46 | 10.93 | 100% |
| ـكم (suffix) | +1.10 | 7.36 | 1.28 | 100% |
| أيها | +0.97 | 0.59 | 0.07 | 100% |
| أنت | +0.93 | 1.54 | 0.5 | 100% |
| ـك (suffix) | +0.88 | 34.89 | 26.06 | 100% |
| عن | +0.82 | 10.53 | 6.81 | 100% |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| ذلك | -1.85 | 10.34 | 21.37 | 100% |
| أن | -1.60 | 15.88 | 26.67 | 100% |
| كـ (proclitic) | -1.35 | 2.67 | 5.72 | 100% |
| ـها (suffix) | -1.01 | 19.52 | 32.94 | 100% |
| إما | -0.78 | 0.09 | 0.75 | 100% |
| أو | -0.77 | 2.83 | 4.56 | 100% |
| متى | -0.75 | 0.27 | 0.91 | 100% |
| إنما | -0.73 | 2.45 | 3.86 | 100% |
| الذي | -0.69 | 6.14 | 8.11 | 100% |
| هي | -0.66 | 1.46 | 2.63 | 100% |

### Lemmas

**Used more by al-Bayān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| بن | +1.93 | 24.93 | 7.36 | 100% |
| عبد | +1.90 | 5.9 | 1.32 | 100% |
| الله | +1.75 | 17.29 | 6.31 | 100% |
| يا | +1.63 | 2.74 | 0.59 | 100% |
| علي | +1.62 | 1.55 | 0.25 | 100% |
| حسن | +1.61 | 3.52 | 1.04 | 100% |
| مؤمن | +1.40 | 1.26 | 0.11 | 100% |
| أمير | +1.37 | 1.63 | 0.19 | 100% |
| قال | +1.25 | 60.56 | 35.06 | 100% |
| معاوية | +1.25 | 1.53 | 0.2 | 100% |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| ذلك | -2.03 | 7.78 | 18.41 | 100% |
| أن | -1.87 | 11.82 | 22.92 | 100% |
| في | -1.27 | 26.11 | 33.92 | 100% |
| زعم | -1.19 | 0.56 | 2.73 | 100% |
| ليس | -1.14 | 2.27 | 4.27 | 100% |
| موضع | -1.11 | 0.76 | 1.95 | 100% |
| شيء | -1.06 | 2.51 | 4.59 | 100% |
| إنسان | -1.05 | 0.29 | 1.5 | 100% |
| حيوان | -1.05 | 0.09 | 1.12 | 100% |
| جنس | -1.02 | 0.08 | 1.16 | 100% |

### Part-of-speech sequences (أقسام الكلم)

**Used more by al-Bayān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| فعل + علم | +2.37 | 6.8 | 2.63 | 100% |
| علم | +2.35 | 31.04 | 11.51 | 100% |
| علم + علم + اسم | +2.27 | 3.64 | 1.0 | 100% |
| علم + اسم | +2.13 | 8.91 | 3.2 | 100% |
| اسم + فعل + علم | +2.11 | 2.27 | 0.81 | 100% |
| فعل + علم + علم | +2.09 | 2.08 | 0.6 | 100% |
| علم + علم | +2.08 | 10.07 | 2.91 | 100% |
| فعل + فعل + علم | +2.05 | 1.45 | 0.34 | 100% |
| اسم + علم | +1.94 | 10.35 | 4.33 | 100% |
| علم + فعل | +1.79 | 5.13 | 2.43 | 100% |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| اسم إشارة | -2.01 | 5.14 | 9.22 | 100% |
| أداة مصدرية أو شرطية + اسم | -1.81 | 0.88 | 2.58 | 100% |
| اسم إشارة + اسم | -1.76 | 2.73 | 5.17 | 100% |
| اسم + حرف عطف | -1.74 | 3.46 | 5.6 | 100% |
| فعل + اسم إشارة | -1.70 | 1.41 | 2.85 | 100% |
| أداة مصدرية أو شرطية (أنْ، أنّ، إنْ، لو) | -1.69 | 5.37 | 9.09 | 100% |
| اسم + أداة مصدرية أو شرطية | -1.66 | 1.68 | 3.39 | 100% |
| اسم + أداة مصدرية أو شرطية + اسم | -1.58 | 0.24 | 0.93 | 100% |
| اسم + حرف عطف + فعل | -1.50 | 2.39 | 3.81 | 100% |
| حرف جر + اسم + اسم | -1.46 | 9.36 | 12.91 | 100% |

### Patterns (awzān)

**Used more by al-Bayān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| اعلّٰل (اسم) | +1.71 | 24.33 | 9.19 | 100% |
| فُعَل (اسم) | +1.64 | 5.1 | 1.51 | 100% |
| فال (فعل) | +1.45 | 91.46 | 55.41 | 100% |
| أَعِيل (اسم) | +1.31 | 2.46 | 0.44 | 100% |
| مُفَعَّل (اسم) | +1.30 | 3.14 | 1.23 | 100% |
| فُعَلاء (اسم) | +1.01 | 4.5 | 1.49 | 100% |
| فُعَيْل (اسم) | +0.99 | 4.57 | 2.18 | 100% |
| فَعْلو (اسم) | +0.99 | 2.28 | 0.76 | 100% |
| فَعِل (فعل) | +0.96 | 5.89 | 3.46 | 100% |
| فِيل (فعل) | +0.94 | 3.07 | 1.36 | 100% |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| فَيْع (فعل) | -1.37 | 2.53 | 5.77 | 100% |
| يَفْعُل (فعل) | -1.20 | 3.44 | 6.9 | 100% |
| فَيَوان (اسم) | -1.04 | 0.13 | 1.62 | 100% |
| فَيْء (اسم) | -0.99 | 2.74 | 5.15 | 100% |
| إِعْلان (اسم) | -0.97 | 0.36 | 2.04 | 100% |
| فُعّ (اسم) | -0.94 | 5.19 | 8.05 | 100% |
| وَعْل (اسم) | -0.82 | 1.92 | 3.52 | 100% |
| يُفْعَل (فعل) | -0.82 | 0.71 | 1.66 | 100% |
| مَوْعِل (اسم) | -0.78 | 1.23 | 2.4 | 100% |
| فِيل (اسم) | -0.76 | 1.0 | 5.34 | 100% |

### iʿrāb functions

**Used more by al-Bayān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| F:منادي | +1.88 | 3.39 | 0.58 | 100% |
| F:فعل أمر | +1.85 | 5.01 | 1.41 | 100% |
| منادي>منادي | +1.76 | 0.97 | 0.14 | 100% |
| بدل>مضاف إليه | +1.72 | 4.57 | 1.36 | 100% |
| مضاف إليه>فعل ماض | +1.59 | 7.36 | 4.65 | 100% |
| فاعل>فاعل | +1.48 | 3.8 | 1.48 | 100% |
| F:فاعل | +1.42 | 37.71 | 24.52 | 100% |
| فعل أمر>مفعول به | +1.42 | 1.48 | 0.36 | 100% |
| مضاف إليه>بدل | +1.36 | 2.68 | 1.23 | 100% |
| فاعل>جار ومجرور | +1.32 | 4.08 | 2.36 | 100% |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| F:فعل مضارع | -1.54 | 29.49 | 39.5 | 100% |
| حرف لا محل له>اسم مجرور | -1.48 | 35.22 | 42.74 | 100% |
| F:اسم مجرور | -1.47 | 35.38 | 42.83 | 100% |
| F:حرف لا محل له | -1.31 | 85.26 | 98.78 | 100% |
| فعل مضارع>حرف لا محل له | -1.31 | 6.07 | 9.08 | 100% |
| حرف لا محل له>فعل مضارع | -1.29 | 8.99 | 12.99 | 100% |
| اسم مجرور>حرف لا محل له | -1.21 | 3.8 | 5.7 | 100% |
| F:اسم حرف ناسخ | -1.03 | 4.93 | 7.11 | 100% |
| توكيد>اسم حرف ناسخ | -1.03 | 0.64 | 1.37 | 100% |
| فعل مضارع>فعل مضارع | -1.01 | 0.76 | 1.63 | 100% |

### iʿrāb links

**Used more by al-Bayān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| تعلق→فعل أمر | +1.63 | 6.79 | 1.78 | 100% |
| بدل:-2-3 | +1.55 | 4.41 | 1.46 | 100% |
| hidden:no | +1.17 | 143.63 | 113.25 | 100% |
| بدل→مضاف إليه | +1.09 | 7.04 | 3.27 | 100% |
| عطف جملة→فعل أمر | +1.06 | 1.32 | 0.32 | 100% |
| نعت:-2-3 | +1.04 | 7.41 | 4.45 | 100% |
| بدل→منادي | +1.02 | 1.69 | 0.46 | 100% |
| عطف→حرف لا محل له | +0.85 | 1.63 | 0.8 | 100% |
| بدل:-1 | +0.84 | 16.55 | 12.09 | 100% |
| نعت→صفة | +0.82 | 1.32 | 0.34 | 100% |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| تعلق→فعل مضارع | -1.63 | 39.46 | 57.83 | 100% |
| عطف:-1 | -1.40 | 21.39 | 34.88 | 100% |
| تعلق→محذوف صفة | -1.10 | 11.79 | 16.57 | 100% |
| تعلق:-8+ | -0.99 | 6.88 | 10.15 | 100% |
| تعلق:+4-7 | -0.88 | 5.03 | 6.91 | 100% |
| عطف→مضاف إليه | -0.86 | 6.26 | 9.84 | 100% |
| تعلق→محذوف حال | -0.79 | 11.03 | 14.71 | 100% |
| تعلق→اسم حرف ناسخ | -0.74 | 1.29 | 2.78 | 100% |
| تعلق:+8+ | -0.73 | 2.7 | 4.24 | 100% |
| عطف:+1 | -0.72 | 0.85 | 1.83 | 100% |

### iʿrāb roles

**Used more by al-Bayān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| R:VOC_PART | +1.90 | 2.13 | 0.39 | 100% |
| R:CV | +1.84 | 4.67 | 1.33 | 100% |
| APPOS>GEN_CONS | +1.62 | 3.21 | 0.77 | 100% |
| CV>OBJ | +1.54 | 1.84 | 0.43 | 100% |
| AGNT>AGNT | +1.53 | 4.37 | 1.92 | 100% |
| NON_INFLECT>AGNT | +1.48 | 8.33 | 4.96 | 100% |
| R:AGNT | +1.46 | 42.85 | 29.39 | 100% |
| ADJ>GEN_CONS | +1.45 | 4.6 | 2.08 | 100% |
| GEN_CONS>OBJ | +1.45 | 2.9 | 1.73 | 100% |
| GEN_CONS>GEN_CONS | +1.29 | 11.0 | 7.01 | 100% |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān | al-Ḥayawān | agree |
|---|---|---|---|---|
| R:SUBOR_ANN_CONJ | -2.08 | 3.28 | 8.15 | 100% |
| SUBOR_ANN_CONJ>SUBJ_COP_PART | -1.79 | 1.6 | 4.44 | 100% |
| R:PREP_OBJ | -1.46 | 56.58 | 65.11 | 100% |
| PREP>PREP_OBJ | -1.45 | 35.84 | 43.05 | 100% |
| R:SUBJ_COP_PART | -1.19 | 4.13 | 6.45 | 100% |
| R:IV | -1.15 | 31.06 | 38.13 | 100% |
| PREP_OBJ>PREP | -1.04 | 4.18 | 5.76 | 100% |
| PREP_OBJ>APPOS | -0.97 | 1.21 | 2.03 | 100% |
| R:PREP | -0.95 | 58.73 | 64.26 | 100% |
| IV>SUBOR_ANN_CONJ | -0.94 | 0.53 | 1.13 | 100% |

## 4. Profiles

### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)

MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words used once.

| unit / measure | al-Bayān | al-Ḥayawān | p (Mann–Whitney) |
|---|---|---|---|
| lemma/mattr | 0.514 ± 0.008 | 0.495 ± 0.005 | 0.00029 |
| lemma/mtld | 60.3 ± 3.4 | 61.9 ± 2.0 | 0.36 |
| lemma/yule_k | 108.5 ± 8.7 | 91.5 ± 3.5 | 0.00019 |
| lemma/hapax | 0.271 ± 0.007 | 0.253 ± 0.005 | 0.00048 |
| lemma_nn/mattr | 0.515 ± 0.009 | 0.490 ± 0.005 | 2.3e-06 |
| lemma_nn/mtld | 57.4 ± 3.5 | 59.0 ± 2.0 | 0.27 |
| lemma_nn/yule_k | 115.8 ± 9.4 | 96.4 ± 4.0 | 2.1e-05 |
| lemma_nn/hapax | 0.273 ± 0.007 | 0.250 ± 0.005 | 1.6e-06 |
| form/mattr | 0.665 ± 0.009 | 0.674 ± 0.005 | 0.06 |
| form/mtld | 219.5 ± 22.3 | 257.2 ± 13.7 | 0.0026 |
| form/yule_k | 47.4 ± 5.3 | 39.5 ± 1.9 | 0.0025 |
| form/hapax | 0.448 ± 0.009 | 0.452 ± 0.006 | 0.31 |

Per unit (MATTR on lemmas without names):

| unit | MATTR | pieces |
|---|---|---|
| BayanWaTabyin 1st half | 0.518 | 31 |
| BayanWaTabyin 2nd half | 0.511 | 30 |
| Hayawan 1st half | 0.489 | 64 |
| Hayawan 2nd half | 0.492 | 63 |

### Quoting (per 1,000 words)

| | al-Bayān | al-Ḥayawān |
|---|---|---|
| Qur'an, woven in | 0.53 | 0.16 |
| Qur'an, quoted at length | 1.15 | 1.4 |
| hadith, woven in | 0.49 | 0.07 |
| hadith, quoted at length | 0.42 | 0.09 |
| proverbs, woven in | 0.17 | 0.1 |
| proverbs, quoted | 0.28 | 0.32 |
| isnads | 0.82 | 0.45 |

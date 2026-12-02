# al-Imtāʿ vs al-Baṣāʾir

52 chunks of al-Imtāʿ (0414AbuHayyanTawhidi.Imtac), 141 chunks of al-Baṣāʾir (0414AbuHayyanTawhidi.Basair); about 2,000 of the authors' own words each (quotations and isnads removed). Default pipeline: layer 1, 2a morph_v9, 2b irab_v7.

## 1. Can the system tell them apart?

Held out in turn: each of 5 consecutive blocks of both works. Balanced accuracy over chunks (chance 50%).

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 86.2% | 82.7% |
| lemmas | 85.4% | 82.0% |
| POS 1-3-grams | 82.3% | 78.9% |
| patterns | 81.8% | 76.7% |
| iʿrāb (functions, links, roles) | 89.8% | 82.6% |
| lemma + function + POS + pattern | 88.0% | 82.0% |
| all of the above + iʿrāb | 89.9% | 82.4% |

Verdicts per held-out unit (all of the above + iʿrāb, logistic regression):

| held out | truth | chunks right | verdict |
|---|---|---|---|
| block 1 (al-Baṣāʾir) | al-Baṣāʾir | 29/29 | al-Baṣāʾir |
| block 1 (al-Imtāʿ) | al-Imtāʿ | 11/11 | al-Imtāʿ |
| block 2 (al-Baṣāʾir) | al-Baṣāʾir | 28/28 | al-Baṣāʾir |
| block 2 (al-Imtāʿ) | al-Imtāʿ | 10/10 | al-Imtāʿ |
| block 3 (al-Baṣāʾir) | al-Baṣāʾir | 28/28 | al-Baṣāʾir |
| block 3 (al-Imtāʿ) | al-Imtāʿ | 6/11 | al-Imtāʿ |
| block 4 (al-Baṣāʾir) | al-Baṣāʾir | 24/28 | al-Baṣāʾir |
| block 4 (al-Imtāʿ) | al-Imtāʿ | 7/10 | al-Imtāʿ |
| block 5 (al-Baṣāʾir) | al-Baṣāʾir | 28/28 | al-Baṣāʾir |
| block 5 (al-Imtāʿ) | al-Imtāʿ | 9/10 | al-Imtāʿ |

## 2. Is each side consistent?

Mean cosine distance between unit profiles (all feature families): within a side 0.496, between the sides 1.744.

| unit | side | nearer its own side? |
|---|---|---|
| Basair 1st half | al-Baṣāʾir | yes |
| Basair 2nd half | al-Baṣāʾir | yes |
| Imtac 1st half | al-Imtāʿ | yes |
| Imtac 2nd half | al-Imtāʿ | yes |

## 3. What separates them?

d: difference in chunk means in standard deviations (|d| ≥ 0.8 is large); rates per 1,000 words or tokens of the family; agree: share of the leading side's units that lean the same way.

### Function words and clitics

**Used more by al-Imtāʿ**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| هذا | +1.47 | 20.57 | 11.49 | 100% |
| وـ (proclitic) | +1.27 | 188.81 | 160.77 | 100% |
| ذلك | +1.01 | 8.16 | 5.2 | 100% |
| الذي | +0.88 | 6.13 | 4.0 | 100% |
| وهاهنا | +0.73 | 0.08 | 0.0 | 100% |
| أن | +0.61 | 19.33 | 15.96 | 100% |
| بل | +0.58 | 0.86 | 0.47 | 100% |
| ـهم (suffix) | +0.57 | 12.58 | 9.26 | 100% |
| إما | +0.55 | 0.73 | 0.32 | 100% |
| فو | +0.54 | 0.19 | 0.03 | 100% |

**Used more by al-Baṣāʾir**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| فـ (proclitic) | -0.90 | 41.47 | 55.73 | 100% |
| ـك (suffix) | -0.90 | 26.83 | 39.55 | 100% |
| أي | -0.81 | 1.18 | 3.32 | 100% |
| عن | -0.68 | 8.25 | 10.42 | 100% |
| إن | -0.66 | 12.32 | 15.51 | 100% |
| إيا | -0.64 | 0.23 | 0.67 | 100% |
| يا | -0.63 | 2.25 | 4.26 | 100% |
| كأن | -0.63 | 0.98 | 2.93 | 100% |
| ن | -0.60 | 0.0 | 0.15 | 100% |
| لم | -0.58 | 5.78 | 7.39 | 100% |

### Lemmas

**Used more by al-Imtāʿ**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| هذا | +1.65 | 18.46 | 9.01 | 100% |
| ذلك | +1.24 | 7.21 | 4.06 | 100% |
| إنسان | +1.22 | 2.31 | 0.64 | 100% |
| جواب | +1.22 | 1.25 | 0.3 | 100% |
| الذي | +1.13 | 5.45 | 3.09 | 100% |
| وزير | +1.12 | 1.06 | 0.22 | 100% |
| حديث | +1.09 | 1.82 | 0.73 | 100% |
| كل | +1.08 | 5.48 | 3.39 | 100% |
| في | +1.06 | 30.03 | 24.61 | 100% |
| أن | +0.99 | 17.18 | 12.37 | 100% |

**Used more by al-Baṣāʾir**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| طويل | -1.11 | 0.34 | 1.47 | 100% |
| قال | -1.08 | 31.98 | 48.89 | 100% |
| أعرابي | -1.02 | 0.57 | 2.65 | 100% |
| رجل | -0.95 | 2.54 | 5.06 | 100% |
| تعالى | -0.88 | 0.58 | 1.69 | 100% |
| كامل | -0.87 | 0.15 | 0.73 | 100% |
| بن | -0.80 | 4.39 | 8.13 | 100% |
| دهر | -0.78 | 0.23 | 0.74 | 100% |
| أي | -0.76 | 0.99 | 2.59 | 100% |
| عبد | -0.75 | 1.42 | 2.68 | 100% |

### Part-of-speech sequences

**Used more by al-Imtāʿ**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| pron_dem + noun | +2.04 | 5.33 | 2.48 | 100% |
| prep + pron_dem + noun | +1.94 | 1.65 | 0.6 | 100% |
| pron_dem + noun + noun | +1.77 | 1.64 | 0.72 | 100% |
| pron_dem | +1.75 | 8.79 | 4.71 | 100% |
| prep + pron_dem | +1.69 | 2.3 | 1.04 | 100% |
| noun + prep + pron_dem | +1.65 | 0.93 | 0.34 | 100% |
| verb + pron_dem + noun | +1.55 | 1.42 | 0.72 | 100% |
| noun + pron_dem | +1.40 | 2.9 | 1.5 | 100% |
| pron_dem + noun + adj | +1.36 | 0.54 | 0.19 | 100% |
| noun + adj | +1.35 | 10.03 | 7.19 | 100% |

**Used more by al-Baṣāʾir**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| verb | -1.35 | 69.25 | 80.22 | 100% |
| verb + noun | -1.31 | 25.99 | 31.27 | 100% |
| noun + verb | -1.26 | 23.33 | 29.18 | 100% |
| verb + adj + noun | -1.21 | 0.8 | 1.56 | 100% |
| verb + adj | -1.20 | 2.65 | 4.21 | 100% |
| noun + noun + verb | -1.18 | 8.51 | 10.92 | 100% |
| prep + noun + verb | -1.17 | 4.54 | 6.01 | 100% |
| noun_prop + verb | -1.13 | 2.1 | 3.72 | 100% |
| verb + verb + noun | -1.07 | 2.75 | 3.96 | 100% |
| noun + verb + adj | -1.07 | 1.05 | 1.98 | 100% |

### Patterns (awzān)

**Used more by al-Imtāʿ**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| عْلا (noun) | +1.19 | 4.37 | 1.74 | 100% |
| فَعِيل (noun) | +0.99 | 24.14 | 18.11 | 100% |
| فَي (noun) | +0.99 | 8.58 | 5.47 | 100% |
| فْتِعال (noun) | +0.96 | 3.75 | 1.98 | 100% |
| فْوال (noun) | +0.95 | 2.5 | 1.28 | 100% |
| عُول (noun) | +0.93 | 3.7 | 2.07 | 100% |
| فَوال (noun) | +0.85 | 3.15 | 1.85 | 100% |
| فَيْع (verb) | +0.78 | 3.85 | 2.48 | 100% |
| فَعائِل (noun) | +0.77 | 3.5 | 2.1 | 100% |
| فْعال (noun) | +0.75 | 15.29 | 11.8 | 100% |

**Used more by al-Baṣāʾir**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| فَوِيل (adj) | -1.07 | 0.5 | 2.06 | 100% |
| فْعالِي (adj) | -1.04 | 0.83 | 3.86 | 100% |
| فال (verb) | -0.92 | 60.86 | 79.56 | 100% |
| فاعَى (verb) | -0.86 | 1.16 | 2.79 | 100% |
| فَعُل (noun) | -0.83 | 2.85 | 5.4 | 100% |
| فَعّ (verb) | -0.80 | 8.46 | 12.16 | 100% |
| فَعَى (noun) | -0.76 | 0.52 | 1.43 | 100% |
| فَعَل (verb) | -0.75 | 26.09 | 31.36 | 100% |
| ف (verb) | -0.73 | 3.87 | 5.99 | 100% |
| فَعْلِي (noun) | -0.71 | 1.58 | 2.7 | 100% |

### iʿrāb functions

**Used more by al-Imtāʿ**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| جار ومجرور>صفة | +1.81 | 5.02 | 2.67 | 100% |
| F:صفة | +1.59 | 19.3 | 12.8 | 100% |
| صفة>جار ومجرور | +1.59 | 3.57 | 1.76 | 100% |
| F:معطوف | +1.49 | 36.05 | 22.8 | 100% |
| جار ومجرور>معطوف | +1.41 | 7.74 | 4.5 | 100% |
| جار ومجرور>بدل | +1.39 | 2.46 | 1.31 | 100% |
| صفة>معطوف | +1.36 | 3.04 | 1.16 | 100% |
| جار ومجرور>جار ومجرور | +1.26 | 52.55 | 45.18 | 100% |
| معطوف>جار ومجرور | +1.24 | 5.79 | 3.38 | 100% |
| معطوف>معطوف | +1.19 | 7.94 | 3.21 | 100% |

**Used more by al-Baṣāʾir**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| F:فاعل | -1.59 | 21.87 | 34.56 | 100% |
| F:فعل ماض | -1.32 | 57.61 | 73.35 | 100% |
| فعل ماض>فاعل | -1.27 | 12.35 | 19.85 | 100% |
| فاعل>مفعول به | -1.26 | 1.83 | 3.24 | 100% |
| فاعل>جار ومجرور | -1.20 | 5.08 | 7.38 | 100% |
| F:مفعول به ثان | -1.14 | 1.61 | 2.75 | 100% |
| فاعل>مضاف إليه | -1.05 | 3.63 | 6.25 | 100% |
| خبر>فعل ماض | -1.03 | 0.6 | 1.27 | 100% |
| مضاف إليه>فعل ماض | -0.99 | 4.5 | 6.38 | 100% |
| فعل مضارع>فعل ماض | -0.97 | 0.5 | 1.07 | 100% |

### iʿrāb links

**Used more by al-Imtāʿ**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| عطف→جار ومجرور | +1.68 | 18.13 | 10.24 | 100% |
| تعلق:-8+ | +1.55 | 11.73 | 7.03 | 100% |
| نعت:-1 | +1.37 | 30.91 | 22.06 | 100% |
| عطف:-1 | +1.34 | 30.44 | 19.98 | 100% |
| عطف→معطوف | +1.20 | 25.84 | 12.6 | 100% |
| نعت→جار ومجرور | +1.16 | 12.34 | 8.16 | 100% |
| نعت→معطوف | +1.12 | 7.73 | 3.69 | 100% |
| عطف:-2-3 | +1.09 | 26.97 | 19.42 | 100% |
| عطف:+8+ | +1.08 | 1.68 | 0.6 | 100% |
| نعت:+8+ | +1.01 | 0.88 | 0.23 | 100% |

**Used more by al-Baṣāʾir**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| hidden:yes | -1.72 | 136.8 | 174.02 | 100% |
| تعلق→فاعل | -1.29 | 5.4 | 10.68 | 100% |
| hidden:no | -1.23 | 97.23 | 129.62 | 100% |
| تعلق→فعل ماض | -0.93 | 60.64 | 72.24 | 100% |
| تعلق→محذوف خبر | -0.93 | 9.7 | 13.28 | 100% |
| تعلق:-2-3 | -0.84 | 36.26 | 41.58 | 100% |
| تعلق→فعل أمر | -0.83 | 4.46 | 7.49 | 100% |
| حال→فاعل | -0.77 | 0.33 | 1.0 | 100% |
| تعلق:+1 | -0.70 | 5.54 | 7.14 | 100% |
| تعلق:-1 | -0.66 | 101.08 | 107.35 | 100% |

### iʿrāb roles

**Used more by al-Imtāʿ**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| PREP_OBJ>CONJ_N | +1.72 | 6.26 | 3.22 | 100% |
| PREP_OBJ>APPOS | +1.56 | 2.38 | 1.04 | 100% |
| R:CONJ_N | +1.53 | 32.13 | 19.25 | 100% |
| R:ADJ | +1.53 | 19.41 | 13.62 | 100% |
| PREP_OBJ>ADJ | +1.51 | 4.96 | 3.07 | 100% |
| ADJ>PREP | +1.45 | 2.28 | 1.15 | 100% |
| ADJ>CONJ_N | +1.34 | 2.82 | 1.06 | 100% |
| PREP>PREP_OBJ | +1.23 | 39.91 | 34.62 | 100% |
| CONJ_N>CONJ_N | +1.20 | 7.47 | 2.93 | 100% |
| SUBOR_ANN_CONJ>SUBJ_COP_PART | +1.16 | 3.16 | 1.69 | 100% |

**Used more by al-Baṣāʾir**

| feature | d | al-Imtāʿ | al-Baṣāʾir | agree |
|---|---|---|---|---|
| R:OBJ | -1.58 | 34.84 | 43.51 | 100% |
| R:AGNT | -1.56 | 26.21 | 39.49 | 100% |
| NON_INFLECT>AGNT | -1.51 | 5.59 | 10.65 | 100% |
| AGNT>OBJ | -1.43 | 3.69 | 5.89 | 100% |
| OBJ>AGNT | -1.22 | 2.5 | 3.82 | 100% |
| GEN_CONS>CONJ | -1.18 | 2.18 | 3.66 | 100% |
| OBJ>GEN_CONS | -1.05 | 3.61 | 4.96 | 100% |
| AGNT>GEN_CONS | -1.03 | 3.55 | 6.02 | 100% |
| AGNT>PREP_OBJ | -1.02 | 1.53 | 2.43 | 100% |
| PREP_OBJ>CONJ | -0.96 | 2.98 | 4.35 | 100% |

## 4. Profiles

### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)

MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words used once.

| unit / measure | al-Imtāʿ | al-Baṣāʾir | p (Mann–Whitney) |
|---|---|---|---|
| lemma/mattr | 0.536 ± 0.015 | 0.571 ± 0.006 | 0.00012 |
| lemma/mtld | 85.4 ± 8.9 | 92.2 ± 4.0 | 0.037 |
| lemma/yule_k | 81.7 ± 5.2 | 76.6 ± 2.4 | 0.15 |
| lemma/hapax | 0.299 ± 0.015 | 0.332 ± 0.005 | 0.00011 |
| lemma_nn/mattr | 0.536 ± 0.015 | 0.571 ± 0.006 | 5.8e-05 |
| lemma_nn/mtld | 82.8 ± 9.1 | 87.8 ± 3.8 | 0.042 |
| lemma_nn/yule_k | 84.6 ± 5.2 | 81.5 ± 2.6 | 0.54 |
| lemma_nn/hapax | 0.299 ± 0.015 | 0.332 ± 0.005 | 8.8e-05 |
| form/mattr | 0.700 ± 0.012 | 0.723 ± 0.005 | 0.00072 |
| form/mtld | 371.3 ± 48.8 | 435.3 ± 29.2 | 0.019 |
| form/yule_k | 35.2 ± 2.6 | 31.4 ± 1.1 | 0.001 |
| form/hapax | 0.496 ± 0.016 | 0.527 ± 0.006 | 0.00095 |

Per unit (MATTR on lemmas without names):

| unit | MATTR | pieces |
|---|---|---|
| Basair 1st half | 0.577 | 71 |
| Basair 2nd half | 0.564 | 69 |
| Imtac 1st half | 0.550 | 26 |
| Imtac 2nd half | 0.522 | 26 |

### Quoting (per 1,000 words)

| | al-Imtāʿ | al-Baṣāʾir |
|---|---|---|
| Qur'an, woven in | 0.4 | 0.39 |
| Qur'an, quoted at length | 0.3 | 1.1 |
| hadith, woven in | 0.21 | 0.21 |
| hadith, quoted at length | 0.13 | 0.2 |
| proverbs, woven in | 0.07 | 0.14 |
| proverbs, quoted | 0.11 | 0.19 |
| isnads | 0.52 | 0.69 |

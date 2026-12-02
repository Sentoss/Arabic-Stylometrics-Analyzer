# al-Kāmil (al-Mubarrad) vs ʿUyūn al-akhbār (Ibn Qutayba)

68 chunks of al-Kāmil (al-Mubarrad) (0285IbnYazidMubarrad.KamilFiLugha), 81 chunks of ʿUyūn al-akhbār (Ibn Qutayba) (0276IbnQutaybaDinawari.CuyunAkhbar); about 2,000 of the authors' own words each (quotations and isnads removed). Default pipeline: layer 1, 2a morph_v9, 2b irab_v7.

## 1. Can the system tell them apart?

Held out in turn: each of 5 consecutive blocks of both works. Balanced accuracy over chunks (chance 50%).

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 94.7% | 91.6% |
| lemmas | 99.3% | 95.8% |
| POS 1-3-grams | 92.9% | 92.5% |
| patterns | 94.5% | 90.6% |
| iʿrāb (functions, links, roles) | 90.6% | 84.7% |
| lemma + function + POS + pattern | 98.1% | 94.9% |
| all of the above + iʿrāb | 96.1% | 91.5% |

Verdicts per held-out unit (lemmas, logistic regression):

| held out | truth | chunks right | verdict |
|---|---|---|---|
| block 1 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| block 1 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 2 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| block 2 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 3 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 13/13 | al-Kāmil (al-Mubarrad) |
| block 3 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 4 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 13/14 | al-Kāmil (al-Mubarrad) |
| block 4 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 5 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 13/13 | al-Kāmil (al-Mubarrad) |
| block 5 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |

## 2. Is each side consistent?

Mean cosine distance between unit profiles (all feature families): within a side 0.559, between the sides 1.716.

| unit | side | nearer its own side? |
|---|---|---|
| KamilFiLugha 1st half | al-Kāmil (al-Mubarrad) | yes |
| KamilFiLugha 2nd half | al-Kāmil (al-Mubarrad) | yes |
| CuyunAkhbar 1st half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |
| CuyunAkhbar 2nd half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |

## 3. What separates them?

d: difference in chunk means in standard deviations (|d| ≥ 0.8 is large); rates per 1,000 words or tokens of the family; agree: share of the leading side's units that lean the same way.

### Function words and clitics

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| هذا | +1.95 | 15.56 | 7.24 | 100% |
| إنما | +1.81 | 5.18 | 1.47 | 100% |
| كما | +1.46 | 3.63 | 1.03 | 100% |
| هو | +1.38 | 9.23 | 5.02 | 100% |
| أي | +1.31 | 4.52 | 1.31 | 100% |
| ذلك | +1.09 | 11.08 | 6.8 | 100% |
| كـ (proclitic) | +1.01 | 4.49 | 2.29 | 100% |
| أما | +0.75 | 3.34 | 2.01 | 100% |
| لكن | +0.67 | 1.89 | 1.18 | 100% |
| أن | +0.64 | 20.87 | 17.59 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| لا | -1.65 | 12.27 | 22.23 | 100% |
| عن | -1.30 | 8.14 | 13.75 | 100% |
| إن | -1.14 | 13.53 | 19.31 | 100% |
| بـ (proclitic) | -1.00 | 20.99 | 26.6 | 100% |
| هل | -0.89 | 0.19 | 0.97 | 100% |
| ـك (suffix) | -0.75 | 29.44 | 42.84 | 100% |
| ما | -0.65 | 15.77 | 19.27 | 100% |
| إلا | -0.62 | 3.92 | 5.34 | 100% |
| أنا | -0.58 | 1.35 | 2.25 | 100% |
| إيا | -0.55 | 0.37 | 0.75 | 100% |

### Lemmas

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| قول | +2.15 | 13.0 | 1.98 | 100% |
| هذا | +2.01 | 11.68 | 5.4 | 100% |
| إنما | +1.79 | 3.91 | 1.11 | 100% |
| جل | +1.63 | 2.29 | 0.42 | 100% |
| هو | +1.44 | 6.92 | 3.74 | 100% |
| كما | +1.44 | 2.74 | 0.79 | 100% |
| عز | +1.41 | 2.14 | 0.54 | 100% |
| معنى | +1.36 | 2.44 | 0.31 | 100% |
| أي | +1.31 | 3.41 | 0.97 | 100% |
| روى | +1.31 | 2.06 | 0.46 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| لا | -1.57 | 9.27 | 16.86 | 100% |
| عن | -1.36 | 6.1 | 10.3 | 100% |
| وجد | -1.18 | 0.49 | 1.34 | 100% |
| إن | -1.05 | 10.23 | 14.64 | 100% |
| بعض | -1.01 | 1.76 | 3.53 | 100% |
| قدر | -0.92 | 0.33 | 1.02 | 100% |
| أعرابي | -0.89 | 0.57 | 1.79 | 100% |
| بلغ | -0.88 | 0.77 | 1.64 | 100% |
| نفس | -0.87 | 1.43 | 2.88 | 100% |
| حين | -0.85 | 0.28 | 0.75 | 100% |

### Part-of-speech sequences

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| pron_dem | +2.07 | 6.96 | 3.71 | 100% |
| pron_dem + noun | +1.86 | 3.75 | 1.77 | 100% |
| noun + pron_dem | +1.80 | 2.35 | 1.01 | 100% |
| pron_dem + noun + verb | +1.46 | 1.01 | 0.48 | 100% |
| noun + pron_dem + noun | +1.36 | 1.21 | 0.55 | 100% |
| noun + noun + pron_dem | +1.31 | 0.85 | 0.32 | 100% |
| conj_sub + noun | +1.23 | 1.6 | 0.86 | 100% |
| noun_prop + noun + noun_prop | +1.21 | 2.08 | 0.97 | 100% |
| noun + pron | +1.20 | 1.9 | 1.16 | 100% |
| verb + pron_dem | +1.19 | 2.04 | 1.22 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| part_neg | -1.34 | 8.26 | 11.38 | 100% |
| part_neg + verb | -1.22 | 6.49 | 8.69 | 100% |
| noun + part_neg | -1.11 | 3.5 | 5.02 | 100% |
| part_neg + verb + noun | -1.10 | 2.08 | 3.08 | 100% |
| verb + noun + part_neg | -1.01 | 0.77 | 1.25 | 100% |
| noun + prep + noun | -0.97 | 7.72 | 9.69 | 100% |
| noun + noun + prep | -0.97 | 3.82 | 5.13 | 100% |
| noun + verb + adj | -0.97 | 0.92 | 1.51 | 100% |
| noun + prep | -0.95 | 12.27 | 14.68 | 100% |
| prep + noun + verb | -0.95 | 5.42 | 6.73 | 100% |

### Patterns (awzān)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| فَوْل (noun) | +1.87 | 27.5 | 11.51 | 100% |
| فْعَى (noun) | +1.23 | 3.65 | 1.02 | 100% |
| فَعّ (verb) | +1.16 | 13.9 | 8.7 | 100% |
| فُول (verb) | +1.04 | 16.5 | 11.07 | 100% |
| فْعا (noun) | +0.90 | 3.04 | 1.5 | 100% |
| فَعّال (noun) | +0.87 | 6.4 | 3.95 | 100% |
| فَعِي (noun) | +0.84 | 8.11 | 4.92 | 100% |
| فْعِيل (noun) | +0.80 | 3.8 | 1.54 | 100% |
| فَعِيلَل (noun) | +0.80 | 1.28 | 0.4 | 100% |
| فَواعِل (noun) | +0.66 | 2.77 | 0.8 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| فَعْل (adj) | -0.90 | 3.4 | 5.67 | 100% |
| فُعَلا (noun) | -0.89 | 1.02 | 2.58 | 100% |
| فْعالِي (adj) | -0.85 | 0.9 | 2.6 | 100% |
| فْعَل (verb) | -0.73 | 21.97 | 26.63 | 100% |
| فْعِل (verb) | -0.73 | 10.3 | 13.04 | 100% |
| فَعّ (noun) | -0.71 | 10.09 | 13.52 | 100% |
| فُعُول (noun) | -0.71 | 4.65 | 6.9 | 100% |
| عَل (verb) | -0.69 | 9.33 | 11.87 | 100% |
| فَعا (noun) | -0.67 | 4.5 | 6.83 | 100% |
| عَلا (noun) | -0.67 | 0.7 | 1.45 | 100% |

### iʿrāb functions

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| مبتدأ>خبر | +1.48 | 9.17 | 5.64 | 100% |
| F:بدل | +1.43 | 8.55 | 5.22 | 100% |
| مضاف إليه>بدل | +1.39 | 3.12 | 1.28 | 100% |
| مضاف إليه>مضاف إليه | +1.29 | 10.85 | 6.8 | 100% |
| خبر>صفة | +1.26 | 1.26 | 0.51 | 100% |
| F:خبر | +1.17 | 16.84 | 11.56 | 100% |
| مضاف إليه>مبتدأ | +1.15 | 3.03 | 1.79 | 100% |
| خبر>فعل ماض | +1.14 | 1.38 | 0.7 | 100% |
| توكيد>اسم حرف ناسخ | +1.12 | 1.08 | 0.46 | 100% |
| F:مبتدأ | +1.11 | 28.53 | 21.23 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| حرف لا محل له>حرف لا محل له | -1.01 | 8.12 | 11.45 | 100% |
| مفعول به>حرف لا محل له | -1.00 | 1.41 | 2.26 | 100% |
| F:مفعول به | -0.95 | 22.46 | 26.28 | 100% |
| جار ومجرور>مفعول به | -0.94 | 2.83 | 4.2 | 100% |
| F:فعل أمر | -0.89 | 4.21 | 6.42 | 100% |
| فعل أمر>مفعول به | -0.86 | 0.8 | 1.58 | 100% |
| مفعول به>جار ومجرور | -0.84 | 3.6 | 4.58 | 100% |
| ظرف مكان>مضاف إليه | -0.82 | 1.99 | 2.76 | 100% |
| مضاف إليه>جار ومجرور | -0.81 | 6.02 | 7.64 | 100% |
| مفعول به>فعل أمر | -0.80 | 0.19 | 0.51 | 100% |

### iʿrāb links

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| بدل→مضاف إليه | +1.61 | 10.91 | 2.77 | 100% |
| بدل:-1 | +1.46 | 17.61 | 10.19 | 100% |
| تعلق→محذوف خبر | +1.18 | 13.24 | 8.88 | 100% |
| نعت→خبر | +1.15 | 4.26 | 1.92 | 100% |
| بدل:+1 | +1.06 | 1.66 | 0.38 | 100% |
| تعلق→محذوف صفة | +0.83 | 14.57 | 11.15 | 100% |
| بدل:-2-3 | +0.79 | 4.2 | 2.52 | 100% |
| بدل→جار ومجرور | +0.77 | 7.0 | 4.76 | 100% |
| بدل→مبتدأ | +0.77 | 1.18 | 0.49 | 100% |
| بدل:+4-7 | +0.74 | 0.63 | 0.14 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| تعلق:-4-7 | -1.04 | 12.88 | 16.52 | 100% |
| عطف جملة:-8+ | -1.03 | 0.35 | 1.39 | 100% |
| عطف جملة:-2-3 | -1.00 | 7.36 | 11.01 | 100% |
| عطف جملة:-4-7 | -0.99 | 2.35 | 4.78 | 100% |
| عطف:-4-7 | -0.98 | 4.56 | 7.8 | 100% |
| عطف جملة→فعل مضارع | -0.95 | 4.51 | 7.54 | 100% |
| تعلق→جار ومجرور | -0.93 | 5.46 | 8.44 | 100% |
| تعلق→معطوف | -0.92 | 2.04 | 4.66 | 100% |
| تعلق:-2-3 | -0.90 | 39.77 | 46.65 | 100% |
| عطف:-8+ | -0.84 | 1.04 | 2.71 | 100% |

### iʿrāb roles

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| R:PART_PREV | +1.75 | 2.0 | 0.63 | 100% |
| R:APPOS | +1.65 | 8.43 | 5.08 | 100% |
| GEN_CONS>APPOS | +1.63 | 2.47 | 0.81 | 100% |
| GEN_CONS>SUBJ | +1.54 | 3.0 | 1.56 | 100% |
| R:SUBOR_ANN_CONJ | +1.42 | 5.52 | 3.39 | 100% |
| SUBJ>PRED | +1.38 | 8.9 | 5.62 | 100% |
| R:SUBJ | +1.35 | 28.86 | 19.98 | 100% |
| R:COMPL | +1.26 | 1.83 | 0.75 | 100% |
| GEN_CONS>GEN_CONS | +1.25 | 11.17 | 7.08 | 100% |
| SUBOR_ANN_CONJ>SUBJ_COP_PART | +1.17 | 2.68 | 1.57 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| R:NON_INFLECT | -1.20 | 31.74 | 38.23 | 100% |
| NON_INFLECT>IV | -1.06 | 3.85 | 5.59 | 100% |
| R:PREP | -0.90 | 58.83 | 65.4 | 100% |
| R:CV | -0.86 | 4.04 | 6.03 | 100% |
| PREP_OBJ>NON_INFLECT | -0.79 | 2.43 | 3.24 | 100% |
| CV>OBJ | -0.79 | 1.07 | 1.86 | 100% |
| R:SUBOR_CONJ | -0.77 | 3.01 | 4.1 | 100% |
| ADV_PLCE>GEN_CONS | -0.77 | 2.24 | 3.12 | 100% |
| GEN_CONS>PREP | -0.76 | 4.14 | 5.38 | 100% |
| OBJ>NON_INFLECT | -0.76 | 1.48 | 2.19 | 100% |

## 4. Profiles

### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)

MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words used once.

| unit / measure | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | p (Mann–Whitney) |
|---|---|---|---|
| lemma/mattr | 0.483 ± 0.006 | 0.506 ± 0.006 | 1.7e-06 |
| lemma/mtld | 59.9 ± 2.3 | 62.9 ± 2.9 | 0.19 |
| lemma/yule_k | 95.9 ± 3.1 | 109.5 ± 5.7 | 0.004 |
| lemma/hapax | 0.233 ± 0.006 | 0.261 ± 0.006 | 9.8e-09 |
| lemma_nn/mattr | 0.483 ± 0.006 | 0.503 ± 0.006 | 3.6e-05 |
| lemma_nn/mtld | 58.7 ± 2.4 | 60.6 ± 3.3 | 0.6 |
| lemma_nn/yule_k | 102.3 ± 3.6 | 120.0 ± 7.3 | 0.0026 |
| lemma_nn/hapax | 0.237 ± 0.005 | 0.261 ± 0.005 | 7.3e-08 |
| form/mattr | 0.657 ± 0.006 | 0.672 ± 0.007 | 0.0018 |
| form/mtld | 222.1 ± 13.9 | 247.7 ± 20.6 | 0.16 |
| form/yule_k | 38.8 ± 1.9 | 42.1 ± 2.0 | 0.012 |
| form/hapax | 0.422 ± 0.007 | 0.456 ± 0.008 | 4.7e-08 |

Per unit (MATTR on lemmas without names):

| unit | MATTR | pieces |
|---|---|---|
| CuyunAkhbar 1st half | 0.499 | 41 |
| CuyunAkhbar 2nd half | 0.507 | 39 |
| KamilFiLugha 1st half | 0.483 | 34 |
| KamilFiLugha 2nd half | 0.483 | 34 |

### Quoting (per 1,000 words)

| | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) |
|---|---|---|
| Qur'an, woven in | 0.3 | 0.47 |
| Qur'an, quoted at length | 2.67 | 0.67 |
| hadith, woven in | 0.18 | 0.47 |
| hadith, quoted at length | 0.11 | 0.39 |
| proverbs, woven in | 0.09 | 0.12 |
| proverbs, quoted | 0.21 | 0.48 |
| isnads | 0.62 | 3.68 |

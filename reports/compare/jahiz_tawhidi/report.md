# al-Jāḥiẓ vs al-Tawḥīdī

> **Pipeline note (8 Dec 2026):** the analyses behind this report were made between 2 and 7 Dec, when 2a used الحالة الإعرابية and mood in choosing a reading, against the decision of 30 Nov (fixed in commit 3960e17). Measured on 50 of the comparison chunks: lemma, POS or pattern differ for 0.27% of words; about half of that is أنا, which commit 28665ea returns to the reading these analyses already had, so the remaining difference is about 0.1–0.15% of words (mostly names now read as names). Not rerun for so small a change; everything is rerun once after the next 2a model (morph_v10).

296 chunks of al-Jāḥiẓ (0255Jahiz.BayanWaTabyin, 0255Jahiz.Bukhala, 0255Jahiz.BursanWaCurjan, 0255Jahiz.Cuthmaniyya, 0255Jahiz.Hayawan, 0255Jahiz.Rasail, 0255Jahiz.TarbicWaTadwir), 219 chunks of al-Tawḥīdī (0414AbuHayyanTawhidi.AkhlaqWazirayn, 0414AbuHayyanTawhidi.Basair, 0414AbuHayyanTawhidi.Imtac); about 2,000 of the authors' own words each (quotations and isnads removed). Default pipeline: layer 1, 2a morph_v9, 2b irab_v7.

## 1. Can the system tell them apart?

Held out in turn: each book. Balanced accuracy over chunks (chance 50%).

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 79.5% | 88.6% |
| lemmas | 81.6% | 87.3% |
| POS 1-3-grams | 77.5% | 62.6% |
| patterns | 76.4% | 80.6% |
| iʿrāb (functions, links, roles) | 80.2% | 77.7% |
| lemma + function + POS + pattern | 84.3% | 84.8% |
| all of the above + iʿrāb | 86.0% | 84.5% |

Verdicts per held-out unit (all of the above + iʿrāb, logistic regression):

| held out | truth | chunks right | verdict |
|---|---|---|---|
| 0255Jahiz.BayanWaTabyin | al-Jāḥiẓ | 34/61 | al-Jāḥiẓ |
| 0255Jahiz.Bukhala | al-Jāḥiẓ | 22/22 | al-Jāḥiẓ |
| 0255Jahiz.BursanWaCurjan | al-Jāḥiẓ | 13/13 | al-Jāḥiẓ |
| 0255Jahiz.Cuthmaniyya | al-Jāḥiẓ | 24/24 | al-Jāḥiẓ |
| 0255Jahiz.Hayawan | al-Jāḥiẓ | 125/127 | al-Jāḥiẓ |
| 0255Jahiz.Rasail | al-Jāḥiẓ | 38/42 | al-Jāḥiẓ |
| 0255Jahiz.TarbicWaTadwir | al-Jāḥiẓ | 7/7 | al-Jāḥiẓ |
| 0414AbuHayyanTawhidi.AkhlaqWazirayn | al-Tawḥīdī | 26/26 | al-Tawḥīdī |
| 0414AbuHayyanTawhidi.Basair | al-Tawḥīdī | 109/141 | al-Tawḥīdī |
| 0414AbuHayyanTawhidi.Imtac | al-Tawḥīdī | 47/52 | al-Tawḥīdī |

## 2. Is each side consistent?

Mean cosine distance between unit profiles (all feature families): within a side 0.973, between the sides 1.187.

| unit | side | nearer its own side? |
|---|---|---|
| 0255Jahiz.BayanWaTabyin | al-Jāḥiẓ | yes |
| 0255Jahiz.Bukhala | al-Jāḥiẓ | yes |
| 0255Jahiz.BursanWaCurjan | al-Jāḥiẓ | yes |
| 0255Jahiz.Cuthmaniyya | al-Jāḥiẓ | yes |
| 0255Jahiz.Hayawan | al-Jāḥiẓ | yes |
| 0255Jahiz.Rasail | al-Jāḥiẓ | yes |
| 0255Jahiz.TarbicWaTadwir | al-Jāḥiẓ | yes |
| 0414AbuHayyanTawhidi.AkhlaqWazirayn | al-Tawḥīdī | yes |
| 0414AbuHayyanTawhidi.Basair | al-Tawḥīdī | yes |
| 0414AbuHayyanTawhidi.Imtac | al-Tawḥīdī | yes |

## 3. What separates them?

d: difference in chunk means in standard deviations (|d| ≥ 0.8 is large); rates per 1,000 words or tokens of the family; agree: share of the leading side's units that lean the same way.

### Function words and clitics

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| ذلك | +1.67 | 16.12 | 6.05 | 100% |
| أن | +0.94 | 23.61 | 16.91 | 86% |
| إنما | +0.89 | 3.25 | 1.74 | 86% |
| الذي | +0.79 | 7.13 | 4.77 | 86% |
| إلا | +0.72 | 6.54 | 4.64 | 100% |
| لم | +0.71 | 9.57 | 6.88 | 100% |
| في | +0.66 | 37.54 | 32.98 | 100% |
| ـهم (suffix) | +0.65 | 15.65 | 9.84 | 86% |
| وـ (proclitic) | +0.62 | 187.91 | 172.24 | 100% |
| من | +0.62 | 47.12 | 42.28 | 86% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| بـ (proclitic) | -1.04 | 23.13 | 28.9 | 100% |
| ب | -0.94 | 6.3 | 8.86 | 100% |
| إلى | -0.88 | 10.85 | 14.84 | 100% |
| هكذا | -0.85 | 0.16 | 0.72 | 100% |
| ما | -0.84 | 16.61 | 21.64 | 100% |
| هذا | -0.79 | 10.04 | 14.73 | 100% |
| ذاك | -0.78 | 0.24 | 0.76 | 100% |
| يا | -0.71 | 1.68 | 3.55 | 100% |
| ل | -0.67 | 12.25 | 15.52 | 100% |
| أنت | -0.65 | 1.06 | 2.05 | 100% |

### Lemmas

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| ذلك | +1.57 | 13.44 | 5.01 | 100% |
| كان | +1.14 | 21.02 | 14.46 | 100% |
| زعم | +0.99 | 1.87 | 0.37 | 100% |
| ذكر | +0.98 | 3.72 | 1.57 | 100% |
| جميع | +0.89 | 1.61 | 0.62 | 100% |
| أن | +0.88 | 19.64 | 13.86 | 71% |
| إنما | +0.88 | 2.69 | 1.42 | 86% |
| موضع | +0.83 | 1.34 | 0.55 | 100% |
| الذي | +0.75 | 5.89 | 3.94 | 86% |
| لم | +0.74 | 7.9 | 5.53 | 100% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| طويل | -0.99 | 0.27 | 1.08 | 100% |
| إلى | -0.87 | 8.82 | 11.97 | 100% |
| ب | -0.87 | 5.17 | 7.18 | 100% |
| هذا | -0.77 | 8.17 | 12.35 | 100% |
| ما | -0.76 | 13.63 | 17.47 | 100% |
| يا | -0.75 | 1.29 | 2.74 | 100% |
| فعل | -0.72 | 0.71 | 1.42 | 100% |
| ل | -0.71 | 9.9 | 12.42 | 100% |
| نفس | -0.68 | 2.44 | 3.98 | 100% |
| عقل | -0.68 | 0.78 | 1.8 | 100% |

### Part-of-speech sequences (أقسام الكلم)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| أداة مصدرية أو شرطية (أنْ، أنّ، إنْ، لو) | +0.81 | 8.25 | 6.23 | 71% |
| ظرف | +0.80 | 2.03 | 1.29 | 100% |
| اسم + ظرف | +0.74 | 1.13 | 0.66 | 100% |
| أداة مصدرية أو شرطية + اسم | +0.68 | 1.97 | 1.29 | 86% |
| اسم + أداة مصدرية أو شرطية | +0.67 | 2.95 | 2.19 | 71% |
| اسم إشارة + حرف جر | +0.67 | 0.72 | 0.43 | 71% |
| اسم إشارة + حرف جر + اسم | +0.67 | 0.49 | 0.28 | 71% |
| اسم + اسم + ظرف | +0.67 | 0.48 | 0.26 | 100% |
| حرف | +0.66 | 1.95 | 1.43 | 100% |
| حرف داخل على الفعل + فعل | +0.64 | 2.79 | 2.22 | 100% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| فعل + حرف جر + فعل | -0.95 | 1.27 | 1.9 | 100% |
| صفة | -0.89 | 14.06 | 16.65 | 100% |
| صفة + اسم | -0.89 | 4.84 | 6.24 | 100% |
| اسم + فعل + صفة | -0.89 | 0.97 | 1.64 | 100% |
| حرف نداء | -0.87 | 0.48 | 1.08 | 100% |
| حرف جر + اسم + فعل | -0.86 | 4.26 | 5.44 | 67% |
| صفة + اسم + اسم | -0.82 | 1.75 | 2.44 | 100% |
| اسم + حرف جر + فعل | -0.80 | 1.03 | 1.42 | 100% |
| اسم + فعل | -0.76 | 22.75 | 26.97 | 67% |
| اسم + صفة + اسم | -0.76 | 2.37 | 3.31 | 100% |

### Patterns (awzān)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| فالُوا (فعل) | +1.10 | 4.75 | 1.45 | 100% |
| فَيْع (فعل) | +0.74 | 4.65 | 2.86 | 86% |
| أَفْعَل (صفة) | +0.72 | 3.15 | 1.8 | 100% |
| فِعال (اسم) | +0.69 | 16.1 | 11.97 | 71% |
| فَعَلُوا (فعل) | +0.68 | 2.15 | 1.06 | 100% |
| مَوْعِل (اسم) | +0.68 | 1.82 | 0.94 | 100% |
| أَفُعّ (اسم) | +0.66 | 1.14 | 0.5 | 100% |
| فُعَيْل (اسم) | +0.63 | 3.27 | 1.55 | 71% |
| أَفْعال (اسم) | +0.62 | 10.44 | 7.61 | 100% |
| يَفُول (فعل) | +0.62 | 9.95 | 7.41 | 100% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| فَعْلِي (اسم) | -1.01 | 0.64 | 1.95 | 100% |
| فَعِلْت (فعل) | -0.89 | 1.23 | 2.48 | 100% |
| فاعِل (صفة) | -0.87 | 2.74 | 4.67 | 100% |
| فَعَلْت (فعل) | -0.78 | 3.23 | 5.63 | 100% |
| فِيل (فعل) | -0.78 | 1.62 | 3.47 | 67% |
| فُلْت (فعل) | -0.75 | 3.14 | 5.98 | 100% |
| فاعِيَة (اسم) | -0.74 | 1.11 | 2.13 | 100% |
| مَفْعُول (صفة) | -0.72 | 1.97 | 3.4 | 100% |
| فَعاء (اسم) | -0.71 | 1.88 | 3.22 | 100% |
| فَعِيل (صفة) | -0.67 | 5.96 | 8.25 | 100% |

### iʿrāb functions

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| اسم مجرور>مضاف إليه | +1.41 | 11.79 | 8.3 | 100% |
| مضاف إليه>حرف لا محل له | +1.19 | 8.82 | 6.55 | 100% |
| F:حرف لا محل له | +1.11 | 95.38 | 83.27 | 86% |
| F:مضاف إليه | +1.11 | 63.55 | 51.81 | 100% |
| مضاف إليه>مضاف إليه | +1.00 | 8.52 | 5.0 | 100% |
| F:اسم فعل ناسخ | +0.99 | 5.26 | 3.53 | 100% |
| F:اسم مجرور | +0.91 | 39.82 | 34.5 | 100% |
| حرف لا محل له>اسم مجرور | +0.91 | 39.72 | 34.34 | 100% |
| حرف لا محل له>حرف لا محل له | +0.89 | 13.23 | 10.13 | 100% |
| فعل ماض>اسم فعل ناسخ | +0.81 | 3.06 | 2.05 | 100% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| F:جار ومجرور | -1.63 | 49.26 | 59.91 | 100% |
| F:خبر | -1.20 | 12.96 | 18.34 | 100% |
| F:مبتدأ | -1.18 | 22.58 | 29.07 | 100% |
| مبتدأ>جار ومجرور | -1.09 | 1.64 | 2.76 | 100% |
| مبتدأ>خبر | -0.98 | 6.38 | 9.17 | 100% |
| جار ومجرور>جار ومجرور | -0.96 | 4.65 | 6.84 | 100% |
| F:فعل أمر | -0.91 | 2.51 | 4.66 | 100% |
| خبر>مبتدأ | -0.90 | 0.87 | 2.04 | 100% |
| جار ومجرور>خبر | -0.87 | 0.67 | 1.23 | 100% |
| فعل ماض>جار ومجرور | -0.82 | 9.66 | 11.98 | 100% |

### iʿrāb links

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| عطف→مضاف إليه | +0.76 | 8.7 | 5.65 | 86% |
| عطف→مفعول به | +0.72 | 5.22 | 3.64 | 100% |
| عطف جملة→حرف لا محل له | +0.68 | 2.37 | 0.93 | 100% |
| تعلق→حرف لا محل له | +0.67 | 10.26 | 7.73 | 100% |
| توكيد:+1 | +0.64 | 2.14 | 1.26 | 100% |
| عطف:-1 | +0.60 | 29.63 | 23.64 | 71% |
| بدل→مضاف إليه | +0.55 | 4.53 | 2.31 | 71% |
| عطف→اسم مجرور | +0.53 | 8.69 | 6.56 | 71% |
| تعلق:-4-7 | +0.48 | 16.92 | 15.21 | 100% |
| عطف→خبر فعل ناسخ | +0.46 | 1.43 | 0.82 | 100% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| تعلق→فعل أمر | -0.80 | 3.41 | 6.42 | 100% |
| بدل→منادي | -0.68 | 0.77 | 1.68 | 100% |
| نعت→جار ومجرور | -0.65 | 3.32 | 4.85 | 100% |
| تعلق:-1 | -0.63 | 98.82 | 105.94 | 100% |
| تعلق→حال | -0.61 | 0.91 | 1.89 | 100% |
| hidden:yes | -0.57 | 147.17 | 161.94 | 33% |
| تعلق→خبر | -0.52 | 9.77 | 12.32 | 100% |
| عطف→مبتدأ | -0.51 | 4.39 | 6.1 | 100% |
| نعت:+2-3 | -0.50 | 0.58 | 1.01 | 100% |
| تعلق→فاعل | -0.48 | 6.87 | 9.27 | 67% |

### iʿrāb roles

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| PREP_OBJ>GEN_CONS | +1.12 | 16.65 | 13.45 | 100% |
| R:GEN_CONS | +1.10 | 61.58 | 50.25 | 100% |
| GEN_CONS>GEN_CONS | +0.94 | 8.68 | 5.13 | 100% |
| R:SUBJ_COP_V | +0.94 | 7.35 | 5.33 | 100% |
| R:IV_COP | +0.94 | 3.31 | 2.01 | 100% |
| R:SUBOR_ANN_CONJ | +0.91 | 6.73 | 4.26 | 86% |
| SUBOR_ANN_CONJ>SUBJ_COP_PART | +0.87 | 3.61 | 2.08 | 86% |
| R:PART_PREV | +0.77 | 1.32 | 0.76 | 86% |
| SUBJ_COP_PART>GEN_CONS | +0.75 | 1.09 | 0.66 | 100% |
| GEN_CONS>CONJ_N | +0.72 | 6.83 | 4.8 | 100% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| R:PRED | -1.22 | 11.15 | 16.04 | 100% |
| R:SUBJ | -1.16 | 21.21 | 27.96 | 100% |
| SUBJ>PRED | -1.00 | 6.19 | 8.98 | 100% |
| R:CV | -0.93 | 2.37 | 4.43 | 100% |
| SUBJ>PREP_OBJ | -0.92 | 0.77 | 1.41 | 100% |
| PRED>SUBJ | -0.85 | 0.79 | 1.86 | 100% |
| PREP_OBJ>CONJ | -0.75 | 2.87 | 3.89 | 100% |
| R:VOC_PART | -0.75 | 0.95 | 1.94 | 100% |
| AGNT>PREP_OBJ | -0.74 | 1.47 | 2.11 | 100% |
| OBJ>CONJ | -0.73 | 2.57 | 3.57 | 100% |

## 4. Profiles

### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)

MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words used once.

| unit / measure | al-Jāḥiẓ | al-Tawḥīdī | p (Mann–Whitney) |
|---|---|---|---|
| lemma/mattr | 0.500 ± 0.004 | 0.564 ± 0.006 | 3.8e-45 |
| lemma/mtld | 63.6 ± 1.7 | 92.4 ± 3.7 | 3.5e-37 |
| lemma/yule_k | 93.4 ± 2.8 | 77.4 ± 2.1 | 9.7e-24 |
| lemma/hapax | 0.258 ± 0.004 | 0.325 ± 0.006 | 4.1e-50 |
| lemma_nn/mattr | 0.498 ± 0.004 | 0.563 ± 0.006 | 3e-47 |
| lemma_nn/mtld | 61.0 ± 1.7 | 88.5 ± 3.6 | 7.9e-37 |
| lemma_nn/yule_k | 98.2 ± 3.0 | 81.7 ± 2.2 | 1.5e-20 |
| lemma_nn/hapax | 0.258 ± 0.004 | 0.325 ± 0.005 | 2.7e-51 |
| form/mattr | 0.669 ± 0.004 | 0.719 ± 0.005 | 1.1e-39 |
| form/mtld | 247.5 ± 11.3 | 426.4 ± 24.0 | 3.7e-33 |
| form/yule_k | 41.9 ± 1.6 | 32.2 ± 1.0 | 4.6e-34 |
| form/hapax | 0.449 ± 0.005 | 0.521 ± 0.006 | 2.7e-47 |

Per unit (MATTR on lemmas without names):

| unit | MATTR | pieces |
|---|---|---|
| 0255Jahiz.BayanWaTabyin | 0.515 | 61 |
| 0255Jahiz.Bukhala | 0.509 | 22 |
| 0255Jahiz.BursanWaCurjan | 0.501 | 13 |
| 0255Jahiz.Cuthmaniyya | 0.450 | 24 |
| 0255Jahiz.Hayawan | 0.490 | 127 |
| 0255Jahiz.Rasail | 0.514 | 42 |
| 0255Jahiz.TarbicWaTadwir | 0.528 | 7 |
| 0414AbuHayyanTawhidi.AkhlaqWazirayn | 0.576 | 26 |
| 0414AbuHayyanTawhidi.Basair | 0.571 | 140 |
| 0414AbuHayyanTawhidi.Imtac | 0.536 | 52 |

### Quoting (per 1,000 words)

| | al-Jāḥiẓ | al-Tawḥīdī |
|---|---|---|
| Qur'an, woven in | 0.28 | 0.4 |
| Qur'an, quoted at length | 1.1 | 0.95 |
| hadith, woven in | 0.22 | 0.19 |
| hadith, quoted at length | 0.17 | 0.17 |
| proverbs, woven in | 0.11 | 0.12 |
| proverbs, quoted | 0.25 | 0.16 |
| isnads | 0.47 | 0.65 |

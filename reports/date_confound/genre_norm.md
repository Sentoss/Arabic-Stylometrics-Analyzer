# Date as a confound: `reports/genre_norm/evaluation.json`

> **Pipeline note (8 Dec 2026):** the analyses behind this report were made between 2 and 7 Dec, when 2a used الحالة الإعرابية and mood in choosing a reading, against the decision of 30 Nov (fixed in commit 3960e17). Measured on 50 of the comparison chunks: lemma, POS or pattern differ for 0.27% of words; about half of that is أنا, which commit 28665ea returns to the reading these analyses already had, so the remaining difference is about 0.1–0.15% of words (mostly names now read as names). Not rerun for so small a change; everything is rerun once after the next 2a model (morph_v10).

19 candidates (255–429 AH). For the wrongly attributed books: mean gap in death dates between the true and the chosen author, against two baselines (any other candidate; other candidates with a book in the same genre). p: chance of a gap this small if the wrong author were drawn from that baseline.

| features | method | wrong / books | gap (AH) | any other: gap, p | same genre: gap, p | within 50 years (same-genre baseline) |
|---|---|---|---|---|---|---|
| surface words (300) | none/delta | 41/67 | 55.3 | 63.0, 0.114 | 60.4, 0.180 | 58% (49%) |
| surface words (300) | none/cosine | 37/67 | 51.6 | 62.9, 0.043 | 59.4, 0.081 | 57% (50%) |
| surface words (300) | none/logreg | 30/67 | 63.2 | 60.8, 0.637 | 60.5, 0.665 | 40% (48%) |
| surface words (300) | centre/delta | 41/67 | 57.8 | 64.4, 0.151 | 62.5, 0.209 | 56% (48%) |
| surface words (300) | centre/cosine | 35/67 | 55.7 | 63.6, 0.119 | 59.4, 0.266 | 60% (50%) |
| surface words (300) | centre/logreg | 30/67 | 58.7 | 61.1, 0.368 | 59.0, 0.487 | 47% (49%) |
| surface words (300) | score/delta | 41/67 | 52.5 | 64.7, 0.027 | 63.0, 0.037 | 58% (47%) |
| surface words (300) | score/cosine | 36/67 | 52.0 | 61.7, 0.070 | 58.0, 0.155 | 58% (50%) |
| surface words (300) | score/logreg | 31/67 | 69.5 | 59.9, 0.909 | 59.6, 0.942 | 36% (49%) |
| lemmas (300) | none/delta | 41/67 | 51.6 | 64.3, 0.022 | 61.2, 0.046 | 61% (49%) |
| lemmas (300) | none/cosine | 35/67 | 53.2 | 63.1, 0.071 | 60.2, 0.116 | 57% (50%) |
| lemmas (300) | none/logreg | 32/67 | 56.8 | 61.5, 0.255 | 60.6, 0.282 | 50% (48%) |
| lemmas (300) | centre/delta | 37/67 | 54.4 | 63.3, 0.090 | 59.9, 0.179 | 57% (50%) |
| lemmas (300) | centre/cosine | 35/67 | 54.6 | 63.6, 0.089 | 61.2, 0.148 | 60% (49%) |
| lemmas (300) | centre/logreg | 33/67 | 61.2 | 61.9, 0.462 | 60.2, 0.561 | 52% (49%) |
| lemmas (300) | score/delta | 41/67 | 48.4 | 65.2, 0.004 | 61.7, 0.010 | 58% (49%) |
| lemmas (300) | score/cosine | 36/67 | 62.0 | 62.2, 0.486 | 60.3, 0.611 | 47% (48%) |
| lemmas (300) | score/logreg | 28/67 | 60.8 | 62.4, 0.425 | 62.5, 0.408 | 54% (47%) |
| function words + clitics (150) | none/delta | 51/67 | 54.9 | 66.9, 0.020 | 63.0, 0.068 | 55% (49%) |
| function words + clitics (150) | none/cosine | 40/67 | 50.1 | 63.9, 0.016 | 62.7, 0.016 | 52% (47%) |
| function words + clitics (150) | none/logreg | 37/67 | 60.9 | 63.0, 0.378 | 61.4, 0.471 | 43% (47%) |
| function words + clitics (150) | centre/delta | 43/67 | 61.5 | 64.9, 0.295 | 63.3, 0.374 | 58% (48%) |
| function words + clitics (150) | centre/cosine | 39/67 | 50.1 | 62.8, 0.025 | 61.0, 0.027 | 54% (48%) |
| function words + clitics (150) | centre/logreg | 37/67 | 59.6 | 63.1, 0.301 | 62.6, 0.310 | 49% (46%) |
| function words + clitics (150) | score/delta | 49/67 | 58.8 | 67.8, 0.067 | 65.3, 0.129 | 49% (47%) |
| function words + clitics (150) | score/cosine | 39/67 | 61.1 | 63.8, 0.338 | 62.1, 0.438 | 44% (48%) |
| function words + clitics (150) | score/logreg | 39/67 | 50.5 | 63.8, 0.023 | 62.5, 0.022 | 59% (46%) |
| POS 1-3-grams (300) | none/delta | 43/67 | 63.1 | 64.0, 0.431 | 61.2, 0.631 | 44% (49%) |
| POS 1-3-grams (300) | none/cosine | 40/67 | 59.6 | 63.5, 0.265 | 63.1, 0.274 | 50% (48%) |
| POS 1-3-grams (300) | none/logreg | 34/67 | 58.7 | 62.5, 0.286 | 59.7, 0.434 | 50% (50%) |
| POS 1-3-grams (300) | centre/delta | 41/67 | 65.8 | 65.5, 0.524 | 64.9, 0.562 | 46% (48%) |
| POS 1-3-grams (300) | centre/cosine | 43/67 | 59.8 | 63.9, 0.254 | 61.2, 0.395 | 46% (48%) |
| POS 1-3-grams (300) | centre/logreg | 32/67 | 67.0 | 62.8, 0.724 | 58.8, 0.908 | 44% (51%) |
| POS 1-3-grams (300) | score/delta | 41/67 | 49.9 | 65.8, 0.007 | 63.3, 0.010 | 61% (48%) |
| POS 1-3-grams (300) | score/cosine | 39/67 | 57.9 | 62.4, 0.248 | 61.2, 0.290 | 46% (49%) |
| POS 1-3-grams (300) | score/logreg | 34/67 | 68.5 | 62.7, 0.796 | 60.0, 0.919 | 41% (50%) |
| patterns (300) | none/delta | 41/67 | 58.6 | 64.2, 0.195 | 60.7, 0.362 | 49% (49%) |
| patterns (300) | none/cosine | 40/67 | 56.5 | 62.7, 0.168 | 60.6, 0.240 | 55% (49%) |
| patterns (300) | none/logreg | 37/67 | 61.1 | 63.1, 0.386 | 61.5, 0.482 | 51% (47%) |
| patterns (300) | centre/delta | 39/67 | 62.6 | 66.2, 0.297 | 60.6, 0.630 | 46% (50%) |
| patterns (300) | centre/cosine | 39/67 | 65.4 | 65.2, 0.510 | 60.9, 0.783 | 44% (51%) |
| patterns (300) | centre/logreg | 39/67 | 61.8 | 62.9, 0.439 | 60.6, 0.586 | 51% (49%) |
| patterns (300) | score/delta | 38/67 | 51.0 | 65.2, 0.016 | 61.6, 0.041 | 55% (49%) |
| patterns (300) | score/cosine | 40/67 | 55.2 | 63.1, 0.112 | 61.0, 0.152 | 55% (49%) |
| patterns (300) | score/logreg | 34/67 | 52.8 | 63.7, 0.060 | 61.9, 0.072 | 56% (48%) |
| char 3-4-grams (1000) | none/delta | 37/67 | 52.0 | 63.8, 0.037 | 59.8, 0.089 | 62% (50%) |
| char 3-4-grams (1000) | none/cosine | 36/67 | 54.7 | 61.3, 0.157 | 59.1, 0.225 | 56% (49%) |
| char 3-4-grams (1000) | none/logreg | 33/67 | 68.5 | 62.1, 0.817 | 58.9, 0.942 | 39% (49%) |
| char 3-4-grams (1000) | centre/delta | 37/67 | 54.3 | 62.8, 0.098 | 59.8, 0.171 | 57% (49%) |
| char 3-4-grams (1000) | centre/cosine | 38/67 | 60.6 | 62.9, 0.363 | 59.9, 0.549 | 53% (49%) |
| char 3-4-grams (1000) | centre/logreg | 34/67 | 67.1 | 62.3, 0.769 | 59.0, 0.917 | 38% (49%) |
| char 3-4-grams (1000) | score/delta | 37/67 | 48.0 | 65.0, 0.006 | 60.6, 0.014 | 70% (50%) |
| char 3-4-grams (1000) | score/cosine | 33/67 | 55.6 | 60.7, 0.233 | 57.6, 0.373 | 52% (51%) |
| char 3-4-grams (1000) | score/logreg | 30/67 | 56.8 | 60.6, 0.300 | 57.2, 0.478 | 50% (50%) |
| lemma+function+POS+pattern | none/delta | 42/67 | 58.0 | 64.9, 0.139 | 62.3, 0.221 | 52% (48%) |
| lemma+function+POS+pattern | none/cosine | 40/67 | 63.8 | 63.0, 0.553 | 61.7, 0.651 | 48% (47%) |
| lemma+function+POS+pattern | none/logreg | 27/67 | 61.6 | 60.3, 0.574 | 60.1, 0.592 | 41% (48%) |
| lemma+function+POS+pattern | centre/delta | 36/67 | 58.0 | 63.3, 0.212 | 60.5, 0.340 | 50% (50%) |
| lemma+function+POS+pattern | centre/cosine | 37/67 | 56.8 | 62.6, 0.194 | 59.7, 0.306 | 54% (50%) |
| lemma+function+POS+pattern | centre/logreg | 32/67 | 61.8 | 62.3, 0.477 | 60.5, 0.582 | 50% (49%) |
| lemma+function+POS+pattern | score/delta | 41/67 | 52.1 | 65.9, 0.016 | 63.3, 0.028 | 56% (48%) |
| lemma+function+POS+pattern | score/cosine | 36/67 | 67.9 | 62.4, 0.793 | 60.4, 0.897 | 39% (49%) |
| lemma+function+POS+pattern | score/logreg | 25/67 | 68.8 | 62.1, 0.790 | 61.7, 0.834 | 40% (49%) |
| iʿrāb: all three | none/delta | 42/67 | 57.3 | 65.0, 0.115 | 59.4, 0.358 | 52% (51%) |
| iʿrāb: all three | none/cosine | 37/67 | 58.5 | 63.7, 0.222 | 61.3, 0.320 | 49% (49%) |
| iʿrāb: all three | none/logreg | 32/67 | 58.1 | 61.7, 0.314 | 60.0, 0.381 | 47% (48%) |
| iʿrāb: all three | centre/delta | 41/67 | 51.5 | 64.3, 0.018 | 62.3, 0.029 | 58% (48%) |
| iʿrāb: all three | centre/cosine | 39/67 | 59.9 | 62.9, 0.330 | 62.9, 0.317 | 44% (46%) |
| iʿrāb: all three | centre/logreg | 36/67 | 58.1 | 60.9, 0.345 | 59.4, 0.412 | 50% (49%) |
| iʿrāb: all three | score/delta | 41/67 | 63.8 | 66.2, 0.352 | 60.7, 0.714 | 42% (50%) |
| iʿrāb: all three | score/cosine | 40/67 | 67.1 | 64.1, 0.678 | 61.7, 0.827 | 40% (48%) |
| iʿrāb: all three | score/logreg | 32/67 | 53.6 | 62.3, 0.112 | 60.0, 0.147 | 53% (49%) |
| function words + iʿrāb | none/delta | 39/67 | 59.0 | 64.3, 0.207 | 59.9, 0.434 | 49% (51%) |
| function words + iʿrāb | none/cosine | 37/67 | 59.6 | 63.0, 0.312 | 60.6, 0.438 | 43% (49%) |
| function words + iʿrāb | none/logreg | 31/67 | 56.9 | 61.1, 0.283 | 62.1, 0.217 | 55% (46%) |
| function words + iʿrāb | centre/delta | 37/67 | 58.1 | 63.2, 0.221 | 60.8, 0.328 | 49% (48%) |
| function words + iʿrāb | centre/cosine | 41/67 | 52.6 | 62.8, 0.057 | 61.0, 0.065 | 51% (47%) |
| function words + iʿrāb | centre/logreg | 33/67 | 58.7 | 61.9, 0.320 | 61.4, 0.323 | 52% (47%) |
| function words + iʿrāb | score/delta | 41/67 | 59.8 | 65.7, 0.180 | 62.1, 0.344 | 46% (48%) |
| function words + iʿrāb | score/cosine | 39/67 | 67.4 | 62.6, 0.775 | 59.7, 0.913 | 38% (49%) |
| function words + iʿrāb | score/logreg | 31/67 | 49.8 | 61.8, 0.049 | 63.0, 0.020 | 61% (46%) |
| combined + iʿrāb | none/delta | 37/67 | 55.0 | 63.6, 0.098 | 58.5, 0.275 | 57% (51%) |
| combined + iʿrāb | none/cosine | 35/67 | 56.0 | 61.6, 0.203 | 58.8, 0.316 | 49% (50%) |
| combined + iʿrāb | none/logreg | 28/67 | 54.2 | 60.8, 0.183 | 58.4, 0.263 | 54% (49%) |
| combined + iʿrāb | centre/delta | 34/67 | 61.2 | 63.2, 0.388 | 59.9, 0.594 | 47% (51%) |
| combined + iʿrāb | centre/cosine | 39/67 | 57.3 | 62.9, 0.193 | 61.1, 0.254 | 51% (48%) |
| combined + iʿrāb | centre/logreg | 31/67 | 58.9 | 62.0, 0.342 | 59.9, 0.445 | 52% (50%) |
| combined + iʿrāb | score/delta | 37/67 | 48.5 | 64.9, 0.006 | 59.9, 0.024 | 62% (50%) |
| combined + iʿrāb | score/cosine | 35/67 | 65.9 | 61.3, 0.761 | 57.3, 0.934 | 37% (51%) |
| combined + iʿrāb | score/logreg | 30/67 | 62.8 | 62.9, 0.496 | 60.4, 0.651 | 47% (48%) |

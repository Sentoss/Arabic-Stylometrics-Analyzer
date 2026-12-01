# Layer 3 on the 574 `sample_syn` chunks: first run vs morph_v9 + iʿrāb (2 Dec 2026)

Same chunks, same 19 candidate authors, same classifier (logistic regression, noise0). Scores are chunk % / book % (67 books) / same-genre books / cross-genre books. One book = 1.5 points; one chunk ≈ 0.2 points.

- **First run:** layer 1 + CAMeL's MSA disambiguator + the Classical supplement (`analyzed_l2`).
- **This run:** layer 1 + 2a morph_v9 (Lane/Arramooz, stem pattern) → `analyzed_v9`; 2b irab_v7 → `irab_v9`. CATiB parses unchanged.

| Configuration | First run | This run |
|---|---|---|
| surface words (300) | 38.4 / 41.8 / 27/55 / 1/12 | 38.2 / 41.8 / 27/55 / 1/12 |
| function words + clitics (150) | 31.5 / 38.8 / 25/55 / 1/12 | 31.9 / 35.8 / 23/55 / 1/12 |
| POS 1-3-grams (300) | 34.0 / 38.8 / 26/55 / 0/12 | 36.9 / 47.8 / 32/55 / 0/12 |
| lemma+function+POS+pattern | 40.3 / 46.3 / 30/55 / 1/12 | 40.0 / 52.2 / 33/55 / 2/12 |
| syntax: dependencies (200) | 29.5 / 43.3 / 29/55 / 0/12 | 29.5 / 43.3 / 29/55 / 0/12 |
| syntax: clause frames (150) | 21.6 / 26.9 / 18/55 / 0/12 | 21.6 / 26.9 / 18/55 / 0/12 |
| syntax: distances (60) | 23.9 / 31.3 / 20/55 / 1/12 | 23.9 / 31.3 / 20/55 / 1/12 |
| syntax: all three | 28.4 / 35.8 / 23/55 / 1/12 | 28.4 / 35.8 / 23/55 / 1/12 |
| function words + syntax | 35.7 / 46.3 / 30/55 / 1/12 | 34.9 / 43.3 / 29/55 / 0/12 |
| combined + syntax | 40.3 / 50.7 / 34/55 / 0/12 | 40.2 / 46.3 / 31/55 / 0/12 |
| iʿrāb: functions (200) | — | 29.0 / 43.3 / 27/55 / 2/12 |
| iʿrāb: links (150) | — | 25.7 / 40.3 / 27/55 / 0/12 |
| iʿrāb: roles (150) | — | 33.2 / 43.3 / 27/55 / 2/12 |
| iʿrāb: all three | — | 36.1 / 47.8 / 30/55 / 2/12 |
| CATiB + iʿrāb | — | 37.8 / 46.3 / 31/55 / 0/12 |
| function words + iʿrāb | — | 38.2 / 47.8 / 30/55 / 2/12 |
| combined + iʿrāb | — | 42.5 / 50.7 / 32/55 / 2/12 |
| combined + syntax + iʿrāb | — | 42.3 / 49.3 / 33/55 / 0/12 |

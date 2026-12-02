# Date as a confound: `reports/layer3_s40/evaluation.json`

19 candidates (255–429 AH). For the wrongly attributed books: mean gap in death dates between the true and the chosen author, against two baselines (any other candidate; other candidates with a book in the same genre). p: chance of a gap this small if the wrong author were drawn from that baseline.

| features | method | wrong / books | gap (AH) | any other: gap, p | same genre: gap, p | within 50 years (same-genre baseline) |
|---|---|---|---|---|---|---|
| surface words (300) | delta | 40/67 | 56.3 | 62.5, 0.167 | 60.0, 0.248 | 57% (49%) |
| surface words (300) | cosine | 37/67 | 51.5 | 62.9, 0.041 | 59.4, 0.080 | 57% (50%) |
| surface words (300) | logreg | 30/67 | 63.4 | 60.8, 0.647 | 60.5, 0.674 | 40% (48%) |
| surface words (300) | svm | 30/67 | 54.7 | 60.5, 0.205 | 57.7, 0.309 | 50% (50%) |
| lemmas (300) | delta | 40/67 | 48.0 | 63.7, 0.006 | 60.0, 0.016 | 65% (49%) |
| lemmas (300) | cosine | 36/67 | 49.8 | 63.1, 0.023 | 60.9, 0.031 | 61% (49%) |
| lemmas (300) | logreg | 32/67 | 61.3 | 61.7, 0.476 | 60.9, 0.531 | 44% (48%) |
| lemmas (300) | svm | 33/67 | 52.9 | 61.3, 0.110 | 60.1, 0.129 | 55% (48%) |
| function words + clitics (150) | delta | 51/67 | 57.3 | 66.3, 0.060 | 61.0, 0.241 | 45% (50%) |
| function words + clitics (150) | cosine | 41/67 | 55.5 | 62.7, 0.127 | 61.0, 0.168 | 51% (49%) |
| function words + clitics (150) | logreg | 37/67 | 61.8 | 63.2, 0.419 | 61.4, 0.529 | 43% (48%) |
| function words + clitics (150) | svm | 41/67 | 55.2 | 62.1, 0.135 | 60.7, 0.168 | 51% (48%) |
| POS 1-3-grams (300) | delta | 47/67 | 60.3 | 66.4, 0.156 | 63.1, 0.304 | 45% (49%) |
| POS 1-3-grams (300) | cosine | 42/67 | 61.4 | 64.7, 0.298 | 61.8, 0.480 | 40% (49%) |
| POS 1-3-grams (300) | logreg | 35/67 | 57.3 | 63.4, 0.189 | 58.5, 0.417 | 49% (51%) |
| POS 1-3-grams (300) | svm | 34/67 | 42.8 | 60.9, 0.004 | 55.3, 0.013 | 62% (52%) |
| patterns (300) | delta | 40/67 | 58.0 | 63.6, 0.196 | 59.5, 0.404 | 50% (50%) |
| patterns (300) | cosine | 40/67 | 53.8 | 63.0, 0.079 | 59.5, 0.150 | 55% (49%) |
| patterns (300) | logreg | 37/67 | 62.8 | 62.2, 0.535 | 60.5, 0.657 | 49% (48%) |
| patterns (300) | svm | 38/67 | 64.1 | 62.5, 0.601 | 60.4, 0.743 | 50% (48%) |
| char 3-4-grams (1000) | delta | 37/67 | 52.0 | 63.8, 0.039 | 59.8, 0.088 | 62% (50%) |
| char 3-4-grams (1000) | cosine | 36/67 | 54.7 | 61.3, 0.157 | 59.1, 0.224 | 56% (49%) |
| char 3-4-grams (1000) | logreg | 35/67 | 60.9 | 62.1, 0.430 | 60.5, 0.525 | 46% (48%) |
| char 3-4-grams (1000) | svm | 32/67 | 55.2 | 62.0, 0.164 | 58.6, 0.290 | 56% (49%) |
| lemma+function+POS+pattern | delta | 41/67 | 52.3 | 64.6, 0.025 | 58.7, 0.133 | 63% (52%) |
| lemma+function+POS+pattern | cosine | 35/67 | 56.7 | 61.5, 0.232 | 59.3, 0.327 | 51% (50%) |
| lemma+function+POS+pattern | logreg | 27/67 | 56.9 | 60.8, 0.311 | 60.2, 0.319 | 44% (49%) |
| lemma+function+POS+pattern | svm | 31/67 | 48.5 | 59.9, 0.048 | 59.3, 0.039 | 58% (47%) |

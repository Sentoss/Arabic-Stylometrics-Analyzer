# Date as a confound: `reports/syntax_v9/evaluation.json`

19 candidates (255–429 AH). For the wrongly attributed books: mean gap in death dates between the true and the chosen author, against two baselines (any other candidate; other candidates with a book in the same genre). p: chance of a gap this small if the wrong author were drawn from that baseline.

| features | method | wrong / books | gap (AH) | any other: gap, p | same genre: gap, p | within 50 years (same-genre baseline) |
|---|---|---|---|---|---|---|
| surface words (300) | logreg | 39/67 | 57.9 | 62.3, 0.246 | 57.5, 0.531 | 44% (50%) |
| function words + clitics (150) | logreg | 43/67 | 58.8 | 62.2, 0.293 | 60.8, 0.360 | 54% (48%) |
| POS 1-3-grams (300) | logreg | 35/67 | 51.6 | 61.3, 0.073 | 57.3, 0.167 | 57% (52%) |
| lemma+function+POS+pattern | logreg | 32/67 | 61.0 | 61.7, 0.462 | 59.3, 0.611 | 44% (49%) |
| syntax: dependencies (200) | logreg | 38/67 | 54.2 | 61.4, 0.135 | 59.5, 0.178 | 45% (49%) |
| syntax: clause frames (150) | logreg | 49/67 | 80.0 | 64.6, 0.996 | 59.8, 1.000 | 31% (50%) |
| syntax: distances (60) | logreg | 46/67 | 59.2 | 62.1, 0.312 | 58.5, 0.557 | 50% (50%) |
| syntax: all three | logreg | 43/67 | 69.7 | 63.1, 0.863 | 60.8, 0.943 | 40% (49%) |
| function words + syntax | logreg | 38/67 | 65.0 | 61.4, 0.712 | 58.9, 0.858 | 42% (50%) |
| combined + syntax | logreg | 36/67 | 57.9 | 62.5, 0.255 | 60.2, 0.360 | 44% (49%) |
| iʿrāb: functions (200) | logreg | 38/67 | 54.8 | 61.5, 0.145 | 61.8, 0.121 | 50% (48%) |
| iʿrāb: links (150) | logreg | 40/67 | 53.5 | 61.3, 0.104 | 60.7, 0.102 | 52% (48%) |
| iʿrāb: roles (150) | logreg | 38/67 | 62.2 | 62.1, 0.505 | 61.5, 0.540 | 42% (47%) |
| iʿrāb: all three | logreg | 35/67 | 52.5 | 61.8, 0.082 | 62.2, 0.059 | 54% (46%) |
| CATiB + iʿrāb | logreg | 36/67 | 54.8 | 59.9, 0.220 | 59.9, 0.195 | 44% (49%) |
| function words + iʿrāb | logreg | 35/67 | 60.4 | 61.8, 0.420 | 62.2, 0.387 | 46% (46%) |
| combined + iʿrāb | logreg | 33/67 | 56.1 | 62.9, 0.171 | 61.1, 0.219 | 48% (48%) |
| combined + syntax + iʿrāb | logreg | 34/67 | 62.6 | 61.9, 0.546 | 61.2, 0.592 | 38% (49%) |

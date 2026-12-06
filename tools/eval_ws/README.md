# One-off evaluation scripts (Nov–Dec 2026)

Scripts written while measuring layers 2a and 2b; kept for the record and for re-running.
They use the paths of the original working session (`/home/claude/...`, `data_ext/...`), so
adjust the paths before running. **Their results** (same folder names) are in the private Kaggle
dataset `rebornash/stylometry-pipeline-inputs`, folder `eval_ws/`.

- `pipe_eval/` — the default pipeline on the 400 held-out Tashkeela passages (the
  `tashkeela_book` rows of the iʿrāb dataset's test split): internal vowels (`inner*.py`;
  `inner3.py` makes the error classes of 30 Nov, results in `inner_classes_ctx.json`: choice 180,
  left unvowelled 145, no fitting reading 58, vowel before a pronoun 83), endings (`score.py`),
  CAMeL's MSA disambiguator as baseline (`run_camel.py`), Qur'an test verses (`runq.py`).
- `impq/` — 2a model against model on held-out prose (fixed / broken words).
- `oov_test/` — 2a on words the dictionary lacks (morph_v7, morph_v9).
- `qeval/` — the whole-Qur'an QAC morphology evaluation (kept version: `layer2/qac_eval/`).
- `end_eval/` — final-vowel (`end`) evaluation.
- `fused/` — fused-word review.
- `sent10*/` — the ten test sentences, per model version.
- `wsapi.py` — Wikisource download helper.

# Layer 2b: the iʿrāb model

Goal: the grammatical analysis of each word of unvowelled Classical text in the
terms of naḥw. The model is CAMeLBERT-CA
fine-tuned with one output ("head") per question; a head is trained only on the
words whose source answers that question, and skips the rest.

## What it outputs, per word

| head | answers | example |
|---|---|---|
| role | MASAQ's iʿrāb role | فاعل، مفعول به، … |
| func | the word's position (الوظيفة) | مبتدأ، فاعل، اسم حرف ناسخ، خبر فعل ناسخ، «حرف لا محل له» for particles |
| rel, target | its link and the word it links to (or an omitted head: محذوف خبر …) | تعلق، نعت، عطف، عطف جملة، بدل، حال |
| hidden | a verb's subject is a ضمير مستتر | |
| conj, part, subj, enc | the attached pieces: و/ف، another prefix, subject pronoun, object/possessive pronoun | |
| ~~cm~~ | the case or mood it carries; irab_v7 and earlier only (see «Relegated to the مُعرِب» below) | رفع، نصب، جر، مضارع مرفوع/منصوب/مجزوم, or none (مبني) |
| ptype | the kind of particle or relative | حرف جر، حرف ناسخ، فعل ناسخ، كافة ومكفوفة (إنّما، كأنّما)، حرف نفي، حرف مصدري، شرط، استفهام … |
| mn | the meaning, where a kind has several | حرف ناسخ: توكيد/تشبيه/استدراك/تمنٍّ/ترجٍّ; كافة ومكفوفة: حصر/تشبيه/…; حرف نفي: نافية للجنس/عاملة عمل ليس/غير عاملة; فعل ناسخ: كان وأخواتها/مقاربة/رجاء/شروع |
| clause | the function of the clause or شبه جملة that starts at this word | صلة، شرط، جواب شرط، خبر، مفعول به، حال، مجرورة (حتى نرى، إلى أن تفعل) … |
| ~~end~~ | the final vowel the word is printed with; irab_v7 and earlier only (see «Final vowels» below) | ضمة، فتحة، كسرة، تنوين ضم/فتح/كسر، سكون، none (long vowel) |

The labels follow one scheme shared by the model, the annotation pages and the
converter (`annotations.py`); a label is changed in all of them or not at all.

## Where the labels come from

| source | gives | licence |
|---|---|---|
| [MASAQ](https://data.mendeley.com/datasets/9yvrzxktmr) v5 | iʿrāb roles and attached pieces for the whole Qur'an (its vowelled words gave `end` up to irab_v7) | CC BY 4.0 |
| [Quranic Arabic Corpus](https://corpus.quran.com) morphology (whole Qur'an) | particle type (stem tag), the meaning of the حرف ناسخ (its lemma); case and mood up to irab_v7 | GNU GPL terms; used for training, not redistributed |
| QAC treebank (sūras 1–9, 59–114; 32,617 words) | positions, links, hidden subjects, clause functions; فعل ناسخ and whether لا/ما governs | as above |
| Muḥyī al-Dīn ʿAbd al-Ḥamīd's iʿrāb of the Alfiyya (vols 1–2) and its shawāhid | positions and links | public domain |
| Tashkeela (up to irab_v7; no longer used) | `end` only, by prediction: the vowels are stripped and the model predicts the printed final vowel | see the main README |
| hand annotations (batch-1 page; the planned expert site) | every head, including labels QAC lacks (تعجب، حرف نداء، clause مبتدأ) | CC BY-NC-SA when released |

Where a source says nothing (e.g. clause functions outside the treebank), the
word is left unlabelled for that head, not guessed.

## Building the training set

```
python layer2b/qac_convert.py QAC_DIR qac_words.jsonl.gz        # treebank + morphology → per-word records
python layer2b/make_dataset.py --masaq MASAQ.csv --qac qac_words.jsonl.gz \
    --alfiyya alfiyya_words.jsonl.gz --qac-morph quranic-corpus-morphology-0.4.txt \
    --out irab_dataset
python layer2b/annotations.py BATCH ANNOTATIONS irab_dataset    # add hand annotations
```

- Qur'an verses are split by sūra, the same way as layer 2a: sūras with number
  % 10 == 3 are test (3, 13 … 113; 668 verses, 8,396 words), % 10 == 7 validation
  (768 verses), so the whole pipeline can be scored on sūras neither layer trained on
  (`--quran-split sura`, the default since 6 Dec 2026). irab_v7 and earlier used
  1 verse in 10 by hash (`--quran-split verse` rebuilds that split exactly), so their
  Qur'an test scores are not comparable with later models'. The split is recorded
  in `labels.json` (`quran_split`) and so in the model's `config.json`.
- Alfiyya rows are split by hash: 10% test, 10% validation.
- No Tashkeela rows and no `end` labels since 7 Dec 2026 (see «Final vowels» below).
  The options that added them (`--tashkeela`, `--tashkeela-books` …) are commented out
  in `make_dataset.py`, not deleted. Up to irab_v7 they added AliOsm's lines or the full
  Tashkeela split by book (48 books for training, 49 never trained on).
- Datasets containing QAC are kept private (Kaggle `rebornash/irab-dataset-1`).

Training: `training/train_irab.py` or `training/kaggle_irab.ipynb` (see
[`training/TRAINING.md`](../training/TRAINING.md)). Every batch has a fixed
share of rows with iʿrāb labels (`--grammar-share 0.2`), however much prose
there is; without Tashkeela every row has them, and batches are plain shuffled rows.

## Results

**irab_v7** (the default since 30 Nov; label scheme of 30 Nov, head p2; 1M words from the
training books + Qur'an/Alfiyya): role 94.3, func 92.4, rel 95.0, target 86.4, cm 97.7,
ptype 99.2, clause 97.2, end 97.5; p2 43/43 on the Qur'an test. Endings on the held-out
books 96.4% (v5 96.8%); in the full pipeline with morph_v6, 94.4% vs 93.8% for the old pair.

### A fault in the verb labels, and the verb rule (24 Dec 2026)
Until 24 Dec `make_dataset.py` gave a verb after a negation or another governing particle the
particle's function (لم يكن، ما كان → «حرف لا محل له»): the treebank ties the verb to its particle
by the relation نفي, which the label scheme of 30 Nov turned into «حرف لا محل له». «فعل وفاعل» in
the Alfiyya notes likewise became «فاعل». About one labelled verb in seven was affected (991 of 6,774
in train, 186 of 1,211 in validation, 155 of 1,090 in test), in the answers of the test set
too. **Fixed in `make_dataset.py`: a verb's function is always its tense.** All models up to irab_v7, and the
`irab-dataset-2` built on 23 Dec for irab_v8, have the fault.

For models trained with it, `morph_rules.py` corrects the output with what layer 2a is sure of: a word 2a
reads as a verb (p ≥ 0.9) gets a verb function; a verb whose ending is its subject hides
none; no attached pronoun on a word that does not end like one. irab_v7 on verses it never trained on,
scored against the corrected answers:

| | validation | | test | |
|---|---|---|---|---|
| | before | with the rule | before | with the rule |
| function | 89.6% | 93.4% | 88.7% | 91.6% |
| verbs | 82.6% | 98.1% | 84.4% | 97.0% |
| hidden subject | 97.0% | 97.0% | 96.9% | 96.6% |

(The 92.4% above was measured against the faulty answers.) On the five modern passages marked by the
user (374 words) every change it made to a marked word was a correction. In a corpus run it is on
whenever the analysed files have the `morph` column (`stylometry/analyze_chunks.py`, since 24 Dec).

**irab_v5** (1M Tashkeela words + Qur'an/Alfiyya), test set:
role 94.1, func 92.2, rel 95.1, target 88.1, hidden 96.9, cm 97.5, ptype 99.3,
mn 99.8, clause 97.1, end 98.0.

The `end` head, words ending in a case vowel or tanwīn:

| test | irab_v5 | irab_v6 (10M words) |
|---|---|---|
| 49 held-out Tashkeela books (134k words; unseen authors) | 96.8% | 96.6% |
| AliOsm test lines (same books as training) | 97.3% | 97.5% |
| Qur'an test verses | 97.0% | 97.9% |

Ten times more prose did not help on unseen books, so the remaining errors are
to be studied (by book and by construction) before any larger run.

**Caveats.** The iʿrāb heads are measured on the Qur'an and the Alfiyya only;
on prose they are untested until the hand-annotated test sentences exist. In
prose, the case head (`cm`) made endings worse than 2a's own (it has seen only
the Qur'an), which is why the ending comes from `end` instead (see
`layer2/ending_from_irab.py`).

## Using it

```python
from layer2b.irab import IrabTagger
IrabTagger("models/irab_model").tag(["قال", "محمد", "هو", "ابن", "مالك"])
```

Corpus run for layer-3 features:
`python -m layer2b.irab MODEL_DIR CORPUS_DIR SAMPLE.tsv OUT_DIR`.

## Relegated to the مُعرِب spin-off: الحالة الإعرابية (user, 8 Dec 2026)

The `cm` head (رفع، نصب، جر، مضارع مرفوع/منصوب/مجزوم, مبني) is not used by stylometry
either. `make_dataset.py` no longer builds `cm` labels (the lines are commented out; QAC's
case and mood are still read), and `annotations.py` leaves out the field when the dataset
has no `cm` list, so models after irab_v7 have no `cm` head. `layer2/case_from_irab.py`
and `layer2/qac_eval/run_combined.py` need irab_v7 or earlier. The annotation site still
asks for «حكم الإعراب»; its answers are kept in the Sheet for the مُعرِب.

## Final vowels: relegated to the مُعرِب spin-off (user, 7 Dec 2026)

The `end` head (the final vowel the word is printed with, learned from Tashkeela) is not
part of the stylometry program, which uses only functions, links, clauses and particles.
It is set aside for the standalone مُعرِب (below), with the rest of the full iʿrāb
statement:
- `make_dataset.py` builds no `end` labels and no Tashkeela rows, so models after irab_v7
  have no `end` head; training is on the Qur'an and the Alfiyya (and the hand
  annotations) only.
- The `--endings` option of `restore_cli.py`, `analyze.py` and
  `stylometry/analyze_chunks.py` is commented out. `Restorer(irab_model=…)` and
  `layer2/ending_from_irab.py` still work with irab_v7 or earlier, for the old
  evaluations; given a later model they stop with a clear error.
- Whether the Tashkeela rows helped the other heads on prose was never measured.

## A standalone مُعرِب or iʿrāb checker

Not part of the stylometry program, which needs only the functions. What it would take
to build one from layers 2a and 2b (tables, missing pieces, licences):
[`IRAB_TOOL.md`](IRAB_TOOL.md).

## Files

- `qac_convert.py`: QAC treebank and morphology → per-word records (functions, links, clause functions, nasikh names).
- `make_dataset.py`: the training set from MASAQ, QAC and the Alfiyya (Tashkeela up to irab_v7); the label lists.
- `alfiyya_extract.py`, `alfiyya_parse.py`: the iʿrāb of the Alfiyya from Muḥyī al-Dīn's commentary.
- `annotations.py`: hand annotations from the batch pages into training rows (older saves converted to the current scheme).
- `irab.py`: the tagger, and the corpus run.
- `resources/qac_relations.json`: QAC's 45 relations and their Arabic names.

## Prepositional phrases (4 Dec 2026)

A separate preposition (في، إلى، على …) is «حرف لا محل له» (type «حرف جر») and keeps the
phrase's link to its مُتعلَّق; the noun right after it is «اسم مجرور»; a word holding both
(بالقلم، لهم، فيه) stays «جار ومجرور». The sources and models up to irab_v7 call both words
«جار ومجرور», so `prep_labels.py` renames them when the data is built, on the model's output,
on the annotation site's pre-fill and when reading older tagged files.

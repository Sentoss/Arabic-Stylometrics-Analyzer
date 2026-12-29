<img src="app/web/logo.svg" alt="القائف: المحلل الأسلوبي الإحصائي" width="380">

# Al-Qaif (القائف): Arabic stylometrics

A program for stylistic and stylometric analysis of Arabic texts, with a focus on
**Classical Arabic** prose and the Qur'an. It aims to go beyond
counting surface words: features are computed over morphology (lemmas, roots,
patterns, part of speech), and the analysis extends to the rhetorical devices of
the Arabic tradition (بلاغة). It is made for prose: metre and rhyme are left to [al-Farāhīdī](https://www.faraheedy.com).

> **Status (28 December 2026):** the program for users is published: Arabic screens, a Windows
> installer and a Linux package. Layers 1 to 3 work and are evaluated; layers 4 to 7 are planned. Scope is
> Classical Arabic and MSA; dialects are deliberately out of scope.

## The program

القائف runs on your own computer, offline, with its screens in the browser. It keeps a library of
your books and offers four functions: a portrait of a style, a comparison of two writers or two groups of writers, a search (word, lemma,
root, wazn, syntactic function), and an estimate of who wrote a text. Books are chosen by an equation, such as (3rd century AH ∪ 4th century AH) − al-Tawḥīdī, so a century, a decade or a genre can be
described or compared like a writer. It can also draw a random sample of a book for you to review, and tells you how
often its own analysis is right there.

- **Download:** the [Releases page](https://github.com/Sentoss/Arabic-Stylometrics-Analyzer/releases).
- **Manual:** [Arabic](docs/manual/AlQaif-0.5.0-Manual-Arabic.pdf) and
  [English](docs/manual/AlQaif-0.5.0-Manual-English.pdf), with an explanation of the statistical methods.
- **Licence:** the code is GPL-2.0-or-later. **The models are for non-commercial use only** (CC BY-NC-SA 4.0), and so are
  the quotation fingerprints. The dictionary is GPL-2.0.
- **From the source:** install `packaging/requirements.txt` and then `pip install --no-deps camel-tools==1.6.0`; put the files of the
  branch `models` in a folder and run `python packaging/get_models.py FOLDER`; then `python -m app` opens the program and
  `python -m app --help` lists the commands.
- **Code:** `app/` (library, analysis, four functions, reports, server, screens), `packaging/` (installers),
  `docs/manual/` (the manual's text; `build.py` makes the pages and PDFs).

## Why this project

- General-purpose Arabic NLP tools (CAMeL Tools, Farasa, MADAMIRA) are trained on
  modern news text and lose accuracy on Classical texts.
- Existing stylometry tools (e.g. R `stylo`, used by the KITAB project on
  OpenITI) work on surface word forms and know nothing of Arabic morphology,
  so وكتابه and بكتابهم count as unrelated words, and an edition's printing habits
  (فى for في) look like an author's style.
- Research on Classical Arabic authorship suggests authors differ more in
  syntax than in vocabulary, which argues for morphosyntactic features.
- No tool brings stylometry, Classical morphology and بلاغة together.

## Architecture

| Layer | What it does | Status |
|---|---|---|
| 1. Spelling restoration | Undoes each edition's printing conventions (dropped hamza, ى for ي, ه for ة) while keeping real distinctions; strips apparatus; flags Qur'an quotations | ✅ working |
| 2a. Classical morphology | Which word each word is (lemma, part of speech, clitics, internal vowels): a CAMeLBERT-CA disambiguator over CAMeL's analyzer plus words from Lane's Lexicon and Arramooz, trained on labels from vowelled text (Tashkeela) and on QAC's hand-checked Qur'an morphology. See [`layer2/README.md`](layer2/README.md) | ✅ working (`morph_v9`, with a stem-pattern head); words the dictionary lacks get 2a's own part of speech and features |
| 2b. Classical syntax (iʿrāb) | Each word's function in the terms of naḥw (فاعل، مفعول به، اسم/خبر حرف ناسخ…) and the word it depends on, hidden subjects, the kind and meaning of particles, and the function of the clause a word opens (الحالة الإعرابية and the word's final vowel were relegated to the standalone مُعرِب on 7–8 Dec 2026). A CAMeLBERT-CA model trained on MASAQ's iʿrāb roles, the Quranic Arabic Corpus (morphology and treebank), Muḥyī al-Dīn's iʿrāb of the Alfiyya and its shawāhid; prose iʿrāb to come from hand-checked corpus sentences. See [`layer2b/README.md`](layer2b/README.md) | ⏳ working (`irab_v7`); iʿrāb measured on the Qur'an only |
| 3. Stylometry | Style portraits, comparisons and attribution, from particles, awzān, syntactic functions, constructions and vocabulary | ✅ working |
| 4. Surface rhetoric | Rule-based سجع, جناس, طباق, repetition, parallelism | planned |
| 5. Semantics | How words are used: word senses (عين = eye / spring / notable), each author's usage of a word learned from its contexts across OpenITI, semantic fields drawn from Classical onomasiological works (Ibn Sīda's *al-Mukhaṣṣaṣ*, al-Thaʿālibī's *Fiqh al-lugha*), collocations; the basis for telling literal from figurative use in layer 6 | planned |
| 6. Deep rhetoric | استعارة, كناية, تقديم وتأخير, حذف; literal vs figurative use built on layer 5; LLM-assisted with human review | planned |

### Data sources
- **Qur'an:** Arabic Wikisource, الرسم الإملائي edition (Ḥafṣ). Standard spelling, so no Uthmānī conversion is needed.
- **Classical prose and poetry:** al-Maktaba al-Shāmila, OpenITI.
- **Training/frequency data:** Tashkeela (diacritized Classical text: the AliOsm split, and the full 97 books split by book for layer 2b).
- **Dictionaries:** CAMeL's MSA morphology database; Lane's *Arabic-English Lexicon* (Perseus TEI XML); Arramooz (Zerrouki).
- **Grammar:** MASAQ (iʿrāb roles), the Quranic Arabic Corpus (morphology and treebank), Muḥyī al-Dīn ʿAbd al-Ḥamīd's iʿrāb of the Alfiyya.
- **Gold evaluation:** QuranMorph (Qabas lemmas, SAMA tagset), QAC morphology (whole Qur'an, used in `layer2/qac_eval/`); Noor-Sharaye (205k words, 17 Classical books; only al-Fātiḥa and al-Baqara are public).

## Layer 1: spelling restorer

Many Classical editions on Shamela/OpenITI were printed with conventions that
are not the author's: Cairo prints write في as فى; older prints drop the hamza
(الى, اصحاب) and write ة as ه (القضاه). Erasing these distinctions everywhere
would merge different words (على/علي, إن/أن), so the restorer *restores*
instead of normalizing.

### How it works
1. **Cleanup** (`restorer/markup.py`): removes footnote markers, page markers,
   metre labels and item numbers; tokenizes with character offsets; flags Qur'an
   quotations (﴿…﴾ certain, `(…)` after تعالى/قوله probable).
2. **Source profile** (`restorer/profile.py`): measures five conventions on
   diagnostic words (فى/في, الى/إلى, الصلاه/الصلاة, حتي/حتى, قايل/قائل). A
   convention is switched on only if ≥15% of the diagnostics use it, so
   well-edited texts pass through untouched.
3. **Candidates** (`restorer/restore.py`): CAMeL Tools proposes readings; only
   those that differ from the written word by substitutions the profile licenses
   are kept.
4. **Choice:** CAMeL's BERT disambiguator (MSA model) ranks candidates by
   context; editor-supplied diacritics act as a constraint; near-ties are settled
   by Classical word frequency (`restorer/prior.py`, built from Tashkeela) only
   when the counts are decisive. An unknown proper noun (واسط) is kept if the
   model prefers a name reading and the written form is attested in Classical
   text while the dictionary alternative is not.
5. **Output:** three aligned tiers per token: raw, restored (letters fixed,
   original diacritics kept), and analysis (lemma, POS, root, pattern), with a
   confidence level (certain / high / low).

### Results
Synthetic test: 2,559 held-out Tashkeela words with all three conventions
introduced everywhere.

| System | Accuracy on words needing a decision |
|---|---|
| Change nothing | 58.6% |
| Context model only | 91.4% |
| + Classical frequency prior | **95.4%** |

Of the corrupted words, 89.9% were restored; 99.2% of already-correct words
were left alone. Confidence labels are reliable: certain 99.5%, high 93.7%,
low 73% (low = review by hand).

Real Shamela passages (in `samples/`):

| Passage | Conventions detected | Changes | Errors |
|---|---|---|---|
| Ṭabarī, *Ṣila* | dropped hamza, ى for ي, ه for ة | 112 | 1 clear (وانهتك→وأنهتك), 2 debatable (الإصفهاني) |
| Nuwayrī, *Nihāyat al-arab* | ى for ي | 28 | 1 (past غنّى read as imperative) |
| Sibṭ Ibn al-Jawzī, *Mirʾāt al-zamān*; Ibn Ḥijja, *Thamarāt al-awrāq* | none | 0 | 0 |

### Known limits
Most remaining errors come from using a modern-Arabic model on Classical text,
which is what layer 2 addresses:
- أن vs إن after a dropped hamza (needs syntax, e.g. إن after قال).
- Classical names and nisbas missing from the dictionary (الطالقاني, الإسنوي) are left as written and flagged.
- Verb forms VII/VIII with hamzat al-waṣl can be mistaken for form IV; imperatives in verse are often missed.
- The frequency prior is built from only 2.1M words and has some noise of its own.

## Layer 2: what each word is, and what it does in its sentence

Two models read the restored text. Both are [CAMeLBERT-CA](https://huggingface.co/CAMeL-Lab/bert-base-arabic-camelbert-ca), a model of
Classical Arabic, trained further on our own data. The program holds small copies of them (about 110 MB each) that need no graphics card.

### 2a. Morphology: which word is it?
Without vowels علم can be عِلْم, عَلَم, عَلِمَ, عَلَّمَ or عُلِمَ. Layer 2a chooses in two steps:
1. **The dictionary lists the readings:** CAMeL's database of modern Arabic, with Classical words from Lane's *Lexicon* and Arramooz, and rules for forms
   that modern Arabic seldom uses, such as the passive.
2. **The model chooses** the reading that suits the sentence. It learnt from texts printed with their vowels (Tashkeela) and from the
   hand-checked morphology of the Qur'an.

It gives each word its lemma, root, wazn and part of speech, and separates what is attached to it (وكتابه: و + كتاب + ه). Without this وكتابه and بكتابهم
would count as unrelated words. A word that the dictionary lacks gets only a predicted part of speech and features, with no lemma, root or wazn.

### 2b. Iʿrāb: what does it do?
Layer 2b gives each word its function in the terms of naḥw (فاعل، مفعول به، نعت، خبر كان…), the word it is linked to, the hidden subject of a verb, the kind of
particle (ما النافية or ما الموصولة), and the function of a clause. It learnt from the iʿrāb of the Qur'an (MASAQ and the
Quranic Arabic Corpus) and Muḥyī al-Dīn's iʿrāb of the Alfiyya. Rules then correct it where 2a is certain, for instance when 2a knows that a word is a verb.

### Results

| What was measured | Result |
|---|---|
| 2a: words right in all features except case and mood, sūras kept out of the training (8,440 words) | 92.6% (CAMeL's model for modern Arabic: 87.9%) |
| 2a: internal vowels right, 400 passages of Classical prose from books kept out of the training | 93.4% (CAMeL: 87.4%) |
| 2b: function right, Qur'an verses kept out of the training | 91.6% |
| Modern prose, 374 words judged by the project's owner | readings 99%, functions about 92% |

**Iʿrāb has not been measured on Classical prose.** «راجع عيّنة» in the program lets you measure both in your own book.
Details, sources and known gaps: [`layer2/README.md`](layer2/README.md) and [`layer2b/README.md`](layer2b/README.md).

## The test books

The program is tested on 78 books by 26 writers (d. 255–429 AH, 9.5 million words) from
[OpenITI](https://github.com/OpenITI): 67 of secure authorship by 19 writers with two or more books, 7 by writers
with one, and 4 of disputed authorship. They are not part of the program, whose library ships empty.
The list, with editions and links, is [`corpus/books.tsv`](corpus/books.tsv); [`corpus/README.md`](corpus/README.md) tells how the corpus of the
older reports was cleaned and cut.

## Layer 3: stylometry

Each book is cut into passages of about 2,000 words. In each the program counts five kinds of features ([`app/scheme.py`](app/scheme.py)): particles and pronouns;
awzān; syntactic functions, of words and of attached pronouns; constructions; and vocabulary (nouns, verbs and adjectives). The same five stand in the tables, the
statistical test and the attribution. Three functions of the program are built on them:

- **Style portrait (وصف الأسلوب): what is this style like?** It takes a book, a writer or a group, and describes it by itself: richness of vocabulary, the
  tenses of verbs, the commonest particles, awzān, constructions and words, with examples from the text, and how often it quotes the Qur'an, hadith, proverbs and
  verse. What sets a writer apart is a question for a comparison.
- **Analytical comparison (مقارنة تحليلية): in what do the two sides differ, and does the difference hold?** It shows what each side uses more, with examples. A logistic
  regression learns from some books and is asked about passages of a book that it has not seen. Either side can be a group, or "the whole library except this writer"; for a
  group the report also tells whether its writers have something in common.
- **Descriptive comparison (مقارنة وصفية): in what do they agree, and in what do they differ?** Two to five writers, books or groups side by side, the same rows for all, with the
  range over each writer's own books. The user can add a word, root, wazn or function of his own. It gives no verdict.
- **Who wrote it? (من الكاتب؟)** It estimates which of several candidates wrote a text, with logistic regression corrected for genre, General Impostors
  and Cosine Delta, and may decline to name anyone.

The [manual](docs/manual/AlQaif-0.5.0-Manual-English.pdf) explains each function and its statistics.

Results of 30 December 2026, made with version 0.5.0 on whole books, isnāds and quotations kept. The five kinds of features replaced seven that repeated each other,
at a cost of 0.6 points on average ([report](reports/scheme/report.md)).

**Comparing two sides.** Each book is hidden in turn, or each of five consecutive parts when there is one book a side:

| Comparison | Passages given to the right side (guessing: 50%) |
|---|---|
| [al-Jāḥiẓ and al-Tawḥīdī](reports/compare/jahiz_tawhidi/report.md), ten books | 83.5%, and 10 of 10 books |
| [al-Kāmil (al-Mubarrad) and ʿUyūn al-akhbār (Ibn Qutayba)](reports/compare/kamil_uyun/report.md) | 99.3% |
| Control: [two works by al-Jāḥiẓ](reports/compare/ctl_bayan_hayawan/report.md) | 92.1% |
| Control: [two works by al-Tawḥīdī](reports/compare/ctl_imta_basair/report.md) | 82.6% |

The controls show that two works by *one* author can be told apart nearly as well. So a high figure for two single works does
not show that their authors differ; that takes several books on each side.

**Who wrote it?** ([full report](reports/attribution/report.md))

| | Right author comes first | Named, right | Named, wrong | Nobody named |
|---|---|---|---|---|
| All writers as candidates, 53 books | 62% | 36% | 4% | 60% |
| Five candidates, 53 books | 74% | 38% | 6% | 57% |

- **When the author is not in the library, a wrong name is given for 16% of 67 books (18% with five candidates).** The program's own
  estimate, shown in its reports, was lower: 11% and 10%.
- **Genre is the main obstacle.** With all writers as candidates the right author came first for 22 of 26 books of adab, 3 of 10 of criticism and 1 of 7 of history.
- **Modern writers are easier to tell apart:** 95% of passages on average over 60 pairs of writers of one genre, against 68% over
  71 pairs of classical ones, though these also mix genres.
- **Adding 16 outside books of law, criticism and history** left the right answers as they were (tested with 0.4.0 only).
- **Disputed works:** nobody was named for any of the four. The closest writer to *al-Maḥāsin wa-l-aḍdād* is al-Bayhaqī; al-Jāḥiẓ is 16th of 19.

**Older reports,** made with research scripts on the older corpus, are in [`reports/`](reports): the first results (`layer3`, `layer3_s40`),
verification and the disputed works, whether wrong attributions go to contemporaries (`date_confound`), correcting for genre (`genre_norm`), the effect of removing
quotations (`quotation_ablation`) and profiles of authors and genres (`profiles`). Their figures are superseded by those above.

## Installation

```bash
pip install camel-tools
camel_data -i morphology-db-msa-r13
camel_data -i disambig-bert-unfactored-msa
```

## Usage

```bash
# restore a text; writes OUT/<name>.restored.txt, .tokens.tsv, .profile.json
python restore_cli.py samples/tabari_sila.txt out/

# override a detected convention
python restore_cli.py book.txt out/ --force hamza_dropped_on_alif=on

# synthetic evaluation on clean (standard-spelling) text
python evaluate.py clean.txt --words 3000 [--no-prior]

# run all samples and print a report
python run_samples.py
```

## Repository layout

```
restorer/            layer 1 package (markup, profile, restore, prior, text)
restore_cli.py       command-line interface
evaluate.py          synthetic corruption test
run_samples.py       runs the Shamela samples
resources/           Classical form frequencies (from Tashkeela)
layer2/              layer 2a: analyzer supplement, training labels from Tashkeela, the disambiguator,
                     endings from 2b (ending_from_irab.py; relegated to the مُعرِب, 7 Dec); lane/ (Lane and Arramooz words);
                     qac_eval/ (gold tests against QAC)
app/                 the program: library, analysis, the functions and their reports, server and screens
layer2b/             layer 2b: QAC/MASAQ/Alfiyya conversion, the training set (make_dataset.py),
                     the tagger (irab.py), hand annotations (annotations.py)
training/            training scripts and Kaggle notebooks for both models (TRAINING.md)
stylometry/          layer 3: features, methods, comparison
reports/             comparisons, the attribution test, and older reports
corpus/              the list of test books; reading OpenITI files, removing editorial insertions, dividing
                     long paragraphs, recognising quotations
tools/               compare_page.py makes the pages of reports/compare
samples/             test passages from al-Maktaba al-Shāmila
```

## Roadmap

**Next, in the program**
- Periods: comparing the stages of a writer's life, or one age with another.
- Finding quotations better: sayings that are announced («وفي الحديث»), then sayings told in other words.
- Taking the final vowel out of the dictionary forms that the program shows (عَبْدِهِ → عَبْد).

**Known weaknesses being worked on**
- Attribution across genres, and the program's estimate of its own wrong names, which is too low.
- Regular words that the dictionary lacks, such as اضطجاع and استحباب.
- Iʿrāb of Classical prose, which has to be annotated by hand before it can be measured.

**Later layers**
- Layer 4, surface rhetoric: سجع, جناس, طباق, repetition, parallelism.
- Layer 5, how words are used: senses, semantic fields, collocations. This serves description more than attribution, since it follows the topic.
- Layer 6, deep rhetoric: استعارة, كناية, تقديم وتأخير, حذف.

## License

Copyright (C) 2026 the Arabic Stylometrics contributors.

This program is free software: you can redistribute it and/or modify it under
the terms of the GNU General Public License as published by the Free Software
Foundation, **either version 2 of the License, or (at your option) any later
version**. It is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A
PARTICULAR PURPOSE. See [`LICENSE`](LICENSE) (the GPL v2 text) for details.

## Data and licensing notes

| source | used for | license | consequence |
|---|---|---|---|
| [Tashkeela](https://sourceforge.net/projects/tashkeela/) (Zerrouki & Balla 2017), via the [AliOsm split](https://github.com/AliOsm/arabic-text-diacritization) (code MIT) and the full 97 books | frequency prior (`resources/form_freq_tashkeela.tsv`), layer 2a labels, Classical variants (`layer2/resources/classical_variants.tsv`), attested forms (`layer2/resources/tashkeela_forms.tsv`), the ending learned by layer 2b; the author confirmed (Nov 2026) that he holds the rights to the corpus | GPL v2 (listed as "v2 only" by some redistributors) | derived files (tables, word lists) are distributed under GPL v2. The models trained on it are published for non-commercial use (CC BY-NC-SA 4.0): Taha Zerrouki, author of Tashkeela and Arramooz, kindly agreed in December 2026 to the publication of models trained on them for non-profit purposes. The derived files cannot be combined with GPL-v3-only material unless the author permits "v2 or later" |
| [CAMeLBERT-CA](https://huggingface.co/CAMeL-Lab/bert-base-arabic-camelbert-ca) (CAMeL Lab, NYU Abu Dhabi; Inoue et al. 2021) | the base of both our models (layers 2a and 2b) | Apache 2.0 | credited here; **we changed it**: retrained on our own data for morphology and iʿrāb, and reduced in size. The licence text is in the program's licence page and in [`licences/Apache-2.0.txt`](licences/Apache-2.0.txt) |
| [CAMeL Tools](https://github.com/CAMeL-Lab/camel_tools) | analyzer, MSA disambiguator | code MIT; MSA morphology database GPL v2 | as above |
| [CamelParser](https://github.com/CAMeL-Lab/camel_parser) and its CATiB model | dependency parses (syntax experiments) | see its repository; not redistributed here | parses are produced locally |
| [OpenITI](https://openiti.org) | benchmark texts, downloaded at build time; the fingerprints of the Qur'an, nine hadith collections and three proverb books by which the program finds quotations (`app/quotes.bin`, made by `corpus/fingerprints.py`) | CC BY-NC-SA 4.0 | texts are not redistributed here. The fingerprint file is under the same licence, **non-commercial**: we changed the texts into numbers from which they cannot be read back |
| al-Maktaba al-Shāmila | short sample passages for testing | excerpts | — |
| [MASAQ](https://data.mendeley.com/datasets/9yvrzxktmr) | iʿrāb roles of the whole Qur'an (layer 2b) | **version 5 (11 Nov 2024): CC BY 4.0**, used here (MASAQ.csv, sha256 777d0cc8…aca900); version 6 changed to CC BY-NC 3.0 | attribution required, and given here; the model trained on it is ours, under CC BY-NC-SA 4.0 |
| [Quranic Arabic Corpus](https://corpus.quran.com) (Kais Dukes) | morphology (layer 2a gold labels and test), treebank, case and particle types (layer 2b) | GNU GPL terms of use | used for training; the data is not redistributed, and datasets containing it are kept private |
| [Lane's *Arabic-English Lexicon*](https://github.com/quranic-research/lexicon_xml) (Perseus TEI XML, ed. Leclaire) | Classical words added to the layer 2a dictionary | may be freely distributed with the credit "Text provided by Perseus Digital Library, with funding from The U.S. Department of Education and The Max Planck Society.", the availability statement intact, and modifications offered to Perseus | credited here and in [`layer2/lane/README.md`](layer2/lane/README.md) |
| [Arramooz](https://github.com/linuxscout/arramooz) (Taha Zerrouki) | nouns for roots ك–ي and verb conjugation classes (layer 2a) | GPL v2 | as for Tashkeela, including the author's agreement about models |
| Sylajone / ArAnaSyn (Taha Zerrouki; Mishkal's syntax analyzer) | read as a reference only (relation → case list) | GPL | no code or data copied |
| Camel Treebank (NYU Abu Dhabi, Habash et al. 2022) | evaluation only | internal research and evaluation only; no modification or redistribution | not used for training; not redistributed |
| Muḥammad Muḥyī al-Dīn ʿAbd al-Ḥamīd's iʿrāb of the *Alfiyya* | positions and links (layer 2b) | treated as public domain (d. 1972) | credited; the text is not redistributed. Recent i'rāb books under copyright are not used |


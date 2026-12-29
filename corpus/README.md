# The test books, and how the research corpus was made

**The program does not use this corpus.** Its library ships empty, and it reads whole books that the user adds.
The books listed here are the ones we test it on, because their authors are known: 78 books by 26 writers
(d. 255–429 AH), listed with their OpenITI versions and links in [`books.tsv`](books.tsv).

Since 28 December 2026 the tests are made with the program itself, on whole books with isnāds and quotations
kept (see [`reports/attribution`](../reports/attribution/report.md) and [`reports/compare`](../reports/compare)). The rest of this page
describes the corpus of ready-cut passages that the older reports used (`reports/layer3`, `layer3_s40`,
`genre_norm`, `quotation_ablation` and others). It is kept so that they can be checked. The scripts that built and used it, `corpus.build`,
`analyze.py` and `stylometry.evaluate` among them, were removed on 28 December 2026; the last commit that has them is
[`e0f8cf6`](https://github.com/Sentoss/Arabic-Stylometrics-Analyzer/tree/e0f8cf6).
The program still uses some of this code: reading OpenITI files, removing editorial insertions, dividing long
paragraphs and recognising quotations.

## How the older corpus was built

Built from [OpenITI](https://github.com/OpenITI) by `python -m corpus.build DATA_DIR`
(selection in `corpus/benchmark.py`). Texts are downloaded at build time, not
stored in this repo; `corpus/books.tsv` and `corpus/manifest.tsv` record exactly
which versions and chunks were used.

| | |
|---|---|
| Authors | 26 (d. 255–429 AH), 19 with two or more secure books |
| Books | 78 used: 67 secure, 4 disputed, 7 single-work authors (impostor pool); 3 excluded as uncorrected OCR |
| Prose | 9.5M words in 4,638 chunks of ~2,000 words |
| Poetry | 1.4M words, separated from prose and excluded from chunks |
| Genres (chunks) | history 2,140 · adab 1,951 · criticism 332 · ethics 96 · law 60 · zuhd 59 |

**Disputed test cases:** al-Jāḥiẓ, *al-Maḥāsin wa-l-aḍdād* and *al-Tāj*;
Ibn Qutayba, *al-Imāma wa-l-siyāsa*; Abū l-Faraj al-Iṣfahānī, *Adab al-ghurabāʾ*.
Natural impostors include al-Bayhaqī's *al-Maḥāsin wa-l-masāwī* and Ibn ʿAbd
Rabbih's *al-ʿIqd al-farīd*.

**Cleaning:** OpenITI headers, page markers, milestones, footnote markers and
editorial tags are removed. Verses are split out of prose in all three notations
found (`%~%`, `( a % b )`, `a ... b`). Very long paragraphs are split at sentence
punctuation.

**Editorial insertions** (`corpus/editorial.py`, counts per book in
`corpus/editorial.tsv`). Brackets and quotation marks come from modern editors,
and each edition uses its own system, so the cleaner removes what editors *added*
and keeps what they only *marked*:
- **Removed** (~13,500 items): metre labels such as `[من الخفيف]`; Qur'an
  references such as `[النساء: 163]`; bare numbers; manuscript sigla such as
  `«خ»`; editors' glosses of the form `(headword: explanation)`; item numbering.
  Glosses introduced by أي, يعني or قال are kept, as they are usually the
  author's own voice.
- **Kept, re-marked:** Qur'an in `{ }` or `' '` becomes `﴿ ﴾` (a Qur'an hint);
  text in `« » " " ( )` becomes `« »` (a quotation hint: proverb, ḥadīth, speech,
  name or title, to be decided by reference matching); words restored by editors
  in `[ ]` keep their text without the brackets. About 109,000 hint spans.
- **Excluded books:** three versions are uncorrected OCR with the editor's
  introduction, apparatus and indexes mixed into the text, and OpenITI has no
  clean alternative: al-Ṣūlī's *Khilāfat al-Wāthiq*, Ḥamza al-Iṣfahānī's
  *al-Durra al-fākhira*, Miskawayh's *al-Ḥikma al-khālida*. After exclusion,
  paragraphs with editorial markers (في نسخة, page references, etc.) are a few
  hundred words, some of them authorial (al-Masʿūdī's own "ووجدت في نسخة").

After cleaning: 78 books, 4,638 chunks, 9.5M prose words; 19 authors still
have two or more secure books.

**Quotations** (`python -m corpus.quotations DATA_DIR REFS_DIR`; counts per book in
`corpus/quotations.tsv`). Much of a Classical book is other people's words, so
borrowed text is found and then classified by how the author uses it:

| Found by | Kind |
|---|---|
| word 4-grams shared with the Qur'an (OpenITI *Muṣḥaf*, basmala excluded) | Q |
| word 5-grams shared with nine ḥadīth collections (Bukhārī, Muslim, the four Sunan, Muwaṭṭaʾ, Musnad Aḥmad, Dārimī); isnād words and shared formulas (dates, piety, letter openings) are not indexed, phrases found in more than 10% of benchmark books are treated as common phrasing, and a match needs 6+ words | H |
| 5,345 proverb headwords from al-Maydānī, Abū ʿUbayd and al-Zamakhsharī (explanations not indexed) | M |
| *off by default since 23 Dec 2026* (`--isnads` turns it on): transmission chains by a hand-written rule, a transmission verb (حدثنا, أخبرني, سمعت…) linked by عن and name links (بن, أبي…) up to the reporter's قال / أنّ; a lone "سمعت أعرابيا" is not a chain | isnād |

Each Q/H/M span is then either **reproduction** (12+ words, or its whole
sentence apart from framing such as قال تعالى, وفي الحديث, وفي المثل) or
**embedded** (woven into the author's sentence: اقتباس, a proverb in passing).
Reproduced blocks are replaced by placeholders (`<Q-BLOCK>`, `<H-BLOCK>`,
`<M-BLOCK>`, and `<ISNAD>` when the isnād rule is on); embedded quotations by
`<Q>`, `<H>`, `<M>`.
Their words stop counting as the author's, while the act of quoting stays
countable as a feature. Chunks are then rebuilt from the author's own words
(`python -m corpus.quotations DATA_DIR REFS_DIR --chunk 2000`: 4,566 chunks;
`corpus/manifest_authorial.tsv` in the repo still lists the 4,378 chunks built
with the isnād rule on, until the rebuilt corpus is uploaded; samples drawn with
`corpus/samples.py`: up to 40 evenly spaced chunks per book, every chunk of a
disputed book, and every chunk of the 12 comparison books).

Result (since 23 Dec 2026, isnāds kept): 98.4% of prose words remain the
authors' own. Removed or masked: Qur'an 90k (67k reproduced, 23k embedded),
ḥadīth 46k, proverbs 12k. Extremes: *Taʾwīl mushkil al-Qurʾān* 81% own words;
Ibn Abī l-Dunyā's zuhd works 93–97%; al-Jāḥiẓ 97–99%; Miskawayh 99.6–99.9%.
(With the isnād rule on, as before 23 Dec: 94.3%, isnāds 391k words, Ibn Abī
l-Dunyā 52–69%, *al-Aghānī* 89%.) A random sample of detected spans read in context showed
correct matches throughout; one embedded proverb was classified as a block.

Known limits: reported speech and quotations from sources not in the
reference sets (letters, sermons, other prose works) stay in the author's text;
shared narrative material (e.g. sīra episodes retold by historians) is
caught only where it also appears in the ḥadīth collections; verse remaining
in prose (unmarked editions) is not yet handled.

**Known limits:**
- **Unmarked verse.** 17 books (flag `verse_marked = no` in `books.tsv`) have
  less than 1% detected poetry. In adab and history works this usually means the
  edition's verses run on as ordinary lines, so some poetry remains in their
  chunks. Detecting verses by metre would fix this, but metre is outside the project.
- **Isnāds are kept in the author's text (user, 23 Dec 2026).** The hand-written
  rule was only partly right. Checked
  against 100 passages marked by hand (Dec 2026): 36 of 45 detected chains are
  real, only 21 of 35 have exactly the right boundaries, and roughly a quarter of
  all chains are missed (those that do not open with حدثنا/أخبرنا: «روى عبد الرزاق
  عن معمر…», «أبو الحسن عن…»). Keeping isnāds changed the results little: with
  surface features, attribution rose by about 3 points, carried by transmission
  verbs and informants' names, and the two-way comparisons moved by at most 2
  points (`reports/quotation_ablation/report.md`). So the rule is switched off
  until a trained isnād/matn detector exists.
- **Scope: separating narration and poetry, not detecting text reuse.** The
  program separates the author's own words from what can be recognised in the
  text itself: Qur'an, ḥadīth and proverbs through the reference lists above, and
  — planned, as a trained detector to replace the isnād rule — isnād, matn and
  verse. It does **not** detect text an author took from earlier books without
  saying so (al-Ṭabarī copying passages from Ibn Abī Ṭāhir Ṭayfūr, for example).
  That needs a different kind of program, one that compares each book against a
  whole library: text-reuse detection with
  [passim](https://github.com/dasmiq/passim) over OpenITI, whose results the
  KITAB project publishes as the
  [KITAB text reuse data](https://zenodo.org/records/11501559). Such reuse
  stays in the chunks as if it were the author's.
- **Book sizes are very unequal.** Ṭabarī's *Tārīkh*, *al-Aghānī* and *Ansāb
  al-ashrāf* contribute 400–700 chunks each, so analyses should cap chunks per
  book.

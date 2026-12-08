# A standalone iʿrāb tool (مُعرِب) or iʿrāb checker: what it would take

This project needs from layer 2b only what carries an author's style: each word's
function (وظيفة), what it attaches to, the function of each clause, and the kind and
meaning of each particle. A full iʿrāb statement («فاعل مرفوع وعلامة رفعه الضمة الظاهرة»)
adds nothing to stylometry, because الحالة الإعرابية follows from the function and the
sign (علامة الإعراب) follows from the word's form. So the full statement is **not**
part of the stylometry program.

Layers 2a and 2b are built so that someone (us later, or anyone) can take them out and
build a مُعرِب, or a program that checks a student's iʿrāb, without layers 1 and 3.
This file lists what already exists and what is still missing.

## What already exists

| Part | Where | What it gives |
|---|---|---|
| Layer 2a: the word | `layer2/`, `restorer/restore.py` | For each word: lemma, part of speech, prefixes and suffixes (التقسيم: ال + مُعَلِّم + انِ), number, gender, the internal vowels. Duals, sound plurals and الأفعال الخمسة come with their suffix, which already shows the iʿrāb sign. |
| Layer 2b: the sentence | `layer2b/irab.py` (`IrabTagger`) | For each word: الوظيفة (`func`), the word it attaches to (`target`, or a محذوف slot), ضمير مستتر (`hidden`), the و/ف before it (`conj`), attached pronouns and their function (`subj`, `enc`), particle type and meaning (`ptype`, `mn`), the fused ما/لا/مَن (`p2`), and the function of the clause it opens (`clause`). الحالة الإعرابية (`cm`) and the final vowel (`end`) only in irab_v7 and earlier (see below). |
| Label scheme | `layer2b/make_dataset.py` (the label lists), `layer2b/README.md` | One list of labels shared by the model, the annotation pages and the planned expert site. |
| Layer 1 (optional) | `restorer/` | Spelling clean-up (hamza, ى/ي…) before 2a and 2b. Useful but not required. |

2b's output is one record per word (JSON), documented at the top of `layer2b/irab.py`.
A new program should read that format rather than the model's internals.

## Relegated here from the stylometry program (user, 8 Dec 2026): الحالة الإعرابية

Up to irab_v7, 2b had a `cm` head: the case or mood each word carries (رفع، نصب، جر،
مضارع مرفوع/منصوب/مجزوم, or none for مبني), learned from QAC's morphology of the whole
Qur'an (test 97.7% in irab_v7). Stylometry does not use it, so on 8 Dec 2026 it was set
aside for this tool: `make_dataset.py` no longer builds the labels (commented out; QAC's
case and mood are still read in `qac_morph`), and `annotations.py` leaves the field out
when the dataset has no `cm` list. To bring it back, uncomment the three lines marked
«relegated to the مُعرِب spin-off (8 Dec)» in `make_dataset.py` and retrain. The
annotation site still collects «حكم الإعراب», so prose labels for it keep accumulating
in the Sheet. For a مُعرِب, table 1 (function → الحالة الإعرابية) is the other route;
the two can check each other.

## Relegated here from the stylometry program (user, 7 Dec 2026): the final vowel

Up to irab_v7, 2b also predicted the vowel each word is printed with (the `end` head),
learned by prediction from vowelled prose (Tashkeela) and the vowelled Qur'an (MASAQ), and
the pipeline could put it on 2a's word (`layer2/ending_from_irab.py`, the `--endings`
option). Stylometry does not use it, so on 7 Dec 2026 it was set aside for this tool:
- `layer2b/make_dataset.py` builds no `end` labels and no Tashkeela rows; the code is
  commented out, not deleted, with the options `--tashkeela`, `--tashkeela-books`,
  `--books-train-words` … Models after irab_v7 have no `end` head.
- `--endings` is commented out in `restore_cli.py`, `analyze.py` and
  `stylometry/analyze_chunks.py`; `Restorer(irab_model=…)` still runs with irab_v7 or
  earlier, and refuses a model without the head.
- What was measured (`layer2b/README.md`, «Results»): endings with a case vowel or tanwīn
  right on 96.8% of 49 held-out Tashkeela books (irab_v5); in the full pipeline 82% → 95%
  over 2a's own endings. Ten times more prose (irab_v6) did not help on unseen books.
- To bring it back for a مُعرِب: uncomment the Tashkeela code and the `end` labels in
  `make_dataset.py` (and `--endings`), redo the labels as in item 4 below, retrain.
  Whether the prose also helped the other heads was never measured; compare with and
  without on prose test sentences.

## What a مُعرِب still needs

1. **Table 1: function → الحالة الإعرابية or المحل** (فاعل → مرفوع، مفعول به → منصوب،
   ضمير متصل → في محل جر …; «مبني» for الفعل الماضي and the like). The empty table, ready
   to fill in: [`resources/irab_tables/i3rab_functions_to_case.xlsx`](resources/irab_tables/i3rab_functions_to_case.xlsx)
   (three sheets: word functions, clause functions, attached pronouns).
2. **Table 2: word form → علامة الإعراب or البناء** (مثنى: الألف/الياء؛ جمع مذكر سالم:
   الواو/الياء؛ الأسماء الخمسة؛ الممنوع من الصرف؛ المقصور والمنقوص: مقدّرة للتعذر/للثقل؛
   الأفعال الخمسة: ثبوت النون/حذفها؛ the built verbs and nouns). The empty table:
   [`resources/irab_tables/i3rab_shape_to_sign.xlsx`](resources/irab_tables/i3rab_shape_to_sign.xlsx)
   (five sheets: المعرب من الأسماء والأفعال، المبني من الأفعال والأسماء، الحروف). Each row also says which of 2a's features pick out the form.
   Still open on our side: recognising الممنوع من الصرف and the الملحقات.
3. **Separate paths for what neither table covers:** الحالة الإعرابية of الفعل المضارع
   comes from the particle before it (`ptype`), not from a function; اسم لا النافية للجنس;
   المنادى; a noun with ياء المتكلم (اشتغال المحل); clauses with no position
   (الابتدائية، الصلة، الاعتراضية، جواب الشرط غير الجازم).
4. **The vowel before an attached pronoun.** 2b's `end` head (irab_v7 and earlier) was trained on the last
   vowel of the whole word, so in حُكْمُهُ it learns the vowel of هُ, not the ضمة on م.
   For a مُعرِب, the `end` labels must be redone so the model learns the vowel on the
   letter that carries the iʿrāb (حرف الإعراب), and says «بالحرف» or «مقدّرة» where the
   sign is a letter or cannot be seen. This needs a new training run.
5. **Putting the statement together:** function (2b) + الحالة الإعرابية (table 1) +
   علامة الإعراب (table 2 from 2a's form) + what it attaches to (2b), written out in the
   traditional wording. 2b's predicted ending can serve as a check: if it contradicts
   the table, the function is probably wrong.

## What an iʿrāb checker needs on top

- **Reading the answer:** free-text iʿrāb must be turned into labels before it can be
  compared. Answers chosen from lists (as on the planned expert site) are much easier.
- **More than one right answer:** where the grammarians allow two readings, the checker
  must accept both. 2b gives one; it would need to give its top few with their scores.
- **A test on prose:** 2b's functions are measured so far on the Qur'an and the Alfiyya
  only. Before anyone uses it for teaching, it must be measured on hand-checked prose
  (the annotation batches and the expert site will give this).

## Licences: check before releasing anything

- **The trained 2a and 2b models** were trained partly on the Quranic Arabic Corpus
  (QAC). QAC is under the GNU GPL, and its FAQ also asks that the data be used for
  research and not for commercial purposes. Before the models are released as a
  separate tool, read both and decide what that means for models trained on its data.
  The QAC-derived training data itself is not to be redistributed.
- **Tashkeela:** its author confirmed (24 Nov 2026) the rights to use it; the corpus
  itself is not shipped. **CAMeL Tools:** MIT. **Lane (Perseus) and Arramooz (GPL-2):**
  credited in `layer2/lane/README.md`.
- The stylometry program is GPL v2 or later; a spin-off would inherit at least that.

## Status

Not started; parked on 1 Dec 2026 so the stylometry program can focus on functions.
The two tables are in `resources/irab_tables/`, with the function labels exactly as the
model writes them (keep their spelling, e.g. «منادي», «مستثني»); a reviewer is filling in
a copy. Fill in only the yellow columns; the legend at the top of each sheet says how. Nothing in the stylometry program depends on them.

# مُدوَّنة الإعراب: the iʿrāb annotation site

A page where annotators correct the iʿrāb of real corpus sentences, and a reviewer
approves them. The answers go to a Google Sheet in the project owner's account
through a small Apps Script web app. Only the page's code is public (GitHub
Pages); the sentences live in the Sheet.

- **Sentences:** chosen by `tools/select_site.py` from the stylometry corpus
  (authorial OpenITI chunks; batch-1 sentences left out). Pilot: 500, of which
  about 1 in 10 (by hash) is kept for testing only. Each keeps its paragraph
  (≤120 words) or the sentence before and after, shown by the «السياق» button.
- **Labels:** exactly those of the batch-1 page (`labels.json` and the lists in
  `page/template.html`), pre-filled from 2b (iʿrāb model) and 2a (attached pieces).
- **Workflow:** one annotator and one reviewer per sentence. A sentence counts as
  complete only when every word has been changed or confirmed («✓ صحيح كما هو»);
  otherwise it is saved unfinished («ناقصة») and stays open for any annotator (answers kept).
  Complete sentences are not handed to annotators again. A sentence is reserved for
  30 minutes while someone works on it. Rows are overwritten (no history; the Sheet's
  own version history is the safety net). Drafts stay in the annotator's browser
  until Save / Next.
- **Order:** each sentence is drawn at random among those still open, new and partly done alike
  (for the reviewer: among the completed ones); since 5 Dec 2026 (before: sheet order, with
  partly done sentences first).
- **Broken sentences:** an annotator ticks «الجملة مكسورة أو غير صالحة» (state «متخطّاة»). The
  reviewer then either removes it («احذف الجملة»: state «محذوفة», never handed out again and
  left out of the data) or sends it back («ليست مكسورة: أعِدها للمُعلِّقين»). The reviewer can
  also remove a completed sentence («الجملة مكسورة: احذفها»). **When using the data, drop
  every sentence whose state is «محذوفة».**
- **Speed:** each sentence is read on its own and cached for 6 hours (before 3 Dec 2026 every
  request read the whole 3 MB sentences tab); the page's first request also brings the role and
  the counts; reading the counts takes no lock.
- **Layout:** the sentence on the left (pinned at the top on phones), the words and
  their iʿrāb on the right.

## The Sheet

| tab | made by | one row per |
|---|---|---|
| `sentences` | import of `sentences.csv` | sentence: id, split (train/test), author, genre, data (JSON) |
| `status` | `setup()` | sentence: الحالة (ناقصة / مكتملة / متخطّاة / مراجَعة / محذوفة), words checked, notes, reservation |
| `words` | `setup()` | word: الوظيفة، الربط، بـ، فاعل مستتر؟، الواو/الفاء، حرف ملتصق، ضمير الرفع المتصل، الضمير المتصل، ما/لا/مَن المتصلة، نوع الحرف أو الأداة، المعنى، حكم الإعراب، وظيفة الجملة، رُوجعت |

In `words`, «بـ» holds the number of the word linked to (counted from 1) or a «محذوف …» slot.

## Setting it up (once, on a computer)

1. Create a new Google Sheet.
2. File → Import → Upload `sentences.csv` → "Insert new sheet(s)". Name the new tab `sentences`.
3. Extensions → Apps Script. Replace everything with `apps_script/Code.gs`; set
   `ANNOTATOR_KEY` and `REVIEWER_KEY` to two long random strings. Save.
4. Choose `setup` in the function list and Run. Allow access when Google asks
   (it warns that the app is unverified: Advanced → continue). The tabs `status`
   and `words` appear.
5. Deploy → New deployment → type "Web app"; Execute as: **Me**; Who has access:
   **Anyone**. Copy the web app URL.
6. Build the page with that URL: `python annotation_site/build.py URL docs/annotate/index.html`;
   GitHub Pages serves `docs/`.
7. Links: `…/annotate/?k=ANNOTATOR_KEY` for annotators, `…/annotate/?k=REVIEWER_KEY`
   for the reviewer. Whoever has a link can use it: share them privately.

**Updating the sentences** (same ids and words, e.g. better context or pre-fill): open the
`sentences` tab → File → Import → Upload the new `sentences.csv` → **Replace current sheet**. The
header of its fifth column names the data version (e.g. «data 2026-12-03»); the web app keys its
cache on it, so the new data is used at once. Saved answers are kept (they live in `words`).

After changing `Code.gs`, deploy again with Deploy → Manage deployments → edit → New version
(the URL stays the same).

## Limits

Apps Script (personal account): 30 runs at once, 6 minutes per run, no daily cap on
web-app calls. Each save is one run of about a second. A Sheet holds up to 20 million
cells; the pilot uses about 25,000.

## Tests

`node test/test_script.js sentences.csv` runs `Code.gs` on in-memory sheets
(hand-out, reservations, partial and complete saves, lock-out, review).
`node test/server.js sentences.csv` + `python test/test_page.py` drive the page
in Chrome against that stand-in (desktop and phone layout, drafts, wrong link).

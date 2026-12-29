# «من الكاتب؟» on whole books: rules fixed before any result was seen (28 Dec 2026)

Program: القائف 0.4.0 (numbered 0.3.2 when this was made), commit 7c185d1, models morph_v9 and irab_v7 (small copies). The program is not changed after the results are seen.

**Books.** The 78 usable books of `corpus/books.tsv` (OpenITI versions named there): 67 secure books by 19 writers with two or more; 7 books by 7 writers with one; 4 disputed. Three books that are uncorrected OCR stay out, as before.
**Text.** Read by the program's own reader; isnads and quotations kept, verse left out, passages of about 2,000 words. The program uses at most 40 passages of a book, evenly spread; only those are analysed. Spelling habits are taken from the whole book, as in the program.
**Genres given to the program.** adab → أدب قديم; history → تاريخ; criticism → نقد; ethics → فلسفة; zuhd → فكر; law → نوع آخر. (Only sameness matters.)

**Tests.** Each of the 67 books is asked about in turn, by `measures.who` as the user would do it.
1. *All candidates:* the 19 writers are candidates, the 7 others for comparison only.
2. *Five candidates:* the true writer and the four others nearest to him: writers with a book in the asked book's genre first, then by the distance of the years of death. The rest are for comparison only.
3. *Writer missing:* as test 1 and test 2, with the true writer left out (in test 2 the next nearest takes his place). Any name is wrong.

**Counted.** Nearest candidate is right; named and right; named and wrong; no name. Wilson 95% intervals. Split by whether the writer has another book in the genre, by length (under 10 passages, 10 to 39, 40), and by whether the book was among the 35 on which the rule for declining was chosen, if that list can be found.
**Disputed books:** asked with the 19 as candidates; reported, not scored.
**Known limits, stated beforehand:** a writer may quote another at length, and shared text is not removed. The limit for accepting an answer is learnt from other books of the same library, never from the asked book.

## Added before any result was seen (28 Dec, while the books were being analysed)
- The program admits as a candidate only a writer with two books besides the one asked about. Of the 67 books, 53 are by twelve writers who still have two; 14 are by seven writers who have only one left, and can only be there for comparison. For those 14 the best the program can do is name nobody and say that he is the closest writer. They are reported apart.
- So the figures are: (A) *nearest writer*, all 67 books hidden in turn, 19 writers, each with at least one other book: the program's own trial («التجربة على كتب مكتبتك»), with all 67 books instead of at most 40; comparable to the 60% of November. (B) *asked as a user would*, 53 books, all candidates and five candidates. (C) the same with the writer missing. (D) the 14 books.
- In the five-candidate test the four others are taken from writers who can be candidates.
- The text of five books by Abū l-Faraj al-Iṣfahānī is the same OpenITI version as before; OpenITI has moved it (356 for 362 AH).

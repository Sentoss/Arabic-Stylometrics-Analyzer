# «من الكاتب؟» with outside books of law, criticism and history: rules written before any result was seen (28 Dec 2026)

Question: genre was the main obstacle in the test of this afternoon. Does it help the user to add books of the text's genre by writers who are «للمقارنة فقط»?

**Program:** القائف 0.4.0 (numbered 0.3.2 when this was made), `measures.py` unchanged since that test. Nothing in it is changed after the results are seen.
**Library:** the same 78 books with the same analyses, and the 16 outside books of December by 16 writers (`corpus/normalization_books.tsv` without the two not found then): law 5, criticism 6, history 5; same editions, whole files read by the program, at most 40 passages a book analysed. All 16 writers are always «للمقارنة فقط».
**Questions:** the same as before (all candidates, five candidates, writer missing in both; 14 writers with one other book; 4 disputed; the 67 hidden in turn), with the same candidates in each.
**Counted:** as before, with the change per question (paired; McNemar exact). Groups fixed now:
 1. law, criticism and history (the genres that got new books);
 2. of these, the books that are their writer's only work in the genre;
 3. adab, ethics and zuhd, which got none: these should change little, and a loss there counts against the outside books.
**Also reported:** which writer the corrected passages alone put first (the program adds the uncorrected rounds to them). It is an observation, not a proposal tested here: a rule chosen on these books must be tried on others.
**Limits known beforehand:** three of the outside writers lived later or earlier than the rest; new writers also enter the rounds and can be «closer», so not every change is due to the correction; books of a genre are few, so intervals are wide.

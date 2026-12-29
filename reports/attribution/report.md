# «من الكاتب؟» tested on whole books

## Version 0.5.0 (30 Dec 2026)
Version 0.5.0 (commit c83336f) counts five kinds of features in place of seven ([why, and what it costs](../scheme/report.md)). The 272 questions of 28 December and the trial on 67 books were asked again, with the same analyses, candidates and rules. 95% Wilson intervals in brackets.

| | Books | 0.4.0 | 0.5.0 |
|---|---|---|---|
| The program's own trial, 19 writers: right writer first | 67 | 38 (57%) | 37 (55% [43–67]) |
| **All writers as candidates:** right writer first | 53 | 34 (64%) | 33 (62% [49–74]) |
| named, right / wrong | 53 | 17 / 3 | 19 / 2 |
| **Five candidates:** right writer first | 53 | 40 (75%) | 39 (74% [60–84]) |
| named, right / wrong | 53 | 22 / 5 | 20 / 3 |
| **Writer missing:** a wrong name, all writers | 67 | 12 (18%) | 11 (16% [9–27]) |
| a wrong name, five candidates | 67 | 16 (24%) | 12 (18% [11–29]) |
| the program's own estimate of these, all / five | | 12% / 9% | 11% / 10% |

- **No real difference:** every change is a few books. When a name is given it is right in 19 of 21 (all) and 20 of 23 (five).
- **The program's own estimate of wrong names is still too low,** above all with five candidates.
- By genre, right writer first, all writers / five: adab 22 / 23 of 26, criticism 3 / 4 of 10, history 1 / 4 of 7, ethics 3 / 3 of 4, zuhd 4 / 4 of 4, law 0 / 1 of 2.
- Disputed books: nobody is named, as before. al-Maḥāsin wa-l-aḍdād: al-Jāḥiẓ is 16th of 19 and al-Bayhaqī the closest of all. al-Imāma wa-l-siyāsa: Ibn Qutayba 10th, al-Bayhaqī the closest. al-Tāj: al-Jāḥiẓ 2nd. Adab al-ghurabāʾ: Abū al-Faraj 2nd, al-Tanūkhī first.
- The test with 16 outside books (below) was not repeated.

Every answer: [`results-0.5.0.jsonl`](results-0.5.0.jsonl). What follows is the report on version 0.4.0.

---

# Version 0.4.0 (28 Dec 2026)

Program 0.4.0 (numbered 0.3.2 when this was made) (commit 7c185d1), unchanged during and after the test. The rules were written down before any result was seen ([`plan.md`](plan.md)). 78 OpenITI books by 26 writers (d. 255–429 AH), 9.5M words; at most 40 passages of a book, as the program does (4.1M words analysed, 65 minutes). Isnāds and quotations kept. 95% Wilson intervals in brackets.

## Results
| Test | Books | Right writer comes first | Named, right | Named, wrong | Names nobody |
|---|---|---|---|---|---|
| A. The program's own trial, 19 writers (chance 5%) | 67 | 57% [45–68] | | | |
| B1. Asked as a user would, all candidates | 53 | 64% [51–76] | 32% [21–45] | 6% [2–15] | 62% [49–74] |
| B2. Five candidates (chance 20%) | 53 | 75% [62–85] | 42% [29–55] | 9% [4–20] | 49% [36–62] |

- When it gives a name, the name is right in 17 of 20 (all candidates) and 22 of 27 (five). This holds when the writer is among the candidates.
- **Writer missing from the library: a wrong name in 18% [11–29] (all) and 24% [15–35] (five).** Earlier we said about 1 in 10. The program's own estimate, shown in the report, averaged 12% and 9% in these questions, so it is too optimistic, most of all with few candidates.
- 53 books are by the twelve writers who still have two books when one is hidden; the program accepts no others as candidates. The 14 books by writers with two books in all: somebody else was named in 0 of 14 (all) and 2 of 14 (five); he was pointed out as the closest writer in 4 of 14, both times.

## Where it works and where it does not
| | Right writer first, all candidates | five | Named, wrong (all / five) |
|---|---|---|---|
| adab | 24 of 26 | 23 of 26 | 0 / 0 |
| zuhd (one writer) | 4 of 4 | 4 of 4 | 0 / 0 |
| ethics | 3 of 4 | 3 of 4 | 1 / 1 |
| criticism | 3 of 10 | 5 of 10 | 0 / 2 |
| history | 0 of 7 | 4 of 7 | 2 / 2 |
| law | 0 of 2 | 1 of 2 | 0 / 0 |
| the writer has another book in the genre | 34 of 45 | 35 of 45 | 2 / 4 |
| his only work in the genre | 0 of 8 | 5 of 8 | 1 / 1 |

- Always first in both tests: al-Jāḥiẓ 7 of 7, al-Tawḥīdī 5 of 5, Ibn Abī al-Dunyā 4 of 4, al-Mubarrad 3 of 3, al-Tanūkhī 3 of 3.
- Hardly ever: al-Ṭabarī 0 of 3, Ibn Qutayba 1–2 of 6, al-Ṣūlī 0–2 of 4.
- Length made no clear difference (under 10 passages 4 of 6; 10–39 65–81%; 40 62–69%).

## The wrong names
- al-Hawāmil wa-l-shawāmil → al-Tawḥīdī instead of Miskawayh. The book is al-Tawḥīdī's questions with Miskawayh's answers, so this is hardly an error of the program. It was counted as one, by the rules.
- al-Maʿārif (Ibn Qutayba) and al-Muntakhab min Dhayl al-mudhayyal (al-Ṭabarī) → al-Balādhurī; Akhbār al-shuʿarāʾ (al-Ṣūlī) → al-Marzubānī; al-Ṣināʿatayn (al-ʿAskarī) → al-Thaʿālibī. All of them went to a writer of the same genre.

## Disputed books (19 candidates; not scored)
| Book | Traditional author, his place among the 19 | Closest writer of all | Named |
|---|---|---|---|
| al-Maḥāsin wa-l-aḍdād | al-Jāḥiẓ, 13th | al-Bayhaqī | nobody |
| al-Imāma wa-l-siyāsa | Ibn Qutayba, 9th | al-Bayhaqī | nobody |
| al-Tāj | al-Jāḥiẓ, 2nd | Ibn Wahb al-Kātib | nobody |
| Adab al-ghurabāʾ | Abū al-Faraj, 5th | al-Tanūkhī | nobody (5 passages) |

This agrees with the test of November, made with other methods. al-Maḥāsin wa-l-aḍdād also shares much text with al-Bayhaqī's al-Maḥāsin wa-l-masāwī (10.9% of its 8-word sequences).

## Limits
- One period and mostly adab and history; nothing here speaks for modern writers.
- The rule for declining was chosen in December on 35 of these books. Their list was not kept, so the other books could not be reported apart as planned.
- The five-candidate rivals are the nearest in genre and date, so this is a hard five, not five at random.
- Books by one writer in one genre are few (law 2, zuhd by one writer only).

Every answer: [`results.jsonl`](results.jsonl).

## Compared with November
The nearest thing in November was `reports/layer3_s40` (15 Nov): the same 67 books hidden in turn, the same 19 writers, up to 40 passages a book, and the best of its feature sets with logistic regression. It stands beside test A here. November named a writer every time, so the refusals and wrong names of the B tests have nothing to be set against.

| Right author comes first | Books | November | Now (test A) |
|---|---|---|---|
| **All** | 67 | **40 (60%)** | **38 (57%)** |
| The writer has another book in the genre | 55 | 39 | 38 |
| His only work in the genre | 12 | 1 | 0 |
| adab | 26 | 22 | 24 |
| history | 15 | 4 | 4 |
| criticism | 16 | 6 | 3 |
| zuhd | 4 | 3 | 4 |
| ethics | 4 | 4 | 3 |
| law | 2 | 1 | 0 |

**There is no real difference.** 33 books are right both times and 22 wrong both times; 5 were gained and 7 lost, which chance alone would easily give (McNemar, p = 0.77).
- **Gained:** both books of al-Balādhurī, al-Kāmil (al-Mubarrad), Makārim al-akhlāq (Ibn Abī al-Dunyā), Jamharat al-amthāl (al-ʿAskarī).
- **Lost:** Adab al-kātib and Taʾwīl mukhtalif al-ḥadīth (Ibn Qutayba), al-Buldān (al-Yaʿqūbī), al-Muntakhab min Dhayl al-mudhayyal (al-Ṭabarī), al-Ṣināʿatayn (al-ʿAskarī), Fiqh al-lugha (al-Thaʿālibī), al-Hawāmil wa-l-shawāmil (Miskawayh).
- **Always right, both times:** al-Jāḥiẓ 7, al-Tawḥīdī 5, al-Tanūkhī 3, al-Masʿūdī 2.
- **Never right, both times:** al-Ṣūlī 4, Qudāma 2, Ibn al-Muʿtazz 2, Ḥamza al-Iṣfahānī 2, al-Marzubānī 2.

**What changed in between:**

| | November | Now |
|---|---|---|
| Text | Qur'an, hadith, proverbs and isnāds taken out | Everything kept |
| Morphology | Modern-Arabic model | Our Classical model (morph_v9) |
| Features | Lemmas, function words, parts of speech, awzān | The same, and iʿrāb |
| Choice of the author | Most passages | Most passages and rounds won together |
| Genre | No correction | Votes corrected when two outside writers have the genre (since December; see the last section) |
| Can it refuse? | No | Yes |

So a better morphology, the iʿrāb and the rest have not made attribution more accurate on these books. An experiment in November had foretold it for the morphology: with a third of all words misread on purpose, the share of passages given to the right author fell by only 3.4 points. The obstacle is the same both times: genre, and compilers whose own voice is thin. All these things changed together, so the test cannot say what each did alone.

**What is new is the refusal.** November gave a name for all 67 books, and 27 were wrong. Asked now about the 53 books it can be asked about, with all writers as candidates, the program names 20 and is wrong in 3.

**Disputed books, both times the same answer:** none belongs with its traditional author.

| Book | Closest writer, November | Closest writer, now |
|---|---|---|
| al-Maḥāsin wa-l-aḍdād | al-Bayhaqī | al-Bayhaqī |
| al-Tāj | Ibn Wahb al-Kātib | Ibn Wahb al-Kātib |
| Adab al-ghurabāʾ | al-Tanūkhī | al-Tanūkhī |
| al-Imāma wa-l-siyāsa | Abū Ḥanīfa al-Dīnawarī (with 12 passages a book: al-Bayhaqī) | al-Bayhaqī |

## Do outside books of the text's genre help? (28 Dec, evening)
In December, correcting the votes for genre with 16 outside books took the writers' only works in a genre from 1 of 12 to 7 of 12, and the other books from 39 of 55 to 35. The program has had this correction since, for the votes of the passages and not for the rounds. This test asks what it gives a user. The rules were written first; the program was not changed.

**What was added:** the same 16 books by 16 other writers, all «للمقارنة فقط»: law 5, criticism 6, history 5. The library had no outside writer of law, one of criticism and two of history, and the correction needs two. The 272 questions above were asked again with the same candidates.

| | Books | Before | With the outside books |
|---|---|---|---|
| **All writers as candidates:** right author first | 53 | 34 | 34 |
| named, right / wrong | 53 | 17 / 3 | 18 / 3 |
| **Five candidates:** right author first | 53 | 40 | 39 |
| named, right / wrong | 53 | 22 / 5 | 23 / 7 |
| **Author missing:** a wrong name, all writers | 67 | 12 | 6 (p = 0.07) |
| a wrong name, five candidates | 67 | 16 | 12 (p = 0.12) |
| **Law, criticism, history,** all writers: right author first | 19 | 3 | 3 |
| the same, five candidates | 19 | 10 | 9 |
| **All 67 hidden in turn** (test A) | 67 | 38 | 38 |

**In the program's answer the outside books changed almost nothing.** They may make a wrong name rarer when the author is missing (12 → 6, 16 → 12), but this could still be chance, and with the author present and five candidates the wrong names went from 5 to 7. The disputed books keep the answer «nobody».

**The correction itself works as it did in December, but the rounds hide it.** This is the vote of the passages alone, on the 67 books:

| Right author has most passages | Books | Not corrected | Corrected, with the outside books | December |
|---|---|---|---|---|
| His only work in the genre | 12 | 1 | **5** | 1 → 7 |
| He has another book in the genre | 55 | 38 | **34** | 39 → 35 |
| **All** | 67 | 39 | 39 | 40 → 42 |
| history | 15 | 2 | 7 | |
| criticism | 16 | 6 | 3 | |
| adab | 26 | 22 | 21 | |
| law, ethics, zuhd | 10 | 9 | 8 | |

- **It gains what it loses.** It helps history and harms criticism, where most candidates have another book of criticism.
- **The program adds the rounds to the votes, and the rounds are not corrected.** With both, the 12 books go from 0 right to 1, not from 1 to 5.
- So neither «correct always» nor «correct the rounds too» can be recommended from this. One idea to try, on other books: correct only when a candidate has no book in the genre.
- The table of passages alone was made after the main results were seen, to repeat December's measure. It is an observation on a few books.

**Limits:** the genres are small (law 2 books, history 15, criticism 16), three of the outside writers are much earlier or later than the rest, and more writers also change the rounds.

The rules: [`genre-plan.md`](genre-plan.md). Every answer: [`genre-results.jsonl`](genre-results.jsonl).

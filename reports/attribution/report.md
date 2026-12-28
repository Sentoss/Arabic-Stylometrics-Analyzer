# «من الكاتب؟» tested on whole books (28 Dec 2026)

Program 0.3.2 (commit 7c185d1), unchanged during and after the test. The rules were written down before any result was seen ([`plan.md`](plan.md)). 78 OpenITI books by 26 writers (d. 255–429 AH), 9.5M words; at most 40 passages of a book, as the program does (4.1M words analysed, 65 minutes). Isnāds and quotations kept. 95% Wilson intervals in brackets.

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

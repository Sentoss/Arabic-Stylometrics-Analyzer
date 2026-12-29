# al-Bayān wa-l-tabyīn vs al-Ḥayawān

> **Made again on 28 Dec 2026** with the program itself, version 0.4.0 (numbered 0.3.2 when this was made), in place of the page of 24 Dec, which came from a separate research script on texts with isnāds and quotations taken out. **A control:** both works are by al-Jāḥiẓ. It shows how far two works by one author can differ.

Made with the program itself (القائف 0.4.0 (numbered 0.3.2 when this was made), «مقارنة»). 63 passages of al-Bayān wa-l-tabyīn (al-Bayān wa-l-tabyīn) and 131 of al-Ḥayawān (al-Ḥayawān), about 2,000 words each; 391,929 words in all. Isnāds and quotations count as the author's words; verse is left out.

| book | OpenITI file | words |
|---|---|---|
| al-Bayān wa-l-tabyīn | `0255Jahiz.BayanWaTabyin.Shamela0010614-ara1.completed` | 127,825 |
| al-Ḥayawān | `0255Jahiz.Hayawan.Shamela0023775-ara1.completed` | 264,104 |

## 1. Can the program tell them apart?

Hidden in turn: each of 5 consecutive parts of both works. Share of passages given to the right side, both sides weighing the same (guessing gives 50%). The program reports the last row, by logistic regression.

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 85.1% | 86.4% |
| lemmas | 93.7% | 91.1% |
| POS 1-3-grams | 89.4% | 88.4% |
| awzān | 90.6% | 88.8% |
| iʿrāb (functions, links, roles) | 88.6% | 88.0% |
| lemma + function + POS + awzān | 92.5% | 89.2% |
| all of the above + iʿrāb | 92.1% | 90.0% |

All features, logistic regression:

| hidden | side | passages right | verdict |
|---|---|---|---|
| part 1 | al-Bayān wa-l-tabyīn | 9/13 | al-Bayān wa-l-tabyīn |
| part 1 | al-Ḥayawān | 27/27 | al-Ḥayawān |
| part 2 | al-Bayān wa-l-tabyīn | 13/13 | al-Bayān wa-l-tabyīn |
| part 2 | al-Ḥayawān | 23/26 | al-Ḥayawān |
| part 3 | al-Bayān wa-l-tabyīn | 12/12 | al-Bayān wa-l-tabyīn |
| part 3 | al-Ḥayawān | 26/26 | al-Ḥayawān |
| part 4 | al-Bayān wa-l-tabyīn | 10/13 | al-Bayān wa-l-tabyīn |
| part 4 | al-Ḥayawān | 26/26 | al-Ḥayawān |
| part 5 | al-Bayān wa-l-tabyīn | 11/12 | al-Bayān wa-l-tabyīn |
| part 5 | al-Ḥayawān | 25/26 | al-Ḥayawān |

## 2. Is each side consistent?

Mean cosine distance between the halves (all features): 0.445 within a side, 1.776 between the sides.

| | side | nearer its own side? |
|---|---|---|
| al-Bayān wa-l-tabyīn, first half | al-Bayān wa-l-tabyīn | yes |
| al-Bayān wa-l-tabyīn, second half | al-Bayān wa-l-tabyīn | yes |
| al-Ḥayawān, first half | al-Ḥayawān | yes |
| al-Ḥayawān, second half | al-Ḥayawān | yes |

## 3. What separates them?

d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. Agree: how many of the leading side's halves lean the same way. The ten that separate most are shown, of those that recur in at least five passages; the lemma table leaves out the particles, which have their own. Every feature measured is in `tables.csv`.

> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern prose. It has not been measured on Classical prose. Check each one against its examples.

### Function words and clitics

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree |
|---|---|---|---|---|
| يا | +1.71 | 3.83 | 0.81 | 2 of 2 |
| ل | +1.22 | 15.93 | 10.78 | 2 of 2 |
| إن | +1.20 | 16.98 | 11.2 | 2 of 2 |
| ـكم (suffix) | +1.18 | 7.97 | 1.67 | 2 of 2 |
| لما | +1.13 | 3.72 | 1.65 | 2 of 2 |
| إيا | +1.02 | 0.87 | 0.18 | 2 of 2 |
| أنت | +0.97 | 1.52 | 0.51 | 2 of 2 |
| ـك (suffix) | +0.90 | 34.62 | 25.92 | 2 of 2 |
| عن | +0.79 | 10.84 | 7.02 | 2 of 2 |
| فـ (proclitic) | +0.74 | 50.14 | 40.51 | 2 of 2 |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree |
|---|---|---|---|---|
| ذلك | -1.92 | 10.2 | 21.02 | 2 of 2 |
| أن | -1.59 | 15.81 | 26.37 | 2 of 2 |
| كـ (proclitic) | -1.23 | 2.74 | 5.71 | 2 of 2 |
| ـها (suffix) | -1.04 | 19.73 | 33.02 | 2 of 2 |
| أو | -0.82 | 2.85 | 4.6 | 2 of 2 |
| الذي | -0.74 | 6.23 | 8.4 | 2 of 2 |
| متى | -0.74 | 0.27 | 0.89 | 2 of 2 |
| إما | -0.72 | 0.11 | 0.74 | 2 of 2 |
| حتى | -0.69 | 3.03 | 4.44 | 2 of 2 |
| إنما | -0.67 | 2.48 | 3.78 | 2 of 2 |

### Lemmas

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree |
|---|---|---|---|---|
| بن | +1.93 | 24.92 | 7.63 | 2 of 2 |
| عبد | +1.93 | 5.92 | 1.41 | 2 of 2 |
| الله | +1.70 | 17.57 | 6.59 | 2 of 2 |
| علي | +1.66 | 1.6 | 0.26 | 2 of 2 |
| حسن | +1.63 | 3.46 | 1.05 | 2 of 2 |
| أمير | +1.41 | 1.63 | 0.19 | 2 of 2 |
| مؤمن | +1.37 | 1.26 | 0.13 | 2 of 2 |
| قال | +1.28 | 59.65 | 34.74 | 2 of 2 |
| معاوية | +1.21 | 1.49 | 0.19 | 2 of 2 |
| كلام | +1.18 | 3.39 | 1.07 | 2 of 2 |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree |
|---|---|---|---|---|
| زعم | -1.21 | 0.54 | 2.66 | 2 of 2 |
| ليس | -1.16 | 2.25 | 4.19 | 2 of 2 |
| جنس | -1.10 | 0.08 | 1.13 | 2 of 2 |
| موضع | -1.07 | 0.74 | 1.9 | 2 of 2 |
| شيء | -1.04 | 2.52 | 4.57 | 2 of 2 |
| إنسان | -0.99 | 0.32 | 1.48 | 2 of 2 |
| حيوان | -0.99 | 0.09 | 1.09 | 2 of 2 |
| سبع | -0.97 | 0.12 | 1.07 | 2 of 2 |
| جميع | -0.94 | 0.75 | 1.96 | 2 of 2 |
| بدن | -0.89 | 0.11 | 0.71 | 2 of 2 |

### Constructions: iʿrāb functions (one word, or two neighbouring words)

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| فعل أمر | +1.71 | 5.15 | 1.63 | 2 of 2 | … الباب فيقال له **انصرف** … / … لا زوال لها **فانتقلوا** منها بخير ما … |
| حرف لا محل له + منادي | +1.67 | 0.97 | 0.16 | 2 of 2 | … **يا** **معشر** عدوان إن الخير … / … هأنذا **يا** **أمير** المؤمنين لا أملك … |
| بدل + مضاف إليه | +1.66 | 4.08 | 1.26 | 2 of 2 | … على عبد الملك **بن** **مروان** فقال له … / … البصرة واليا لمعاوية **بن** **أبي** سفيان وضم إليه … |
| منادي | +1.65 | 1.9 | 0.29 | 2 of 2 | … يا **معشر** عدوان إن الخير … / … هأنذا يا **أمير** المؤمنين لا أملك … |
| فاعل + فاعل | +1.56 | 3.56 | 1.39 | 2 of 2 | … دخل **الهيثم** **بن** الأسود بن العريان … / … فقام **الأحنف** **بن** قيس فقال … |
| مضاف إليه + فعل ماض | +1.52 | 7.76 | 4.98 | 2 of 2 | … بن الأسود بن **العريان** **وكان** خطيبا شاعرا على … / … إلا نفسي وابن **أخي** **فأمرنا** بأمرك فوالله لنمضين … |
| فاعل | +1.41 | 34.67 | 22.01 | 2 of 2 | … ومر **المسيح** ع بقوم يبكون … / … فقام له **رجل** من الأزد يقال … |
| فعل أمر + مفعول به | +1.36 | 1.52 | 0.41 | 2 of 2 | … اللهم **قني** **عثرات** الكرام … / … **فاستأنفوا** **أموركم** وأرعوا على أنفسكم … |
| فعل ماض | +1.34 | 79.96 | 63.65 | 2 of 2 | … **ومر** المسيح ع بقوم … / … **فقام** له رجل من … |
| فعل ماض + فاعل | +1.29 | 23.78 | 14.03 | 2 of 2 | … **ومر** **المسيح** ع بقوم يبكون … / … كيت وكيت فإذا **جاء** **القتال** قلتم حيدي حياد … |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| حرف لا محل له | -1.59 | 80.57 | 94.42 | 2 of 2 | … ببعض ما تعرفه **لا** نشك أن الهر … / … **ولا** تنازع بين الأعراب … |
| حرف لا محل له + اسم مجرور | -1.49 | 36.4 | 43.9 | 2 of 2 | … أن الهر أقوى **من** **الهرة** في كل الحالات … / … سواها وقد أجمعوا **على** **أن** الأفعى إذا هرمت … |
| اسم مجرور | -1.47 | 36.61 | 44.0 | 2 of 2 | … الهر أقوى من **الهرة** في كل الحالات … / … وقد أجمعوا على **أن** الأفعى إذا هرمت … |
| فعل مضارع | -1.34 | 37.01 | 45.82 | 2 of 2 | … **وسأقرب** ذلك عندك ببعض … / … والهمج فهم ليس **يعبرون** إلا بها وليس … |
| فعل مضارع + حرف لا محل له | -1.28 | 7.7 | 10.79 | 2 of 2 | … عندك ببعض ما **تعرفه** **لا** نشك أن الهر … / … والهمج فهم ليس **يعبرون** **إلا** بها وليس يعرفون … |
| اسم مجرور + حرف لا محل له | -1.14 | 4.05 | 5.89 | 2 of 2 | … الهر أقوى من **الهرة** **في** كل الحالات حتى … / … وهل عندنا في **ذلك** **إلا** تكذيبهم أو الرجوع … |
| توكيد + اسم حرف ناسخ | -1.00 | 0.56 | 1.19 | 2 of 2 | … كل باب طرفا **لأن** **إخراجك** من باب إلى … / … الفاصل الذي أنكرتموه **لأن** **أحدا** لا يموت من … |
| اسم حرف ناسخ | -0.99 | 4.93 | 7.0 | 2 of 2 | … لا نشك أن **الهر** أقوى من الهرة … / … أجمعوا على أن **الأفعى** إذا هرمت فلم … |
| مبتدأ + حرف لا محل له | -0.97 | 2.59 | 3.68 | 2 of 2 | … **والخصي** **من** كل شيء أضعف … / … في ذلك إلا **تكذيبهم** **أو** الرجوع إلى الفاصل … |
| فعل مضارع + فعل مضارع | -0.96 | 0.98 | 1.84 | 2 of 2 | … ذلك أن الجرذ **يخصى** **ويرمى** به في أنابير … / … مخافة أن **يكون** **يريغ** بإكرامه سوءا لحسن … |

### Constructions: links (what attaches to what)

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| تعلق بـ«فعل أمر» | +1.50 | 6.92 | 2.06 | 2 of 2 | … اللهم **اغفر** **له** وأرحنا منه … / … لا زوال لها **فانتقلوا** **منها** بخير ما يحضركم … |
| بدل, linked to 2–3 words before | +1.44 | 3.75 | 1.43 | 2 of 2 | … فقال **عبد** الله **ابن** الحسن … / … فقام إليه **عبد** الله **بن** الأهتم فقال … |
| فعل فاعله ظاهر | +1.27 | 157.76 | 123.71 | 2 of 2 | … **ومر** المسيح ع بقوم … / … **فقام** له رجل من … |
| نعت, linked to 2–3 words before | +1.00 | 6.82 | 4.05 | 2 of 2 | … **الرجل** المتواني والرجل **العالم** والفرس المرح والملك … / … أيها **الناس** المجتمعة أبدانهم **المختلفة** أهواؤكم … |
| بدل من «مضاف إليه» | +0.98 | 5.92 | 3.0 | 2 of 2 | … دخل الهيثم بن **الأسود** **بن** العريان وكان خطيبا … / … إني رأيت آخر **هذا** **الأمر** لا يصلح إلا … |
| عطف جملة على «فعل أمر» | +0.95 | 1.34 | 0.38 | 2 of 2 | … اللهم **اغفر** له **وأرحنا** منه … / … وإذا سمعتموها مني **فاغتمزوها** في **واعلموا** أن عندي أمثالها … |
| بدل, linked to the word right after | +0.93 | 0.82 | 0.28 | 2 of 2 | … **الفحل** **الخنذيذ** … / … الوليد بن يزيد **بن** **عبد** الملك بن مروان … |
| بدل من «حرف لا محل له» | +0.81 | 1.09 | 0.35 | 2 of 2 | … يأيها **الناس** إن الله … بالفتح قم **يا** ابن الزبير … / … **يا** **غلام** أكتب لنا هذا … |
| نعت لـ«صفة» | +0.78 | 1.11 | 0.32 | 2 of 2 | … سفيان بن الأبرد **الأصم** **الكلبي** فبلغ في الترهيب … / … وكان نسابة علامة **راوية** **صدوقا** مقلدا … |
| عطف على «حرف لا محل له» | +0.77 | 1.63 | 0.86 | 2 of 2 | … **إن** كنت كاذبا فجعلك الله صادقا **وإن** كنت مليما فجعلك … / … سفيهه صنع من **لا** يخاف عاقبة **ولا** يرجو معادا … |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| تعلق بـ«فعل مضارع» | -1.45 | 46.44 | 63.02 | 2 of 2 | … **وسأقرب** ذلك **عندك** ببعض ما تعرفه … / … والهمج فهم ليس **يعبرون** إلا **بها** وليس يعرفون سواها … |
| عطف, linked to the word right before | -1.34 | 21.16 | 34.28 | 2 of 2 | … سفدها فحدثت بينهما **بغضاء** **ومطالبة** حدثت للهرة شجاعة … / … بيوتهم وأبنيتهم وسط **السباع** **والأحناش** والهمج فهم ليس … |
| تعلق, linked to 8 or more words before | -1.15 | 6.4 | 10.19 | 2 of 2 | … **وسأقرب** ذلك عندك … من الهرة **في** كل الحالات … / … ولا **تنازع** بين الأعراب … ولم يبق **في** فمها دم … |
| تعلق بـ«محذوف صفة» | -1.10 | 10.18 | 14.54 | 2 of 2 | … وأحدث علم الجرذان **بحال** الخصاء لها جبنا … / … ويفلق إنسان بطيخة **في** أدنى الدار فلا … |
| تعلق, linked to 4–7 words after | -1.01 | 4.53 | 6.54 | 2 of 2 | … يريد عضه فيضرب **بيساره** إلى مشفره فيجذبه جذبة **يفصل** بها بين دأيات … / … **بالشم** لا بالسم منه **أقصدا** وقال الآخر … |
| عطف على «مضاف إليه» | -0.93 | 5.79 | 9.41 | 2 of 2 | … قدمناه على جميع **البهائم** **والسباع** وإنما نقدمه على … / … بيوتهم وأبنيتهم وسط **السباع** **والأحناش** والهمج فهم ليس … |
| تعلق بـ«محذوف حال» | -0.76 | 9.25 | 12.55 | 2 of 2 | … أنفسها شيئا وهو **مع** ذلك يشد على … / … الأصمعي بفرق ما **بين** النكز وغيره عند … |
| عطف, linked to the word right after | -0.76 | 0.76 | 1.72 | 2 of 2 | … عشيرته في النادي **والمجالس** **كالخراطيم** والمقاديم والهوادي وعلى … / … المتكلمين منهم معمر **ومحمد** **بن** الجهم وإبراهيم بن … |
| تعلق, linked to 8 or more words after | -0.69 | 2.56 | 3.98 | 2 of 2 | … في الماء وتصاد **بضروب** من الحيوان تجعل لها في الشصوص ثم **ينصبون** لكل ضرب من … / … **وعلى** أن نكز الحية التي يصفه الشعراء بأن **المنكوز** ميت لا محالة … |
| تعلق بـ«اسم حرف ناسخ» | -0.68 | 1.4 | 2.74 | 2 of 2 | … ومثل ذلك أن **الجرذ** يخصى ويرمى به في أنابير التجار **وفي** الأقرحة والبيادر فلا … / … **وعلى** أن نكز الحية التي يصفه الشعراء بأن **المنكوز** ميت لا محالة … |

### Awzān

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| فَعَل (فعل) | +1.49 | 170.0 | 123.32 | 2 of 2 | al-Bayān wa-l-tabyīn: قال، كان، قالوا، كانت; al-Ḥayawān: كان، قال، كانت، قالوا |
| فَعُل (اسم) | +1.36 | 15.75 | 7.93 | 2 of 2 | al-Bayān wa-l-tabyīn: أبو، رجل، رجلا، لرجل; al-Ḥayawān: رجل، أبو، رجلا، سبع |
| مُفْعِل (اسم) | +1.27 | 4.65 | 1.76 | 2 of 2 | al-Bayān wa-l-tabyīn: مؤمنين، مسلم، مسلمين، مؤمن; al-Ḥayawān: مسلمين، مؤمنين، مسلم، مسلمون |
| فَعِل (فعل) | +1.13 | 14.33 | 9.45 | 2 of 2 | al-Bayān wa-l-tabyīn: رحمه، سمعت، رضي، شاء; al-Ḥayawān: شاء، سمعت، سمع، رضي |
| فُعاوِيَلة (اسم) | +1.08 | 1.52 | 0.12 | 2 of 2 | al-Bayān wa-l-tabyīn: معاوية; al-Ḥayawān: معاوية |
| أَفْعَل (فعل) | +0.98 | 21.34 | 15.69 | 2 of 2 | al-Bayān wa-l-tabyīn: أراد، أنشد، أقبل، أنشدني; al-Ḥayawān: أراد، أنشد، أشبه، أنشدني |
| فُعَلاء (اسم) | +0.88 | 5.42 | 1.77 | 2 of 2 | al-Bayān wa-l-tabyīn: خطباء، علماء، شعراء، حكماء; al-Ḥayawān: علماء، شعراء، حكماء، قدماء |
| مُفَعِّل (اسم) | +0.86 | 1.67 | 0.67 | 2 of 2 | al-Bayān wa-l-tabyīn: مطرف، مورق، مغني، مقصر; al-Ḥayawān: مفسرين، معلم، مفكر، مغني |
| أَفْعالِيّ (صفة) | +0.75 | 2.94 | 1.17 | 2 of 2 | al-Bayān wa-l-tabyīn: أعرابي، لأعرابي، أعرابيا، أنصاري; al-Ḥayawān: أعرابي، أعرابيا، لأعرابي، أعرابيان |
| فَعِيل (صفة) | +0.71 | 13.09 | 10.25 | 2 of 2 | al-Bayān wa-l-tabyīn: نبي، قليل، عدي، شديد; al-Ḥayawān: شديد، نبي، قليل، عظيم |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| يَفْعُل (فعل) | -1.12 | 28.48 | 37.9 | 2 of 2 | al-Bayān wa-l-tabyīn: يقول، يكون، تقول، تكون; al-Ḥayawān: يكون، يقول، تكون، يخرج |
| فَعَلان (اسم) | -1.08 | 0.27 | 2.23 | 2 of 2 | al-Bayān wa-l-tabyīn: حيوان، قفزان، كروان، غليان; al-Ḥayawān: حيوان، طيران، حيوانا، طيرانه |
| فَعْل (اسم) | -1.05 | 124.61 | 143.19 | 2 of 2 | al-Bayān wa-l-tabyīn: عبد، بين، بعد، أهل; al-Ḥayawān: شيء، بين، قول، غير |
| يَفْتَعِل (فعل) | -1.02 | 3.31 | 6.18 | 2 of 2 | al-Bayān wa-l-tabyīn: يحتاج، يشتد، يعتري، يحتمل; al-Ḥayawān: يحتاج، يعتري، يعتريه، يشتد |
| فُعْل (اسم) | -0.90 | 16.01 | 21.43 | 2 of 2 | al-Bayān wa-l-tabyīn: كل، لكل، سوء، حسن; al-Ḥayawān: كل، كله، وكل، كلها |
| فِعْلان (اسم) | -0.90 | 1.91 | 5.46 | 2 of 2 | al-Bayān wa-l-tabyīn: إنسان، صبيان، إخوان، فتيان; al-Ḥayawān: إنسان، إنسانا، صبيان، ذبان |
| يُفْعَل (فعل) | -0.89 | 5.95 | 10.32 | 2 of 2 | al-Bayān wa-l-tabyīn: يقال، يعرف، يكنى، يذكر; al-Ḥayawān: يقال، يعرف، يضرب، يوصف |
| فِعْل (اسم) | -0.88 | 26.7 | 34.97 | 2 of 2 | al-Bayān wa-l-tabyīn: عند، مثل، حين، علم; al-Ḥayawān: عند، مثل، حين، ذكر |
| فَعالِل (اسم) | -0.85 | 0.27 | 1.9 | 2 of 2 | al-Bayān wa-l-tabyīn: براقش، ضفادع، جواهر، غلاصم; al-Ḥayawān: عقارب، أرانب، ضفادع، خنافس |
| فُعُول (اسم) | -0.80 | 10.17 | 14.27 | 2 of 2 | al-Bayān wa-l-tabyīn: ملوك، أمور، قلوب، عقول; al-Ḥayawān: أمور، ضروب، ملوك، وجوه |

## 4. Vocabulary and quotation

### Vocabulary richness

Measured on lemmas, in pieces of the same length; mean ± 95% interval. Higher is richer, except Yule's K. «Usual difference» is how far apart two sides of this size often are when nothing separates them.

| measure | al-Bayān wa-l-tabyīn | al-Ḥayawān | usual difference | beyond it? |
|---|---|---|---|---|
| MATTR | 0.516 ± 0.008 | 0.489 ± 0.006 | 0.089 | no |
| MTLD | 59.1 ± 3.4 | 58.8 ± 2.0 | 51.9 | no |
| Yule's K | 112.0 ± 8.5 | 95.3 ± 3.6 | 66.1 | no |
| words used once (share) | 0.274 ± 0.008 | 0.249 ± 0.005 | 0.080 | no |

### Quotation, per 1,000 words

Near-exact wording only, so hadith are undercounted.

| | al-Bayān wa-l-tabyīn | al-Ḥayawān |
|---|---|---|
| Qur'an | 1.43 (183) | 1.57 (415) |
| hadith | 0.86 (110) | 0.16 (43) |
| proverbs | 0.38 (48) | 0.42 (110) |

## 5. The passages

![passages on the first two principal components](chunks.png)

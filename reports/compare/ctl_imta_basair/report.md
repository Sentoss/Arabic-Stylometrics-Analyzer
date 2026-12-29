# al-Imtāʿ wa-l-muʾānasa vs al-Baṣāʾir wa-l-dhakhāʾir

> **Made again on 28 Dec 2026** with the program itself, version 0.4.0 (numbered 0.3.2 when this was made), in place of the page of 24 Dec, which came from a separate research script on texts with isnāds and quotations taken out. **A control:** both works are by al-Tawḥīdī. It shows how far two works by one author can differ.

Made with the program itself (القائف 0.4.0 (numbered 0.3.2 when this was made), «مقارنة»). 53 passages of al-Imtāʿ wa-l-muʾānasa (al-Imtāʿ wa-l-muʾānasa) and 144 of al-Baṣāʾir wa-l-dhakhāʾir (al-Baṣāʾir wa-l-dhakhāʾir), about 2,000 words each; 412,815 words in all. Isnāds and quotations count as the author's words; verse is left out.

| book | OpenITI file | words |
|---|---|---|
| al-Imtāʿ wa-l-muʾānasa | `0414AbuHayyanTawhidi.Imtac.Shamela0010521-ara1.mARkdown` | 108,035 |
| al-Baṣāʾir wa-l-dhakhāʾir | `0414AbuHayyanTawhidi.Basair.JK009288-ara1` | 304,780 |

## 1. Can the program tell them apart?

Hidden in turn: each of 5 consecutive parts of both works. Share of passages given to the right side, both sides weighing the same (guessing gives 50%). The program reports the last row, by logistic regression.

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 84.3% | 80.5% |
| lemmas | 84.1% | 80.6% |
| POS 1-3-grams | 80.7% | 78.0% |
| awzān | 77.1% | 79.9% |
| iʿrāb (functions, links, roles) | 86.6% | 81.4% |
| lemma + function + POS + awzān | 84.5% | 78.7% |
| all of the above + iʿrāb | 84.2% | 80.3% |

All features, logistic regression:

| hidden | side | passages right | verdict |
|---|---|---|---|
| part 1 | al-Baṣāʾir wa-l-dhakhāʾir | 29/29 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 1 | al-Imtāʿ wa-l-muʾānasa | 10/11 | al-Imtāʿ wa-l-muʾānasa |
| part 2 | al-Baṣāʾir wa-l-dhakhāʾir | 29/29 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 2 | al-Imtāʿ wa-l-muʾānasa | 8/11 | al-Imtāʿ wa-l-muʾānasa |
| part 3 | al-Baṣāʾir wa-l-dhakhāʾir | 29/29 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 3 | al-Imtāʿ wa-l-muʾānasa | 5/10 | al-Imtāʿ wa-l-muʾānasa |
| part 4 | al-Baṣāʾir wa-l-dhakhāʾir | 27/29 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 4 | al-Imtāʿ wa-l-muʾānasa | 6/11 | al-Imtāʿ wa-l-muʾānasa |
| part 5 | al-Baṣāʾir wa-l-dhakhāʾir | 28/28 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 5 | al-Imtāʿ wa-l-muʾānasa | 8/10 | al-Imtāʿ wa-l-muʾānasa |

## 2. Is each side consistent?

Mean cosine distance between the halves (all features): 0.505 within a side, 1.739 between the sides.

| | side | nearer its own side? |
|---|---|---|
| al-Baṣāʾir wa-l-dhakhāʾir, first half | al-Baṣāʾir wa-l-dhakhāʾir | yes |
| al-Baṣāʾir wa-l-dhakhāʾir, second half | al-Baṣāʾir wa-l-dhakhāʾir | yes |
| al-Imtāʿ wa-l-muʾānasa, first half | al-Imtāʿ wa-l-muʾānasa | yes |
| al-Imtāʿ wa-l-muʾānasa, second half | al-Imtāʿ wa-l-muʾānasa | yes |

## 3. What separates them?

d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. Agree: how many of the leading side's halves lean the same way. The ten that separate most are shown, of those that recur in at least five passages; the lemma table leaves out the particles, which have their own. Every feature measured is in `tables.csv`.

> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern prose. It has not been measured on Classical prose. Check each one against its examples.

### Function words and clitics

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree |
|---|---|---|---|---|
| هذا | +1.40 | 20.45 | 11.45 | 2 of 2 |
| وـ (proclitic) | +1.20 | 188.02 | 160.59 | 2 of 2 |
| ذلك | +0.99 | 8.05 | 5.17 | 2 of 2 |
| الذي | +0.78 | 6.25 | 4.28 | 2 of 2 |
| و | +0.64 | 0.31 | 0.09 | 2 of 2 |
| أن | +0.59 | 19.13 | 15.95 | 2 of 2 |
| بل | +0.56 | 0.85 | 0.47 | 2 of 2 |
| ـهم (suffix) | +0.54 | 12.65 | 9.52 | 2 of 2 |
| إما | +0.50 | 0.71 | 0.33 | 2 of 2 |
| قل | +0.50 | 0.1 | 0.02 | 2 of 2 |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree |
|---|---|---|---|---|
| ـك (suffix) | -0.91 | 26.88 | 39.49 | 2 of 2 |
| أي | -0.85 | 1.15 | 3.31 | 2 of 2 |
| فـ (proclitic) | -0.82 | 41.71 | 55.58 | 2 of 2 |
| إيا | -0.69 | 0.23 | 0.68 | 2 of 2 |
| إن | -0.64 | 12.57 | 15.69 | 2 of 2 |
| يا | -0.64 | 2.28 | 4.31 | 2 of 2 |
| كأن | -0.63 | 0.98 | 2.92 | 2 of 2 |
| لم | -0.62 | 5.68 | 7.36 | 2 of 2 |
| عن | -0.61 | 8.44 | 10.6 | 2 of 2 |
| أنت | -0.55 | 1.37 | 2.29 | 2 of 2 |

### Lemmas

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree |
|---|---|---|---|---|
| جواب | +1.19 | 1.22 | 0.29 | 2 of 2 |
| إنسان | +1.13 | 2.26 | 0.65 | 2 of 2 |
| وزير | +1.11 | 1.09 | 0.21 | 2 of 2 |
| حديث | +1.08 | 1.83 | 0.73 | 2 of 2 |
| كل | +1.03 | 5.61 | 3.45 | 2 of 2 |
| شيء | +0.84 | 4.25 | 2.76 | 2 of 2 |
| حكمة | +0.84 | 0.9 | 0.39 | 2 of 2 |
| عنى | +0.83 | 1.14 | 0.53 | 2 of 2 |
| عقل | +0.82 | 3.03 | 1.32 | 2 of 2 |
| صاحب | +0.80 | 2.63 | 1.64 | 2 of 2 |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree |
|---|---|---|---|---|
| طويل | -1.13 | 0.33 | 1.45 | 2 of 2 |
| قال | -1.09 | 31.7 | 48.36 | 2 of 2 |
| أعرابي | -1.03 | 0.56 | 2.59 | 2 of 2 |
| رجل | -0.98 | 2.55 | 4.99 | 2 of 2 |
| كامل | -0.90 | 0.15 | 0.73 | 2 of 2 |
| تعالى | -0.88 | 0.56 | 1.66 | 2 of 2 |
| بن | -0.79 | 4.48 | 8.28 | 2 of 2 |
| دهر | -0.79 | 0.23 | 0.74 | 2 of 2 |
| رأى | -0.76 | 2.84 | 4.19 | 2 of 2 |
| عبد | -0.71 | 1.45 | 2.71 | 2 of 2 |

### Constructions: iʿrāb functions (one word, or two neighbouring words)

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| اسم مجرور + صفة | +1.60 | 2.77 | 1.34 | 2 of 2 | … ممن يرجع إلى **فضل** **واسع** وعلم جامع وعقل … / … أخص بالنفس من **الإحساسات** **الباقية** لأنهما خادما النفس … |
| اسم مجرور + بدل | +1.58 | 1.76 | 0.74 | 2 of 2 | … وكلاما كثيرا من **هذا** **الصوب** أرفع قدره عن … / … يرون له في **هذه** **العصبة** قدما … |
| صفة | +1.56 | 19.12 | 12.52 | 2 of 2 | … فالحظ عرض اللغات **الذي** هو بين أشدها … / … ذكر أن المسموع **الواحد** إنما هو بالحس … |
| معطوف | +1.41 | 34.88 | 22.38 | 2 of 2 | … تجحد في أبنيتها **وإذا** شئت أن تعرف … / … أن يكون ألذ **وأطيب** وأحلى وأعذب … |
| حرف لا محل له + اسم مجرور | +1.35 | 40.0 | 34.09 | 2 of 2 | … وتعاظلا وتعسرا وتعوصا **وإلى** **ما** بعدها مما هو … / … وسأل مرة **عن** **المغني** إذا راسله آخر … |
| اسم مجرور | +1.34 | 40.12 | 34.29 | 2 of 2 | … وتعسرا وتعوصا وإلى **ما** بعدها مما هو … / … وسأل مرة عن **المغني** إذا راسله آخر … |
| صفة + معطوف | +1.26 | 3.01 | 1.12 | 2 of 2 | … يرجع إلى فضل **واسع** **وعلم** جامع وعقل سديد … / … المهيأة وتحركت بالمناسبات **التامة** **والأشكال** المتفقة أيضا حدث … |
| اسم مجرور + معطوف | +1.24 | 3.57 | 2.02 | 2 of 2 | … أشرنا إليه في **العوائص** **والأغماض** … / … إنالته للذة على **التمام** **والوفاء** فإذا ثني المسموع … |
| صفة + جار ومجرور | +1.20 | 1.9 | 0.91 | 2 of 2 | … ولا يحلم بهذه **اللطيفة** **وكذلك** الرومي والهندي وغيرهما … / … ومسموعا **واحدا** **بالطبيعة** والحس لا يعشق … |
| صفة + حرف لا محل له | +1.18 | 3.26 | 2.0 | 2 of 2 | … سرى قليلا **قليلا** **حتى** وقف على العربية … / … ذكر أن المسموع **الواحد** **إنما** هو بالحس الواحد … |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| فعل ماض | -1.44 | 62.82 | 81.31 | 2 of 2 | … **قتل** الحجاج ابن الزبير … / … قصر متنها فإن **صادف** هذا من الراوية … |
| فاعل | -1.36 | 19.07 | 28.96 | 2 of 2 | … قتل **الحجاج** ابن الزبير وصلبه … / … متنها فإن صادف **هذا** من الراوية لسانا … |
| فعل ماض + فاعل | -1.28 | 12.35 | 19.76 | 2 of 2 | … **قتل** **الحجاج** ابن الزبير وصلبه … / … قصر متنها فإن **صادف** **هذا** من الراوية لسانا … |
| فعل مضارع + فعل ماض | -1.15 | 0.71 | 1.52 | 2 of 2 | … ما عميت أن **تأتيه** **فأبت** … / … ما أدري كيف **أشكرك** **قال** … |
| خبر + فعل ماض | -1.05 | 0.67 | 1.49 | 2 of 2 | … **الوافر** **غدا** ناعيك حين غدا … / … وهذا **القائل** **كان** يعرف بأبي فرعون … |
| فاعل + مضاف إليه | -1.01 | 3.69 | 6.11 | 2 of 2 | … حتى مر به **عبد** **الله** بن عمر فوقف … / … قال أمية **بن** **أبي** الصلت في ابن … |
| مفعول به ثان | -1.01 | 1.49 | 2.47 | 2 of 2 | … كنت ما علمتك **صواما** قواماص … / … أجعل العوض منه **النزوع** منه … |
| مضاف إليه + فعل ماض | -0.96 | 4.81 | 6.75 | 2 of 2 | … قتل الحجاج ابن **الزبير** **وصلبه** على عقبة فجعلت … / … الحق في أيدي **جماعة** **فطولب** به تشابهت في … |
| فاعل + حرف لا محل له | -0.95 | 2.35 | 3.44 | 2 of 2 | … أوحى **الله** **إلى** آدم … / … متنها فإن صادف **هذا** **من** الراوية لسانا ذليقا … |
| اسم مجرور + فعل ماض | -0.93 | 2.86 | 4.1 | 2 of 2 | … الزبير وصلبه على **عقبة** **فجعلت** قريش تمر به … / … رأيت كتابا على **وجازته** **أحاط** بما أحاط به … |

### Constructions: links (what attaches to what)

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| تعلق, linked to 8 or more words before | +1.45 | 11.71 | 6.99 | 2 of 2 | … وهذا شيء **يجده** كل من … محبا للإنصاف **في** الخصومة متحريا … / … في جواب **هذه** المطالب ما … إنما هو **بالحس** الواحد … |
| عطف, linked to the word right before | +1.42 | 29.72 | 19.46 | 2 of 2 | … هو بين أشدها **تلابسا** **وتداخلا** … / … يجب أن يكون **ألذ** **وأطيب** وأحلى وأعذب … |
| عطف على «اسم مجرور» | +1.35 | 8.81 | 4.83 | 2 of 2 | … أشرنا إليه في **العوائص** **والأغماض** … / … إنالته للذة على **التمام** **والوفاء** فإذا ثني المسموع … |
| نعت, linked to the word right before | +1.32 | 30.37 | 21.41 | 2 of 2 | … أمثلتها **والمساواة** **التي** لا تجحد في … / … جواب ذكر أن **المسموع** **الواحد** إنما هو بالحس … |
| بدل من «اسم مجرور» | +1.31 | 3.67 | 1.85 | 2 of 2 | … وهذا المعنى على **هذا** **النظم** قد عدمه أصحاب … / … يرون له في **هذه** **العصبة** قدما … |
| عطف على «جار ومجرور» | +1.29 | 8.49 | 4.63 | 2 of 2 | … وهذا **لشدة** شبههم بالكلاب **وجرائها** والذئاب وأطلائها وكلاما … / … ما لم يسمع **بحس** أو **أكثر** وكماأن الحس إذا … |
| عطف, linked to 8 or more words after | +1.20 | 1.65 | 0.54 | 2 of 2 | … وتعاظلا وتعسرا **وتعوصا** وإلى ما … وأحلى مخرجا **وأجلى** منهجا وأعلى … / … لها والشوق **والطلب** والحرص لا … برزت الأريحية **والهزة** والشوق والعزة … |
| عطف على «معطوف» | +1.18 | 25.24 | 12.61 | 2 of 2 | … **وترادفا** **وتعاظلا** وتعسرا وتعوصا وإلى … / … الذي يشعر بالعقل **وطلوعه** **وانكشافه** وانجلائه … |
| نعت لـ«اسم مجرور» | +1.16 | 6.69 | 3.63 | 2 of 2 | … ممن يرجع إلى **فضل** **واسع** وعلم جامع وعقل … / … أخص بالنفس من **الإحساسات** **الباقية** لأنهما خادما النفس … |
| نعت لـ«معطوف» | +1.07 | 7.49 | 3.46 | 2 of 2 | … واسع وعلم جامع **وعقل** **سديد** وأدب كثير إذا … / … وتحركت بالمناسبات التامة **والأشكال** **المتفقة** أيضا حدث الاعتدال … |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| فعل فاعله ضمير مستتر | -1.66 | 149.8 | 187.52 | 2 of 2 | … الحجاج ابن الزبير **وصلبه** على عقبة فجعلت … / … وهذا القائل **كان** يعرف بأبي فرعون … |
| فعل فاعله ظاهر | -1.42 | 106.47 | 146.09 | 2 of 2 | … **قتل** الحجاج ابن الزبير … / … قصر متنها فإن **صادف** هذا من الراوية … |
| تعلق بـ«فعل ماض» | -1.02 | 67.02 | 80.84 | 2 of 2 | … الحجاج ابن الزبير **وصلبه** **على** عقبة فجعلت قريش … / … قصر متنها فإن **صادف** هذا **من** الراوية لسانا ذليقا … |
| تعلق بـ«محذوف خبر» | -0.85 | 9.8 | 13.15 | 2 of 2 | … لك ولولدك واحدة **لي** وواحدة لك وواحدة … / … وهي تجذبني والغلبة **لها** … |
| تعلق بـ«فعل أمر» | -0.83 | 4.5 | 7.37 | 2 of 2 | … بينك وبين الناس **فاصحبهم** **بالذي** تحب أن يصحبوك … / … **انزلي** **ولك** الأمان … |
| تعلق, linked to 2–3 words before | -0.70 | 35.89 | 40.27 | 2 of 2 | … أرفع لرسول الله **صلى** الله **عليه** وسلم ولأبي بكر … / … **ملح** النادرة **في** لحنها وحرارتها في … |
| تعلق بـ«فاعل» | -0.69 | 0.69 | 1.5 | 2 of 2 | … رسول الله صلى **الله** **عليه** وسلم … / … قد **حال** الواجب **في** كل شيء عدوا … |
| حال, linked to 4–7 words before | -0.55 | 0.61 | 1.1 | 2 of 2 | … إن الله لم **يخلق** النار عبثا ولا الجنة **هملا** ولا الإنسان سدى … / … ما يقوله الولي **اختيارا** والبعيد يثق من إنعامك **عاما** بما يثق به … |
| تعلق, linked to the word right before | -0.53 | 100.82 | 105.75 | 2 of 2 | … الحجاج ابن الزبير **وصلبه** **على** عقبة فجعلت قريش … / … النادرة في لحنها **وحرارتها** **في** حسن مقطعها وحلاوتها … |
| تعلق, linked to the word right after | -0.53 | 5.41 | 6.69 | 2 of 2 | … **باليقين** **طلبت** الجنة وباليقين هرب … / … أن تطيب فمي **ببصلة** **فأعطاها** بصلة وقال لها … |

### Awzān

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| مُفْتَعِلة (صفة) | +1.32 | 0.99 | 0.17 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: مختلفة، متصلة، مشتملة، معتزلة; al-Baṣāʾir wa-l-dhakhāʾir: مختلفة، معتزلة، متصلة، ملتبسة |
| فاعِلة (صفة) | +1.22 | 3.87 | 1.58 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: عامة، خاصة، ثانية، حاضرة; al-Baṣāʾir wa-l-dhakhāʾir: خاصة، عامة، ثانية، ثالثة |
| فَعِيلة (اسم) | +1.11 | 9.81 | 5.69 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: كثيرة، طبيعة، حقيقة، بديهة; al-Baṣāʾir wa-l-dhakhāʾir: حقيقة، كثيرة، مدينة، خليفة |
| فِعالة (اسم) | +1.05 | 7.2 | 4.04 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: زيادة، صناعة، رسالة، سياسة; al-Baṣāʾir wa-l-dhakhāʾir: زيادة، رواية، قيامة، عبادة |
| مَفْعُولة (اسم) | +1.00 | 1.15 | 0.37 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: موجودة، محمودة، محبوبة، مجموعة; al-Baṣāʾir wa-l-dhakhāʾir: محمودة، مقصورة، مضروبة، مردودة |
| فاعِلة (اسم) | +0.99 | 10.58 | 7.37 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: جارية، فائدة، واحدة، طائفة; al-Baṣāʾir wa-l-dhakhāʾir: جارية، آخرة، واحدة، عائشة |
| فَعِيلة (صفة) | +0.93 | 2.65 | 1.32 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: شديدة، غريبة، شريفة، لطيفة; al-Baṣāʾir wa-l-dhakhāʾir: طويلة، خفيفة، شديدة، كريمة |
| فَعَلان (اسم) | +0.93 | 1.4 | 0.18 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: حيوان، سيلان، جولانها، غليان; al-Baṣāʾir wa-l-dhakhāʾir: حيوان، هذيان، ثوران، لمعان |
| مَفْعُولة (صفة) | +0.88 | 1.8 | 0.81 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: معروفة، موقوفة، مذمومة، مشهورة; al-Baṣāʾir wa-l-dhakhāʾir: معروفة، مفتوحة، مكسورة، مشهورة |
| أَفْعال (اسم) | +0.86 | 16.96 | 12.41 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: أحوال، أصحاب، أصحابنا، أخلاق; al-Baṣāʾir wa-l-dhakhāʾir: أصحاب، أصحابنا، أمثال، أخلاق |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| فَعَل (فعل) | -1.02 | 112.32 | 144.49 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: كان، قال، كانت، رأيت; al-Baṣāʾir wa-l-dhakhāʾir: قال، كان، رأيت، كانت |
| أَفْعَل (فعل) | -1.01 | 15.95 | 21.4 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: أراد، أدام، أقبل، أنشد; al-Baṣāʾir wa-l-dhakhāʾir: أنشد، أراد، أصبحت، أقبل |
| أَفْعالِيّ (صفة) | -1.01 | 0.85 | 3.8 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: أعرابي، لأعرابي، أعرابيا; al-Baṣāʾir wa-l-dhakhāʾir: أعرابي، لأعرابي، أعرابيا، أعرابيك |
| فُعال (اسم) | -0.88 | 3.37 | 6.01 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: غلام، فلان، حجاج، تراب; al-Baṣāʾir wa-l-dhakhāʾir: فلان، غلام، حجاج، فلانا |
| فَعِل (فعل) | -0.79 | 11.21 | 14.5 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: سمعت، شاء، سمع، بقي; al-Baṣāʾir wa-l-dhakhāʾir: سمعت، رضي، سمع، شاء |
| فَعُل (اسم) | -0.71 | 8.26 | 12.3 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: أبو، رجل، رجلا، لرجل; al-Baṣāʾir wa-l-dhakhāʾir: أبو، رجل، رجلا، لرجل |
| فَعْلاء (اسم) | -0.71 | 0.7 | 1.8 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: عيناء، بيضاء، حسناء، حمراء; al-Baṣāʾir wa-l-dhakhāʾir: عيناء، سوداء، بيضاء، خضراء |
| فَع (اسم) | -0.70 | 2.1 | 3.67 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: يد، يدي، يديه، يدك; al-Baṣāʾir wa-l-dhakhāʾir: يده، يدي، يديه، يد |
| افْعَلة (اسم) | -0.66 | 0.29 | 0.92 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: امرأة، بامرأة; al-Baṣāʾir wa-l-dhakhāʾir: امرأة، لامرأة، بامرأة، امرأتان |
| تَفاعَل (فعل) | -0.59 | 2.31 | 3.67 | 2 of 2 | al-Imtāʿ wa-l-muʾānasa: تعالى، توالى، تنافسوا، تناول; al-Baṣāʾir wa-l-dhakhāʾir: تعالى، تجاوز، تباعد، تطاول |

## 4. Vocabulary and quotation

### Vocabulary richness

Measured on lemmas, in pieces of the same length; mean ± 95% interval. Higher is richer, except Yule's K. «Usual difference» is how far apart two sides of this size often are when nothing separates them.

| measure | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | usual difference | beyond it? |
|---|---|---|---|---|
| MATTR | 0.548 ± 0.015 | 0.568 ± 0.006 | 0.089 | no |
| MTLD | 85.0 ± 9.5 | 86.9 ± 4.0 | 75.0 | no |
| Yule's K | 83.5 ± 5.2 | 82.1 ± 2.7 | 56.9 | no |
| words used once (share) | 0.306 ± 0.014 | 0.330 ± 0.006 | 0.080 | no |

### Quotation, per 1,000 words

Near-exact wording only, so hadith are undercounted.

| | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir |
|---|---|---|
| Qur'an | 0.63 (68) | 1.28 (391) |
| hadith | 0.33 (36) | 0.38 (116) |
| proverbs | 0.20 (22) | 0.30 (91) |

## 5. The passages

![passages on the first two principal components](chunks.png)

# al-Kāmil (al-Mubarrad) vs ʿUyūn al-akhbār (Ibn Qutayba)

> **Made again on 28 Dec 2026** with the program itself, version 0.4.0 (numbered 0.3.2 when this was made), in place of the page of 24 Dec, which came from a separate research script on texts with isnāds and quotations taken out. The earlier figure was 98.1%. The comparison was run on two computers, with identical reports from the same build. **This does not show that the authors differ:** two works by one author can be told apart nearly as well, al-Bayān from al-Ḥayawān 92.1% (`ctl_bayan_hayawan`), al-Imtāʿ from al-Baṣāʾir 84.2% (`ctl_imta_basair`).

Made with the program itself (القائف 0.4.0 (numbered 0.3.2 when this was made), «مقارنة»). 70 passages of al-Kāmil (al-Mubarrad) (al-Kāmil fī l-lugha wa-l-adab) and 86 of ʿUyūn al-akhbār (Ibn Qutayba) (ʿUyūn al-akhbār), about 2,000 words each; 316,999 words in all. Isnāds and quotations count as the author's words; verse is left out.

| book | OpenITI file | words |
|---|---|---|
| al-Kāmil fī l-lugha wa-l-adab | `0285IbnYazidMubarrad.KamilFiLugha.Shamela0008505-ara1` | 142,606 |
| ʿUyūn al-akhbār | `0276IbnQutaybaDinawari.CuyunAkhbar.Shamela0023790-ara1` | 174,394 |

## 1. Can the program tell them apart?

Hidden in turn: each of 5 consecutive parts of both works. Share of passages given to the right side, both sides weighing the same (guessing gives 50%). The program reports the last row, by logistic regression.

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 96.2% | 92.8% |
| lemmas | 100.0% | 96.7% |
| POS 1-3-grams | 93.2% | 93.5% |
| awzān | 96.8% | 93.8% |
| iʿrāb (functions, links, roles) | 94.1% | 87.4% |
| lemma + function + POS + awzān | 97.0% | 95.7% |
| all of the above + iʿrāb | 98.8% | 93.7% |

All features, logistic regression:

| hidden | side | passages right | verdict |
|---|---|---|---|
| part 1 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 1 | ʿUyūn al-akhbār (Ibn Qutayba) | 18/18 | ʿUyūn al-akhbār (Ibn Qutayba) |
| part 2 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 2 | ʿUyūn al-akhbār (Ibn Qutayba) | 15/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| part 3 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 3 | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| part 4 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 4 | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| part 5 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 5 | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |

## 2. Is each side consistent?

Mean cosine distance between the halves (all features): 0.568 within a side, 1.713 between the sides.

| | side | nearer its own side? |
|---|---|---|
| al-Kāmil fī l-lugha wa-l-adab, first half | al-Kāmil (al-Mubarrad) | yes |
| al-Kāmil fī l-lugha wa-l-adab, second half | al-Kāmil (al-Mubarrad) | yes |
| ʿUyūn al-akhbār, first half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |
| ʿUyūn al-akhbār, second half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |

## 3. What separates them?

d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. Agree: how many of the leading side's halves lean the same way. The ten that separate most are shown, of those that recur in at least five passages; the lemma table leaves out the particles, which have their own. Every feature measured is in `tables.csv`.

> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern prose. It has not been measured on Classical prose. Check each one against its examples.

### Function words and clitics

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| هذا | +2.02 | 15.29 | 7.12 | 2 of 2 |
| إنما | +1.82 | 5.08 | 1.48 | 2 of 2 |
| كما | +1.47 | 3.58 | 0.99 | 2 of 2 |
| أي | +1.41 | 4.45 | 1.28 | 2 of 2 |
| هو | +1.39 | 9.15 | 4.95 | 2 of 2 |
| ذلك | +1.11 | 11.02 | 6.69 | 2 of 2 |
| كـ (proclitic) | +0.98 | 4.52 | 2.29 | 2 of 2 |
| أما | +0.78 | 3.28 | 1.95 | 2 of 2 |
| أن | +0.75 | 21.04 | 17.29 | 2 of 2 |
| لكن | +0.69 | 1.9 | 1.14 | 2 of 2 |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| عن | -1.75 | 8.49 | 22.05 | 2 of 2 |
| لا | -1.61 | 12.34 | 22.3 | 2 of 2 |
| بـ (proclitic) | -1.02 | 21.01 | 26.3 | 2 of 2 |
| إن | -1.01 | 13.95 | 19.33 | 2 of 2 |
| ـنا (suffix) | -0.96 | 6.72 | 11.76 | 2 of 2 |
| هل | -0.82 | 0.21 | 0.91 | 2 of 2 |
| ـك (suffix) | -0.66 | 29.46 | 41.91 | 2 of 2 |
| ما | -0.63 | 15.74 | 19.04 | 2 of 2 |
| إلا | -0.62 | 4.11 | 5.56 | 2 of 2 |
| أنا | -0.60 | 1.53 | 2.53 | 2 of 2 |

### Lemmas

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| قول | +2.08 | 12.7 | 1.86 | 2 of 2 |
| جل | +1.66 | 2.23 | 0.4 | 2 of 2 |
| عز | +1.47 | 2.09 | 0.52 | 2 of 2 |
| معنى | +1.40 | 2.39 | 0.31 | 2 of 2 |
| أصل | +1.31 | 1.33 | 0.21 | 2 of 2 |
| روى | +1.23 | 2.0 | 0.43 | 2 of 2 |
| جاز | +1.21 | 0.82 | 0.1 | 2 of 2 |
| أراد | +1.09 | 3.91 | 2.02 | 2 of 2 |
| عباس | +1.03 | 2.46 | 0.88 | 2 of 2 |
| ذكر | +0.96 | 3.57 | 1.92 | 2 of 2 |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| حدث | -1.19 | 1.37 | 5.77 | 2 of 2 |
| بعض | -0.93 | 1.74 | 3.4 | 2 of 2 |
| حاتم | -0.89 | 0.16 | 0.87 | 2 of 2 |
| بلغ | -0.88 | 0.75 | 1.56 | 2 of 2 |
| قدر | -0.88 | 0.33 | 0.97 | 2 of 2 |
| وجد | -0.85 | 0.51 | 1.28 | 2 of 2 |
| أعرابي | -0.84 | 0.58 | 1.7 | 2 of 2 |
| الأصمعي | -0.82 | 0.55 | 1.58 | 2 of 2 |
| محمد | -0.79 | 1.11 | 2.3 | 2 of 2 |
| أخبر | -0.78 | 0.34 | 0.97 | 2 of 2 |

### Constructions: iʿrāb functions (one word, or two neighbouring words)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| مبتدأ + خبر | +1.49 | 8.98 | 5.35 | 2 of 2 | … شحاج إنما **هو** **استعارة** في شدة الصوت … / … من **هو** **أقرب** إلينا على حال … |
| خبر | +1.30 | 16.61 | 10.9 | 2 of 2 | … السمع في الأصل **مصدر** … / … هاهنا **رجلان** كلاهما إليك بغيض … |
| مضاف إليه + مبتدأ | +1.30 | 3.0 | 1.67 | 2 of 2 | … استعارة في شدة **الصوت** **وأصله** للبغل والعرب تستعير … / … لرجل من بني **هاشم** **وهو** جعفر بن محمد … |
| بدل | +1.26 | 7.95 | 5.28 | 2 of 2 | … بدئه أي وهذه **الحالة** والنصب على وجهين … / … الحنفية عبد الله **بن** الزبير فقال معاوية … |
| مبتدأ | +1.23 | 27.97 | 20.14 | 2 of 2 | … شحاج إنما **هو** استعارة في شدة … / … هاهنا رجلان **كلاهما** إليك بغيض … |
| مضاف إليه + بدل | +1.17 | 2.85 | 1.42 | 2 of 2 | … ويجوز في غير **هذا** **الموضع** أن تقع إما … / … بن الحنفية عبد **الله** **بن** الزبير فقال معاوية … |
| خبر + فعل ماض | +1.16 | 1.5 | 0.72 | 2 of 2 | … ساج أي **ساكن** **قال** الله عز وجل … / … ابن السكة وهي **أمه** **وكانت** سوداء حبشية وكان … |
| خبر + صفة | +1.16 | 1.24 | 0.52 | 2 of 2 | … **ضيق** **شديد** الضيق … / … المهيرات مهيرة وهي **الحرة** **الممهورة** و مفعول يخرج … |
| توكيد + اسم حرف ناسخ | +1.14 | 0.95 | 0.34 | 2 of 2 | … رسول صاحب الثغر **فإن** **إبطاء** ساعة يفسد تدبير … / … بلال عند جرير **أن** **جريرا** في أول دخوله … |
| مبتدأ + مبتدأ | +1.04 | 0.92 | 0.38 | 2 of 2 | … وعوده على بدئه **أي** **وهذه** الحالة والنصب على … / … **من** **هو** أقرب إلينا على … |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| مضاف إليه + حرف لا محل له | -1.43 | 6.49 | 9.71 | 2 of 2 | … يا أهل **الإسلام** **إن** الصبر عز وإن … / … الأنصار فلامه عبد **الملك** **في** ذلك فكتب إليه … |
| حرف لا محل له + فعل مضارع | -0.91 | 12.66 | 15.87 | 2 of 2 | … كنا مائة كالذهب **لم** **نكثر** فنتواكل ولم نقل … / … تسمع لأضراسها قعقعة **ولا** **تزال** جارتها مفزعة … |
| اسم مجرور | -0.83 | 35.41 | 38.77 | 2 of 2 | … ومن **أحسن** ما قيل في … / … وعن **أنس** قال قال رسول … |
| حرف لا محل له + اسم مجرور | -0.83 | 35.23 | 38.57 | 2 of 2 | … **ومن** **أحسن** ما قيل في … / … **وعن** **أنس** قال قال رسول … |
| مفعول به + حرف لا محل له | -0.81 | 3.46 | 4.55 | 2 of 2 | … وهو بأنطاكية فدعا **رجالا** **من** عظمائهم فقال … / … من رجل أحفى **شعره** **ثم** أعفاه أو قصر … |
| فعل أمر | -0.71 | 4.37 | 6.19 | 2 of 2 | … **احرص** على الموت توهب … / … **شمي** عوارضها وانظري إلى … |
| اسم مجرور + حرف لا محل له | -0.71 | 4.14 | 5.16 | 2 of 2 | … بالمعروف وينهون عن **المنكر** **ولا** يظلمون أحدا ويتناصفون … / … وأكرم به من **اللؤم** **فلا** عار على مسلم … |
| جار ومجرور + مفعول به | -0.70 | 2.26 | 3.21 | 2 of 2 | … على الموت توهب **لك** **الحياة** … / … الله قد رفع **بالإسلام** **الخسيسة** وأتم النقيصة وأكرم … |
| ظرف مكان + مضاف إليه | -0.70 | 2.01 | 2.71 | 2 of 2 | … النصر **مع** **الصبر** … / … قبضها أمره يقسمها **بين** **جلسائه** … |
| فعل أمر + مفعول به | -0.69 | 0.86 | 1.53 | 2 of 2 | … فإنه ظل الموت **واتق** **الرمح** فإنه رشاء المنية … / … **شمي** **عوارضها** وانظري إلى عقبها … |

### Constructions: links (what attaches to what)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| بدل من «مضاف إليه» | +1.45 | 9.52 | 2.5 | 2 of 2 | … ويجوز في غير **هذا** **الموضع** أن تقع إما … / … إلى قيس بن **سعد** **بن** عبادة يعلمه فدخل … |
| بدل, linked to the word right before | +1.33 | 15.5 | 9.29 | 2 of 2 | … على بدئه أي **وهذه** **الحالة** والنصب على وجهين … / … إلى قيس بن **سعد** **بن** عبادة يعلمه فدخل … |
| تعلق بـ«محذوف خبر» | +1.08 | 12.98 | 9.01 | 2 of 2 | … يفعل فعلا فالاسم **منه** على فعل فرق … / … يومه فمات غريبا **بحوران** والسلام … |
| نعت لـ«خبر» | +1.03 | 4.02 | 1.89 | 2 of 2 | … **ضيق** **شديد** الضيق … / … غربان العرب وهو **السليك** بن عمير **السعدي** … |
| توكيد لـ«محذوف خبر» | +0.78 | 0.38 | 0.07 | 2 of 2 | … فيه إلا النصب **لأنك** لست تريد بايعته … / … أمي فتاة **فكأني** نقصت في عينه … |
| بدل, linked to the word right after | +0.75 | 1.08 | 0.37 | 2 of 2 | … كعب بن ربيعة **بن** **عامر** بن صعصعة وهو … / … ابن عبد الله **بن** **عبد** المطلب بن هاشم … |
| تعلق بـ«محذوف صفة» | +0.73 | 12.35 | 9.42 | 2 of 2 | … شدة الصوت وأصله **للبغل** والعرب تستعير من … / … احتجنا إلى رأيك **فيه** فقال … |
| بدل من «مبتدأ» | +0.68 | 1.1 | 0.47 | 2 of 2 | … على بدئه أي **وهذه** **الحالة** والنصب على وجهين … / … **محمد** بن الحنفية عبد الله **بن** الزبير فقال معاوية … |
| عطف على «خبر» | +0.66 | 3.97 | 2.5 | 2 of 2 | … فإنما هي **إقبال** **وإدبار** يجوز أن تكون … / … تدركوا شأوه ونحن **أنصار** الدين الذي خرجت منه **وأعداء** الدين الذي خرجت … |
| حال من «فاعل» | +0.65 | 0.74 | 0.3 | 2 of 2 | … زيدت الهمزة **أولا** في أفعلت … اللص وعافاه **الله** … / … **عبيطا** **خرادله** فالعبيط الطري يقال … |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| تعلق, linked to 4–7 words before | -1.19 | 13.04 | 17.58 | 2 of 2 | … **وقال** أبو بكر الصديق رضي الله عنه **لخالد** بن الوليد حين … / … رفع بالإسلام الخسيسة **وأتم** النقيصة وأكرم به **من** اللؤم فلا عار … |
| تعلق بـ«حرف لا محل له» | -1.09 | 2.34 | 6.11 | 2 of 2 | … **إذا** استمكن عدوي من ظهري **فلا** يبق … / … وكيف لا **أعجب** **بهن** وهن يأتين بمثلك … |
| تعلق, linked to 2–3 words before | -0.97 | 39.15 | 45.91 | 2 of 2 | … أبو بكر الصديق **رضي** الله **عنه** لخالد بن الوليد … / … قال رسول الله **صلى** الله **عليه** وسلم وأم سليم … |
| عطف, linked to 8 or more words before | -0.94 | 0.8 | 2.44 | 2 of 2 | … **وإقامته** ظهره وإدارته … إلى أذنه **ورفعه** بياض عينيه … / … نشأ فيهم **علي** بن الحسين … أبي بكر **وسالم** بن عبد … |
| تعلق بـ«اسم مجرور» | -0.91 | 1.62 | 3.23 | 2 of 2 | … والترك للاستعانة في **ضرب** الكرة **بسوط** والتأثير في الأرض … / … وعن **الحسن** عن سمرة **عن** النبي صلى الله … |
| تعلق بـ«معطوف» | -0.86 | 1.94 | 4.21 | 2 of 2 | … وكفه إلى صدره **وإلقاؤه** **ببصره** إلى معلم الرمي … / … **والحسب** **على** ما قد علمته … |
| عطف جملة, linked to 8 or more words before | -0.86 | 0.33 | 1.12 | 2 of 2 | … بالليل ويوفون بالعهد **ويأمرون** بالمعروف وينهون عن المنكر ولا يظلمون أحدا **ويتناصفون** بينهم ومن أجل … / … **فكب** مجاشع على الكتابة إناء ثم أدخل كاتبا **فقرأه** فأخرج نصرا وطلقها … |
| عطف جملة, linked to 4–7 words before | -0.85 | 2.07 | 4.1 | 2 of 2 | … لأن القوم **يصومون** بالنهار ويقومون بالليل **ويوفون** بالعهد ويأمرون بالمعروف … / … خير نسائكم التي **تدخل** قيسا وتخرج ميسا **وتملأ** بيتها أقطا وحيسا … |
| عطف, linked to 4–7 words before | -0.83 | 4.28 | 7.0 | 2 of 2 | … جمعوا وكم من **ميتة** علتها طلب الحياة **وحياة** سببها التعرض للموت … / … بلى لا أريده **أخا** فلان ولا ابن فلان ولا **الظريف** المتظرف ولا السمين … |
| عطف جملة, linked to 2–3 words before | -0.82 | 6.77 | 9.58 | 2 of 2 | … حملوا علينا صدقوا **ونحمل** عليهم **فنكذب** ويحملون علينا فلا … / … **شمي** عوارضها **وانظري** إلى عقبها … |

### Awzān

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| مَفْعَل (اسم) | +1.56 | 9.8 | 4.2 | 2 of 2 | al-Kāmil (al-Mubarrad): معنى، معناه، مصدر، مطلب; ʿUyūn al-akhbār (Ibn Qutayba): معنى، معمر، مكان، مقام |
| يُفْعَل (فعل) | +1.45 | 17.68 | 7.84 | 2 of 2 | al-Kāmil (al-Mubarrad): يقال، يروى، يراد، ينشد; ʿUyūn al-akhbār (Ibn Qutayba): يقال، يعرف، يلقى، يعلى |
| تَفْعِيل (اسم) | +1.04 | 6.08 | 2.55 | 2 of 2 | al-Kāmil (al-Mubarrad): تأويله، تفسير، تأويل، تقديره; ʿUyūn al-akhbār (Ibn Qutayba): تقصير، تأويل، تقدير، تدبير |
| فَعْل (اسم) | +0.99 | 146.47 | 127.2 | 2 of 2 | al-Kāmil (al-Mubarrad): عبد، قوله، غير، بعد; ʿUyūn al-akhbār (Ibn Qutayba): عبد، بين، غير، يوم |
| فَعْلَلة (اسم) | +0.79 | 1.3 | 0.42 | 2 of 2 | al-Kāmil (al-Mubarrad): عنترة، حنظلة، ثعلبة، علقمة; ʿUyūn al-akhbār (Ibn Qutayba): علقمة، حنظلة، حرملة، ثعلبة |
| مُفَعَّل (اسم) | +0.78 | 5.49 | 0.94 | 2 of 2 | al-Kāmil (al-Mubarrad): مهلب، مؤنث، مذكر، مؤنثا; ʿUyūn al-akhbār (Ibn Qutayba): مهلب، مجرب، مدبرا، مدبر |
| يَفْعُل (فعل) | +0.64 | 33.56 | 28.92 | 2 of 2 | al-Kāmil (al-Mubarrad): يقول، يكون، تقول، تكون; ʿUyūn al-akhbār (Ibn Qutayba): يقول، يكون، تقول، تكون |
| فُعَلة (اسم) | +0.61 | 0.6 | 0.21 | 2 of 2 | al-Kāmil (al-Mubarrad): رواة، جفاة، قضاة، حماة; ʿUyūn al-akhbār (Ibn Qutayba): ولاة، قضاته، غزاة، وشاة |
| مُفْعَل (صفة) | +0.58 | 1.59 | 0.77 | 2 of 2 | al-Kāmil (al-Mubarrad): محدثين، مضمر، معد، مضاف; ʿUyūn al-akhbār (Ibn Qutayba): محدثين، معد، مرسلين، مصاب |
| مُفْتَعَل (صفة) | +0.57 | 0.46 | 0.14 | 2 of 2 | al-Kāmil (al-Mubarrad): مقتضب، معتل، مختار، معترض; ʿUyūn al-akhbār (Ibn Qutayba): مغتر، مختار، مختلف، محتملا |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| فُعَلاء (اسم) | -0.90 | 0.98 | 2.75 | 2 of 2 | al-Kāmil (al-Mubarrad): حكماء، شعراء، فقهاء، علماء; ʿUyūn al-akhbār (Ibn Qutayba): شعراء، حكماء، أمراء، علماء |
| فَعْل (صفة) | -0.84 | 3.69 | 6.09 | 2 of 2 | al-Kāmil (al-Mubarrad): بعض، بعضهم، بعضه، لبعض; ʿUyūn al-akhbār (Ibn Qutayba): بعض، بعضهم، لبعض، ببعض |
| فَعْلان (صفة) | -0.78 | 0.05 | 0.45 | 2 of 2 | al-Kāmil (al-Mubarrad): عجلان، كسلان، غضبان; ʿUyūn al-akhbār (Ibn Qutayba): يقظان، غضبان، عجلان |
| أَفْعالِيّ (صفة) | -0.77 | 0.98 | 2.57 | 2 of 2 | al-Kāmil (al-Mubarrad): أعرابي، لأعرابي، أعرابيا، بأعرابي; ʿUyūn al-akhbār (Ibn Qutayba): أعرابي، لأعرابي، أعرابيا، بأعرابي |
| مَفْعَلة (اسم) | -0.75 | 0.95 | 2.07 | 2 of 2 | al-Kāmil (al-Mubarrad): مسألة، ميمنة، مقالة، محالة; ʿUyūn al-akhbār (Ibn Qutayba): محبة، مسألة، مودة، مخافة |
| يَفْعَل (فعل) | -0.72 | 13.86 | 18.29 | 2 of 2 | al-Kāmil (al-Mubarrad): يفعل، يمدح، يجعل، يعلم; ʿUyūn al-akhbār (Ibn Qutayba): يعلم، يذهب، تعلم، يفعل |
| فِعَل (اسم) | -0.72 | 1.54 | 2.93 | 2 of 2 | al-Kāmil (al-Mubarrad): قبل، نعم، غنى، سوى; ʿUyūn al-akhbār (Ibn Qutayba): غنى، نعم، قبل، رضا |
| فَعَّل (فعل) | -0.68 | 17.72 | 23.81 | 2 of 2 | al-Kāmil (al-Mubarrad): صلى، سلم، حدثني، فوجه; ʿUyūn al-akhbār (Ibn Qutayba): حدثني، صلى، سلم، حدثنا |
| فُعُول (اسم) | -0.64 | 7.19 | 10.06 | 2 of 2 | al-Kāmil (al-Mubarrad): حروف، سيوف، ملوك، أمور; ʿUyūn al-akhbār (Ibn Qutayba): ملوك، أمور، عيون، قلوب |
| فَعال (اسم) | -0.60 | 14.2 | 17.96 | 2 of 2 | al-Kāmil (al-Mubarrad): كلام، سلام، سماء، نهار; ʿUyūn al-akhbār (Ibn Qutayba): سلام، كلام، سماء، نهار |

## 4. Vocabulary and quotation

### Vocabulary richness

Measured on lemmas, in pieces of the same length; mean ± 95% interval. Higher is richer, except Yule's K. «Usual difference» is how far apart two sides of this size often are when nothing separates them.

| measure | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | usual difference | beyond it? |
|---|---|---|---|---|
| MATTR | 0.485 ± 0.006 | 0.501 ± 0.006 | 0.089 | no |
| MTLD | 59.8 ± 2.6 | 58.8 ± 3.1 | 51.9 | no |
| Yule's K | 101.1 ± 3.8 | 117.7 ± 6.5 | 70.1 | no |
| words used once (share) | 0.240 ± 0.006 | 0.261 ± 0.006 | 0.080 | no |

### Quotation, per 1,000 words

Near-exact wording only, so hadith are undercounted.

| | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) |
|---|---|---|
| Qur'an | 2.83 (404) | 0.95 (166) |
| hadith | 0.23 (33) | 0.78 (136) |
| proverbs | 0.30 (43) | 0.54 (94) |

## 5. The passages

![passages on the first two principal components](chunks.png)

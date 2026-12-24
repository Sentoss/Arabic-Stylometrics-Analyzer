# al-Jāḥiẓ vs al-Tawḥīdī

> **Rebuilt 24 Dec 2026** with the program as it goes into release 0.1. **Verbs in the constructions:** the iʿrāb model used to call about one verb in eight a particle or a فاعل (لم يكن، رأيت); what the morphology is sure of now corrects it (`layer2b/morph_rules.py`). **Awzān:** the grammarians' own, from each word's full root, in place of CAMeL's notation (فالُوا، فَيْع). The awzān separate the two sides less strongly than the old notation did, because weak verbs such as قال and كان no longer have a "wazn" of their own. The texts are the same as before (quotations and isnads removed); they change when the corpus is rebuilt with isnads kept.

296 chunks of al-Jāḥiẓ (0255Jahiz.BayanWaTabyin, 0255Jahiz.Bukhala, 0255Jahiz.BursanWaCurjan, 0255Jahiz.Cuthmaniyya, 0255Jahiz.Hayawan, 0255Jahiz.Rasail, 0255Jahiz.TarbicWaTadwir), 219 chunks of al-Tawḥīdī (0414AbuHayyanTawhidi.AkhlaqWazirayn, 0414AbuHayyanTawhidi.Basair, 0414AbuHayyanTawhidi.Imtac); about 2,000 of the authors' own words each (quotations and isnads removed). Pipeline of release 0.1: layer 1, 2a morph_v9, 2b irab_v7 with 2a's verb rule (`layer2b/morph_rules.py`), in their small copies.

## 1. Can the system tell them apart?

Held out in turn: each book. Balanced accuracy over chunks (chance 50%).

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 78.1% | 88.4% |
| lemmas | 81.6% | 87.1% |
| POS 1-3-grams | 77.9% | 62.1% |
| awzān | 69.1% | 66.1% |
| iʿrāb (functions, links, roles) | 80.6% | 75.9% |
| lemma + function + POS + awzān | 82.7% | 81.8% |
| all of the above + iʿrāb | 84.4% | 83.0% |

Verdicts per held-out unit (all of the above + iʿrāb, logistic regression):

| held out | truth | chunks right | verdict |
|---|---|---|---|
| 0255Jahiz.BayanWaTabyin | al-Jāḥiẓ | 33/61 | al-Jāḥiẓ |
| 0255Jahiz.Bukhala | al-Jāḥiẓ | 22/22 | al-Jāḥiẓ |
| 0255Jahiz.BursanWaCurjan | al-Jāḥiẓ | 13/13 | al-Jāḥiẓ |
| 0255Jahiz.Cuthmaniyya | al-Jāḥiẓ | 24/24 | al-Jāḥiẓ |
| 0255Jahiz.Hayawan | al-Jāḥiẓ | 126/127 | al-Jāḥiẓ |
| 0255Jahiz.Rasail | al-Jāḥiẓ | 38/42 | al-Jāḥiẓ |
| 0255Jahiz.TarbicWaTadwir | al-Jāḥiẓ | 7/7 | al-Jāḥiẓ |
| 0414AbuHayyanTawhidi.AkhlaqWazirayn | al-Tawḥīdī | 26/26 | al-Tawḥīdī |
| 0414AbuHayyanTawhidi.Basair | al-Tawḥīdī | 103/141 | al-Tawḥīdī |
| 0414AbuHayyanTawhidi.Imtac | al-Tawḥīdī | 46/52 | al-Tawḥīdī |

## 2. Is each side consistent?

Mean cosine distance between unit profiles (all feature families): within a side 0.978, between the sides 1.181.

| unit | side | nearer its own side? |
|---|---|---|
| 0255Jahiz.BayanWaTabyin | al-Jāḥiẓ | yes |
| 0255Jahiz.Bukhala | al-Jāḥiẓ | yes |
| 0255Jahiz.BursanWaCurjan | al-Jāḥiẓ | yes |
| 0255Jahiz.Cuthmaniyya | al-Jāḥiẓ | yes |
| 0255Jahiz.Hayawan | al-Jāḥiẓ | yes |
| 0255Jahiz.Rasail | al-Jāḥiẓ | yes |
| 0255Jahiz.TarbicWaTadwir | al-Jāḥiẓ | yes |
| 0414AbuHayyanTawhidi.AkhlaqWazirayn | al-Tawḥīdī | yes |
| 0414AbuHayyanTawhidi.Basair | al-Tawḥīdī | yes |
| 0414AbuHayyanTawhidi.Imtac | al-Tawḥīdī | yes |

## 3. What separates them?

d: difference in chunk means in standard deviations (|d| ≥ 0.8 is large); rates per 1,000 words or tokens of the family; agree: share of the leading side's units that lean the same way.

The tables show the ten features of each kind that separate the sides most. The test uses many more: the 300 commonest lemmas, 200 commonest awzān, 150 commonest function words and so on.

> **Note on the constructions:** they come from layer 2b (irab_v7). On Qur'an verses it was not trained on, 92% of the functions are right (97% of the verbs); on 374 words of modern literature, about 93%. It has not been measured on Classical prose. Check each one against its examples.

### Function words and clitics

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| ذلك | +1.67 | 16.12 | 6.05 | 100% |
| أن | +0.94 | 23.62 | 16.91 | 86% |
| إنما | +0.89 | 3.25 | 1.74 | 86% |
| الذي | +0.79 | 7.13 | 4.77 | 86% |
| إلا | +0.72 | 6.53 | 4.64 | 100% |
| لم | +0.71 | 9.57 | 6.87 | 100% |
| في | +0.66 | 37.53 | 32.96 | 100% |
| ـهم (suffix) | +0.65 | 15.65 | 9.83 | 86% |
| وـ (proclitic) | +0.62 | 187.9 | 172.22 | 100% |
| من | +0.62 | 47.11 | 42.26 | 86% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| بـ (proclitic) | -1.04 | 23.15 | 28.93 | 100% |
| ب | -0.95 | 6.29 | 8.86 | 100% |
| إلى | -0.88 | 10.85 | 14.83 | 100% |
| هكذا | -0.85 | 0.16 | 0.72 | 100% |
| ما | -0.84 | 16.62 | 21.65 | 100% |
| هذا | -0.79 | 10.04 | 14.73 | 100% |
| ذاك | -0.78 | 0.24 | 0.76 | 100% |
| يا | -0.71 | 1.68 | 3.55 | 100% |
| ل | -0.67 | 12.25 | 15.52 | 100% |
| أنت | -0.65 | 1.06 | 2.05 | 100% |

### Lemmas

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| ذلك | +1.57 | 13.44 | 5.01 | 100% |
| كان | +1.14 | 21.02 | 14.46 | 100% |
| ذكر | +0.99 | 3.73 | 1.56 | 100% |
| زعم | +0.99 | 1.87 | 0.37 | 100% |
| جميع | +0.89 | 1.61 | 0.62 | 100% |
| أن | +0.88 | 19.65 | 13.87 | 71% |
| إنما | +0.88 | 2.69 | 1.42 | 86% |
| موضع | +0.83 | 1.34 | 0.55 | 100% |
| لم | +0.75 | 7.9 | 5.53 | 100% |
| الذي | +0.75 | 5.89 | 3.94 | 86% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| طويل | -0.99 | 0.27 | 1.08 | 100% |
| إلى | -0.87 | 8.82 | 11.97 | 100% |
| ب | -0.87 | 5.16 | 7.18 | 100% |
| هذا | -0.77 | 8.17 | 12.35 | 100% |
| ما | -0.76 | 13.65 | 17.49 | 100% |
| يا | -0.75 | 1.29 | 2.74 | 100% |
| فعل | -0.72 | 0.71 | 1.42 | 100% |
| ل | -0.71 | 9.9 | 12.43 | 100% |
| نفس | -0.68 | 2.44 | 3.98 | 100% |
| عقل | -0.68 | 0.78 | 1.8 | 100% |

### Constructions: iʿrāb functions (one word, or two neighbouring words)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| اسم مجرور + مضاف إليه | +1.38 | 12.19 | 8.69 | 100% | … آكل الدواب فعلى **حساب** **ذلك** يزيد أكلها إذا … / … العظايا ليست من **ذوات** **السموم** وأن سام أبرص … |
| مضاف إليه + حرف لا محل له | +1.15 | 9.01 | 6.77 | 100% | … ولغلظ **مؤونتها** **على** الراعي قالوا … / … ليست من ذوات **السموم** **وأن** سام أبرص من … |
| مضاف إليه | +1.11 | 63.5 | 51.85 | 100% | … فذو **الركبة** الذي يقول … / … والعظايا تألف **المزابل** والخرابات … |
| حرف لا محل له | +1.02 | 90.04 | 79.8 | 71% | … رغبة وأكلا وهي **لا** تبرك كبروك الإبل … / … والوزغ قريبة **من** الناس … |
| اسم فعل ناسخ | +1.02 | 5.2 | 3.45 | 100% | … وكان **معاذ** أمة وكان يشبه … / … كان **الحظ** الأوفر لكل شيء … |
| مضاف إليه + مضاف إليه | +0.99 | 8.51 | 5.02 | 86% | … وكان عند **رسول** **الله** وجيها وفي عيون … / … البحر لقتل عشرة **آلاف** **سمكة** … |
| فعل ماض + اسم فعل ناسخ | +0.82 | 3.06 | 2.07 | 100% | … **وكان** **معاذ** أمة وكان يشبه … / … **كان** **الحظ** الأوفر لكل شيء … |
| اسم مجرور | +0.81 | 41.02 | 36.34 | 100% | … ولغلظ مؤونتها على **الراعي** قالوا … / … والوزغ قريبة من **الناس** … |
| حرف لا محل له + اسم مجرور | +0.81 | 40.91 | 36.19 | 100% | … ولغلظ مؤونتها **على** **الراعي** قالوا … / … والوزغ قريبة **من** **الناس** … |
| حرف لا محل له + حرف لا محل له | +0.76 | 5.0 | 3.79 | 100% | … ويقال **إنه** **لو** جمع أكل المرأة … / … **لأنها** **لولا** إفراط طباعها في … |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| جار ومجرور | -1.49 | 46.9 | 56.07 | 100% | … جئتني **بسؤال** من غير العالم … / … أسهل مطالبة السائل **بهذا** الأمر الصعب الهائل … |
| خبر | -1.25 | 12.8 | 18.45 | 100% | … ما **هذا** يا رسول الله … / … وأما **قوله** … |
| مبتدأ | -1.16 | 22.52 | 28.91 | 100% | … رجل على امرأته **وهي** على فاحشة فطلقها … / … **وما** المعاد … |
| مبتدأ + جار ومجرور | -1.05 | 1.55 | 2.57 | 100% | … تطيل الهم والحزن **والزهد** **فيها** راحة القلب والبدن … / … بل أتمنى هذا **ومن** **لي** به أي إن … |
| مبتدأ + خبر | -0.97 | 6.27 | 9.03 | 100% | … **ما** **هذا** يا رسول الله … / … **وما** **المعاد** … |
| فعل ماض + جار ومجرور | -0.91 | 10.43 | 13.12 | 100% | … **جئتني** **بسؤال** من غير العالم … / … عنه يصرح وكل **كان** **عنه** يكني وكل مترنم … |
| جار ومجرور + جار ومجرور | -0.90 | 3.31 | 4.7 | 100% | … سلقني ابن عم **لي** **بلسانه** فقال … / … أتمنى هذا ومن **لي** **به** أي إن أعطيت … |
| فعل أمر | -0.90 | 2.52 | 4.65 | 100% | … **صف** لي الجنة … / … فيه كل الرضا **فقل** له عند ذلك … |
| خبر + مبتدأ | -0.90 | 0.84 | 2.0 | 100% | … ويلك **مجهول** **والاستواء** غير معقول والإيمان … / … أنه يقال له **حي** **وهذا** وقف على الأسماء … |
| فعل ماض + فعل ماض | -0.86 | 3.69 | 5.19 | 100% | … وهي على فاحشة **فطلقها** **فاجتمع** أهلها إليه وقالوا … / … فإن عينك إذا **بقيت** **أبصرت** العالم بعدك كما … |

### Constructions: links (what attaches to what)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| عطف على «مضاف إليه» | +0.80 | 8.37 | 5.35 | 100% | … وكان صعتريا صاحب **نيزكية** وتخلع وكان يتشال **وإذا** تكلم عقف أصابعه … / … والعظايا تألف **المزابل** **والخرابات** … |
| عطف على «مفعول به» | +0.72 | 5.03 | 3.51 | 100% | … وأنا غلام أشتهي **الصعترية** **والمواثبة** والتكاتف والتشال وتعقيف … / … المصباح فتحرق بذلك **البيت** **والقبائل** الكثيرة والمدن العظام … |
| عطف جملة على «حرف لا محل له» | +0.67 | 1.91 | 0.67 | 100% | … **لا** حول **ولا** قوة إلا بالله … / … ولو كان انصداعها **من** جهة الأسر **ومن** قوة الآلة ومن … |
| عطف, linked to the word right before | +0.62 | 29.44 | 23.19 | 71% | … آكل شيء وأدومه **رغبة** **وأكلا** وهي لا تبرك … / … والعظايا تألف **المزابل** **والخرابات** … |
| تعلق بـ«حرف لا محل له» | +0.61 | 2.94 | 1.76 | 100% | … وهو فارس صبور **على** شدة الركض **وعلى** طول السرى … / … التغذي بما لا **يتغذي** **به** … |
| بدل من «مضاف إليه» | +0.54 | 4.04 | 2.08 | 71% | … السلمي في تعيير **الربيع** **بن** أبي الحقيق … / … **خوص** **المقل** … |
| تعلق, linked to 4–7 words before | +0.52 | 16.75 | 14.9 | 100% | … بطنه أسود وقد **ذكر** خلف بن خليفة **بذلك** وقال عبيد الراعي … / … منه السم القاتل **أسرع** من سم البيش **ومن** لعاب الأفاعي فأما … |
| توكيد, linked to the word right after | +0.52 | 1.92 | 1.23 | 100% | … السلف أحسن جردة **ولا** **أنعم** بدنا من معاذ … / … ليس يقتل بالحرارة **ولا** **بالبرودة** إذا كان باردا … |
| عطف على «اسم مجرور» | +0.50 | 8.43 | 6.51 | 71% | … لكان أكثر من **غداء** الرجل **وعشائه** … / … جعلت وجهها إلى **الخرابات** **والمزابل** فإذا رأيت العظاية … |
| عطف على «خبر فعل ناسخ» | +0.47 | 1.3 | 0.71 | 100% | … أثاثة فقد كان **ربيبه** **وابن** خالته وعلى يده … / … وكان **أعلاهم** في العلم **ومن** ضرب به المثل … |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| تعلق بـ«فعل أمر» | -0.82 | 3.28 | 6.23 | 100% | … **صف** **لي** الجنة … / … **انظر** **إلى** وجهك ثم اعشق … |
| تعلق, linked to the word right before | -0.67 | 97.57 | 104.8 | 100% | … **جئتني** **بسؤال** من غير العالم … / … الذي كل أمر **متعلق** **به** وكل رجاء حائم … |
| تعلق بـ«حال» | -0.67 | 0.88 | 1.93 | 100% | … **شاملا** أشياء **في** الخلق أتى بها … / … بها للآجل وعاش **عاشقا** **لفضله** محجوبا عن الله … |
| بدل من «منادي» | -0.65 | 0.74 | 1.57 | 100% | … الهمم فإن استطعتم **أيها** **المرتحلون** عن قريب أن … / … **أيها** **الوزير** قال أبو سليمان … |
| نعت لـ«جار ومجرور» | -0.59 | 3.1 | 4.43 | 100% | … **بيلسان** **عربي** ميبن … / … أو **باتفاق** **رديء** عليك من عشى … |
| تعلق بـ«خبر» | -0.57 | 8.98 | 11.53 | 100% | … يا هذا **خندق** **على** وجهك لا يتحول … / … الذي كل أمر **متعلق** **به** وكل رجاء حائم … |
| عطف على «مبتدأ» | -0.53 | 4.03 | 5.68 | 100% | … فيها **فاكهة** **ونخل** ورمان … / … من هذا العجيب **عقل** لا يعلق به **وروح** لا يهش لسماعه … |
| فعل فاعله ضمير مستتر | -0.45 | 162.81 | 174.97 | 33% | … وهي على فاحشة **فطلقها** فاجتمع أهلها إليه … / … وكل إنسان به **يهيم** وكل مصرح عنه … |
| نعت لـ«خبر» | -0.44 | 2.44 | 3.4 | 67% | … **مولعة** منها بجولانها مفصوة الأجزاع **مجهولة** … / … الحصافة سيئ النظر **حيوان** **خسيس** في مسك إنسان … |
| عطف جملة على «فعل ماض» | -0.43 | 6.97 | 8.71 | 100% | … كان منها فلما **بانت** مني **وصارت** غريبة أفضحها … / … أن تصف الله **جل** **وعلا** بشيء من ذلك … |

### Awzān

The grammarians' awzān, from each word's full root: قال → فَعَل, يقول → يَفْعُل, شَدَّ → فَعَل, قُلْتُ → فُل. Person, number and gender endings and the final vowel are left off, and the imperfect is always written with ي. Proper names and الله are not counted; 97.7% of the other content words have a wazn.

Examples: the commonest words of each side in the wazn, as they stand in the texts (قيل is فُعِل: the passive of قال, from قُوِلَ).

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| أَفْعَل (اسم) | +0.84 | 19.15 | 13.34 | 100% | al-Jāḥiẓ: آخر، أشد، أعظم، أحسن; al-Tawḥīdī: آخر، أحسن، أشد، أولى |
| يَفْعُل (فعل) | +0.70 | 33.76 | 28.04 | 100% | al-Jāḥiẓ: يكون، يقول، يذكر، يزعمون; al-Tawḥīdī: يقول، يكون، ينظر، يأخذ |
| فِعال (اسم) | +0.62 | 23.48 | 18.74 | 86% | al-Jāḥiẓ: كتاب، لسان، رجال، نساء; al-Tawḥīdī: كتاب، لسان، نساء، رجال |
| أَفْعَل (صفة) | +0.62 | 5.71 | 3.85 | 100% | al-Jāḥiẓ: أكثر، أول، أبعد، أفضل; al-Tawḥīdī: أول، أكثر، أفضل، أعلى |
| فِعْل (اسم) | +0.57 | 31.4 | 26.95 | 100% | al-Jāḥiẓ: عند، مثل، حين، ذكر; al-Tawḥīdī: عند، مثل، علم، ذكر |
| أَفْعال (اسم) | +0.55 | 17.3 | 13.55 | 100% | al-Jāḥiẓ: أصحاب، أعراب، أشباه، أولاد; al-Tawḥīdī: أصحاب، أخلاق، أحوال، أسباب |
| يَفُل (فعل) | +0.54 | 2.68 | 1.68 | 100% | al-Jāḥiẓ: يكن، يقل، يقم، يمت; al-Tawḥīdī: يكن، تقل، يحك، يقم |
| أَفاعِيل (اسم) | +0.54 | 0.65 | 0.23 | 100% | al-Jāḥiẓ: أحاديث، أعاجيب، أقاويل، أسانيد; al-Tawḥīdī: أحاديث، أعاجيب، أراجيف، أكاذيب |
| فاعِلِيّة (صفة) | +0.49 | 0.48 | 0.16 | 71% | al-Jāḥiẓ: جاهلية، فارسية، هاشمية، خارجية; al-Tawḥīdī: جاهلية، فارسية، عامية، رافضية |
| مِفْعال (اسم) | +0.48 | 1.63 | 0.83 | 86% | al-Jāḥiẓ: مقدار، مرداس، منقار، ميزان; al-Tawḥīdī: مقدار، ميراث، ميزان، مفتاح |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| فاعِل (صفة) | -0.91 | 7.58 | 11.19 | 100% | al-Jāḥiẓ: واحد، سائر، ثابت، جاهل; al-Tawḥīdī: كامل، ثاني، وافر، جاهل |
| فَيْعَلُول (اسم) | -0.85 | 0.01 | 0.8 | 100% | al-Jāḥiẓ: فيلسوف; al-Tawḥīdī: فيلسوف، خيتعور |
| مَفْعُول (صفة) | -0.77 | 3.48 | 5.56 | 100% | al-Jāḥiẓ: معروف، مكروه، مشهور، مذكور; al-Tawḥīdī: معروف، مكروه، مشهور، مظلوم |
| فاعِلة (اسم) | -0.70 | 6.06 | 8.22 | 100% | al-Jāḥiẓ: واحدة، عامة، جارية، عائشة; al-Tawḥīdī: جارية، آخرة، فائدة، واحدة |
| فَعال (اسم) | -0.67 | 17.9 | 22.34 | 100% | al-Jāḥiẓ: كلام، سلام، طعام، زمان; al-Tawḥīdī: كلام، سلام، زمان، جواب |
| فُل (فعل) | -0.61 | 5.16 | 7.84 | 100% | al-Jāḥiẓ: قلت، كنت، قمت، مت; al-Tawḥīdī: قلت، كنت، قمت، عدت |
| فاعِل (اسم) | -0.60 | 21.41 | 25.5 | 100% | al-Jāḥiẓ: صاحب، شاعر، واحد، ظاهر; al-Tawḥīdī: صاحب، شاعر، واحد، كاتب |
| أَفْعالِيّ (صفة) | -0.57 | 1.24 | 2.75 | 33% | al-Jāḥiẓ: أعرابي، أنصاري; al-Tawḥīdī: أعرابي، أنصاري |
| فُعِل (فعل) | -0.56 | 5.33 | 7.31 | 67% | al-Jāḥiẓ: قيل، قتل، سئل، ذكر; al-Tawḥīdī: قيل، سئل، قتل، أتي |
| تَفَعَّل (فعل) | -0.56 | 3.44 | 4.63 | 100% | al-Jāḥiẓ: تكلم، تقدم، تزوج، تأمل; al-Tawḥīdī: تقدم، تكلم، تزوج، تولى |

## 4. Profiles

### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)

MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words used once.

| unit / measure | al-Jāḥiẓ | al-Tawḥīdī | p (Mann–Whitney) |
|---|---|---|---|
| lemma/mattr | 0.500 ± 0.004 | 0.564 ± 0.006 | 3.7e-45 |
| lemma/mtld | 63.8 ± 1.8 | 92.4 ± 3.7 | 3.9e-37 |
| lemma/yule_k | 93.4 ± 2.8 | 77.4 ± 2.1 | 9.7e-24 |
| lemma/hapax | 0.259 ± 0.004 | 0.326 ± 0.006 | 3.6e-50 |
| lemma_nn/mattr | 0.498 ± 0.004 | 0.563 ± 0.006 | 3.2e-47 |
| lemma_nn/mtld | 61.2 ± 1.8 | 88.5 ± 3.6 | 1e-36 |
| lemma_nn/yule_k | 98.3 ± 3.0 | 81.7 ± 2.2 | 2.3e-20 |
| lemma_nn/hapax | 0.258 ± 0.004 | 0.325 ± 0.005 | 2.6e-51 |
| form/mattr | 0.669 ± 0.004 | 0.719 ± 0.005 | 1.1e-39 |
| form/mtld | 247.5 ± 11.3 | 426.4 ± 24.0 | 3.7e-33 |
| form/yule_k | 41.9 ± 1.6 | 32.2 ± 1.0 | 4.6e-34 |
| form/hapax | 0.449 ± 0.005 | 0.521 ± 0.006 | 2.7e-47 |

Per unit (MATTR on lemmas without names):

| unit | MATTR | pieces |
|---|---|---|
| 0255Jahiz.BayanWaTabyin | 0.515 | 61 |
| 0255Jahiz.Bukhala | 0.510 | 22 |
| 0255Jahiz.BursanWaCurjan | 0.501 | 13 |
| 0255Jahiz.Cuthmaniyya | 0.450 | 24 |
| 0255Jahiz.Hayawan | 0.490 | 127 |
| 0255Jahiz.Rasail | 0.514 | 42 |
| 0255Jahiz.TarbicWaTadwir | 0.529 | 7 |
| 0414AbuHayyanTawhidi.AkhlaqWazirayn | 0.576 | 26 |
| 0414AbuHayyanTawhidi.Basair | 0.571 | 140 |
| 0414AbuHayyanTawhidi.Imtac | 0.536 | 52 |

### Quoting (per 1,000 words)

| | al-Jāḥiẓ | al-Tawḥīdī |
|---|---|---|
| Qur'an, woven in | 0.28 | 0.4 |
| Qur'an, quoted at length | 1.1 | 0.95 |
| hadith, woven in | 0.22 | 0.19 |
| hadith, quoted at length | 0.17 | 0.17 |
| proverbs, woven in | 0.11 | 0.12 |
| proverbs, quoted | 0.25 | 0.16 |
| isnads | 0.47 | 0.65 |

# al-Jāḥiẓ vs al-Tawḥīdī

> **Pipeline note (8 Dec 2026):** the analyses behind this report were made between 2 and 7 Dec, when 2a used الحالة الإعرابية and mood in choosing a reading, against the decision of 30 Nov (fixed in commit 3960e17). Measured on 50 of the comparison chunks: lemma, POS or pattern differ for 0.27% of words; about half of that is أنا, which commit 28665ea returns to the reading these analyses already had, so the remaining difference is about 0.1–0.15% of words (mostly names now read as names). Not rerun for so small a change; everything is rerun once for release 0.1.
>
> **Awzān rewritten (24 Dec 2026):** the awzān are now the grammarians' own, weighed on each word's full root (`layer2/resources/full_roots.tsv`), in place of CAMeL's notation of the whole word (فالُوا، فَيْع، أَفُعّ). They no longer carry person, number and gender endings, so rows such as فالُوا (قالوا) and فَعَلُوا are gone. By themselves the awzān now tell the two authors apart less well (67.8% of chunks, 76.4% before). Dropping the endings and names alone costs little (75.6%, `reports/stem_wazn/`); most of the drop comes with the full roots: weak verbs such as قال and كان used to have a "wazn" of their own, so the old awzān partly counted those words, and now they are counted under فَعَل and يَفْعُل with every other verb of that wazn. All features together: 85.3% (86.0% before). Everything outside the awzān is unchanged.

296 chunks of al-Jāḥiẓ (0255Jahiz.BayanWaTabyin, 0255Jahiz.Bukhala, 0255Jahiz.BursanWaCurjan, 0255Jahiz.Cuthmaniyya, 0255Jahiz.Hayawan, 0255Jahiz.Rasail, 0255Jahiz.TarbicWaTadwir), 219 chunks of al-Tawḥīdī (0414AbuHayyanTawhidi.AkhlaqWazirayn, 0414AbuHayyanTawhidi.Basair, 0414AbuHayyanTawhidi.Imtac); about 2,000 of the authors' own words each (quotations and isnads removed). Default pipeline: layer 1, 2a morph_v9, 2b irab_v7.

## 1. Can the system tell them apart?

Held out in turn: each book. Balanced accuracy over chunks (chance 50%).

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 79.5% | 88.6% |
| lemmas | 81.6% | 87.3% |
| POS 1-3-grams | 77.5% | 62.6% |
| awzān | 67.8% | 64.9% |
| iʿrāb (functions, links, roles) | 80.2% | 77.7% |
| lemma + function + POS + awzān | 83.1% | 81.8% |
| all of the above + iʿrāb | 85.3% | 82.4% |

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
| 0414AbuHayyanTawhidi.Basair | al-Tawḥīdī | 106/141 | al-Tawḥīdī |
| 0414AbuHayyanTawhidi.Imtac | al-Tawḥīdī | 47/52 | al-Tawḥīdī |

## 2. Is each side consistent?

Mean cosine distance between unit profiles (all feature families): within a side 0.977, between the sides 1.183.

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

> **Note on the constructions:** they come from layer 2b (irab_v7), which has been measured on Qur'an test verses (function 92.4%, link 86.4%) and, in a small check of 374 words of modern literature, at about 92% for the function; not yet on Classical prose. It calls some verbs a particle or a فاعل. Check each one against its examples.

### Function words and clitics

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| ذلك | +1.67 | 16.12 | 6.05 | 100% |
| أن | +0.94 | 23.61 | 16.91 | 86% |
| إنما | +0.89 | 3.25 | 1.74 | 86% |
| الذي | +0.79 | 7.13 | 4.77 | 86% |
| إلا | +0.72 | 6.54 | 4.64 | 100% |
| لم | +0.71 | 9.57 | 6.88 | 100% |
| في | +0.66 | 37.54 | 32.98 | 100% |
| ـهم (suffix) | +0.65 | 15.65 | 9.84 | 86% |
| وـ (proclitic) | +0.62 | 187.91 | 172.24 | 100% |
| من | +0.62 | 47.12 | 42.28 | 86% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| بـ (proclitic) | -1.04 | 23.13 | 28.9 | 100% |
| ب | -0.94 | 6.3 | 8.86 | 100% |
| إلى | -0.88 | 10.85 | 14.84 | 100% |
| هكذا | -0.85 | 0.16 | 0.72 | 100% |
| ما | -0.84 | 16.61 | 21.64 | 100% |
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
| زعم | +0.99 | 1.87 | 0.37 | 100% |
| ذكر | +0.98 | 3.72 | 1.57 | 100% |
| جميع | +0.89 | 1.61 | 0.62 | 100% |
| أن | +0.88 | 19.64 | 13.86 | 71% |
| إنما | +0.88 | 2.69 | 1.42 | 86% |
| موضع | +0.83 | 1.34 | 0.55 | 100% |
| الذي | +0.75 | 5.89 | 3.94 | 86% |
| لم | +0.74 | 7.9 | 5.53 | 100% |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| طويل | -0.99 | 0.27 | 1.08 | 100% |
| إلى | -0.87 | 8.82 | 11.97 | 100% |
| ب | -0.87 | 5.17 | 7.18 | 100% |
| هذا | -0.77 | 8.17 | 12.35 | 100% |
| ما | -0.76 | 13.63 | 17.47 | 100% |
| يا | -0.75 | 1.29 | 2.74 | 100% |
| فعل | -0.72 | 0.71 | 1.42 | 100% |
| ل | -0.71 | 9.9 | 12.42 | 100% |
| نفس | -0.68 | 2.44 | 3.98 | 100% |
| عقل | -0.68 | 0.78 | 1.8 | 100% |

### Constructions: iʿrāb functions (one word, or two neighbouring words)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| اسم مجرور + مضاف إليه | +1.41 | 11.79 | 8.3 | 100% | … آكل الدواب فعلى **حساب** **ذلك** يزيد أكلها إذا … / … العظايا ليست من **ذوات** **السموم** وأن سام أبرص … |
| مضاف إليه + حرف لا محل له | +1.19 | 8.82 | 6.55 | 100% | … ولغلظ **مؤونتها** **على** الراعي قالوا … / … ليست من ذوات **السموم** **وأن** سام أبرص من … |
| حرف لا محل له | +1.11 | 95.38 | 83.27 | 86% | … رغبة وأكلا وهي **لا** تبرك كبروك الإبل … / … والوزغ قريبة **من** الناس … |
| مضاف إليه | +1.11 | 63.55 | 51.81 | 100% | … فذو **الركبة** الذي يقول … / … والعظايا تألف **المزابل** والخرابات … |
| مضاف إليه + مضاف إليه | +1.00 | 8.52 | 5.0 | 100% | … وكان عند **رسول** **الله** وجيها وفي عيون … / … البحر لقتل عشرة **آلاف** **سمكة** … |
| اسم فعل ناسخ | +0.99 | 5.26 | 3.53 | 100% | … وكان **معاذ** أمة وكان يشبه … / … كان **الحظ** الأوفر لكل شيء … |
| اسم مجرور | +0.91 | 39.82 | 34.5 | 100% | … ولغلظ مؤونتها على **الراعي** قالوا … / … والوزغ قريبة من **الناس** … |
| حرف لا محل له + اسم مجرور | +0.91 | 39.72 | 34.34 | 100% | … ولغلظ مؤونتها **على** **الراعي** قالوا … / … والوزغ قريبة **من** **الناس** … |
| حرف لا محل له + حرف لا محل له | +0.89 | 13.23 | 10.13 | 100% | … ويقال **إنه** **لو** جمع أكل المرأة … / … نصيب وسط قصد **لا** **يكمل** أن يقتل … |
| فعل ماض + اسم فعل ناسخ | +0.81 | 3.06 | 2.05 | 100% | … **وكان** **معاذ** أمة وكان يشبه … / … **كان** **الحظ** الأوفر لكل شيء … |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| جار ومجرور | -1.63 | 49.26 | 59.91 | 100% | … جئتني **بسؤال** من غير العالم … / … أسهل مطالبة السائل **بهذا** الأمر الصعب الهائل … |
| خبر | -1.20 | 12.96 | 18.34 | 100% | … ما **هذا** يا رسول الله … / … وأما **قوله** … |
| مبتدأ | -1.18 | 22.58 | 29.07 | 100% | … رجل على امرأته **وهي** على فاحشة فطلقها … / … **وما** المعاد … |
| مبتدأ + جار ومجرور | -1.09 | 1.64 | 2.76 | 100% | … تطيل الهم والحزن **والزهد** **فيها** راحة القلب والبدن … / … بل أتمنى هذا **ومن** **لي** به أي إن … |
| مبتدأ + خبر | -0.98 | 6.38 | 9.17 | 100% | … **ما** **هذا** يا رسول الله … / … **وما** **المعاد** … |
| جار ومجرور + جار ومجرور | -0.96 | 4.65 | 6.84 | 100% | … سلقني ابن عم **لي** **بلسانه** فقال … / … أتمنى هذا ومن **لي** **به** أي إن أعطيت … |
| فعل أمر | -0.91 | 2.51 | 4.66 | 100% | … **صف** لي الجنة … / … فيه كل الرضا **فقل** له عند ذلك … |
| خبر + مبتدأ | -0.90 | 0.87 | 2.04 | 100% | … ويلك **مجهول** **والاستواء** غير معقول والإيمان … / … أنه يقال له **حي** **وهذا** وقف على الأسماء … |
| جار ومجرور + خبر | -0.87 | 0.67 | 1.23 | 100% | … الهم والحزن والزهد **فيها** **راحة** القلب والبدن … / … أنه بالنفس إنسان **وبالبدن** **حافظ** لشكل الإنسان … |
| فعل ماض + جار ومجرور | -0.82 | 9.66 | 11.98 | 100% | … **جئتني** **بسؤال** من غير العالم … / … لو **قيل** **لرجل** من عرض الناس … |

### Constructions: links (what attaches to what)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| عطف على «مضاف إليه» | +0.76 | 8.7 | 5.65 | 86% | … وكان صعتريا صاحب **نيزكية** وتخلع وكان يتشال **وإذا** تكلم عقف أصابعه … / … والعظايا تألف **المزابل** **والخرابات** … |
| عطف على «مفعول به» | +0.72 | 5.22 | 3.64 | 100% | … وأنا غلام أشتهي **الصعترية** **والمواثبة** والتكاتف والتشال وتعقيف … / … المصباح فتحرق بذلك **البيت** **والقبائل** الكثيرة والمدن العظام … |
| عطف جملة على «حرف لا محل له» | +0.68 | 2.37 | 0.93 | 100% | … شأنها بأنها مقيمة **لا** تبرح **ولا** تمشي ولا تتصرف … / … ولو كان انصداعها **من** جهة الأسر **ومن** قوة الآلة ومن … |
| تعلق بـ«حرف لا محل له» | +0.67 | 10.26 | 7.73 | 100% | … خليل الرحمن ولم **يكن** **في** السلف أحسن جردة … / … التغذي بما لا **يتغذي** **به** … |
| توكيد, linked to the word right after | +0.64 | 2.14 | 1.26 | 100% | … **لأن** **مفاتيح** المزاليج أشد اعوجاجا … / … ليس يقتل بالحرارة **ولا** **بالبرودة** إذا كان باردا … |
| عطف, linked to the word right before | +0.60 | 29.63 | 23.64 | 71% | … آكل شيء وأدومه **رغبة** **وأكلا** وهي لا تبرك … / … والعظايا تألف **المزابل** **والخرابات** … |
| بدل من «مضاف إليه» | +0.55 | 4.53 | 2.31 | 71% | … السلمي في تعيير **الربيع** **بن** أبي الحقيق … / … **خوص** **المقل** … |
| عطف على «اسم مجرور» | +0.53 | 8.69 | 6.56 | 71% | … لكان أكثر من **غداء** الرجل **وعشائه** … / … جعلت وجهها إلى **الخرابات** **والمزابل** فإذا رأيت العظاية … |
| تعلق, linked to 4–7 words before | +0.48 | 16.92 | 15.21 | 100% | … يرعى الغنم فضيعها **وعاث** فيها الذئب فقال عند ذلك **في** أبيات له … / … منه السم القاتل **أسرع** من سم البيش **ومن** لعاب الأفاعي فأما … |
| عطف على «خبر فعل ناسخ» | +0.46 | 1.43 | 0.82 | 100% | … أثاثة فقد كان **ربيبه** **وابن** خالته وعلى يده … / … وكان **أعلاهم** في العلم **ومن** ضرب به المثل … |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| تعلق بـ«فعل أمر» | -0.80 | 3.41 | 6.42 | 100% | … **صف** **لي** الجنة … / … قرطق قالت لها **قولي** **لهذا** الفتى … |
| بدل من «منادي» | -0.68 | 0.77 | 1.68 | 100% | … الهمم فإن استطعتم **أيها** **المرتحلون** عن قريب أن … / … **أيها** **الوزير** قال أبو سليمان … |
| نعت لـ«جار ومجرور» | -0.65 | 3.32 | 4.85 | 100% | … **بيلسان** **عربي** ميبن … / … أو **باتفاق** **رديء** عليك من عشى … |
| تعلق, linked to the word right before | -0.63 | 98.82 | 105.94 | 100% | … **جئتني** **بسؤال** من غير العالم … / … الذي كل أمر **متعلق** **به** وكل رجاء حائم … |
| تعلق بـ«حال» | -0.61 | 0.91 | 1.89 | 100% | … بها للآجل وعاش **عاشقا** **لفضله** محجوبا عن الله … / … **شفيعا** **عندهم** أن يعرفوني غنى … |
| فعل فاعله ضمير مستتر | -0.57 | 147.17 | 161.94 | 33% | … وهي على فاحشة **فطلقها** فاجتمع أهلها إليه … / … وكل إنسان به **يهيم** وكل مصرح عنه … |
| تعلق بـ«خبر» | -0.52 | 9.77 | 12.32 | 100% | … يا هذا **خندق** **على** وجهك لا يتحول … / … الذي كل أمر **متعلق** **به** وكل رجاء حائم … |
| عطف على «مبتدأ» | -0.51 | 4.39 | 6.1 | 100% | … فيها **فاكهة** **ونخل** ورمان … / … من هذا العجيب **عقل** لا يعلق به **وروح** لا يهش لسماعه … |
| نعت, linked to 2–3 words after | -0.50 | 0.58 | 1.01 | 100% | … موقوفة على الإضافات **الحاصلة** لها بأصحابها **والأنصباء** المذخورة لها باكتسابها … / … **الطويل** رمى ضرع **ناب** فاستمر بطعنة … |
| تعلق بـ«فاعل» | -0.48 | 6.87 | 9.27 | 67% | … من زوجتك فما **رأيت** **فيها** … / … قد **رضيت** بل أتمنى … في حياتي **إذا** فقدتهما فكيف … |

### Awzān

The grammarians' awzān, from each word's full root: قال → فَعَل, يقول → يَفْعُل, شَدَّ → فَعَل, قُلْتُ → فُل. Person, number and gender endings and the final vowel are left off, and the imperfect is always written with ي. Proper names and الله are not counted; 97.7% of the other content words have a wazn.

Examples: the commonest lemmas of each side in the wazn (a plural is shown by its singular: صاحب for أَصْحاب).

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| أَفْعَل (اسم) | +0.84 | 19.24 | 13.39 | 100% | al-Jāḥiẓ: آخر، أشد، أعظم، أحسن; al-Tawḥīdī: آخر، أحسن، أشد، أولى |
| يَفْعُل (فعل) | +0.72 | 33.54 | 27.71 | 100% | al-Jāḥiẓ: كان، قال، ذكر، زعم; al-Tawḥīdī: قال، كان، نظر، أخذ |
| أَفْعَل (صفة) | +0.65 | 3.84 | 2.29 | 100% | al-Jāḥiẓ: أكثر، أبعد، أفضل، أربع; al-Tawḥīdī: أكثر، أفضل، أعلى، أبعد |
| فِعال (اسم) | +0.62 | 23.39 | 18.68 | 86% | al-Jāḥiẓ: كتاب، لسان، رجل، نساء; al-Tawḥīdī: كتاب، لسان، نساء، رجل |
| أَفْعال (اسم) | +0.55 | 17.3 | 13.55 | 100% | al-Jāḥiẓ: صاحب، عرب، شبه، ولد; al-Tawḥīdī: صاحب، خلق، حال، سبب |
| أَفاعِيل (اسم) | +0.54 | 0.64 | 0.23 | 100% | al-Jāḥiẓ: حديث، أعجوبة، قول، إسناد; al-Tawḥīdī: حديث، أعجوبة، إرجاف، أكذوبة |
| يَفُل (فعل) | +0.51 | 2.71 | 1.78 | 100% | al-Jāḥiẓ: كان، قال، قام، حاك; al-Tawḥīdī: كان، قال، حاك، قام |
| فاعِلِيّة (صفة) | +0.50 | 0.49 | 0.16 | 71% | al-Jāḥiẓ: جاهلي، فارسي، هاشمي، خارجي; al-Tawḥīdī: جاهلي، فارسي، عامي، رافضي |
| مِفْعال (اسم) | +0.49 | 1.63 | 0.83 | 86% | al-Jāḥiẓ: مقدار، مرداس، منقار، ميزان; al-Tawḥīdī: مقدار، ميراث، ميزان، مفتاح |
| فَعْلِيّ (صفة) | +0.46 | 1.51 | 0.85 | 57% | al-Jāḥiẓ: وحشي، شعبي، كلبي، نحوي; al-Tawḥīdī: شعبي، نحوي، ثوري، كلبي |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| فاعِل (صفة) | -0.91 | 7.72 | 11.36 | 100% | al-Jāḥiẓ: واحد، سائر، ثابت، جاهل; al-Tawḥīdī: كامل، ثاني، وافر، جاهل |
| فَيْعَلُول (اسم) | -0.85 | 0.01 | 0.8 | 100% | al-Jāḥiẓ: فيلسوف; al-Tawḥīdī: فيلسوف، خيتعور |
| مَفْعُول (صفة) | -0.75 | 3.49 | 5.54 | 100% | al-Jāḥiẓ: معروف، مكروه، مشهور، مذكور; al-Tawḥīdī: معروف، مكروه، مشهور، مظلوم |
| فاعِلة (اسم) | -0.72 | 5.92 | 8.12 | 100% | al-Jāḥiẓ: واحد، جارية، عامة، عائش; al-Tawḥīdī: جارية، آخرة، فائدة، واحد |
| فَعال (اسم) | -0.66 | 17.93 | 22.35 | 100% | al-Jāḥiẓ: كلام، سلام، طعام، زمان; al-Tawḥīdī: كلام، سلام، زمان، جواب |
| فُل (فعل) | -0.61 | 5.17 | 7.86 | 100% | al-Jāḥiẓ: قال، كان، قام، عاد; al-Tawḥīdī: قال، كان، قام، عاد |
| فاعِل (اسم) | -0.59 | 21.24 | 25.21 | 100% | al-Jāḥiẓ: صاحب، شاعر، واحد، ظاهر; al-Tawḥīdī: صاحب، شاعر، واحد، كاتب |
| فُعِل (فعل) | -0.57 | 5.49 | 7.52 | 67% | al-Jāḥiẓ: قال، قتل، سأل، ذكر; al-Tawḥīdī: قال، سأل، قتل، أتى |
| تَفَعَّل (فعل) | -0.57 | 3.39 | 4.59 | 100% | al-Jāḥiẓ: تكلم، تقدم، تزوج، تأمل; al-Tawḥīdī: تقدم، تكلم، تزوج، تولى |
| أَفْعالِيّ (صفة) | -0.57 | 1.24 | 2.75 | 33% | al-Jāḥiẓ: أعرابي، أنصاري; al-Tawḥīdī: أعرابي، أنصاري |

## 4. Profiles

### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)

MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words used once.

| unit / measure | al-Jāḥiẓ | al-Tawḥīdī | p (Mann–Whitney) |
|---|---|---|---|
| lemma/mattr | 0.500 ± 0.004 | 0.564 ± 0.006 | 3.8e-45 |
| lemma/mtld | 63.6 ± 1.7 | 92.4 ± 3.7 | 3.5e-37 |
| lemma/yule_k | 93.4 ± 2.8 | 77.4 ± 2.1 | 9.7e-24 |
| lemma/hapax | 0.258 ± 0.004 | 0.325 ± 0.006 | 4.1e-50 |
| lemma_nn/mattr | 0.498 ± 0.004 | 0.563 ± 0.006 | 3e-47 |
| lemma_nn/mtld | 61.0 ± 1.7 | 88.5 ± 3.6 | 7.9e-37 |
| lemma_nn/yule_k | 98.2 ± 3.0 | 81.7 ± 2.2 | 1.5e-20 |
| lemma_nn/hapax | 0.258 ± 0.004 | 0.325 ± 0.005 | 2.7e-51 |
| form/mattr | 0.669 ± 0.004 | 0.719 ± 0.005 | 1.1e-39 |
| form/mtld | 247.5 ± 11.3 | 426.4 ± 24.0 | 3.7e-33 |
| form/yule_k | 41.9 ± 1.6 | 32.2 ± 1.0 | 4.6e-34 |
| form/hapax | 0.449 ± 0.005 | 0.521 ± 0.006 | 2.7e-47 |

Per unit (MATTR on lemmas without names):

| unit | MATTR | pieces |
|---|---|---|
| 0255Jahiz.BayanWaTabyin | 0.515 | 61 |
| 0255Jahiz.Bukhala | 0.509 | 22 |
| 0255Jahiz.BursanWaCurjan | 0.501 | 13 |
| 0255Jahiz.Cuthmaniyya | 0.450 | 24 |
| 0255Jahiz.Hayawan | 0.490 | 127 |
| 0255Jahiz.Rasail | 0.514 | 42 |
| 0255Jahiz.TarbicWaTadwir | 0.528 | 7 |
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

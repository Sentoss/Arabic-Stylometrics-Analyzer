# al-Bayān wa-l-tabyīn vs al-Ḥayawān

> **Made again on 30 Dec 2026** with version 0.5.0, which counts five kinds of features in place of seven. With version 0.4.0 the figure was the same. **A control:** both works are by al-Jāḥiẓ. It shows how far two works by one author can differ.

Made with the program itself (القائف 0.5.0, «مقارنة»). 63 passages of al-Bayān wa-l-tabyīn (al-Bayān wa-l-tabyīn) and 131 of al-Ḥayawān (al-Ḥayawān), about 2,000 words each; 391,929 words in all. Isnāds and quotations count as the author's words; verse is left out.

| book | OpenITI file | words |
|---|---|---|
| al-Bayān wa-l-tabyīn | `0255Jahiz.BayanWaTabyin.Shamela0010614-ara1.completed` | 127,825 |
| al-Ḥayawān | `0255Jahiz.Hayawan.Shamela0023775-ara1.completed` | 264,104 |

## 1. Can the program tell them apart?

Hidden in turn: each of 5 consecutive parts of both works. Share of passages given to the right side, both sides weighing the same (guessing gives 50%). The program reports the last row, by logistic regression.

| features | logistic regression | Cosine Delta |
|---|---|---|
| Particles and pronouns | 85.9% | 86.0% |
| Awzān | 90.6% | 88.8% |
| Syntactic functions (of words and attached pronouns) | 91.0% | 89.5% |
| Constructions (two neighbours; what a word is linked to) | 90.2% | 85.7% |
| Vocabulary (nouns, verbs, adjectives) | 90.2% | 87.3% |
| all five | 92.1% | 89.5% |

All features, logistic regression:

| hidden | side | passages right | verdict |
|---|---|---|---|
| part 1 | al-Bayān wa-l-tabyīn | 8/13 | al-Bayān wa-l-tabyīn |
| part 1 | al-Ḥayawān | 26/27 | al-Ḥayawān |
| part 2 | al-Bayān wa-l-tabyīn | 13/13 | al-Bayān wa-l-tabyīn |
| part 2 | al-Ḥayawān | 23/26 | al-Ḥayawān |
| part 3 | al-Bayān wa-l-tabyīn | 12/12 | al-Bayān wa-l-tabyīn |
| part 3 | al-Ḥayawān | 26/26 | al-Ḥayawān |
| part 4 | al-Bayān wa-l-tabyīn | 10/13 | al-Bayān wa-l-tabyīn |
| part 4 | al-Ḥayawān | 26/26 | al-Ḥayawān |
| part 5 | al-Bayān wa-l-tabyīn | 12/12 | al-Bayān wa-l-tabyīn |
| part 5 | al-Ḥayawān | 26/26 | al-Ḥayawān |

## 2. Is each side consistent?

Mean cosine distance between the halves (all features): 0.566 within a side, 1.714 between the sides.

| | side | nearer its own side? |
|---|---|---|
| al-Bayān wa-l-tabyīn, first half | al-Bayān wa-l-tabyīn | yes |
| al-Bayān wa-l-tabyīn, second half | al-Bayān wa-l-tabyīn | yes |
| al-Ḥayawān, first half | al-Ḥayawān | yes |
| al-Ḥayawān, second half | al-Ḥayawān | yes |

## 3. What separates them?

d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. Agree: how many of the leading side's halves lean the same way. The ten that separate most are shown, of those that recur in at least five passages. Every feature measured is in `tables.csv`.

> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern prose. It has not been measured on Classical prose. Check each one against its examples.

### Particles and pronouns

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree |
|---|---|---|---|---|
| يا | +1.71 | 3.8 | 0.81 | 2 of 2 |
| اللام مع ضمير (له، لها) | +1.22 | 15.82 | 10.69 | 2 of 2 |
| إن | +1.20 | 16.86 | 11.11 | 2 of 2 |
| الضمير المتصل «ـكم» | +1.18 | 7.91 | 1.66 | 2 of 2 |
| لما | +1.13 | 3.69 | 1.63 | 2 of 2 |
| إيا | +1.02 | 0.86 | 0.18 | 2 of 2 |
| أنت | +0.97 | 1.51 | 0.5 | 2 of 2 |
| الضمير المتصل «ـك» | +0.90 | 34.39 | 25.71 | 2 of 2 |
| عن | +0.79 | 10.76 | 6.96 | 2 of 2 |
| «ف» المتصلة بأول الكلمة | +0.75 | 49.78 | 40.17 | 2 of 2 |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree |
|---|---|---|---|---|
| ذلك | -1.91 | 10.13 | 20.84 | 2 of 2 |
| أن | -1.58 | 15.71 | 26.16 | 2 of 2 |
| «ك» المتصلة بأول الكلمة | -1.22 | 2.73 | 5.66 | 2 of 2 |
| الضمير المتصل «ـها» | -1.05 | 19.58 | 32.75 | 2 of 2 |
| أو | -0.82 | 2.84 | 4.56 | 2 of 2 |
| الذي | -0.74 | 6.19 | 8.33 | 2 of 2 |
| متى | -0.74 | 0.27 | 0.88 | 2 of 2 |
| ربما | -0.72 | 0.6 | 1.66 | 2 of 2 |
| إما | -0.72 | 0.11 | 0.73 | 2 of 2 |
| حتى | -0.69 | 3.01 | 4.4 | 2 of 2 |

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

### Syntactic functions (of words and attached pronouns)

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| فعل أمر | +1.69 | 8.55 | 2.83 | 2 of 2 | … الباب فيقال له **انصرف** … / … لا زوال لها **فانتقلوا** منها بخير ما … |
| منادى | +1.66 | 3.16 | 0.5 | 2 of 2 | … يا **معشر** عدوان إن الخير … / … هأنذا يا **أمير** المؤمنين لا أملك … |
| فاعل: اسم ظاهر | +1.35 | 57.92 | 38.27 | 2 of 2 | … ومر **المسيح** ع بقوم يبكون … / … فقام له **رجل** من الأزد يقال … |
| فعل ماض | +1.24 | 133.65 | 111.0 | 2 of 2 | … **ومر** المسيح ع بقوم … / … **فقام** له رجل من … |
| مضاف إليه | +0.86 | 175.92 | 161.24 | 2 of 2 | … ما بال **هؤلاء** يبكون … / … له فلان بن **عفيف** ثم أخذ بيد … |
| بدل | +0.60 | 12.79 | 10.47 | 2 of 2 | … على عبد الملك **بن** مروان فقال له … / … أيها **الناس** المجتمعة أبدانهم المختلفة … |
| مفعول به | +0.50 | 67.27 | 62.13 | 2 of 2 | … يخافون **ذنوبهم** … / … **وأين** تبلغان ما أريد … |
| خبر حرف ناسخ | +0.47 | 2.03 | 1.5 | 2 of 2 | … عدوان إن الخير **ألوف** عزوف ولن يفارق … / … ألا وإنكم **منقولون** منها إلى دار … |
| المفعول لأجله | +0.40 | 0.39 | 0.23 | 2 of 2 | … **اتهاما** لعقله وتتبعا على … / … المرجع وأراق دموعهم **خوف** المحشر فهم بين … |
| مفعول به ثان | +0.35 | 4.34 | 3.62 | 2 of 2 | … عود نفسك **الصبر** على الجليس السوء … / … قلب من قاساكم **أعاليل** بأضاليل … |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| فعل مضارع | -1.61 | 62.02 | 80.22 | 2 of 2 | … **وسأقرب** ذلك عندك ببعض … / … والهمج فهم ليس **يعبرون** إلا بها وليس … |
| اسم مجرور | -1.51 | 61.5 | 77.28 | 2 of 2 | … الهر أقوى من **الهرة** في كل الحالات … / … وقد أجمعوا على **أن** الأفعى إذا هرمت … |
| اسم حرف ناسخ | -1.25 | 16.05 | 22.7 | 2 of 2 | … لا نشك أن **الهر** أقوى من الهرة … / … أجمعوا على أن **الأفعى** إذا هرمت فلم … |
| معطوف | -0.91 | 38.26 | 53.33 | 2 of 2 | … فحدثت بينهما بغضاء **ومطالبة** حدثت للهرة شجاعة … / … تنازع بين الأعراب **والأعراب** ناس إنما وضعوا … |
| ظرف مكان | -0.77 | 8.27 | 10.53 | 2 of 2 | … وسأقرب ذلك **عندك** ببعض ما تعرفه … / … ولا تنازع **بين** الأعراب والأعراب ناس … |
| توكيد | -0.71 | 3.91 | 5.49 | 2 of 2 | … الفحل إلا الجرذ **فإنه** إذا خصي أحدث … / … الفاصل الذي أنكرتموه **لأن** أحدا لا يموت … |
| ظرف زمان | -0.66 | 10.39 | 12.48 | 2 of 2 | … إلا الجرذ فإنه **إذا** خصي أحدث له … / … على أن الأفعى **إذا** هرمت فلم تطعم … |
| نائب فاعل | -0.53 | 6.11 | 7.45 | 2 of 2 | … سفدها فحدثت بينهما **بغضاء** ومطالبة حدثت للهرة … / … عندكم ويسهل بها **المدخل** … |
| مبتدأ | -0.50 | 36.8 | 40.84 | 2 of 2 | … للهرة شجاعة وللهر **ضعف** … / … السباع والأحناش والهمج **فهم** ليس يعبرون إلا … |
| فاعل: ضمير مستتر | -0.48 | 106.36 | 112.78 | 2 of 2 | … **وسأقرب** ذلك عندك ببعض … / … أن الأفعى إذا **هرمت** فلم تطعم ولم … |

### Constructions (two neighbours; what a word is linked to)

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| بدل + مضاف إليه | +1.72 | 8.9 | 2.81 | 2 of 2 | … على عبد الملك **بن** **مروان** فقال له … / … البصرة واليا لمعاوية **بن** **أبي** سفيان وضم إليه … |
| منادى + مضاف إليه | +1.66 | 1.93 | 0.24 | 2 of 2 | … يا **معشر** **عدوان** إن الخير ألوف … / … هأنذا يا **أمير** **المؤمنين** لا أملك إلا … |
| فاعل + فاعل | +1.52 | 7.84 | 3.08 | 2 of 2 | … دخل **الهيثم** **بن** الأسود بن العريان … / … فقام **الأحنف** **بن** قيس فقال … |
| متعلق بـ«فعل أمر» | +1.44 | 5.83 | 1.8 | 2 of 2 | … اللهم **اغفر** **له** وأرحنا منه … / … لا زوال لها **فانتقلوا** **منها** بخير ما يحضركم … |
| مضاف إليه + فعل ماض | +1.42 | 17.03 | 11.1 | 2 of 2 | … بن الأسود بن **العريان** **وكان** خطيبا شاعرا على … / … إلا نفسي وابن **أخي** **فأمرنا** بأمرك فوالله لنمضين … |
| فعل أمر + مفعول به | +1.33 | 3.38 | 0.92 | 2 of 2 | … اللهم **قني** **عثرات** الكرام … / … **فاستأنفوا** **أموركم** وأرعوا على أنفسكم … |
| فعل ماض + فاعل | +1.24 | 52.42 | 31.26 | 2 of 2 | … **ومر** **المسيح** ع بقوم يبكون … / … كيت وكيت فإذا **جاء** **القتال** قلتم حيدي حياد … |
| فاعل + جار ومجرور | +1.23 | 7.32 | 3.98 | 2 of 2 | … أقبل علي **فلان** **باللحظ** واللفظ وما الكلام … / … ملة إبراهيم صلى **الله** **عليه** وسلم وأحسن السنن … |
| فاعل + مفعول به | +1.19 | 3.72 | 1.87 | 2 of 2 | … رائد الغضب فأخزى **الله** **عقلا** يأتيك بالغضب … / … قدم **زياد** **البصرة** واليا لمعاوية بن … |
| فعل أمر + جار ومجرور | +1.16 | 2.54 | 0.8 | 2 of 2 | … اللهم **اغفر** **له** وأرحنا منه … / … لا زوال لها **فانتقلوا** **منها** بخير ما يحضركم … |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree | examples |
|---|---|---|---|---|---|
| متعلق بـ«فعل مضارع» | -1.50 | 38.85 | 54.83 | 2 of 2 | … **وسأقرب** ذلك **عندك** ببعض ما تعرفه … / … والهمج فهم ليس **يعبرون** إلا **بها** وليس يعرفون سواها … |
| متعلق بـ«محذوف صفة» | -1.27 | 8.43 | 12.59 | 2 of 2 | … وأحدث علم الجرذان **بحال** الخصاء لها جبنا … / … ويفلق إنسان بطيخة **في** أدنى الدار فلا … |
| معطوف على «مضاف إليه» | -1.02 | 4.79 | 8.15 | 2 of 2 | … قدمناه على جميع **البهائم** **والسباع** وإنما نقدمه على … / … بيوتهم وأبنيتهم وسط **السباع** **والأحناش** والهمج فهم ليس … |
| توكيد + اسم حرف ناسخ | -1.02 | 1.21 | 2.65 | 2 of 2 | … كل باب طرفا **لأن** **إخراجك** من باب إلى … / … الفاصل الذي أنكرتموه **لأن** **أحدا** لا يموت من … |
| فعل مضارع + فعل مضارع | -0.98 | 2.15 | 4.09 | 2 of 2 | … ذلك أن الجرذ **يخصى** **ويرمى** به في أنابير … / … مخافة أن **يكون** **يريغ** بإكرامه سوءا لحسن … |
| اسم حرف ناسخ + فعل مضارع | -0.96 | 0.83 | 1.92 | 2 of 2 | … ومثل ذلك أن **الجرذ** **يخصى** ويرمى به في … / … أن **رجلا** **يضرب** الحية من دواهي … |
| صفة + فعل مضارع | -0.95 | 1.98 | 3.46 | 2 of 2 | … والأسد **الذي** **يعتريه** الضعف في الماء … / … أن نكز الحية **التي** **يصفه** الشعراء بأن المنكوز … |
| اسم مجرور + مضاف إليه | -0.94 | 23.64 | 29.09 | 2 of 2 | … من الهرة في **كل** **الحالات** حتى إذا سفدها … / … العجين يكون في **أقصى** **الدار** ويفلق إنسان بطيخة … |
| جار ومجرور + فعل مضارع | -0.90 | 5.04 | 7.17 | 2 of 2 | … أن كان الفرس **عليه** **تقاتل** الأنبياء وأتباع الأنبياء … / … به ولا تعض **بفيها** **فيبلغ** النكز لها ما … |
| فعل مضارع + جار ومجرور | -0.89 | 15.54 | 19.63 | 2 of 2 | … أن الجرذ يخصى **ويرمى** **به** في أنابير التجار … / … فمها دم أنها **تنكز** **بأنفها** … |

### Vocabulary (nouns, verbs, adjectives)

**Used more by al-Bayān wa-l-tabyīn**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree |
|---|---|---|---|---|
| عبد | +1.85 | 9.65 | 2.22 | 2 of 2 |
| حسن | +1.65 | 5.57 | 1.65 | 2 of 2 |
| أمير | +1.41 | 2.64 | 0.3 | 2 of 2 |
| مؤمن | +1.38 | 2.03 | 0.21 | 2 of 2 |
| قال | +1.35 | 95.83 | 54.37 | 2 of 2 |
| خطب | +1.25 | 1.5 | 0.08 | 2 of 2 |
| كلام | +1.20 | 5.44 | 1.68 | 2 of 2 |
| رحم | +1.19 | 2.3 | 0.56 | 2 of 2 |
| أب | +1.12 | 9.09 | 4.36 | 2 of 2 |
| خطبة | +1.10 | 1.86 | 0.09 | 2 of 2 |

**Used more by al-Ḥayawān**

| feature | d | al-Bayān wa-l-tabyīn | al-Ḥayawān | agree |
|---|---|---|---|---|
| زعم | -1.21 | 0.86 | 4.18 | 2 of 2 |
| ليس | -1.13 | 3.59 | 6.57 | 2 of 2 |
| جنس | -1.09 | 0.12 | 1.76 | 2 of 2 |
| موضع | -1.06 | 1.17 | 2.99 | 2 of 2 |
| شيء | -1.02 | 4.02 | 7.16 | 2 of 2 |
| إنسان | -1.00 | 0.5 | 2.31 | 2 of 2 |
| حيوان | -1.00 | 0.14 | 1.7 | 2 of 2 |
| سبع | -0.97 | 0.2 | 1.68 | 2 of 2 |
| جميع | -0.92 | 1.2 | 3.06 | 2 of 2 |
| بدن | -0.89 | 0.17 | 1.12 | 2 of 2 |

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

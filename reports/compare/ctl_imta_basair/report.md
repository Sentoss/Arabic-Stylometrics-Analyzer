# al-Imtāʿ wa-l-muʾānasa vs al-Baṣāʾir wa-l-dhakhāʾir

> **Made again on 30 Dec 2026** with version 0.5.0, which counts five kinds of features in place of seven. With version 0.4.0 the figure was 84.2%. **A control:** both works are by al-Tawḥīdī. It shows how far two works by one author can differ.

Made with the program itself (القائف 0.5.0, «مقارنة»). 53 passages of al-Imtāʿ wa-l-muʾānasa (al-Imtāʿ wa-l-muʾānasa) and 144 of al-Baṣāʾir wa-l-dhakhāʾir (al-Baṣāʾir wa-l-dhakhāʾir), about 2,000 words each; 412,815 words in all. Isnāds and quotations count as the author's words; verse is left out.

| book | OpenITI file | words |
|---|---|---|
| al-Imtāʿ wa-l-muʾānasa | `0414AbuHayyanTawhidi.Imtac.Shamela0010521-ara1.mARkdown` | 108,035 |
| al-Baṣāʾir wa-l-dhakhāʾir | `0414AbuHayyanTawhidi.Basair.JK009288-ara1` | 304,780 |

## 1. Can the program tell them apart?

Hidden in turn: each of 5 consecutive parts of both works. Share of passages given to the right side, both sides weighing the same (guessing gives 50%). The program reports the last row, by logistic regression.

| features | logistic regression | Cosine Delta |
|---|---|---|
| Particles and pronouns | 80.6% | 77.3% |
| Awzān | 77.1% | 79.9% |
| Syntactic functions (of words and attached pronouns) | 81.0% | 78.8% |
| Constructions (two neighbours; what a word is linked to) | 81.3% | 76.8% |
| Vocabulary (nouns, verbs, adjectives) | 83.8% | 78.0% |
| all five | 82.6% | 80.4% |

All features, logistic regression:

| hidden | side | passages right | verdict |
|---|---|---|---|
| part 1 | al-Baṣāʾir wa-l-dhakhāʾir | 28/29 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 1 | al-Imtāʿ wa-l-muʾānasa | 10/11 | al-Imtāʿ wa-l-muʾānasa |
| part 2 | al-Baṣāʾir wa-l-dhakhāʾir | 29/29 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 2 | al-Imtāʿ wa-l-muʾānasa | 9/11 | al-Imtāʿ wa-l-muʾānasa |
| part 3 | al-Baṣāʾir wa-l-dhakhāʾir | 29/29 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 3 | al-Imtāʿ wa-l-muʾānasa | 5/10 | al-Imtāʿ wa-l-muʾānasa |
| part 4 | al-Baṣāʾir wa-l-dhakhāʾir | 26/29 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 4 | al-Imtāʿ wa-l-muʾānasa | 5/11 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 5 | al-Baṣāʾir wa-l-dhakhāʾir | 28/28 | al-Baṣāʾir wa-l-dhakhāʾir |
| part 5 | al-Imtāʿ wa-l-muʾānasa | 7/10 | al-Imtāʿ wa-l-muʾānasa |

## 2. Is each side consistent?

Mean cosine distance between the halves (all features): 0.534 within a side, 1.723 between the sides.

| | side | nearer its own side? |
|---|---|---|
| al-Baṣāʾir wa-l-dhakhāʾir, first half | al-Baṣāʾir wa-l-dhakhāʾir | yes |
| al-Baṣāʾir wa-l-dhakhāʾir, second half | al-Baṣāʾir wa-l-dhakhāʾir | yes |
| al-Imtāʿ wa-l-muʾānasa, first half | al-Imtāʿ wa-l-muʾānasa | yes |
| al-Imtāʿ wa-l-muʾānasa, second half | al-Imtāʿ wa-l-muʾānasa | yes |

## 3. What separates them?

d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. Agree: how many of the leading side's halves lean the same way. The ten that separate most are shown, of those that recur in at least five passages. Every feature measured is in `tables.csv`.

> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern prose. It has not been measured on Classical prose. Check each one against its examples.

### Particles and pronouns

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree |
|---|---|---|---|---|
| هذا | +1.39 | 20.34 | 11.39 | 2 of 2 |
| «و» المتصلة بأول الكلمة | +1.19 | 186.98 | 159.75 | 2 of 2 |
| ذلك | +0.99 | 8.0 | 5.14 | 2 of 2 |
| الذي | +0.78 | 6.21 | 4.26 | 2 of 2 |
| حينئذ | +0.72 | 0.18 | 0.02 | 2 of 2 |
| الواو منفصلة | +0.64 | 0.31 | 0.09 | 2 of 2 |
| أن | +0.59 | 19.02 | 15.86 | 2 of 2 |
| بل | +0.56 | 0.84 | 0.47 | 2 of 2 |
| الضمير المتصل «ـهم» | +0.53 | 12.58 | 9.47 | 2 of 2 |
| إما | +0.50 | 0.7 | 0.32 | 2 of 2 |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree |
|---|---|---|---|---|
| الضمير المتصل «ـك» | -0.91 | 26.74 | 39.28 | 2 of 2 |
| أي | -0.85 | 1.15 | 3.3 | 2 of 2 |
| «ف» المتصلة بأول الكلمة | -0.82 | 41.45 | 55.26 | 2 of 2 |
| إيا | -0.69 | 0.23 | 0.68 | 2 of 2 |
| إن | -0.65 | 12.5 | 15.6 | 2 of 2 |
| يا | -0.64 | 2.26 | 4.29 | 2 of 2 |
| كأن | -0.63 | 0.97 | 2.9 | 2 of 2 |
| لم | -0.62 | 5.65 | 7.32 | 2 of 2 |
| عن | -0.61 | 8.4 | 10.54 | 2 of 2 |
| أنت | -0.56 | 1.37 | 2.28 | 2 of 2 |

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

### Syntactic functions (of words and attached pronouns)

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| صفة | +1.70 | 33.15 | 20.31 | 2 of 2 | … فالحظ عرض اللغات **الذي** هو بين أشدها … / … ذكر أن المسموع **الواحد** إنما هو بالحس … |
| اسم مجرور | +1.62 | 69.26 | 55.67 | 2 of 2 | … وتعسرا وتعوصا وإلى **ما** بعدها مما هو … / … وسأل مرة عن **المغني** إذا راسله آخر … |
| معطوف | +1.55 | 60.5 | 36.38 | 2 of 2 | … تجحد في أبنيتها **وإذا** شئت أن تعرف … / … أن يكون ألذ **وأطيب** وأحلى وأعذب … |
| توكيد | +0.83 | 5.97 | 4.24 | 2 of 2 | … تنتهي إلى العربية **فإنك** تحكم بأن المبدأ … / … بحس أو أكثر **وكماأن** الحس إذا كان … |
| بدل | +0.82 | 10.32 | 8.11 | 2 of 2 | … سكان شاه أي **ملك** الكلاب … / … في جواب هذه **المطالب** ما يمنع من … |
| جار ومجرور | +0.71 | 96.35 | 89.03 | 2 of 2 | … التي لا تجحد **في** أبنيتها وإذا شئت … / … الواحد إنما هو **بالحس** الواحد … |
| اسم حرف ناسخ | +0.65 | 20.69 | 17.39 | 2 of 2 | … فإنك تحكم بأن **المبدأ** الذي أشرنا إليه … / … أن **أبا** سليمان قال في … |
| ظرف مكان | +0.58 | 9.34 | 7.95 | 2 of 2 | … اللغات الذي هو **بين** أشدها تلابسا وتداخلا … / … بالرسم وتفصيلا بالحد **ومع** ذلك يشتاق إلى … |
| اسم فعل ناسخ | +0.53 | 9.19 | 7.71 | 2 of 2 | … ولهذا كان **كسرى** يسمي ملك العرب … / … وربما كان **الحس** الواحد أيضا غليظا … |
| فعل مضارع | +0.44 | 69.7 | 65.45 | 2 of 2 | … والمساواة التي لا **تجحد** في أبنيتها وإذا … / … راسله آخر لم **يجب** أن يكون ألذ … |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| فعل ماض | -1.27 | 107.24 | 131.57 | 2 of 2 | … **قتل** الحجاج ابن الزبير … / … قصر متنها فإن **صادف** هذا من الراوية … |
| فاعل: اسم ظاهر | -1.26 | 32.38 | 46.84 | 2 of 2 | … قتل **الحجاج** ابن الزبير وصلبه … / … متنها فإن صادف **هذا** من الراوية لسانا … |
| مفعول به | -1.01 | 58.8 | 68.79 | 2 of 2 | … قتل الحجاج **ابن** الزبير وصلبه على … / … هذا من الراوية **لسانا** ذليقا ووجها طليقا … |
| مفعول به ثان | -0.92 | 2.55 | 4.0 | 2 of 2 | … كنت ما علمتك **صواما** قواماص … / … أجعل العوض منه **النزوع** منه … |
| فعل أمر | -0.84 | 5.71 | 8.8 | 2 of 2 | … **أروني** سبتي فأخذ نعليه … / … **انزلي** ولك الأمان … |
| مفعول به أول | -0.84 | 1.42 | 2.35 | 2 of 2 | … فلما خرج رأى **عل** باب الدرا نفرا … / … **والثاني** يقول … |
| فاعل: ضمير متصل | -0.81 | 27.68 | 34.07 | 2 of 2 | … أما والله لقد **نهيتك** عن هذا وكنت … / … بن حرب التميمي **شاهدته** سنة ست وخمسين … |
| فاعل: ضمير مستتر | -0.79 | 108.46 | 117.62 | 2 of 2 | … الحجاج ابن الزبير **وصلبه** على عقبة فجعلت … / … وهذا القائل **كان** يعرف بأبي فرعون … |
| منادى | -0.65 | 1.63 | 2.69 | 2 of 2 | … السلام عليك **أبا** خبيب أما والله … / … يا **أمير** المؤمنين حيرتني عارفتك … |
| المفعول لأجله | -0.38 | 0.42 | 0.63 | 2 of 2 | … ليبول فيتسمح بالتراب **مخافة** أن تقوم الساعة … / … وروده ثم ملأني **سرورا** بما رأيت فيه … |

### Constructions (two neighbours; what a word is linked to)

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| اسم مجرور + صفة | +1.50 | 5.63 | 2.89 | 2 of 2 | … ممن يرجع إلى **فضل** **واسع** وعلم جامع وعقل … / … أخص بالنفس من **الإحساسات** **الباقية** لأنهما خادما النفس … |
| اسم مجرور + بدل | +1.48 | 3.58 | 1.6 | 2 of 2 | … وكلاما كثيرا من **هذا** **الصوب** أرفع قدره عن … / … يرون له في **هذه** **العصبة** قدما … |
| معطوف على «اسم مجرور» | +1.40 | 7.74 | 4.08 | 2 of 2 | … أشرنا إليه في **العوائص** **والأغماض** … / … إنالته للذة على **التمام** **والوفاء** فإذا ثني المسموع … |
| معطوف على «جار ومجرور» | +1.36 | 7.46 | 3.9 | 2 of 2 | … وهذا **لشدة** شبههم بالكلاب **وجرائها** والذئاب وأطلائها وكلاما … / … ما لم يسمع **بحس** أو **أكثر** وكماأن الحس إذا … |
| بدل من «اسم مجرور» | +1.36 | 3.21 | 1.57 | 2 of 2 | … وهذا المعنى على **هذا** **النظم** قد عدمه أصحاب … / … يرون له في **هذه** **العصبة** قدما … |
| صفة + معطوف | +1.25 | 6.03 | 2.38 | 2 of 2 | … يرجع إلى فضل **واسع** **وعلم** جامع وعقل سديد … / … المهيأة وتحركت بالمناسبات **التامة** **والأشكال** المتفقة أيضا حدث … |
| معطوف على «معطوف» | +1.23 | 22.18 | 10.62 | 2 of 2 | … **وترادفا** **وتعاظلا** وتعسرا وتعوصا وإلى … / … الذي يشعر بالعقل **وطلوعه** **وانكشافه** وانجلائه … |
| نعت لـ«اسم مجرور» | +1.22 | 5.83 | 3.05 | 2 of 2 | … ممن يرجع إلى **فضل** **واسع** وعلم جامع وعقل … / … أخص بالنفس من **الإحساسات** **الباقية** لأنهما خادما النفس … |
| اسم مجرور + معطوف | +1.15 | 7.24 | 4.34 | 2 of 2 | … أشرنا إليه في **العوائص** **والأغماض** … / … إنالته للذة على **التمام** **والوفاء** فإذا ثني المسموع … |
| معطوف + معطوف | +1.13 | 15.19 | 6.58 | 2 of 2 | … **وترادفا** **وتعاظلا** وتعسرا وتعوصا وإلى … / … أن يكون ألذ **وأطيب** **وأحلى** وأعذب … |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree | examples |
|---|---|---|---|---|---|
| فعل ماض + فاعل | -1.29 | 25.95 | 42.98 | 2 of 2 | … **قتل** **الحجاج** ابن الزبير وصلبه … / … قصر متنها فإن **صادف** **هذا** من الراوية لسانا … |
| فعل مضارع + فعل ماض | -1.16 | 1.5 | 3.31 | 2 of 2 | … ما عميت أن **تأتيه** **فأبت** … / … ما أدري كيف **أشكرك** **قال** … |
| خبر + فعل ماض | -1.08 | 1.4 | 3.23 | 2 of 2 | … **الوافر** **غدا** ناعيك حين غدا … / … وهذا **القائل** **كان** يعرف بأبي فرعون … |
| مضاف إليه + فعل ماض | -1.03 | 10.0 | 14.67 | 2 of 2 | … قتل الحجاج ابن **الزبير** **وصلبه** على عقبة فجعلت … / … الحق في أيدي **جماعة** **فطولب** به تشابهت في … |
| فاعل + مضاف إليه | -1.03 | 7.77 | 13.3 | 2 of 2 | … حتى مر به **عبد** **الله** بن عمر فوقف … / … قال أمية **بن** **أبي** الصلت في ابن … |
| فاعل + فعل ماض | -1.00 | 4.19 | 6.56 | 2 of 2 | … فإذا صلح **القلب** **صلحت** الجوارح وإذا فسد … / … أتاني **كتابك** **فطامن** من قلبي وطرفي … |
| اسم مجرور + فعل ماض | -0.99 | 5.93 | 8.92 | 2 of 2 | … الزبير وصلبه على **عقبة** **فجعلت** قريش تمر به … / … رأيت كتابا على **وجازته** **أحاط** بما أحاط به … |
| مفعول به + مضاف إليه | -0.91 | 6.26 | 8.48 | 2 of 2 | … قتل الحجاج **ابن** **الزبير** وصلبه على عقبة … / … المصيب فيكشف عنك **حيرة** **كل** ريب … |
| مبتدأ + فعل ماض | -0.87 | 3.15 | 4.74 | 2 of 2 | … خير كثير قد **والله** **رأيناهم** يتقاربون في العافية … / … أدري ما يقولون **من** **أكل** من هريستي ساعة … |
| فعل ماض + جار ومجرور | -0.85 | 23.95 | 29.32 | 2 of 2 | … به والناس حتى **مر** **به** عبد الله بن … / … تطيب فمي ببصلة **فأعطاها** **بصلة** وقال لها … |

### Vocabulary (nouns, verbs, adjectives)

**Used more by al-Imtāʿ wa-l-muʾānasa**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree |
|---|---|---|---|---|
| جواب | +1.18 | 1.91 | 0.45 | 2 of 2 |
| إنسان | +1.13 | 3.47 | 1.0 | 2 of 2 |
| كل | +1.06 | 8.63 | 5.26 | 2 of 2 |
| وزير | +1.05 | 1.56 | 0.31 | 2 of 2 |
| عادة | +0.97 | 1.14 | 0.37 | 2 of 2 |
| عنى | +0.85 | 1.77 | 0.81 | 2 of 2 |
| حكمة | +0.85 | 1.38 | 0.59 | 2 of 2 |
| شيء | +0.84 | 6.55 | 4.24 | 2 of 2 |
| حديث | +0.84 | 2.12 | 1.02 | 2 of 2 |
| عقل | +0.82 | 4.69 | 2.03 | 2 of 2 |

**Used more by al-Baṣāʾir wa-l-dhakhāʾir**

| feature | d | al-Imtāʿ wa-l-muʾānasa | al-Baṣāʾir wa-l-dhakhāʾir | agree |
|---|---|---|---|---|
| طويل | -1.12 | 0.5 | 2.22 | 2 of 2 |
| أعرابي | -1.05 | 0.84 | 3.93 | 2 of 2 |
| قال | -1.04 | 49.24 | 74.14 | 2 of 2 |
| رجل | -0.93 | 3.98 | 7.65 | 2 of 2 |
| كامل | -0.89 | 0.22 | 1.1 | 2 of 2 |
| تعالى | -0.87 | 0.87 | 2.56 | 2 of 2 |
| وافر | -0.80 | 0.07 | 0.68 | 2 of 2 |
| دهر | -0.78 | 0.36 | 1.13 | 2 of 2 |
| رأى | -0.75 | 4.38 | 6.41 | 2 of 2 |
| مؤمن | -0.68 | 0.65 | 1.93 | 2 of 2 |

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

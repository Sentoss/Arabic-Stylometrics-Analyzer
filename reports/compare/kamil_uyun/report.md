# al-Kāmil (al-Mubarrad) vs ʿUyūn al-akhbār (Ibn Qutayba)

> **Made again on 30 Dec 2026** with version 0.5.0, which counts five kinds of features in place of seven. With version 0.4.0 the figure was 98.8%. **This does not show that the authors differ:** two works by one author can be told apart nearly as well, al-Bayān from al-Ḥayawān 92.1% (`ctl_bayan_hayawan`), al-Imtāʿ from al-Baṣāʾir 82.6% (`ctl_imta_basair`).

Made with the program itself (القائف 0.5.0, «مقارنة»). 70 passages of al-Kāmil (al-Mubarrad) (al-Kāmil fī l-lugha wa-l-adab) and 86 of ʿUyūn al-akhbār (Ibn Qutayba) (ʿUyūn al-akhbār), about 2,000 words each; 316,999 words in all. Isnāds and quotations count as the author's words; verse is left out.

| book | OpenITI file | words |
|---|---|---|
| al-Kāmil fī l-lugha wa-l-adab | `0285IbnYazidMubarrad.KamilFiLugha.Shamela0008505-ara1` | 142,606 |
| ʿUyūn al-akhbār | `0276IbnQutaybaDinawari.CuyunAkhbar.Shamela0023790-ara1` | 174,394 |

## 1. Can the program tell them apart?

Hidden in turn: each of 5 consecutive parts of both works. Share of passages given to the right side, both sides weighing the same (guessing gives 50%). The program reports the last row, by logistic regression.

| features | logistic regression | Cosine Delta |
|---|---|---|
| Particles and pronouns | 95.5% | 92.1% |
| Awzān | 96.8% | 93.8% |
| Syntactic functions (of words and attached pronouns) | 81.4% | 76.7% |
| Constructions (two neighbours; what a word is linked to) | 86.6% | 84.3% |
| Vocabulary (nouns, verbs, adjectives) | 97.3% | 96.6% |
| all five | 99.3% | 95.5% |

All features, logistic regression:

| hidden | side | passages right | verdict |
|---|---|---|---|
| part 1 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 1 | ʿUyūn al-akhbār (Ibn Qutayba) | 18/18 | ʿUyūn al-akhbār (Ibn Qutayba) |
| part 2 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 2 | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| part 3 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 3 | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| part 4 | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| part 4 | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| part 5 | al-Kāmil (al-Mubarrad) | 13/14 | al-Kāmil (al-Mubarrad) |
| part 5 | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |

## 2. Is each side consistent?

Mean cosine distance between the halves (all features): 0.629 within a side, 1.682 between the sides.

| | side | nearer its own side? |
|---|---|---|
| al-Kāmil fī l-lugha wa-l-adab, first half | al-Kāmil (al-Mubarrad) | yes |
| al-Kāmil fī l-lugha wa-l-adab, second half | al-Kāmil (al-Mubarrad) | yes |
| ʿUyūn al-akhbār, first half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |
| ʿUyūn al-akhbār, second half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |

## 3. What separates them?

d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. Agree: how many of the leading side's halves lean the same way. The ten that separate most are shown, of those that recur in at least five passages. Every feature measured is in `tables.csv`.

> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern prose. It has not been measured on Classical prose. Check each one against its examples.

### Particles and pronouns

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| هذا | +2.02 | 15.15 | 7.05 | 2 of 2 |
| إنما | +1.82 | 5.04 | 1.46 | 2 of 2 |
| كما | +1.46 | 3.55 | 0.98 | 2 of 2 |
| أي | +1.41 | 4.42 | 1.27 | 2 of 2 |
| هو | +1.39 | 9.07 | 4.91 | 2 of 2 |
| ذلك | +1.12 | 10.93 | 6.63 | 2 of 2 |
| «ك» المتصلة بأول الكلمة | +0.98 | 4.48 | 2.27 | 2 of 2 |
| هنا | +0.96 | 0.43 | 0.04 | 2 of 2 |
| أما | +0.78 | 3.25 | 1.93 | 2 of 2 |
| أن | +0.75 | 20.85 | 17.15 | 2 of 2 |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| عن | -1.74 | 8.41 | 21.87 | 2 of 2 |
| لا | -1.61 | 12.23 | 22.12 | 2 of 2 |
| «ب» المتصلة بأول الكلمة | -1.02 | 20.81 | 26.08 | 2 of 2 |
| إن | -1.01 | 13.82 | 19.17 | 2 of 2 |
| الضمير المتصل «ـنا» | -0.96 | 6.65 | 11.66 | 2 of 2 |
| هل | -0.82 | 0.21 | 0.9 | 2 of 2 |
| الضمير المتصل «ـك» | -0.67 | 29.19 | 41.59 | 2 of 2 |
| ما | -0.63 | 15.6 | 18.89 | 2 of 2 |
| إلا | -0.62 | 4.07 | 5.51 | 2 of 2 |
| أنا | -0.60 | 1.51 | 2.5 | 2 of 2 |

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

### Syntactic functions (of words and attached pronouns)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| خبر | +1.26 | 27.11 | 17.85 | 2 of 2 | … السمع في الأصل **مصدر** … / … هاهنا **رجلان** كلاهما إليك بغيض … |
| بدل | +1.25 | 12.99 | 8.61 | 2 of 2 | … بدئه أي وهذه **الحالة** والنصب على وجهين … / … الحنفية عبد الله **بن** الزبير فقال معاوية … |
| مبتدأ | +1.20 | 45.62 | 32.95 | 2 of 2 | … شحاج إنما **هو** استعارة في شدة … / … هاهنا رجلان **كلاهما** إليك بغيض … |
| اسم حرف ناسخ | +0.46 | 18.29 | 16.27 | 2 of 2 | … لأن **السمع** في الأصل مصدر … / … مغلوبا فحدثت أن **قيسا** ليم في ذلك … |
| توكيد | +0.45 | 3.52 | 2.81 | 2 of 2 | … في قول سيبويه **لأن** معناه رجع ناقضا … / … وإنما توجع لخالاته **لأنهن** كن إماء … |
| خبر فعل ناسخ | +0.41 | 5.49 | 4.72 | 2 of 2 | … أحدهما أن يكون **مفعولا** كقولك … / … وكان قيس **سناطا** فكانت الأنصار تقول … |
| صفة | +0.38 | 18.22 | 16.15 | 2 of 2 | … على بدئه والوجه **الآخر** أن يكون حالا … / … الماء كل شيء **حي** وقيل لرجل من … |
| مفعول مطلق | +0.38 | 2.45 | 1.94 | 2 of 2 | … فرق وحذر يحذر **حذرا** فهو حذر وبطر … / … يا **سبحان** الله … |
| حال | +0.35 | 4.26 | 3.6 | 2 of 2 | … أي مشافهة وبايعته **يدا** بيد أي نقدا … / … فنالت ثندوته فأطرق **مغلوبا** فحدثت أن قيسا … |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| اسم مجرور | -0.75 | 57.82 | 63.4 | 2 of 2 | … ومن **أحسن** ما قيل في … / … وعن **أنس** قال قال رسول … |
| فعل أمر | -0.71 | 7.11 | 10.06 | 2 of 2 | … **احرص** على الموت توهب … / … **شمي** عوارضها وانظري إلى … |
| مفعول به | -0.64 | 67.89 | 74.33 | 2 of 2 | … **كم** كنتم يوم الهباءة … / … شمي **عوارضها** وانظري إلى عقبها … |
| ظرف مكان | -0.59 | 6.89 | 8.4 | 2 of 2 | … النصر **مع** الصبر … / … قبضها أمره يقسمها **بين** جلسائه … |
| فاعل: اسم ظاهر | -0.50 | 51.17 | 57.2 | 2 of 2 | … وقال **عمر** بن الخطاب لبني … / … أنس قال قال **رسول** الله صلى الله … |
| منادى | -0.30 | 2.66 | 3.24 | 2 of 2 | … يا **أهل** الإسلام إن الصبر … / … يا **رسول** الله المرأة منا … |
| مستثنى | -0.30 | 0.29 | 0.47 | 2 of 2 | … للنساء منه حظ **إلا** أن يقعد بين … / … لا سر لكم **إلا** في ثلاثة مواضع … |
| جار ومجرور | -0.29 | 80.49 | 83.81 | 1 of 2 | … عمر بن الخطاب **لبني** عبس … / … الله صلى الله **عليه** وسلم وأم سليم … |
| معطوف | -0.27 | 25.03 | 28.27 | 2 of 2 | … منهم عددا ولا **مالا** … / … قد تزوج أمته **وامرأة** عبده … |
| مضاف إليه | -0.25 | 156.39 | 161.03 | 2 of 2 | … وقال عمر بن **الخطاب** لبني عبس … / … قال قال رسول **الله** صلى الله عليه … |

### Constructions (two neighbours; what a word is linked to)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| بدل من «مضاف إليه» | +1.49 | 7.76 | 2.15 | 2 of 2 | … ويجوز في غير **هذا** **الموضع** أن تقع إما … / … إلى قيس بن **سعد** **بن** عبادة يعلمه فدخل … |
| مبتدأ + خبر | +1.44 | 19.89 | 12.1 | 2 of 2 | … شحاج إنما **هو** **استعارة** في شدة الصوت … / … من **هو** **أقرب** إلينا على حال … |
| مضاف إليه + مبتدأ | +1.28 | 6.64 | 3.76 | 2 of 2 | … استعارة في شدة **الصوت** **وأصله** للبغل والعرب تستعير … / … لرجل من بني **هاشم** **وهو** جعفر بن محمد … |
| خبر + خبر | +1.16 | 1.04 | 0.27 | 2 of 2 | … بني هاشم وهو **جعفر** **بن** محمد بن علي … / … كلهم شاعر وهم **سعيد** **بن** عبد الحمن بن … |
| مضاف إليه + بدل | +1.15 | 6.31 | 3.22 | 2 of 2 | … ويجوز في غير **هذا** **الموضع** أن تقع إما … / … بن الحنفية عبد **الله** **بن** الزبير فقال معاوية … |
| خبر + صفة | +1.15 | 2.74 | 1.17 | 2 of 2 | … **ضيق** **شديد** الضيق … / … المهيرات مهيرة وهي **الحرة** **الممهورة** و مفعول يخرج … |
| خبر + فعل ماض | +1.13 | 3.33 | 1.63 | 2 of 2 | … ساج أي **ساكن** **قال** الله عز وجل … / … ابن السكة وهي **أمه** **وكانت** سوداء حبشية وكان … |
| توكيد + اسم حرف ناسخ | +1.12 | 2.1 | 0.77 | 2 of 2 | … رسول صاحب الثغر **فإن** **إبطاء** ساعة يفسد تدبير … / … بلال عند جرير **أن** **جريرا** في أول دخوله … |
| مبتدأ + مبتدأ | +1.02 | 2.03 | 0.87 | 2 of 2 | … وعوده على بدئه **أي** **وهذه** الحالة والنصب على … / … **من** **هو** أقرب إلينا على … |
| خبر + فعل مضارع | +1.00 | 2.28 | 0.89 | 2 of 2 | … الشعر عيب وهو **الذي** **يسميه** النحويون العطف على … / … **سبلتان** **وتقول** العرب … |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| متعلق بـ«حرف لا محل له» | -1.14 | 1.94 | 5.27 | 2 of 2 | … **إذا** استمكن عدوي من ظهري **فلا** يبق … / … وكيف لا **أعجب** **بهن** وهن يأتين بمثلك … |
| متعلق بـ«اسم مجرور» | -0.95 | 1.35 | 2.8 | 2 of 2 | … والترك للاستعانة في **ضرب** الكرة **بسوط** والتأثير في الأرض … / … وعن **الحسن** عن سمرة **عن** النبي صلى الله … |
| متعلق بـ«معطوف» | -0.89 | 1.61 | 3.68 | 2 of 2 | … وكفه إلى صدره **وإلقاؤه** **ببصره** إلى معلم الرمي … / … **والحسب** **على** ما قد علمته … |
| جملة معطوفة على «فعل مضارع» | -0.82 | 3.51 | 5.96 | 2 of 2 | … حملوا علينا صدقوا **ونحمل** عليهم **فنكذب** ويحملون علينا فلا … / … خير نسائكم التي **تدخل** قيسا **وتخرج** ميسا وتملأ بيتها … |
| جار ومجرور + مفعول به | -0.74 | 5.02 | 7.15 | 2 of 2 | … على الموت توهب **لك** **الحياة** … / … الله قد رفع **بالإسلام** **الخسيسة** وأتم النقيصة وأكرم … |
| متعلق بـ«فعل أمر» | -0.74 | 4.6 | 7.28 | 2 of 2 | … **احرص** **على** الموت توهب لك … / … شمي عوارضها **وانظري** **إلى** عقبها … |
| ظرف مكان + مضاف إليه | -0.72 | 4.47 | 6.11 | 2 of 2 | … النصر **مع** **الصبر** … / … قبضها أمره يقسمها **بين** **جلسائه** … |
| فعل أمر + مفعول به | -0.71 | 1.92 | 3.46 | 2 of 2 | … فإنه ظل الموت **واتق** **الرمح** فإنه رشاء المنية … / … **شمي** **عوارضها** وانظري إلى عقبها … |
| مفعول به + فعل أمر | -0.70 | 0.44 | 1.1 | 2 of 2 | … وارتدوا وانتعلوا وألقوا **الخفاف** **وارموا** الأغراض وألقوا الركب … / … شمي **عوارضها** **وانظري** إلى عقبها … |
| جملة معطوفة على «فعل أمر» | -0.67 | 0.53 | 1.52 | 2 of 2 | … **ائتزروا** **وارتدوا** وانتعلوا وألقوا الخفاف … / … **شمي** عوارضها **وانظري** إلى عقبها … |

### Vocabulary (nouns, verbs, adjectives)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| قول | +2.16 | 20.57 | 2.94 | 2 of 2 |
| جل | +1.67 | 3.62 | 0.64 | 2 of 2 |
| عز | +1.48 | 3.39 | 0.83 | 2 of 2 |
| معنى | +1.42 | 3.87 | 0.48 | 2 of 2 |
| أصل | +1.33 | 2.15 | 0.32 | 2 of 2 |
| روى | +1.24 | 3.27 | 0.68 | 2 of 2 |
| جاز | +1.22 | 1.33 | 0.16 | 2 of 2 |
| أراد | +1.12 | 6.37 | 3.24 | 2 of 2 |
| ذكر | +1.00 | 5.84 | 3.05 | 2 of 2 |
| فعل | +0.93 | 4.88 | 1.95 | 2 of 2 |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| حدث | -1.17 | 2.24 | 9.3 | 2 of 2 |
| بعض | -0.91 | 2.82 | 5.41 | 2 of 2 |
| قدر | -0.86 | 0.55 | 1.54 | 2 of 2 |
| بلغ | -0.85 | 1.22 | 2.5 | 2 of 2 |
| أعرابي | -0.83 | 0.95 | 2.68 | 2 of 2 |
| وجد | -0.82 | 0.84 | 2.05 | 2 of 2 |
| أخبر | -0.76 | 0.55 | 1.56 | 2 of 2 |
| نفس | -0.74 | 2.42 | 4.44 | 2 of 2 |
| حين | -0.72 | 0.45 | 1.12 | 2 of 2 |
| نبي | -0.71 | 0.84 | 1.83 | 2 of 2 |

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

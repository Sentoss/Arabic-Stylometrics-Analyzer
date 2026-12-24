# al-Kāmil (al-Mubarrad) vs ʿUyūn al-akhbār (Ibn Qutayba)

> **Rebuilt 24 Dec 2026** with the program as it goes into release 0.1. **Verbs in the constructions:** the iʿrāb model used to call about one verb in eight a particle or a فاعل (لم يكن، رأيت); what the morphology is sure of now corrects it (`layer2b/morph_rules.py`). **Awzān:** the grammarians' own, from each word's full root, in place of CAMeL's notation (فالُوا، فَيْع). The awzān separate the two sides less strongly than the old notation did, because weak verbs such as قال and كان no longer have a "wazn" of their own. The texts are the same as before (quotations and isnads removed); they change when the corpus is rebuilt with isnads kept.

68 chunks of al-Kāmil (al-Mubarrad) (0285IbnYazidMubarrad.KamilFiLugha), 81 chunks of ʿUyūn al-akhbār (Ibn Qutayba) (0276IbnQutaybaDinawari.CuyunAkhbar); about 2,000 of the authors' own words each (quotations and isnads removed). Pipeline of release 0.1: layer 1, 2a morph_v9, 2b irab_v7 with 2a's verb rule (`layer2b/morph_rules.py`), in their small copies.

## 1. Can the system tell them apart?

Held out in turn: each of 5 consecutive blocks of both works. Balanced accuracy over chunks (chance 50%).

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 94.7% | 91.0% |
| lemmas | 100.0% | 95.8% |
| POS 1-3-grams | 92.2% | 92.4% |
| awzān | 93.1% | 93.0% |
| iʿrāb (functions, links, roles) | 92.6% | 85.4% |
| lemma + function + POS + awzān | 98.8% | 94.3% |
| all of the above + iʿrāb | 98.1% | 92.9% |

Verdicts per held-out unit (lemmas, logistic regression):

| held out | truth | chunks right | verdict |
|---|---|---|---|
| block 1 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| block 1 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 2 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| block 2 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 3 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 13/13 | al-Kāmil (al-Mubarrad) |
| block 3 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 4 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| block 4 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 5 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 13/13 | al-Kāmil (al-Mubarrad) |
| block 5 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |

## 2. Is each side consistent?

Mean cosine distance between unit profiles (all feature families): within a side 0.565, between the sides 1.713.

| unit | side | nearer its own side? |
|---|---|---|
| KamilFiLugha 1st half | al-Kāmil (al-Mubarrad) | yes |
| KamilFiLugha 2nd half | al-Kāmil (al-Mubarrad) | yes |
| CuyunAkhbar 1st half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |
| CuyunAkhbar 2nd half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |

## 3. What separates them?

d: difference in chunk means in standard deviations (|d| ≥ 0.8 is large); rates per 1,000 words or tokens of the family; agree: share of the leading side's units that lean the same way.

The tables show the ten features of each kind that separate the sides most. The test uses many more: the 300 commonest lemmas, 200 commonest awzān, 150 commonest function words and so on.

> **Note on the constructions:** they come from layer 2b (irab_v7). On Qur'an verses it was not trained on, 92% of the functions are right (97% of the verbs); on 374 words of modern literature, about 93%. It has not been measured on Classical prose. Check each one against its examples.

### Function words and clitics

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| هذا | +1.95 | 15.56 | 7.24 | 100% |
| إنما | +1.81 | 5.18 | 1.47 | 100% |
| كما | +1.46 | 3.63 | 1.03 | 100% |
| هو | +1.38 | 9.22 | 5.01 | 100% |
| أي | +1.31 | 4.51 | 1.31 | 100% |
| ذلك | +1.09 | 11.07 | 6.79 | 100% |
| كـ (proclitic) | +1.01 | 4.48 | 2.3 | 100% |
| أما | +0.75 | 3.34 | 2.01 | 100% |
| لكن | +0.67 | 1.89 | 1.18 | 100% |
| أن | +0.64 | 20.87 | 17.58 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| لا | -1.65 | 12.27 | 22.22 | 100% |
| عن | -1.30 | 8.13 | 13.74 | 100% |
| إن | -1.13 | 13.52 | 19.3 | 100% |
| بـ (proclitic) | -1.01 | 21.0 | 26.66 | 100% |
| هل | -0.89 | 0.19 | 0.97 | 100% |
| ـك (suffix) | -0.75 | 29.41 | 42.81 | 100% |
| ما | -0.64 | 15.76 | 19.24 | 100% |
| أنا | -0.63 | 1.55 | 2.64 | 100% |
| إلا | -0.62 | 3.92 | 5.33 | 100% |
| إيا | -0.55 | 0.37 | 0.75 | 100% |

### Lemmas

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| قول | +2.15 | 13.0 | 1.98 | 100% |
| هذا | +2.01 | 11.68 | 5.4 | 100% |
| إنما | +1.79 | 3.91 | 1.11 | 100% |
| جل | +1.63 | 2.29 | 0.42 | 100% |
| هو | +1.44 | 6.92 | 3.74 | 100% |
| كما | +1.44 | 2.74 | 0.79 | 100% |
| عز | +1.41 | 2.14 | 0.54 | 100% |
| معنى | +1.36 | 2.44 | 0.31 | 100% |
| أي | +1.31 | 3.41 | 0.97 | 100% |
| روى | +1.31 | 2.05 | 0.45 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| لا | -1.57 | 9.27 | 16.86 | 100% |
| عن | -1.36 | 6.1 | 10.3 | 100% |
| وجد | -1.18 | 0.49 | 1.34 | 100% |
| إن | -1.05 | 10.23 | 14.64 | 100% |
| بعض | -1.01 | 1.76 | 3.53 | 100% |
| قدر | -0.92 | 0.33 | 1.02 | 100% |
| أعرابي | -0.89 | 0.57 | 1.79 | 100% |
| بلغ | -0.88 | 0.77 | 1.64 | 100% |
| نفس | -0.87 | 1.43 | 2.88 | 100% |
| هل | -0.86 | 0.17 | 0.72 | 100% |

### Constructions: iʿrāb functions (one word, or two neighbouring words)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| مبتدأ + خبر | +1.52 | 9.09 | 5.57 | 100% | … ضد البليد **وهو** **المتيقظ** الذي لا كسل … / … ما قد ذكرناه **وهو** **قول** أبي الطمحان القيني … |
| بدل | +1.40 | 7.95 | 4.91 | 100% | … وجدتم وقرا **جمع** وقر … / … لآخر في هذه **الحال** … |
| مضاف إليه + مضاف إليه | +1.32 | 10.88 | 6.78 | 100% | … نأتي عسكر **ابن** **مخنف** فإنه لا خندق … / … ذكرناه وهو قول **أبي** **الطمحان** القيني … |
| مضاف إليه + بدل | +1.32 | 2.81 | 1.21 | 100% | … نفر من أصحاب **علي** **بن** أبي طالب صلوات … / … بن سليمان بن **يحيى** **بن** أبي حفصة قوما … |
| خبر | +1.22 | 16.78 | 11.38 | 100% | … ضد البليد وهو **المتيقظ** الذي لا كسل … / … قد ذكرناه وهو **قول** أبي الطمحان القيني … |
| خبر + فعل ماض | +1.20 | 1.55 | 0.76 | 100% | … فذاك **الذي** **نكره** منك ما كلنا … / … والمطلق هو **الذي** **ذكره** النابغة في قوله … |
| خبر + صفة | +1.20 | 1.23 | 0.53 | 100% | … ضد البليد وهو **المتيقظ** **الذي** لا كسل عنده … / … فهذا **كلام** **جار** على الألسن … |
| مضاف إليه + مبتدأ | +1.17 | 3.04 | 1.79 | 100% | … ضد **البليد** **وهو** المتيقظ الذي لا … / … ومثل **ذلك** **قول** الآخر … |
| توكيد + اسم حرف ناسخ | +1.15 | 1.0 | 0.39 | 100% | … وكان سبب اختلافهم **أن** **رجلا** حدادا من الأزارقة … / … وطوراص تراجع وذاك **أن** **المنهوش** إذا ألح الوجع … |
| مبتدأ | +1.09 | 28.27 | 21.23 | 100% | … **ضد** البليد وهو المتيقظ … / … المتجاوز الجيد النظم **ما** قد ذكرناه وهو … |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| مفعول به + حرف لا محل له | -1.16 | 3.33 | 4.68 | 100% | … لمروان فربما ركب **حمارا** **قد** شد عليه برذعة … / … آخرتي ولو رجوت **غيره** **لا** نقطع رجائي … |
| حرف لا محل له + فعل مضارع | -1.10 | 12.56 | 16.45 | 100% | … أما **أنت** **فتعرف** في منزلك أنك … / … لا ذنب لي **ولو** **يؤاخذني** لم يظلمني سيدي … |
| مفعول به | -0.88 | 23.0 | 26.63 | 100% | … عائشة أنها سابقت **رسول** الله صلى الله … / … علمه وبلغ فيه **لطفه** … |
| فعل أمر | -0.88 | 4.23 | 6.42 | 100% | … **دع** العراق للأمير فأنظر … / … **اجعل** لي فرجا ومخرجا … |
| فعل أمر + مفعول به | -0.87 | 0.79 | 1.58 | 100% | … **دع** **العراق** للأمير فأنظر فإذا … / … لي فرجا ومخرجا **واقض** **حاجتي** … |
| جار ومجرور + مفعول به | -0.82 | 2.23 | 3.32 | 100% | … حمارا قد شد **عليه** **برذعة** وفي رأسه حلية … / … فيه علمه وبلغ **فيه** **لطفه** … |
| ظرف مكان + مضاف إليه | -0.80 | 2.03 | 2.83 | 100% | … أنه كان **مع** **ابن** عباس وهو محرم … / … يا عدتي **عند** **كربتي** ويا صاحبي في … |
| حرف لا محل له | -0.78 | 77.36 | 82.71 | 100% | … أخبرتني عائشة **أنها** سابقت رسول الله … / … وكان **من** تحميده … |
| مفعول به + فعل أمر | -0.77 | 0.19 | 0.49 | 100% | … دينار اشتريت بها **دينك** **فاقبض** المال واكتب إلي … / … فيما أبتغي فيه **الخيرة** **فيسره** لي وبارك لي … |
| ظرف مكان | -0.72 | 4.27 | 5.38 | 100% | … إن كان **عندك** خيوط من ريح … / … أبواب الملوك مغلقة **دوني** وبابه مفتوح لكل … |

### Constructions: links (what attaches to what)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| بدل من «مضاف إليه» | +1.55 | 9.51 | 2.44 | 100% | … نفر من أصحاب **علي** **بن** أبي طالب صلوات … / … قال سراقة بن **مالك** **بن** جعشم … |
| بدل, linked to the word right before | +1.52 | 15.34 | 8.86 | 100% | … وجدتم **وقرا** **جمع** وقر … / … وقيل لآخر في **هذه** **الحال** … |
| تعلق بـ«محذوف خبر» | +1.18 | 13.6 | 9.12 | 100% | … سبعون من القراء **فيهم** نفر من أصحاب … / … **ومن** تشبيههم المتجاوز الجيد … |
| بدل, linked to the word right after | +1.10 | 1.41 | 0.28 | 100% | … **الرقيق** **الممذوق** … / … الحارث بن نوفل **بن** **الحارث** بن عبد المطلب … |
| نعت لـ«خبر» | +1.08 | 4.02 | 1.91 | 100% | … ضد البليد وهو **المتيقظ** **الذي** لا كسل عنده … / … فهذا **كلام** **جار** على الألسن … |
| بدل من «اسم مجرور» | +0.88 | 3.41 | 2.02 | 100% | … فاقبضها وزدنا من **هذه** **النصال** فوقع الكتاب والدراهم … / … وقيل لآخر في **هذه** **الحال** … |
| بدل, linked to 2–3 words before | +0.72 | 3.76 | 2.25 | 100% | … المهلب وجعفر بن **عبد** الرحمن **بن** مخنف عند المهلب … / … مروان بن سليمان **بن** يحيى **بن** أبي حفصة قوما … |
| نعت لـ«مبتدأ» | +0.72 | 2.65 | 1.52 | 100% | … وأما **التشبيه** **البعيد** الذي لا يقوم … / … **والعيش** **السليم** فلن يرضى بها … |
| بدل, linked to 4–7 words before | +0.72 | 1.6 | 0.71 | 100% | … قتل **رجل** في صلاح الناس **غير** منكر وللإمام أن … / … ومن **تشبيهه** الجيد في هذا **الشعر** الذي ذكرنا قوله … |
| نعت, linked to 2–3 words before | +0.69 | 5.52 | 3.87 | 100% | … وقال **أبو** حرملة **العبدي** يهجو المهلب … / … ومن **التشبيه** القاصد **الصحيح** قول النابغة … |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| عطف, linked to 4–7 words before | -1.02 | 4.13 | 7.24 | 100% | … على النبي صلى **الله** عليه وسلم أخبروه فضحك هو **وأصحابه** منهما حولا … / … والحمد لله **عدد** أنفاس الخلق ولفظهم وطرفهم وظلالهم **وعدد** ما عن أيمانهم … |
| عطف جملة, linked to 4–7 words before | -0.99 | 1.88 | 4.09 | 100% | … يخرج **إلى** الأنس من العبوس **وإلى** الاسترسال من القطوب … / … السحاب وعدد ما **يختلف** به الليل والنهار **وتسير** به الشمس والقمر … |
| عطف جملة على «فعل مضارع» | -0.97 | 4.14 | 7.11 | 100% | … على رجل عملين **ليختار** أحدهما **فيوليه** فقال … / … لله عدد ما **تجري** به الرياح **وتحمله** السحاب وعدد ما … |
| عطف جملة, linked to 2–3 words before | -0.96 | 6.77 | 9.95 | 100% | … عدي بن أرطاة **تزوج** بالكوفة **وشرط** لها دارها فأراد … / … وشمائلهم وعدد ما **قهره** ملكه **ووسعه** حفظه وأحاطت به … |
| تعلق بـ«معطوف» | -0.90 | 1.91 | 4.35 | 100% | … التي قصدها شفاء **ومجاوزة** القدر **فيها** السم المميت … / … أنفاس الخلق ولفظهم **وطرفهم** وظلالهم وعدد ما **عن** أيمانهم وشمائلهم وعدد … |
| تعلق, linked to 2–3 words before | -0.89 | 38.75 | 45.27 | 100% | … سابقت رسول الله **صلى** الله **عليه** وسلم في سفر … / … والحمد لله الذي **حلم** في الذنوب **عن** عقوبتي حتى كأني … |
| عطف, linked to 8 or more words before | -0.89 | 0.84 | 2.45 | 100% | … فجزع واسترجع **فلما** رأى ابن … دن خل **فلما** رآه وضع … / … إلا فيها **ما** أخذ أهلها … حوسبوا به **وما** أخذ منها … |
| عطف جملة, linked to 8 or more words before | -0.89 | 0.29 | 1.13 | 100% | … **أنظروا** قوما إذا … تكونوا منهم **وانظروا** قوما إذا … / … اللهم **احرسنا** بعينك التي … لا يرام **وارحمنا** بقدرتك علينا … |
| تعلق, linked to 4–7 words before | -0.83 | 12.99 | 15.92 | 100% | … **دخل** رجل على الشعبي ومعه **في** البيت امرأة فقال … / … أنفاس الخلق ولفظهم **وطرفهم** وظلالهم وعدد ما **عن** أيمانهم وشمائلهم وعدد … |
| تعلق بـ«فعل أمر» | -0.83 | 5.41 | 8.57 | 100% | … **دع** العراق **للأمير** فأنظر فإذا هو … / … **اجعل** **لي** فرجا ومخرجا واقض … |

### Awzān

The grammarians' awzān, from each word's full root: قال → فَعَل, يقول → يَفْعُل, شَدَّ → فَعَل, قُلْتُ → فُل. Person, number and gender endings and the final vowel are left off, and the imperfect is always written with ي. Proper names and الله are not counted; 97.8% of the other content words have a wazn.

Examples: the commonest words of each side in the wazn, as they stand in the texts (قيل is فُعِل: the passive of قال, from قُوِلَ).

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| مَفْعَل (اسم) | +1.55 | 9.83 | 4.11 | 100% | al-Kāmil (al-Mubarrad): معنى، مصدر، مطلب، مكان; ʿUyūn al-akhbār (Ibn Qutayba): مكان، معنى، مقام، مولى |
| يُفْعَل (فعل) | +1.47 | 17.98 | 8.01 | 100% | al-Kāmil (al-Mubarrad): يقال، يروى، يضرب، يراد; ʿUyūn al-akhbār (Ibn Qutayba): يقال، يعرف، يلقى، يقطع |
| فَعْل (اسم) | +1.03 | 146.29 | 126.09 | 100% | al-Kāmil (al-Mubarrad): عبد، قوله، بين، غير; ʿUyūn al-akhbār (Ibn Qutayba): بين، غير، نفسه، أهل |
| تَفْعِيل (اسم) | +1.00 | 6.17 | 2.56 | 100% | al-Kāmil (al-Mubarrad): تأويله، تقديره، تفسير، توكيد; ʿUyūn al-akhbār (Ibn Qutayba): تقصير، تأويل، توفيق، تعظيم |
| فَعْلَلة (اسم) | +0.86 | 1.34 | 0.38 | 100% | al-Kāmil (al-Mubarrad): عنترة، ثعلبة، حنظلة، علقمة; ʿUyūn al-akhbār (Ibn Qutayba): علقمة، حنظلة، عنترة، ثعلبة |
| مُفَعَّل (اسم) | +0.77 | 5.62 | 0.96 | 100% | al-Kāmil (al-Mubarrad): مهلب، مذكر، مؤنث، مقدم; ʿUyūn al-akhbār (Ibn Qutayba): مهلب، مجرب، مدبرا، مقدم |
| مُفْتَعَل (صفة) | +0.66 | 0.47 | 0.13 | 100% | al-Kāmil (al-Mubarrad): مقتضب، معتل، مختار، معترض; ʿUyūn al-akhbār (Ibn Qutayba): مغتر، محتملا، مختلف، محتقر |
| فُعَلة (اسم) | +0.64 | 0.62 | 0.2 | 100% | al-Kāmil (al-Mubarrad): رواة، جفاة، قضاة، حماة; ʿUyūn al-akhbār (Ibn Qutayba): ولاة، قضاته، غزاة، وشاة |
| مُفْعَل (صفة) | +0.59 | 1.61 | 0.77 | 100% | al-Kāmil (al-Mubarrad): محدثين، مضمر، معد، مضاف; ʿUyūn al-akhbār (Ibn Qutayba): محدثين، معد، منكرا، مصاب |
| فَواعِل (اسم) | +0.58 | 3.49 | 1.42 | 100% | al-Kāmil (al-Mubarrad): خوارج، فوارس، دواب، جوانبها; ʿUyūn al-akhbār (Ibn Qutayba): دواب، عواقب، خوارج، عوام |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| فُعَلاء (اسم) | -0.93 | 0.97 | 2.87 | 100% | al-Kāmil (al-Mubarrad): حكماء، شعراء، فقهاء، علماء; ʿUyūn al-akhbār (Ibn Qutayba): شعراء، حكماء، أمراء، علماء |
| فَعْل (صفة) | -0.90 | 3.69 | 6.2 | 100% | al-Kāmil (al-Mubarrad): بعض، حيان، خمس، صعب; ʿUyūn al-akhbār (Ibn Qutayba): بعض، خمس، حيان، صعب |
| يَفْعَل (فعل) | -0.88 | 13.36 | 18.51 | 100% | al-Kāmil (al-Mubarrad): يفعل، يعلم، أسمع، يجعل; ʿUyūn al-akhbār (Ibn Qutayba): أسأل، يعلم، يسمع، يمنع |
| أَفْعالِيّ (صفة) | -0.83 | 0.95 | 2.7 | 100% | al-Kāmil (al-Mubarrad): أعرابي، أنصاري; ʿUyūn al-akhbār (Ibn Qutayba): أعرابي |
| فِعَل (اسم) | -0.82 | 1.46 | 3.0 | 100% | al-Kāmil (al-Mubarrad): قبل، نعم، غنى، سوى; ʿUyūn al-akhbār (Ibn Qutayba): رضا، غنى، نعم، سوى |
| مَفْعَلة (اسم) | -0.80 | 0.95 | 2.11 | 100% | al-Kāmil (al-Mubarrad): مسألة، مقالة، ميمنة، محبة; ʿUyūn al-akhbār (Ibn Qutayba): مودة، محبة، مسألة، مخافة |
| فُعُول (اسم) | -0.79 | 7.12 | 10.46 | 100% | al-Kāmil (al-Mubarrad): حروف، أمور، خروج، وجوه; ʿUyūn al-akhbār (Ibn Qutayba): أمور، قلوب، ملوك، وجوه |
| فَعْلان (صفة) | -0.74 | 0.05 | 0.44 | 100% | al-Kāmil (al-Mubarrad): عجلان، كسلان، غضبان; ʿUyūn al-akhbār (Ibn Qutayba): يقظان، غضبان، عجلان |
| فَعال (اسم) | -0.68 | 13.96 | 18.24 | 100% | al-Kāmil (al-Mubarrad): كلام، سلام، طعام، نهار; ʿUyūn al-akhbār (Ibn Qutayba): سلام، كلام، طعام، نهار |
| فُعْل (اسم) | -0.65 | 13.04 | 16.84 | 100% | al-Kāmil (al-Mubarrad): كل، أمه، عمرا، رمح; ʿUyūn al-akhbār (Ibn Qutayba): كل، أمه، حسن، سوء |

## 4. Profiles

### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)

MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words used once.

| unit / measure | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | p (Mann–Whitney) |
|---|---|---|---|
| lemma/mattr | 0.483 ± 0.006 | 0.506 ± 0.006 | 1.8e-06 |
| lemma/mtld | 60.1 ± 2.3 | 63.3 ± 2.9 | 0.17 |
| lemma/yule_k | 95.9 ± 3.1 | 109.4 ± 5.7 | 0.004 |
| lemma/hapax | 0.233 ± 0.006 | 0.261 ± 0.006 | 1.3e-08 |
| lemma_nn/mattr | 0.484 ± 0.006 | 0.503 ± 0.006 | 3.7e-05 |
| lemma_nn/mtld | 58.7 ± 2.3 | 60.4 ± 3.3 | 0.71 |
| lemma_nn/yule_k | 102.4 ± 3.6 | 120.0 ± 7.3 | 0.0027 |
| lemma_nn/hapax | 0.238 ± 0.005 | 0.261 ± 0.005 | 7.1e-08 |
| form/mattr | 0.657 ± 0.006 | 0.672 ± 0.007 | 0.0018 |
| form/mtld | 222.1 ± 13.9 | 247.7 ± 20.6 | 0.16 |
| form/yule_k | 38.8 ± 1.9 | 42.1 ± 2.0 | 0.012 |
| form/hapax | 0.422 ± 0.007 | 0.456 ± 0.008 | 4.7e-08 |

Per unit (MATTR on lemmas without names):

| unit | MATTR | pieces |
|---|---|---|
| CuyunAkhbar 1st half | 0.499 | 41 |
| CuyunAkhbar 2nd half | 0.508 | 39 |
| KamilFiLugha 1st half | 0.484 | 34 |
| KamilFiLugha 2nd half | 0.484 | 34 |

### Quoting (per 1,000 words)

| | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) |
|---|---|---|
| Qur'an, woven in | 0.3 | 0.47 |
| Qur'an, quoted at length | 2.67 | 0.67 |
| hadith, woven in | 0.18 | 0.47 |
| hadith, quoted at length | 0.11 | 0.39 |
| proverbs, woven in | 0.09 | 0.12 |
| proverbs, quoted | 0.21 | 0.48 |
| isnads | 0.62 | 3.68 |

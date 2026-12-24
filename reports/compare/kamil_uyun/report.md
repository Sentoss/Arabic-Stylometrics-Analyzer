# al-Kāmil (al-Mubarrad) vs ʿUyūn al-akhbār (Ibn Qutayba)

> **Pipeline note (8 Dec 2026):** the analyses behind this report were made between 2 and 7 Dec, when 2a used الحالة الإعرابية and mood in choosing a reading, against the decision of 30 Nov (fixed in commit 3960e17). Measured on 50 of the comparison chunks: lemma, POS or pattern differ for 0.27% of words; about half of that is أنا, which commit 28665ea returns to the reading these analyses already had, so the remaining difference is about 0.1–0.15% of words (mostly names now read as names). Not rerun for so small a change; everything is rerun once after the next 2a model (morph_v10).

68 chunks of al-Kāmil (al-Mubarrad) (0285IbnYazidMubarrad.KamilFiLugha), 81 chunks of ʿUyūn al-akhbār (Ibn Qutayba) (0276IbnQutaybaDinawari.CuyunAkhbar); about 2,000 of the authors' own words each (quotations and isnads removed). Default pipeline: layer 1, 2a morph_v9, 2b irab_v7.

## 1. Can the system tell them apart?

Held out in turn: each of 5 consecutive blocks of both works. Balanced accuracy over chunks (chance 50%).

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 94.7% | 91.6% |
| lemmas | 99.3% | 95.8% |
| POS 1-3-grams | 92.9% | 92.5% |
| patterns | 98.0% | 96.7% |
| iʿrāb (functions, links, roles) | 90.0% | 84.1% |
| lemma + function + POS + pattern | 98.1% | 95.6% |
| all of the above + iʿrāb | 97.4% | 91.4% |

Verdicts per held-out unit (lemmas, logistic regression):

| held out | truth | chunks right | verdict |
|---|---|---|---|
| block 1 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| block 1 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 17/17 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 2 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 14/14 | al-Kāmil (al-Mubarrad) |
| block 2 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 3 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 13/13 | al-Kāmil (al-Mubarrad) |
| block 3 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 4 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 13/14 | al-Kāmil (al-Mubarrad) |
| block 4 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |
| block 5 (al-Kāmil (al-Mubarrad)) | al-Kāmil (al-Mubarrad) | 13/13 | al-Kāmil (al-Mubarrad) |
| block 5 (ʿUyūn al-akhbār (Ibn Qutayba)) | ʿUyūn al-akhbār (Ibn Qutayba) | 16/16 | ʿUyūn al-akhbār (Ibn Qutayba) |

## 2. Is each side consistent?

Mean cosine distance between unit profiles (all feature families): within a side 0.549, between the sides 1.721.

| unit | side | nearer its own side? |
|---|---|---|
| KamilFiLugha 1st half | al-Kāmil (al-Mubarrad) | yes |
| KamilFiLugha 2nd half | al-Kāmil (al-Mubarrad) | yes |
| CuyunAkhbar 1st half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |
| CuyunAkhbar 2nd half | ʿUyūn al-akhbār (Ibn Qutayba) | yes |

## 3. What separates them?

d: difference in chunk means in standard deviations (|d| ≥ 0.8 is large); rates per 1,000 words or tokens of the family; agree: share of the leading side's units that lean the same way.

> **Note on the constructions:** they come from layer 2b (irab_v7), which has been measured on Qur'an test verses (function 92.4%, link 86.4%) and, in a small check of 374 words of modern literature, at about 92% for the function; not yet on Classical prose. It calls some verbs a particle or a فاعل. Check each one against its examples.

### Function words and clitics

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| هذا | +1.95 | 15.56 | 7.24 | 100% |
| إنما | +1.81 | 5.18 | 1.47 | 100% |
| كما | +1.46 | 3.63 | 1.03 | 100% |
| هو | +1.38 | 9.23 | 5.02 | 100% |
| أي | +1.31 | 4.52 | 1.31 | 100% |
| ذلك | +1.09 | 11.08 | 6.8 | 100% |
| كـ (proclitic) | +1.01 | 4.49 | 2.29 | 100% |
| أما | +0.75 | 3.34 | 2.01 | 100% |
| لكن | +0.67 | 1.89 | 1.18 | 100% |
| أن | +0.64 | 20.87 | 17.59 | 100% |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree |
|---|---|---|---|---|
| لا | -1.65 | 12.27 | 22.23 | 100% |
| عن | -1.30 | 8.14 | 13.75 | 100% |
| إن | -1.14 | 13.53 | 19.31 | 100% |
| بـ (proclitic) | -1.00 | 20.99 | 26.6 | 100% |
| هل | -0.89 | 0.19 | 0.97 | 100% |
| ـك (suffix) | -0.75 | 29.44 | 42.84 | 100% |
| ما | -0.65 | 15.77 | 19.27 | 100% |
| إلا | -0.62 | 3.92 | 5.34 | 100% |
| أنا | -0.58 | 1.35 | 2.25 | 100% |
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
| روى | +1.31 | 2.06 | 0.46 | 100% |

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
| حين | -0.85 | 0.28 | 0.75 | 100% |

### Constructions: iʿrāb functions (one word, or two neighbouring words)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| مبتدأ + خبر | +1.48 | 9.17 | 5.64 | 100% | … ضد البليد **وهو** **المتيقظ** الذي لا كسل … / … ما قد ذكرناه **وهو** **قول** أبي الطمحان القيني … |
| بدل | +1.43 | 8.55 | 5.22 | 100% | … وجدتم وقرا **جمع** وقر … / … لآخر في هذه **الحال** … |
| مضاف إليه + بدل | +1.39 | 3.12 | 1.28 | 100% | … نفر من أصحاب **علي** **بن** أبي طالب صلوات … / … بن سليمان بن **يحيى** **بن** أبي حفصة قوما … |
| مضاف إليه + مضاف إليه | +1.29 | 10.85 | 6.8 | 100% | … نأتي عسكر **ابن** **مخنف** فإنه لا خندق … / … ذكرناه وهو قول **أبي** **الطمحان** القيني … |
| خبر + صفة | +1.26 | 1.26 | 0.51 | 100% | … ضد البليد وهو **المتيقظ** **الذي** لا كسل عنده … / … جل وعز وهذا **البين** **الواضح** … |
| خبر | +1.17 | 16.84 | 11.56 | 100% | … ضد البليد وهو **المتيقظ** الذي لا كسل … / … قد ذكرناه وهو **قول** أبي الطمحان القيني … |
| مضاف إليه + مبتدأ | +1.15 | 3.03 | 1.79 | 100% | … ضد **البليد** **وهو** المتيقظ الذي لا … / … ومثل **ذلك** **قول** الآخر … |
| خبر + فعل ماض | +1.14 | 1.38 | 0.7 | 100% | … فذاك **الذي** **نكره** منك ما كلنا … / … والمطلق هو **الذي** **ذكره** النابغة في قوله … |
| توكيد + اسم حرف ناسخ | +1.12 | 1.08 | 0.46 | 100% | … وكان سبب اختلافهم **أن** **رجلا** حدادا من الأزارقة … / … وطوراص تراجع وذاك **أن** **المنهوش** إذا ألح الوجع … |
| مبتدأ | +1.11 | 28.53 | 21.23 | 100% | … ضد البليد **وهو** المتيقظ الذي لا … / … المتجاوز الجيد النظم **ما** قد ذكرناه وهو … |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| حرف لا محل له + حرف لا محل له | -1.00 | 9.82 | 13.47 | 100% | … توفي البارحة **أما** **شعرت** … / … الذنوب عن عقوبتي **حتى** **كأني** لا ذنب لي … |
| حرف لا محل له | -0.99 | 81.76 | 89.89 | 100% | … أخبرتني عائشة **أنها** سابقت رسول الله … / … وكان **من** تحميده … |
| مفعول به + حرف لا محل له | -0.99 | 3.29 | 4.48 | 100% | … لمروان فربما ركب **حمارا** **قد** شد عليه برذعة … / … آخرتي ولو رجوت **غيره** **لا** نقطع رجائي … |
| مفعول به | -0.95 | 22.46 | 26.28 | 100% | … عائشة أنها سابقت **رسول** الله صلى الله … / … علمه وبلغ فيه **لطفه** … |
| فعل أمر | -0.89 | 4.21 | 6.42 | 100% | … **دع** العراق للأمير فأنظر … / … **اجعل** لي فرجا ومخرجا … |
| فعل أمر + مفعول به | -0.86 | 0.8 | 1.58 | 100% | … **دع** **العراق** للأمير فأنظر فإذا … / … لي فرجا ومخرجا **واقض** **حاجتي** … |
| جار ومجرور + مفعول به | -0.83 | 2.23 | 3.32 | 100% | … حمارا قد شد **عليه** **برذعة** وفي رأسه حلية … / … فيه علمه وبلغ **فيه** **لطفه** … |
| ظرف مكان + مضاف إليه | -0.82 | 1.99 | 2.76 | 100% | … أنه كان **مع** **ابن** عباس وهو محرم … / … يا عدتي **عند** **كربتي** ويا صاحبي في … |
| مضاف إليه + حرف لا محل له | -0.71 | 6.29 | 7.66 | 100% | … حماد بن **سلمة** **عن** ثابت عن أبي … / … وطرفهم وظلالهم وعدد **ما** **عن** أيمانهم وشمائلهم وعدد … |
| ظرف مكان | -0.71 | 4.25 | 5.34 | 100% | … إن كان **عندك** خيوط من ريح … / … أبواب الملوك مغلقة **دوني** وبابه مفتوح لكل … |

### Constructions: links (what attaches to what)

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| بدل من «مضاف إليه» | +1.61 | 10.91 | 2.77 | 100% | … نفر من أصحاب **علي** **بن** أبي طالب صلوات … / … وهجا مروان بن **سليمان** بن يحيى **بن** أبي حفصة قوما … |
| بدل, linked to the word right before | +1.46 | 17.61 | 10.19 | 100% | … وجدتم **وقرا** **جمع** وقر … / … وقيل لآخر في **هذه** **الحال** … |
| تعلق بـ«محذوف خبر» | +1.18 | 13.24 | 8.88 | 100% | … سبعون من القراء **فيهم** نفر من أصحاب … / … **ومن** تشبيههم المتجاوز الجيد … |
| نعت لـ«خبر» | +1.15 | 4.26 | 1.92 | 100% | … ضد البليد وهو **المتيقظ** **الذي** لا كسل عنده … / … جل وعز وهذا **البين** **الواضح** … |
| بدل, linked to the word right after | +1.06 | 1.66 | 0.38 | 100% | … **الرقيق** **الممذوق** … / … **حذرات** **حذرات** ويقظ ويقظ … |
| تعلق بـ«محذوف صفة» | +0.83 | 14.57 | 11.15 | 100% | … الذي لا درع **عليه** … / … **لحلي** النساء في يديه … |
| بدل, linked to 2–3 words before | +0.79 | 4.2 | 2.52 | 100% | … المهلب وجعفر بن **عبد** الرحمن **بن** مخنف عند المهلب … / … وهجا مروان بن **سليمان** بن يحيى **بن** أبي حفصة قوما … |
| بدل من «مبتدأ» | +0.77 | 1.18 | 0.49 | 100% | … **فهذه** **الدراهم** … / … **وهذا** **الشعر** ينشد بالكسر … |
| بدل, linked to 4–7 words after | +0.74 | 0.63 | 0.14 | 100% | … **رئيس** المسلمين من بني **غدانة** بن يربوع فاقتتلوا … / … أحد بني عقيل **بن** كعب بن ربيعة بن **عامر** بن صعصعة وهو … |
| نعت, linked to 2–3 words before | +0.71 | 6.11 | 4.27 | 100% | … وقال **أبو** حرملة **العبدي** يهجو المهلب … / … ومن **التشبيه** القاصد **الصحيح** قول النابغة … |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| تعلق بـ«حرف لا محل له» | -1.10 | 8.06 | 12.21 | 100% | … حماد بن سلمة **عن** ثابت **عن** أبي رافع قال … / … اللهم لا **تؤدبني** **بعقوبتك** ولا تمكر بي … |
| تعلق, linked to 4–7 words before | -1.04 | 12.88 | 16.52 | 100% | … **دخل** رجل على الشعبي ومعه **في** البيت امرأة فقال … / … عدد أنفاس الخلق **ولفظهم** وطرفهم وظلالهم وعدد ما **عن** أيمانهم وشمائلهم وعدد … |
| عطف جملة, linked to 8 or more words before | -1.03 | 0.35 | 1.39 | 100% | … **أنظروا** قوما إذا … تكونوا منهم **وانظروا** قوما إذا … / … اللهم **احرسنا** بعينك التي … لا يرام **وارحمنا** بقدرتك علينا … |
| عطف جملة, linked to 2–3 words before | -1.00 | 7.36 | 11.01 | 100% | … عدي بن أرطاة **تزوج** بالكوفة **وشرط** لها دارها فأراد … / … وشمائلهم وعدد ما **قهره** ملكه **ووسعه** حفظه وأحاطت به … |
| عطف جملة, linked to 4–7 words before | -0.99 | 2.35 | 4.78 | 100% | … يخرج **إلى** الأنس من العبوس **وإلى** الاسترسال من القطوب … / … السحاب وعدد ما **يختلف** به الليل والنهار **وتسير** به الشمس والقمر … |
| عطف, linked to 4–7 words before | -0.98 | 4.56 | 7.8 | 100% | … على النبي صلى **الله** عليه وسلم أخبروه فضحك هو **وأصحابه** منهما حولا … / … والحمد لله **عدد** أنفاس الخلق ولفظهم وطرفهم وظلالهم **وعدد** ما عن أيمانهم … |
| عطف جملة على «فعل مضارع» | -0.95 | 4.51 | 7.54 | 100% | … على رجل عملين **ليختار** أحدهما **فيوليه** فقال … / … لله عدد ما **تجري** به الرياح **وتحمله** السحاب وعدد ما … |
| تعلق بـ«معطوف» | -0.92 | 2.04 | 4.66 | 100% | … التي قصدها شفاء **ومجاوزة** القدر **فيها** السم المميت … / … عدد أنفاس الخلق **ولفظهم** وطرفهم وظلالهم وعدد ما **عن** أيمانهم وشمائلهم وعدد … |
| تعلق, linked to 2–3 words before | -0.90 | 39.77 | 46.65 | 100% | … سابقت رسول الله **صلى** الله **عليه** وسلم في سفر … / … والحمد لله الذي **حلم** في الذنوب **عن** عقوبتي حتى كأني … |
| عطف, linked to 8 or more words before | -0.84 | 1.04 | 2.71 | 100% | … فجزع واسترجع **فلما** رأى ابن … دن خل **فلما** رآه وضع … / … والحمد لله **عدد** أنفاس الخلق … أيمانهم وشمائلهم **وعدد** ما قهره … |

### Patterns (awzān)

Examples: the commonest lemmas of each side in the wazn.

**Used more by al-Kāmil (al-Mubarrad)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| فَوْل (اسم) | +1.91 | 27.18 | 10.85 | 100% | al-Kāmil (al-Mubarrad): قول، قوم، موت، صوت; ʿUyūn al-akhbār (Ibn Qutayba): قول، قوم، موت، فوق |
| يَفْوِي (فعل) | +1.65 | 2.16 | 0.11 | 100% | al-Kāmil (al-Mubarrad): روى، ثوى، لوى; ʿUyūn al-akhbār (Ibn Qutayba): روى، نوى، زوى، هوى |
| يُفال (فعل) | +1.45 | 10.06 | 3.36 | 100% | al-Kāmil (al-Mubarrad): قال، أراد، أضاف، أقاد; ʿUyūn al-akhbār (Ibn Qutayba): قال، أراد، أعاد، أحال |
| فَعّ (فعل) | +1.32 | 10.87 | 5.72 | 100% | al-Kāmil (al-Mubarrad): عز، جل، مر، رد; ʿUyūn al-akhbār (Ibn Qutayba): مر، جل، عز، رد |
| مَفْعَى (اسم) | +1.30 | 2.72 | 0.35 | 100% | al-Kāmil (al-Mubarrad): معنى، مجرى، مرعى، ملهى; ʿUyūn al-akhbār (Ibn Qutayba): معنى، مجرى، مرعى، مشتى |
| يُفِيل (فعل) | +1.20 | 3.31 | 1.24 | 100% | al-Kāmil (al-Mubarrad): أراد، أجاب، أعار، أصاب; ʿUyūn al-akhbār (Ibn Qutayba): أراد، أصاب، أقام، أزال |
| يَفُول (فعل) | +1.15 | 11.25 | 6.92 | 100% | al-Kāmil (al-Mubarrad): قال، كان، جاز، قام; ʿUyūn al-akhbār (Ibn Qutayba): قال، كان، قام، مات |
| فَعِي (اسم) | +1.12 | 3.88 | 1.6 | 100% | al-Kāmil (al-Mubarrad): بني، فم، دم; ʿUyūn al-akhbār (Ibn Qutayba): بني، فم، دم |
| فَعّال (اسم) | +0.99 | 6.11 | 3.44 | 100% | al-Kāmil (al-Mubarrad): عباس، شماخ، عباد، همام; ʿUyūn al-akhbār (Ibn Qutayba): عباس، بشار، حماد، حمام |
| تَفْعِيل (اسم) | +0.85 | 3.69 | 1.38 | 100% | al-Kāmil (al-Mubarrad): تقدير، تفسير، تشبيه، تقديم; ʿUyūn al-akhbār (Ibn Qutayba): تقصير، تعظيم، تدبير، تعريض |

**Used more by ʿUyūn al-akhbār (Ibn Qutayba)**

| feature | d | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | agree | examples |
|---|---|---|---|---|---|
| فَعْل (صفة) | -0.95 | 2.89 | 5.27 | 100% | al-Kāmil (al-Mubarrad): بعض، خمس، صعب، ضخم; ʿUyūn al-akhbār (Ibn Qutayba): بعض، خمس، صعب، ضخم |
| فُعَلاء (اسم) | -0.88 | 0.78 | 2.23 | 100% | al-Kāmil (al-Mubarrad): حكيم، شاعر، فقيه، عالم; ʿUyūn al-akhbār (Ibn Qutayba): شاعر، حكيم، عالم، خليفة |
| أَفْعالِيّ (صفة) | -0.84 | 0.76 | 2.33 | 100% | al-Kāmil (al-Mubarrad): أعرابي، أنصاري; ʿUyūn al-akhbār (Ibn Qutayba): أعرابي |
| آعِل (اسم) | -0.74 | 3.12 | 5.75 | 100% | al-Kāmil (al-Mubarrad): آخر، آمن، آجل، آخذ; ʿUyūn al-akhbār (Ibn Qutayba): آخر، آمن، آكل، آجل |
| فُعُول (اسم) | -0.70 | 4.27 | 6.44 | 100% | al-Kāmil (al-Mubarrad): حرف، خروج، قلب، ملك; ʿUyūn al-akhbār (Ibn Qutayba): قلب، ملك، ذنب، عقل |
| فَعّ (اسم) | -0.66 | 5.39 | 7.85 | 100% | al-Kāmil (al-Mubarrad): حق، عم، جد، شر; ʿUyūn al-akhbār (Ibn Qutayba): حق، شر، عم، حب |
| فَعَلَنِي (فعل) | -0.64 | 0.88 | 1.73 | 100% | al-Kāmil (al-Mubarrad): حدث، بلغ، خبر، غلب; ʿUyūn al-akhbār (Ibn Qutayba): بلغ، حدث، جعل، خبر |
| أَفُول (فعل) | -0.63 | 0.61 | 1.39 | 100% | al-Kāmil (al-Mubarrad): قال، كان، عاد، حاز; ʿUyūn al-akhbār (Ibn Qutayba): قال، كان، عاذ، عاد |
| فَعاء (اسم) | -0.59 | 2.04 | 3.65 | 100% | al-Kāmil (al-Mubarrad): سماء، عطاء، زهاء، بلاء; ʿUyūn al-akhbār (Ibn Qutayba): سماء، قضاء، بلاء، رجاء |
| فُعْل (اسم) | -0.57 | 5.38 | 7.4 | 100% | al-Kāmil (al-Mubarrad): بعد، عنق، حكم، حسن; ʿUyūn al-akhbār (Ibn Qutayba): حسن، بعد، شكر، عنق |

## 4. Profiles

### Vocabulary richness (per 1,500-word piece; mean ± 95% interval)

MATTR (window 500) and MTLD: higher = richer; Yule's K: lower = richer; hapax: share of words used once.

| unit / measure | al-Kāmil (al-Mubarrad) | ʿUyūn al-akhbār (Ibn Qutayba) | p (Mann–Whitney) |
|---|---|---|---|
| lemma/mattr | 0.483 ± 0.006 | 0.506 ± 0.006 | 1.7e-06 |
| lemma/mtld | 59.9 ± 2.3 | 62.9 ± 2.9 | 0.19 |
| lemma/yule_k | 95.9 ± 3.1 | 109.5 ± 5.7 | 0.004 |
| lemma/hapax | 0.233 ± 0.006 | 0.261 ± 0.006 | 9.8e-09 |
| lemma_nn/mattr | 0.483 ± 0.006 | 0.503 ± 0.006 | 3.6e-05 |
| lemma_nn/mtld | 58.7 ± 2.4 | 60.6 ± 3.3 | 0.6 |
| lemma_nn/yule_k | 102.3 ± 3.6 | 120.0 ± 7.3 | 0.0026 |
| lemma_nn/hapax | 0.237 ± 0.005 | 0.261 ± 0.005 | 7.3e-08 |
| form/mattr | 0.657 ± 0.006 | 0.672 ± 0.007 | 0.0018 |
| form/mtld | 222.1 ± 13.9 | 247.7 ± 20.6 | 0.16 |
| form/yule_k | 38.8 ± 1.9 | 42.1 ± 2.0 | 0.012 |
| form/hapax | 0.422 ± 0.007 | 0.456 ± 0.008 | 4.7e-08 |

Per unit (MATTR on lemmas without names):

| unit | MATTR | pieces |
|---|---|---|
| CuyunAkhbar 1st half | 0.499 | 41 |
| CuyunAkhbar 2nd half | 0.507 | 39 |
| KamilFiLugha 1st half | 0.483 | 34 |
| KamilFiLugha 2nd half | 0.483 | 34 |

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

# al-Jāḥiẓ vs al-Tawḥīdī

> **Made again on 28 Dec 2026** with the program itself, version 0.4.0 (numbered 0.3.2 when this was made). The page of 24 Dec came from a separate research script, on texts with isnāds and quotations taken out: 10 of 10 books and 84.4% of passages. The two figures differ in method as well as in text. A first version of this page, earlier on 28 Dec, gave 86.7%: until then the hidden book was counted when rare features were left out, and the differences (d) were up to 0.2% too large. **Two works by one author can also be told apart:** al-Bayān from al-Ḥayawān 92.1%, al-Imtāʿ from al-Baṣāʾir 84.2% (28 Dec, same method, in consecutive parts). What speaks for the authors here is that each book, hidden in turn, goes to its own author.

Made with the program itself (القائف 0.4.0 (numbered 0.3.2 when this was made), «مقارنة»). 306 passages of al-Jāḥiẓ (al-Bayān wa-l-tabyīn, al-Bukhalāʾ, al-Burṣān wa-l-ʿurjān, al-ʿUthmāniyya, al-Ḥayawān, Rasāʾil, al-Tarbīʿ wa-l-tadwīr) and 223 of al-Tawḥīdī (Akhlāq al-wazīrayn, al-Baṣāʾir wa-l-dhakhāʾir, al-Imtāʿ wa-l-muʾānasa), about 2,000 words each; 1,086,520 words in all. Isnāds and quotations count as the author's words; verse is left out.

| book | OpenITI file | words |
|---|---|---|
| al-Bayān wa-l-tabyīn | `0255Jahiz.BayanWaTabyin.Shamela0010614-ara1.completed` | 127,825 |
| al-Bukhalāʾ | `0255Jahiz.Bukhala.Shamela0010501-ara1.mARkdown` | 46,666 |
| al-Burṣān wa-l-ʿurjān | `0255Jahiz.BursanWaCurjan.Shamela0010538-ara1.mARkdown` | 27,447 |
| al-ʿUthmāniyya | `0255Jahiz.Cuthmaniyya.Shia003459BK1-ara1.mARkdown` | 51,088 |
| al-Ḥayawān | `0255Jahiz.Hayawan.Shamela0023775-ara1.completed` | 264,104 |
| Rasāʾil | `0255Jahiz.Rasail.Hindawi047090584-ara1` | 87,706 |
| al-Tarbīʿ wa-l-tadwīr | `0255Jahiz.TarbicWaTadwir.Shamela0010670BK21-ara2.mARkdown` | 14,834 |
| Akhlāq al-wazīrayn | `0414AbuHayyanTawhidi.AkhlaqWazirayn.Shamela0012541-ara1.mARkdown` | 54,061 |
| al-Baṣāʾir wa-l-dhakhāʾir | `0414AbuHayyanTawhidi.Basair.JK009288-ara1` | 304,780 |
| al-Imtāʿ wa-l-muʾānasa | `0414AbuHayyanTawhidi.Imtac.Shamela0010521-ara1.mARkdown` | 108,035 |

## 1. Can the program tell them apart?

Hidden in turn: each book. Share of passages given to the right side, both sides weighing the same (guessing gives 50%). The program reports the last row, by logistic regression.

| features | logistic regression | Cosine Delta |
|---|---|---|
| function words + clitics | 80.4% | 88.9% |
| lemmas | 82.8% | 86.4% |
| POS 1-3-grams | 75.8% | 61.9% |
| awzān | 71.4% | 65.3% |
| iʿrāb (functions, links, roles) | 77.3% | 73.3% |
| lemma + function + POS + awzān | 84.3% | 81.9% |
| all of the above + iʿrāb | 87.4% | 81.9% |

All features, logistic regression:

| hidden | side | passages right | verdict |
|---|---|---|---|
| al-Bayān wa-l-tabyīn | al-Jāḥiẓ | 35/63 | al-Jāḥiẓ |
| al-Bukhalāʾ | al-Jāḥiẓ | 23/23 | al-Jāḥiẓ |
| al-Burṣān wa-l-ʿurjān | al-Jāḥiẓ | 14/14 | al-Jāḥiẓ |
| al-ʿUthmāniyya | al-Jāḥiẓ | 25/25 | al-Jāḥiẓ |
| al-Ḥayawān | al-Jāḥiẓ | 131/131 | al-Jāḥiẓ |
| Rasāʾil | al-Jāḥiẓ | 39/43 | al-Jāḥiẓ |
| al-Tarbīʿ wa-l-tadwīr | al-Jāḥiẓ | 7/7 | al-Jāḥiẓ |
| Akhlāq al-wazīrayn | al-Tawḥīdī | 25/26 | al-Tawḥīdī |
| al-Baṣāʾir wa-l-dhakhāʾir | al-Tawḥīdī | 115/144 | al-Tawḥīdī |
| al-Imtāʿ wa-l-muʾānasa | al-Tawḥīdī | 50/53 | al-Tawḥīdī |

## 2. Is each side consistent?

Mean cosine distance between the books (all features): 0.979 within a side, 1.179 between the sides.

| | side | nearer its own side? |
|---|---|---|
| Rasāʾil | al-Jāḥiẓ | yes |
| al-Bayān wa-l-tabyīn | al-Jāḥiẓ | yes |
| al-Bukhalāʾ | al-Jāḥiẓ | yes |
| al-Burṣān wa-l-ʿurjān | al-Jāḥiẓ | yes |
| al-Tarbīʿ wa-l-tadwīr | al-Jāḥiẓ | yes |
| al-ʿUthmāniyya | al-Jāḥiẓ | yes |
| al-Ḥayawān | al-Jāḥiẓ | yes |
| Akhlāq al-wazīrayn | al-Tawḥīdī | yes |
| al-Baṣāʾir wa-l-dhakhāʾir | al-Tawḥīdī | yes |
| al-Imtāʿ wa-l-muʾānasa | al-Tawḥīdī | yes |

## 3. What separates them?

d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. Agree: how many of the leading side's books lean the same way. The ten that separate most are shown, of those that recur in at least five passages; the lemma table leaves out the particles, which have their own. Every feature measured is in `tables.csv`.

> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern prose. It has not been measured on Classical prose. Check each one against its examples.

### Function words and clitics

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| ذلك | +1.70 | 15.9 | 6.01 | 7 of 7 |
| أن | +0.95 | 23.72 | 16.83 | 6 of 7 |
| إنما | +0.86 | 3.24 | 1.76 | 6 of 7 |
| الذي | +0.77 | 7.42 | 5.0 | 6 of 7 |
| إلا | +0.70 | 6.69 | 4.8 | 7 of 7 |
| لم | +0.69 | 9.44 | 6.84 | 7 of 7 |
| ـهم (suffix) | +0.66 | 15.94 | 10.1 | 6 of 7 |
| من | +0.64 | 47.62 | 42.71 | 6 of 7 |
| في | +0.63 | 37.28 | 32.87 | 7 of 7 |
| وـ (proclitic) | +0.59 | 186.96 | 171.83 | 7 of 7 |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| بـ (proclitic) | -0.96 | 23.24 | 28.83 | 3 of 3 |
| ب | -0.95 | 6.3 | 8.87 | 3 of 3 |
| هكذا | -0.84 | 0.16 | 0.72 | 3 of 3 |
| ما | -0.83 | 16.62 | 21.84 | 3 of 3 |
| إلى | -0.82 | 11.09 | 14.79 | 3 of 3 |
| ذاك | -0.81 | 0.24 | 0.75 | 3 of 3 |
| هذا | -0.79 | 9.94 | 14.62 | 3 of 3 |
| يا | -0.72 | 1.74 | 3.6 | 3 of 3 |
| ل | -0.68 | 12.34 | 15.6 | 3 of 3 |
| أنت | -0.66 | 1.07 | 2.07 | 3 of 3 |

### Lemmas

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| كان | +1.11 | 20.78 | 14.39 | 7 of 7 |
| زعم | +1.01 | 1.82 | 0.36 | 7 of 7 |
| ذكر | +0.99 | 3.67 | 1.56 | 7 of 7 |
| جميع | +0.87 | 1.59 | 0.62 | 7 of 7 |
| موضع | +0.82 | 1.3 | 0.54 | 7 of 7 |
| أكثر | +0.76 | 1.37 | 0.69 | 7 of 7 |
| ربما | +0.71 | 0.95 | 0.24 | 7 of 7 |
| أشد | +0.69 | 0.72 | 0.3 | 7 of 7 |
| قط | +0.66 | 0.62 | 0.23 | 7 of 7 |
| كثرة | +0.64 | 0.55 | 0.22 | 7 of 7 |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| طويل | -0.99 | 0.27 | 1.07 | 3 of 3 |
| فعل | -0.67 | 0.73 | 1.4 | 3 of 3 |
| كتب | -0.64 | 0.49 | 1.17 | 3 of 3 |
| عقل | -0.63 | 0.77 | 1.77 | 3 of 3 |
| دنيا | -0.63 | 0.52 | 1.2 | 3 of 3 |
| نفس | -0.61 | 2.46 | 3.96 | 3 of 3 |
| قلب | -0.61 | 0.75 | 1.32 | 3 of 3 |
| أعرابي | -0.60 | 0.79 | 1.83 | 1 of 3 |
| زمان | -0.57 | 0.3 | 0.65 | 3 of 3 |
| نعمة | -0.56 | 0.29 | 0.66 | 3 of 3 |

### Constructions: iʿrāb functions (one word, or two neighbouring words)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| اسم مجرور + مضاف إليه | +1.35 | 12.13 | 8.69 | 7 of 7 | … وكان رجل من **أهل** **الري** يجالسنا فاحتبس عنا … / … وبكرت على **أبي** **رجاء** إلى باب الجسر … |
| مضاف إليه + حرف لا محل له | +1.07 | 9.02 | 6.77 | 7 of 7 | … لو كنت جلدة **استها** **لما** شهدت بهذا … / … وبكرت على أبي **رجاء** **إلى** باب الجسر أحدثه … |
| مضاف إليه | +1.05 | 63.22 | 51.95 | 7 of 7 | … قال أبو **الحسن** … / … وبكرت على أبي **رجاء** إلى باب الجسر … |
| اسم فعل ناسخ | +0.98 | 5.1 | 3.44 | 7 of 7 | … وكان **رجل** من أهل الري … / … ليس في الحيوان **شيء** هو أصبر على … |
| مضاف إليه + مضاف إليه | +0.97 | 8.41 | 5.04 | 6 of 7 | … هو زوج **أخت** **خالتي** … / … الثوب أو خبر **ابن** **المثنى** في سلامة الفروج … |
| حرف لا محل له | +0.94 | 90.57 | 81.35 | 5 of 7 | … شهد مجنون **على** امرأة ورجل بالزناء … / … وبكرت **على** أبي رجاء إلى … |
| اسم مجرور | +0.81 | 41.0 | 36.32 | 7 of 7 | … شهد مجنون على **امرأة** ورجل بالزناء فقال … / … وبكرت على **أبي** رجاء إلى باب … |
| حرف لا محل له + اسم مجرور | +0.81 | 40.87 | 36.14 | 7 of 7 | … شهد مجنون **على** **امرأة** ورجل بالزناء فقال … / … وبكرت **على** **أبي** رجاء إلى باب … |
| فعل ماض + اسم فعل ناسخ | +0.80 | 3.0 | 2.04 | 7 of 7 | … **وكان** **رجل** من أهل الري … / … من أي شيء **كان** **انتباهك** تحت الشجرة … |
| حرف لا محل له + حرف لا محل له | +0.73 | 5.01 | 3.86 | 6 of 7 | … والله **إن** **لو** كنت جلدة استها … / … **إلا** **أن** أحمد بن المثنى … |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| جار ومجرور | -1.44 | 46.85 | 55.87 | 3 of 3 | … عبدك كاذبا فسلط **عليه** كلبك … / … والحرارة وشهوة الإناث **للسفاد** … |
| خبر | -1.22 | 12.79 | 18.33 | 3 of 3 | … **جليس** الملوك ينبغي أن … / … مبطئا خطوه وهو **ساكن** سكت عنه فإن … |
| مبتدأ | -1.16 | 22.48 | 28.77 | 3 of 3 | … إلى الكوفة فبينما **هو** يدور في سككها … / … **الفرس** من طباعه الزهو … |
| مبتدأ + جار ومجرور | -1.04 | 1.56 | 2.58 | 3 of 3 | … **الحمد** **لله** الذي أنجزنا ما … / … البيت الذي فيه **الحيات** **بدخان** حريق قرن الأيل … |
| مبتدأ + خبر | -0.94 | 6.28 | 8.95 | 3 of 3 | … يا هذا **ما** **أكثر** عنايتك برفع سور … / … الإنسان مبطئا خطوه **وهو** **ساكن** سكت عنه فإن … |
| جار ومجرور + خبر | -0.91 | 0.6 | 1.11 | 3 of 3 | … أنت **للأحرار** **غياث** ومفزع ولأهل النعم … / … رأسها ثم يقطعه **بأسنانه** **وأكبر** من ذلك أنه … |
| خبر + مبتدأ | -0.89 | 0.83 | 1.96 | 3 of 3 | … الجاهل **حصر** **والحكيم** حاكم ولم يعرف … / … البوم **مأواه** **ومحله** الخراب يوافقه الليل … |
| فعل ماض + جار ومجرور | -0.88 | 10.45 | 13.04 | 3 of 3 | … واتصل خبره بجعفر **فخر** **لله** ساجدا وقال … / … خطوه وهو ساكن **سكت** **عنه** فإن رآه خاف … |
| فعل أمر | -0.86 | 2.69 | 4.74 | 3 of 3 | … كان عبدك كاذبا **فسلط** عليه كلبك … / … **احتل** لصيدها بأن تعرض … |
| فعل ماض + فعل ماض | -0.85 | 3.67 | 5.19 | 3 of 3 | … نفسك راحلتك إن **رفهتها** **اضطلعت** وإن نفهتها انقطعت … / … أثر وطء الذئب **ارتعد** **وخرج** الدخان من جسده … |

### Constructions: links (what attaches to what)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| عطف على «مضاف إليه» | +0.77 | 8.26 | 5.31 | 6 of 7 | … قوة **اليدين** **والرجلين** … / … كأنها مصابيح عيون **الأسد** **والنمور** والسنانير والأفاعي … |
| عطف على «مفعول به» | +0.71 | 5.05 | 3.5 | 6 of 7 | … وقد أدركت **رواة** المسجديين والمربديين **ومن** لم يرو أشعار … / … من كان رأى **تدليها** عليه ثم **تقلصها** عنه وهروبها منه … |
| عطف جملة على «حرف لا محل له» | +0.67 | 1.93 | 0.7 | 7 of 7 | … لا يقفون إلا **على** الألفاظ المتخيرة والمعاني المنتخبة **وعلى** الألفاظ العذبة والمخارج … / … وهي تعيش **في** الندى **وفي** الماء وفي البر … |
| عطف, linked to the word right before | +0.63 | 29.17 | 23.0 | 5 of 7 | … شهد مجنون على **امرأة** **ورجل** بالزناء فقال الحاكم … / … كأنها مصابيح عيون **الأسد** **والنمور** والسنانير والأفاعي … |
| بدل من «مضاف إليه» | +0.55 | 4.03 | 2.07 | 5 of 7 | … ما فعل ابن **عمك** **فلان** … / … مشهور في أهل **هذه** **الصناعة** … |
| تعلق بـ«حرف لا محل له» | +0.55 | 2.98 | 1.83 | 7 of 7 | … **وعلى** الطبع المتمكن **وعلى** السبك الجيد وعلى … / … **وفي** صعودها **وفي** سعيها خلف الرجل … |
| توكيد, linked to the word right after | +0.55 | 1.97 | 1.21 | 7 of 7 | … **لأنهم** **إن** قللوا من الترياق … / … غير **أن** **خالدا** كان قد جمع … |
| عطف على «اسم مجرور» | +0.51 | 8.38 | 6.38 | 6 of 7 | … شهد مجنون على **امرأة** **ورجل** بالزناء فقال الحاكم … / … عين غول أو **بعض** أولاء السعالى وذهبت نفسي في **ألوان** من المعاني فقمت … |
| عطف على «خبر فعل ناسخ» | +0.50 | 1.28 | 0.69 | 7 of 7 | … التي لا تكون **فاضلة** ولا **ناقصة** … / … بن كسيب وكان **شاعرا** علامة **وراوية** نسابة وكانت له … |
| بدل, linked to 2–3 words before | +0.44 | 2.2 | 1.26 | 5 of 7 | … أخطب على **عبد** الملك **ابن** الحجاج امرأة جميلة … / … وكنت يوما عند **أبي** عبد الله **أحمد** بن أبي دؤاد … |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| تعلق بـ«فعل أمر» | -0.76 | 3.57 | 6.36 | 3 of 3 | … كان عبدك كاذبا **فسلط** **عليه** كلبك … / … **احتل** **لصيدها** بأن تعرض لها … |
| تعلق بـ«حال» | -0.67 | 0.89 | 1.95 | 3 of 3 | … لكازا في الصدور **دفاعا** **في** الظهور طراحا للقلانس … / … ثم سكت **منصتا** **لأصوات** الكلاب التي مع … |
| تعلق, linked to the word right before | -0.63 | 97.76 | 104.67 | 3 of 3 | … كان عبدك كاذبا **فسلط** **عليه** كلبك … / … خطوه وهو ساكن **سكت** **عنه** فإن رآه خاف … |
| بدل من «منادي» | -0.60 | 0.29 | 0.76 | 3 of 3 | … إنك **أيها** **الحارث** لو ذقت حلاوة … / … بإصبعك **يابن** **الخبيثة** … |
| نعت لـ«جار ومجرور» | -0.58 | 3.12 | 4.44 | 3 of 3 | … الحمد **لله** **الذي** أنجزنا ما وعدنا … / … الثور دابة عمول **كدود** **مقدر** جسمه بقدر قوته … |
| تعلق بـ«خبر» | -0.53 | 9.12 | 11.49 | 3 of 3 | … أنت **للأحرار** **غياث** ومفزع ولأهل النعم … / … ثم يقطعه بأسنانه **وأكبر** **من** ذلك أنه يتعلق … |
| عطف على «مبتدأ» | -0.52 | 4.05 | 5.57 | 3 of 3 | … صفة المؤمن **إيمان** في تقى **وحزم** في يقين وقصد … / … الفرس من طباعه **الزهو** **والحرارة** وشهوة الإناث للسفاد … |
| تعلق بـ«صفة» | -0.47 | 1.47 | 2.31 | 3 of 3 | … يكون حافظا للسمر **صابرا** **على** السهر … / … الحريش دابة **صغيرة** **في** جرم الجدي ساكنة … |
| فعل فاعله ضمير مستتر | -0.46 | 162.45 | 175.01 | 1 of 3 | … كان عبدك كاذبا **فسلط** عليه كلبك … / … أثر وطء الذئب **ارتعد** وخرج الدخان من … |
| نعت لـ«خبر» | -0.46 | 2.42 | 3.45 | 2 of 3 | … **غرة** **مباركة** موصول بها الخصب … / … الحريش **دابة** **صغيرة** في جرم الجدي … |

### Awzān

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| أَفْعَل (اسم) | +0.82 | 19.05 | 13.35 | 7 of 7 | al-Jāḥiẓ: آخر، أشد، أعظم، أحسن; al-Tawḥīdī: آخر، أحسن، أولى، أشد |
| يَفْعُل (فعل) | +0.72 | 33.76 | 27.93 | 7 of 7 | al-Jāḥiẓ: يكون، يقول، تكون، تقول; al-Tawḥīdī: يقول، يكون، تقول، تكون |
| فِعال (اسم) | +0.64 | 23.59 | 18.69 | 6 of 7 | al-Jāḥiẓ: كتاب، رجال، نساء، خطاب; al-Tawḥīdī: كتاب، لسان، نساء، رجال |
| أَفْعَل (صفة) | +0.61 | 5.72 | 3.88 | 7 of 7 | al-Jāḥiẓ: أكثر، أول، أبعد، أفضل; al-Tawḥīdī: أول، أكثر، أفضل، أربع |
| أَفْعال (اسم) | +0.56 | 17.26 | 13.56 | 7 of 7 | al-Jāḥiẓ: أصحاب، أعراب، أخبار، أصناف; al-Tawḥīdī: أصحاب، أصحابنا، أحوال، أخلاق |
| فِعْل (اسم) | +0.54 | 31.23 | 26.88 | 6 of 7 | al-Jāḥiẓ: عند، مثل، حين، علم; al-Tawḥīdī: عند، علم، مثل، عنده |
| يَفُل (فعل) | +0.53 | 2.66 | 1.69 | 7 of 7 | al-Jāḥiẓ: يكن، تكن، يقل، ليكن; al-Tawḥīdī: يكن، تكن، ليكن، تقل |
| أَفاعِيل (اسم) | +0.51 | 0.64 | 0.24 | 7 of 7 | al-Jāḥiẓ: أحاديث، أعاجيب، أقاويل، أعاجيبها; al-Tawḥīdī: أحاديث، أراجيف، أعاجيب، أحاديثه |
| فَعْلِيّ (صفة) | +0.47 | 1.5 | 0.85 | 4 of 7 | al-Jāḥiẓ: شعبي، كلبي، نحوي، عبدي; al-Tawḥīdī: شعبي، نحوي، ثوري، كلبي |
| فَعالِيل (اسم) | +0.46 | 0.86 | 0.22 | 6 of 7 | al-Jāḥiẓ: خنازير، عصافير، براذين، براغيث; al-Tawḥīdī: خنازير، براغيث، عصافير، تفاريق |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| فاعِل (صفة) | -0.89 | 7.55 | 11.19 | 3 of 3 | al-Jāḥiẓ: واحد، سائر، ثابت، ثاني; al-Tawḥīdī: كامل، ثاني، وافر، جاهل |
| فَيْعَلُول (اسم) | -0.82 | 0.01 | 0.79 | 3 of 3 | al-Jāḥiẓ: فيلسوف، فيلسوفا; al-Tawḥīdī: فيلسوف، لفيلسوف، فيلسوفا، خيتعور |
| فَعال (اسم) | -0.67 | 17.92 | 22.35 | 3 of 3 | al-Jāḥiẓ: كلام، سلام، طعام، زمان; al-Tawḥīdī: كلام، سلام، زمان، جواب |
| فاعِلة (اسم) | -0.67 | 6.08 | 8.2 | 3 of 3 | al-Jāḥiẓ: واحدة، عامة، جارية، آخرة; al-Tawḥīdī: جارية، آخرة، فائدة، واحدة |
| مَفْعُول (صفة) | -0.67 | 3.44 | 5.52 | 3 of 3 | al-Jāḥiẓ: معروف، مكروه، مشهور، معلوم; al-Tawḥīdī: معروف، مكروه، مشهور، مظلوم |
| فاعِل (اسم) | -0.61 | 21.47 | 25.59 | 3 of 3 | al-Jāḥiẓ: صاحب، شاعر، واحد، صاحبه; al-Tawḥīdī: شاعر، صاحب، كاتب، واحد |
| فُل (فعل) | -0.61 | 5.21 | 7.9 | 3 of 3 | al-Jāḥiẓ: قلت، كنت، قلنا، كنا; al-Tawḥīdī: قلت، كنت، كنا، قل |
| فُعِل (فعل) | -0.57 | 5.25 | 7.25 | 2 of 3 | al-Jāḥiẓ: قيل، قتل، سئل، ذكر; al-Tawḥīdī: قيل، سئل، أتي، قتل |
| أَفْعالِيّ (صفة) | -0.56 | 1.25 | 2.7 | 1 of 3 | al-Jāḥiẓ: أعرابي، لأعرابي، أعرابيا، أنصاري; al-Tawḥīdī: أعرابي، لأعرابي، أعرابيا، أعرابيك |
| فَعِل (فعل) | -0.55 | 11.04 | 13.54 | 3 of 3 | al-Jāḥiẓ: سمعت، شاء، سمع، رضي; al-Tawḥīdī: سمعت، رضي، سمع، شاء |

## 4. Vocabulary and quotation

### Vocabulary richness

Measured on lemmas, in pieces of the same length; mean ± 95% interval. Higher is richer, except Yule's K. «Usual difference» is how far apart two sides of this size often are when nothing separates them.

| measure | al-Jāḥiẓ | al-Tawḥīdī | usual difference | beyond it? |
|---|---|---|---|---|
| MATTR | 0.497 ± 0.005 | 0.563 ± 0.006 | 0.043 | yes |
| MTLD | 61.6 ± 1.9 | 88.0 ± 3.7 | 22.3 | yes |
| Yule's K | 97.2 ± 2.8 | 82.1 ± 2.2 | 24.1 | no |
| words used once (share) | 0.257 ± 0.004 | 0.325 ± 0.006 | 0.039 | yes |

### Quotation, per 1,000 words

Near-exact wording only, so hadith are undercounted.

| | al-Jāḥiẓ | al-Tawḥīdī |
|---|---|---|
| Qur'an | 1.34 (828) | 1.17 (548) |
| hadith | 0.39 (240) | 0.33 (154) |
| proverbs | 0.34 (211) | 0.27 (125) |

## 5. The passages

![passages on the first two principal components](chunks.png)

# al-Jāḥiẓ vs al-Tawḥīdī

> **Made again on 30 Dec 2026** with version 0.5.0, which counts five kinds of features in place of seven. With version 0.4.0 the figure was 87.4%, also 10 of 10 books. The five kinds were agreed on before any figure was seen, to end double counting. As first tried, with more constructions and words, they gave 80.6%; how many of these the test takes was then set on other writers. On average the change costs 0.6 points over 71 other pairs of classical writers and 0.6 over 60 pairs of modern ones, so the drop here is larger than most. al-Bayān goes to al-Jāḥiẓ by one passage only. **Two works by one author can also be told apart:** al-Bayān from al-Ḥayawān 92.1%, al-Imtāʿ from al-Baṣāʾir 82.6% (in consecutive parts). What speaks for the authors here is that each book, hidden in turn, goes to its own author.

Made with the program itself (القائف 0.5.0, «مقارنة»). 306 passages of al-Jāḥiẓ (al-Bayān wa-l-tabyīn, al-Bukhalāʾ, al-Burṣān wa-l-ʿurjān, al-ʿUthmāniyya, al-Ḥayawān, Rasāʾil, al-Tarbīʿ wa-l-tadwīr) and 223 of al-Tawḥīdī (Akhlāq al-wazīrayn, al-Baṣāʾir wa-l-dhakhāʾir, al-Imtāʿ wa-l-muʾānasa), about 2,000 words each; 1,086,520 words in all. Isnāds and quotations count as the author's words; verse is left out.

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
| Particles and pronouns | 81.7% | 88.9% |
| Awzān | 71.4% | 65.3% |
| Syntactic functions (of words and attached pronouns) | 81.2% | 75.1% |
| Constructions (two neighbours; what a word is linked to) | 69.1% | 65.6% |
| Vocabulary (nouns, verbs, adjectives) | 72.8% | 84.7% |
| all five | 83.5% | 83.9% |

All features, logistic regression:

| hidden | side | passages right | verdict |
|---|---|---|---|
| al-Bayān wa-l-tabyīn | al-Jāḥiẓ | 32/63 | al-Jāḥiẓ |
| al-Bukhalāʾ | al-Jāḥiẓ | 23/23 | al-Jāḥiẓ |
| al-Burṣān wa-l-ʿurjān | al-Jāḥiẓ | 14/14 | al-Jāḥiẓ |
| al-ʿUthmāniyya | al-Jāḥiẓ | 25/25 | al-Jāḥiẓ |
| al-Ḥayawān | al-Jāḥiẓ | 128/131 | al-Jāḥiẓ |
| Rasāʾil | al-Jāḥiẓ | 38/43 | al-Jāḥiẓ |
| al-Tarbīʿ wa-l-tadwīr | al-Jāḥiẓ | 7/7 | al-Jāḥiẓ |
| Akhlāq al-wazīrayn | al-Tawḥīdī | 24/26 | al-Tawḥīdī |
| al-Baṣāʾir wa-l-dhakhāʾir | al-Tawḥīdī | 107/144 | al-Tawḥīdī |
| al-Imtāʿ wa-l-muʾānasa | al-Tawḥīdī | 47/53 | al-Tawḥīdī |

## 2. Is each side consistent?

Mean cosine distance between the books (all features): 0.976 within a side, 1.181 between the sides.

| | side | nearer its own side? |
|---|---|---|
| Rasāʾil | al-Jāḥiẓ | yes |
| al-Bayān wa-l-tabyīn | al-Jāḥiẓ | yes |
| al-Bukhalāʾ | al-Jāḥiẓ | yes |
| al-Burṣān wa-l-ʿurjān | al-Jāḥiẓ | yes |
| al-Tarbīʿ wa-l-tadwīr | al-Jāḥiẓ | no |
| al-ʿUthmāniyya | al-Jāḥiẓ | yes |
| al-Ḥayawān | al-Jāḥiẓ | yes |
| Akhlāq al-wazīrayn | al-Tawḥīdī | yes |
| al-Baṣāʾir wa-l-dhakhāʾir | al-Tawḥīdī | yes |
| al-Imtāʿ wa-l-muʾānasa | al-Tawḥīdī | yes |

## 3. What separates them?

d: difference of the means in standard deviations (0.8 or more is large). Rates per 1,000 words, or per 1,000 of the kind. Agree: how many of the leading side's books lean the same way. The ten that separate most are shown, of those that recur in at least five passages. Every feature measured is in `tables.csv`.

> **On the constructions:** the iʿrāb model is right about 92% of the time on unseen Qur'an verses and on 374 words of modern prose. It has not been measured on Classical prose. Check each one against its examples.

### Particles and pronouns

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| ذلك | +1.70 | 15.78 | 5.97 | 7 of 7 |
| أن | +0.95 | 23.54 | 16.74 | 6 of 7 |
| إنما | +0.86 | 3.21 | 1.75 | 6 of 7 |
| الذي | +0.77 | 7.37 | 4.97 | 6 of 7 |
| ربما | +0.71 | 1.12 | 0.29 | 7 of 7 |
| لم | +0.69 | 9.37 | 6.8 | 7 of 7 |
| إلا | +0.69 | 6.64 | 4.77 | 7 of 7 |
| الضمير المتصل «ـهم» | +0.66 | 15.82 | 10.04 | 6 of 7 |
| من | +0.63 | 47.26 | 42.49 | 6 of 7 |
| في | +0.61 | 37.0 | 32.69 | 7 of 7 |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| «ب» المتصلة بأول الكلمة | -0.97 | 23.06 | 28.67 | 3 of 3 |
| الباء مع ضمير (به، بها) | -0.96 | 6.26 | 8.82 | 3 of 3 |
| ما | -0.84 | 16.49 | 21.72 | 3 of 3 |
| هكذا | -0.84 | 0.16 | 0.71 | 3 of 3 |
| إلى | -0.83 | 11.0 | 14.7 | 3 of 3 |
| ذاك | -0.81 | 0.24 | 0.75 | 3 of 3 |
| هذا | -0.79 | 9.86 | 14.55 | 3 of 3 |
| يا | -0.72 | 1.73 | 3.58 | 3 of 3 |
| اللام مع ضمير (له، لها) | -0.68 | 12.25 | 15.51 | 3 of 3 |
| أنت | -0.66 | 1.06 | 2.06 | 3 of 3 |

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

### Syntactic functions (of words and attached pronouns)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| اسم فعل ناسخ | +0.99 | 11.53 | 8.18 | 7 of 7 | … وكان **رجل** من أهل الري … / … ليس في الحيوان **شيء** هو أصبر على … |
| اسم مجرور | +0.95 | 71.27 | 60.13 | 7 of 7 | … شهد مجنون على **امرأة** ورجل بالزناء فقال … / … وبكرت على **أبي** رجاء إلى باب … |
| مضاف إليه | +0.78 | 171.57 | 156.0 | 7 of 7 | … قال أبو **الحسن** … / … وبكرت على أبي **رجاء** إلى باب الجسر … |
| خبر فعل ناسخ | +0.57 | 8.17 | 6.25 | 7 of 7 | … إن لو كنت **جلدة** استها لما شهدت … / … كنت في منزلي **نائما** في ظلمة وقد … |
| تمييز | +0.53 | 3.19 | 2.14 | 7 of 7 | … هذه خمسة وعشرون **دينارا** وثمن أذنيها ثمانية … / … ذلك أطول الحيوان **عمرا** … |
| ظرف مكان | +0.52 | 10.29 | 8.67 | 5 of 7 | … عنا فأتيته فجلست **معه** على بابه وإذا … / … مارمت حتى مر **معي** إلى الصيدلاني فأريته … |
| اسم حرف ناسخ | +0.41 | 20.59 | 18.2 | 5 of 7 | … لا **بأس** علي ولكن الأسد … / … وأصحابنا يزعمون أن **لعاب** الأفاعي لا يعمل … |
| ظرف زمان | +0.39 | 11.75 | 10.43 | 5 of 7 | … وكان عند الحجاج **يوما** فهاجت به مرته … / … فبينا نحن عنده **إذ** دخل عليه بعض … |
| مستثنى | +0.39 | 0.54 | 0.32 | 7 of 7 | … غاية النحويين إلا **كل** شعر فيه أعراب … / … ليس بحجة إلا **قولها** فقط ولكن الأمور … |
| فعل مضارع | +0.37 | 71.5 | 66.88 | 3 of 7 | … **تشهد** أنك رأيته يدخله … / … إلى باب الجسر **أحدثه** بالحديث فقال لي … |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| خبر | -1.04 | 22.15 | 30.29 | 3 of 3 | … **جليس** الملوك ينبغي أن … / … مبطئا خطوه وهو **ساكن** سكت عنه فإن … |
| جار ومجرور | -1.03 | 81.06 | 92.2 | 3 of 3 | … عبدك كاذبا فسلط **عليه** كلبك … / … والحرارة وشهوة الإناث **للسفاد** … |
| مبتدأ | -0.91 | 38.91 | 47.5 | 3 of 3 | … إلى الكوفة فبينما **هو** يدور في سككها … / … **الفرس** من طباعه الزهو … |
| فعل أمر | -0.82 | 4.57 | 7.74 | 3 of 3 | … كان عبدك كاذبا **فسلط** عليه كلبك … / … **احتل** لصيدها بأن تعرض … |
| منادى | -0.65 | 1.26 | 2.36 | 3 of 3 | … **اللهم** إن كان عبدك … / … فإن كنت يا **رب** قبلت هذا مني … |
| المفعول لأجله | -0.55 | 0.33 | 0.62 | 3 of 3 | … **ارتياعا** للأولى وارتياحا للأخرى … / … فرت منه كلها **خوفا** … |
| فاعل: ضمير مستتر | -0.49 | 108.19 | 114.99 | 3 of 3 | … كان عبدك كاذبا **فسلط** عليه كلبك … / … أثر وطء الذئب **ارتعد** وخرج الدخان من … |
| خبر حرف ناسخ | -0.26 | 1.71 | 2.08 | 3 of 3 | … يقين أني بك **ضنين** وعلى التمسك بما … / … قرنان طويلان كأنهما **منشاران** تنشر بهما الشجر … |
| مفعول به | -0.25 | 63.23 | 65.89 | 2 of 3 | … كاذبا فسلط عليه **كلبك** … / … وإن وطيء الفرس **أثر** وطء الذئب ارتعد … |
| فعل ماض | -0.24 | 117.95 | 122.9 | 1 of 3 | … اللهم إن **كان** عبدك كاذبا فسلط … / … وإن **وطيء** الفرس أثر وطء … |

### Constructions (two neighbours; what a word is linked to)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| اسم مجرور + مضاف إليه | +1.50 | 26.81 | 18.39 | 7 of 7 | … وكان رجل من **أهل** **الري** يجالسنا فاحتبس عنا … / … وبكرت على **أبي** **رجاء** إلى باب الجسر … |
| مضاف إليه + مضاف إليه | +1.05 | 18.44 | 10.75 | 7 of 7 | … هو زوج **أخت** **خالتي** … / … الثوب أو خبر **ابن** **المثنى** في سلامة الفروج … |
| فعل ماض + اسم فعل ناسخ | +0.88 | 6.62 | 4.33 | 7 of 7 | … **وكان** **رجل** من أهل الري … / … من أي شيء **كان** **انتباهك** تحت الشجرة … |
| مضاف إليه + معطوف | +0.81 | 15.68 | 10.69 | 7 of 7 | … وأتيت باب بني **تبر** **وإذا** الرجال صتيتان وإذا … / … كأنها مصابيح عيون **الأسد** **والنمور** والسنانير والأفاعي … |
| معطوف على «مضاف إليه» | +0.76 | 7.04 | 4.55 | 7 of 7 | … قوة **اليدين** **والرجلين** … / … كأنها مصابيح عيون **الأسد** **والنمور** والسنانير والأفاعي … |
| اسم حرف ناسخ + مضاف إليه | +0.75 | 2.37 | 1.4 | 7 of 7 | … خيل إلي أن **أبناء** **أولئك** الشعراء لا يستطيعون … / … وأصحابنا يزعمون أن **لعاب** **الأفاعي** لا يعمل في … |
| معطوف على «مفعول به» | +0.69 | 4.33 | 3.01 | 6 of 7 | … وقد أدركت **رواة** المسجديين والمربديين **ومن** لم يرو أشعار … / … من كان رأى **تدليها** عليه ثم **تقلصها** عنه وهروبها منه … |
| فعل مضارع + اسم فعل ناسخ | +0.68 | 1.94 | 1.01 | 7 of 7 | … وتعود بعد أيام **فسيكون** **ما** تحب … / … كيف **يكون** **نفعه** إذا كان الترياق … |
| مفعول به + مضاف إليه | +0.67 | 9.66 | 7.79 | 7 of 7 | … ترى **بساتين** **هزار** مرد هذه ما … / … وددت أني رأيت **موضع** **القطرة** من قميص الصيدلاني … |
| جملة معطوفة على «حرف لا محل له» | +0.66 | 1.68 | 0.6 | 7 of 7 | … لا يقفون إلا **على** الألفاظ المتخيرة والمعاني المنتخبة **وعلى** الألفاظ العذبة والمخارج … / … وهي تعيش **في** الندى **وفي** الماء وفي البر … |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree | examples |
|---|---|---|---|---|---|
| مبتدأ + جار ومجرور | -0.97 | 3.44 | 5.46 | 3 of 3 | … **الحمد** **لله** الذي أنجزنا ما … / … البيت الذي فيه **الحيات** **بدخان** حريق قرن الأيل … |
| جار ومجرور + خبر | -0.87 | 1.31 | 2.33 | 3 of 3 | … أنت **للأحرار** **غياث** ومفزع ولأهل النعم … / … رأسها ثم يقطعه **بأسنانه** **وأكبر** من ذلك أنه … |
| خبر + مبتدأ | -0.86 | 1.83 | 4.13 | 3 of 3 | … الجاهل **حصر** **والحكيم** حاكم ولم يعرف … / … البوم **مأواه** **ومحله** الخراب يوافقه الليل … |
| مبتدأ + خبر | -0.85 | 13.83 | 19.03 | 3 of 3 | … يا هذا **ما** **أكثر** عنايتك برفع سور … / … الإنسان مبطئا خطوه **وهو** **ساكن** سكت عنه فإن … |
| جار ومجرور + جار ومجرور | -0.76 | 7.23 | 9.84 | 3 of 3 | … بي خبر الفترة **في** **إلمامها** وانحسارها ونبأ الشكاة … / … وثاقها على سكون **منها** **بهذه** الحيلة … |
| فعل ماض + فعل ماض | -0.75 | 8.12 | 11.07 | 3 of 3 | … نفسك راحلتك إن **رفهتها** **اضطلعت** وإن نفهتها انقطعت … / … أثر وطء الذئب **ارتعد** **وخرج** الدخان من جسده … |
| متعلق بـ«فعل أمر» | -0.75 | 3.05 | 5.42 | 3 of 3 | … كان عبدك كاذبا **فسلط** **عليه** كلبك … / … **احتل** **لصيدها** بأن تعرض لها … |
| فعل ماض + جار ومجرور | -0.69 | 23.13 | 27.79 | 3 of 3 | … واتصل خبره بجعفر **فخر** **لله** ساجدا وقال … / … خطوه وهو ساكن **سكت** **عنه** فإن رآه خاف … |
| متعلق بـ«حال» | -0.68 | 0.75 | 1.66 | 3 of 3 | … لكازا في الصدور **دفاعا** **في** الظهور طراحا للقلانس … / … ثم سكت **منصتا** **لأصوات** الكلاب التي مع … |
| مبتدأ + فعل ماض | -0.66 | 2.93 | 4.14 | 2 of 3 | … **فلان** **لبس** المعصفر وفلان كانت … / … فإذا **هي** **صارت** في حجر الفتاة … |

### Vocabulary (nouns, verbs, adjectives)

**Used more by al-Jāḥiẓ**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| كان | +1.16 | 33.37 | 22.22 | 7 of 7 |
| ذكر | +1.03 | 5.83 | 2.39 | 7 of 7 |
| زعم | +1.02 | 2.9 | 0.56 | 7 of 7 |
| جميع | +0.89 | 2.53 | 0.95 | 7 of 7 |
| موضع | +0.85 | 2.06 | 0.83 | 7 of 7 |
| أكثر | +0.80 | 2.17 | 1.07 | 7 of 7 |
| أشد | +0.71 | 1.16 | 0.47 | 7 of 7 |
| ليس | +0.69 | 5.73 | 3.83 | 6 of 7 |
| قط | +0.68 | 1.0 | 0.35 | 7 of 7 |
| ناس | +0.67 | 5.65 | 3.6 | 7 of 7 |

**Used more by al-Tawḥīdī**

| feature | d | al-Jāḥiẓ | al-Tawḥīdī | agree |
|---|---|---|---|---|
| طويل | -0.97 | 0.43 | 1.64 | 3 of 3 |
| كاتب | -0.84 | 0.18 | 1.05 | 3 of 3 |
| سر | -0.76 | 0.31 | 0.92 | 3 of 3 |
| أدب | -0.66 | 0.34 | 0.95 | 3 of 3 |
| فعل | -0.64 | 1.17 | 2.17 | 3 of 3 |
| عقل | -0.61 | 1.22 | 2.73 | 3 of 3 |
| كتب | -0.60 | 0.79 | 1.8 | 3 of 3 |
| حكمة | -0.60 | 0.3 | 0.82 | 3 of 3 |
| دنيا | -0.59 | 0.83 | 1.84 | 3 of 3 |
| أعرابي | -0.58 | 1.26 | 2.78 | 1 of 3 |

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

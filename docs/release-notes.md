<div dir="rtl">

الإصدار الخامس من **القائف: المحلل الأسلوبي الإحصائي**. **لا يفتح هذا الإصدار مكتبة الإصدارات السابقة كما هي.** إن كانت عندك مكتبة منها فانقل الملفين library.db وoriginals.db من مجلدها إلى مجلد آخر، ثم افتح البرنامج وأضف library.db بزر «أضف مكتبة»، فتعود كتبك وتحليلها بلا إعادة. ولا تنتقل المجموعات ولا العيّنات التي راجعتها. والمسرحيات يصير نوعها «نوع آخر»، فاختره من جديد.

**الجديد في 0.5.0**

- **مقارنة وصفية:** نوع جديد من المقارنة يضع من كاتبين إلى خمسة في جدول واحد، والصفوف نفسها لهم جميعًا، فترى فيمَ يتفقون وفيمَ يختلفون. تحت كل رقم أقل ما بلغه وأكثره في كتب الكاتب، أو في مقاطع الكتاب إن كان واحدًا، ولك أن تضيف كلمة أو جذرًا أو وزنًا أو وظيفة نحوية تعدّها في النصوص كلها. ولا يحكم البرنامج فيها على شيء. **والمقارنة القديمة اسمها الآن «مقارنة تحليلية».**
- **وصف الأسلوب** صار يصف الكاتب في نفسه، ولا يدخل فيه كتاب آخر من مكتبتك. حُذف منه «ما يميزه عن بقية مكتبتك» وموضعه من المكتبة في تنوّع المفردات ونسبة الاقتباس في بقية المكتبة، لأنها كانت تتغير بما تضيفه من كتب: أديب حديث أمام مكتبة أكثرها من التراث يظهر مختلفًا في كل شيء. 
- **ما يميز الكاتب** تعرفه الآن من المقارنة وحدها، وأنت تختار بمن تقيسه. فوق كل وصف زر «قارنه بغيره» يفتح المقارنة وهو في طرفها الأول.
- **طول الجملة** حُذف من البرنامج. كان يُحسب بعلامات الترقيم، وهي في كتب التراث من وضع المحقق، فلا يدل على أسلوب الكاتب.
- **إعراب الجمل في «راجع عيّنة»:** ترى تحت أول كلمة من الجملة وظيفتها (خبر، صفة، حال…) وتحكم عليها، مع القراءة والإعراب في عيّنة واحدة. وعند النتيجة تُخرج من الحساب ما لم تنظر فيه. تعلّمه البرنامج من القرآن وحده ولم نقس دقته في النثر، فلا يدخل في التقارير، ومراجعاتكم تعيننا على قياسه.
- **تحليل أسرع:** كانت مكتبة الحساب (numpy) تشغل المعالج كله بلا فائدة وتزاحم التحليل. على جهاز فيه Core i5-1135G7 صارت السرعة 448 كلمة في الثانية، وكانت نحو 256. والنتائج هي نفسها.
- **مسرحية شعرية ومسرحية نثرية:** نوعان مكان «مسرحية». ولا يُعدّ فيهما إلا كلام الشخصيات: أسماء المتكلمين والإرشادات المسرحية تبقى في مواضعها خارج العدّ.
- **الشعر في ملفات EPUB من هنداوي:** كان أكثره يُقرأ نثرًا، لأن كل شطر في سطر. صار البرنامج يعرفه، فيخرج الشعر المقتبس في كتب النثر من العدّ كما في غيرها. **فأعد تحليل كتبك التي من هنداوي.**
- **المعتاد من الفرق من كتبك أنت:** في الإعدادات تختار الكتب التي يُحسب منها الحد الذي يُعتدّ به في ثراء المفردات، وتُكتب في أول المقارنة التحليلية. وفي الدليل معادلته وقواعد اختيارها.
- **أمثلة في قسم «الطرق الإحصائية» من الدليل:** مع كل طريقة مثال محسوب، أكثرها من مقارنة بين الجاحظ والتوحيدي.
- **اسم العمل:** خانة في بيانات الكتاب تجعل أجزاء العمل الواحد كتابًا واحدًا في هذا الحساب.
- **سنة التأليف:** إن كتبت سنة بعد وفاة المؤلف قال لك البرنامج إنها سنة الكتابة لا سنة النشر، وماذا تفعل بكتاب نُشر بعد وفاة صاحبه.
- **عيّنات الكتاب معًا:** تُجمع عيّنات الكتاب كلها في نتيجة واحدة، وصارت تظهر أيضًا تحت نتيجة كل عيّنة.
- **المكتبة كلها** صارت اسمًا في المعادلات، فتكتب: المكتبة كلها − طه حسين. وفي الدليل كيف تقارنه بكتّاب نوعه أو بمعاصريه.
- **خمسة أنواع في كل تقرير:** الأدوات والضمائر، والأوزان، والوظائف النحوية، والتراكيب، والمفردات. وهي نفسها في الجداول والقوائم والاختبار و«من الكاتب؟». كانت سبعة يكرر بعضها بعضًا: الأدوات تُعدّ مرة أخرى في المفردات، والارتباط الواحد يُعدّ مرتين.
- **الوظائف النحوية** جدول جديد، ويدخل فيه الضمير المتصل: هاء «رأيته» مفعول به. كان عدد المفعول به في التقارير نحو نصف الحقيقي. والفاعل ثلاثة صفوف: ظاهر ومتصل ومستتر.
- **النسب في المقارنة و«من الكاتب؟» تختلف عن تقاريرك القديمة** بسبب ذلك، والكتب لا تحتاج إلى إعادة تحليل. فلا تقارن نسبة من 0.4.0 بنسبة من 0.5.0.
- **الأفعال والأسماء والصفات** لكل منها قائمة في «القوائم الطويلة»، فيها أكثر 100 كلمة ومعدلها في كل ألف، مكان قائمة المفردات الواحدة. وذلك في وصف الأسلوب والمقارنة الوصفية.
- **الأفعال لكل نعت:** رقم جديد في وصف الأسلوب وفي نوعي المقارنة، وهو صورة أولى من معادلة بوزيمان كما طبّقها سعد مصلوح. وفي الدليل ما بين العدّين من فروق.
- **ترتيب الوصف** جديد: الأسلوب أولًا، والمفردات التي تتبع الموضوع أخيرًا.
- **هل تجمع المجموعةَ سمات مشتركة؟** انتقل هذا السؤال من وصف المجموعة إلى المقارنة، ويُجاب عنه بالقياس إلى كتّاب الطرف الآخر لا إلى المكتبة كلها، **فقد يختلف الجواب عن تقاريرك القديمة.**

**الجديد في 0.4.0**

**قد تختلف بعض الأرقام عن تقاريرك القديمة:** الشعر في الدواوين والمسرحيات، والاقتباس في كل ألف كلمة، وعدد الكلمات في النصوص المشكولة، وحجم الفرق، ومتى يمتنع «من الكاتب؟» عن الجواب. وتفصيل كل منها فيما يلي. فإن كنت تكتب بحثًا فاذكر رقم الإصدار الذي استعملته.

- **أرسل كتبًا:** علّم على كتب في مكتبتي واضغط «أرسلها»، فيكتب البرنامج ملفًا فيه هذه الكتب وحدها ببياناتها، بلا مجموعاتك ولا مراجعاتك. وتختار: النصوص وحدها، وهو ملف صغير يحلّل كتبَه جهازُ من يستقبلها، أو النصوص مع تحليلها، وهو أكبر كثيرًا وكتبه جاهزة. ويضيفها المستقبل بزر «أضف مكتبة»، **ويحتاج إلى هذا الإصدار.**
- **تحديث التحليل من ملف:** إذا كان الكتاب عندك وتحليله في الملف أحدث، أو كان تحليله عندك لم يكتمل، عرض «أضف مكتبة» أن يحدّث تحليله وحده، وتبقى بياناته ومجموعاته. فلك أن تحلّل كتبك في جهاز سريع وتنقل التحليل إلى جهاز أبطأ.
- **المكتبات الكبيرة:** تُعرض الكتب خمسين في كل صفحة، في مكتبتك وعند إضافة كتب جديدة، فلا تتأخر الكتابة إذا أضفت مئات الكتب معًا. وفي مكتبتي خانة بحث، وقسم للمجموعات وحدها.
- **البرنامج أخف في أثناء العمل:** كان يقرأ ملف المكتبة كله تقريبًا كل ثانيتين ونصف ليعرف ما اكتمل. صار يقرأ فهرسًا صغيرًا، يضيفه مرة واحدة عند أول تشغيل. ولا يتغير شيء من كتبك ولا نتائجك.
- **الملفات غير المقبولة:** كان البرنامج يقبل ملفات ليست نصوصًا، ككتب كيندل والصور والملفات المضغوطة، ويحللها كأنها كتب، فيطول التحليل بلا فائدة. صار ينظر في ما داخل الملف، فيرفضه ويقول ما هو وما تفعل. **إن كان في مكتبتك كتاب كلماته غير مفهومة فاحذفه.** ولم يعد يقبل صفحات الإنترنت (html).
- **تقرير عن مشكلة:** زر في الإعدادات يكتب ملفًا فيه ما يعيننا على فهم البطء أو العطل: الجهاز والذاكرة وعدد الكتب وما تأخر في الصفحة. ليس فيه أسماء كتبك ولا نصوصها، تقرؤه وترسله أنت، والبرنامج لا يرسل شيئًا.
- **من الكاتب؟** إذا كان أقرب الكتّاب إلى النص ممن جعلته «للمقارنة فقط» سمّاه التقرير، وعرض درجاته تحت المرشحين.
- **الشبه في «من الكاتب؟»** صار وصفًا، مثل «أقرب من غيره» و«غيره أقرب»، بدل النسبة المئوية. فقد كانت 100٪ تُقرأ حكمًا بأنه الكاتب، وهي لا تقول إلا أنه الأقرب بين كتّاب مكتبتك. والأعداد باقية في «احفظ الأرقام». ولا يسمّي البرنامج أحد المرشحين إذا كان كاتب «للمقارنة فقط» أقرب منه إلى النص.
- **الكتب المختلف في نسبتها** صارت مجموعة جاهزة، فتكتب مثلًا: الجاحظ − مختلف في نسبته. وإذا كان في اختيارك كتاب منها نبّهك البرنامج، وتستبعده بضغطة.
- **الأمثال:** لم يعد البرنامج يعدّ عناوين الأبواب، مثل «الباب التاسع عشر»، أمثالًا. وتُصحَّح كتبك وحدها حين تطلب تقريرًا.
- **القوائم الطويلة في وصف مجموعة من الكتّاب** صارت مرتبة بحسب المعدل الذي أمامها، وفيه لكل كاتب وزن واحد. كانت مرتبة بحسب عدد المرات، فيغلب فيها صاحب الكتب الكثيرة. ولم تتغير الأرقام.
- **تصحيح الإملاء (في الكتب التي تضيفها بعد التحديث، أو تعيد تحليلها):** لم يعد البرنامج يقسم الكلمة كلمتين. وصار ينظر في إملاء الكتاب كله لا في كل مقطع وحده، ويكتب «شىء» «شيء». وإذا لم تُقرأ الكلمة كما طُبعت، مثل «الاسلام» في كتاب يكتب الهمزات، صحّحها، إلا في الكتب السليمة الإملاء فلا يمسّها.
- **الاقتباس:** حذفنا التفريق بين «صريح» و«منسوج» من التقرير، لأنه كان يتبع طول الاقتباس وعلامات الترقيم أكثر مما يتبع طريقة الكاتب، **فلا تعتمد عليه في تقاريرك القديمة.** والأعداد نفسها باقية.
- **أعد التحليل:** زر جديد في مكتبتي يحلّل كتبك من جديد إذا تحسّن البرنامج، ولا يطلب ملفاتها، وتبقى بياناتها ومجموعاتها. يقرأ أولًا ما حفظه من ملفاتها، فإن تغيّر نص كتاب بذلك فلا نتائج له حتى يكتمل تحليله، وما عدا ذلك تبقى نتائجه القديمة حتى تجهز الجديدة. ولا يبدأ وحده. **الذي تستفيده كتبك منه الآن هو تصحيح الإملاء.**
- **إضافة ملف الكتاب مرة أخرى** تضع نصه مكان القديم، ولا تحذف عيّناتك المراجَعة كما كان يحدث. والكتب التي أضفتها قبل 0.3 يقول البرنامج أيها يحتاج إلى ذلك.
- **حذف الكتب:** كان حجم library.db لا ينقص بعد الحذف، ويبقى فيه نص الكتاب المحذوف وتحليله وإن لم يعرضهما البرنامج. صار المحذوف يُمحى من الملف نفسه ومن originals.db، ويصغر الملفان. ويُنظَّف ما بقي من حذف قديم مرة واحدة بعد أول تشغيل. **فإن حذفت كتبًا من قبل فافتح البرنامج بهذا الإصدار قبل أن ترسل مكتبتك إلى أحد.**
- **الملفات الأصلية:** يحفظ البرنامج نسخة مضغوطة من نص كل ملف تضيفه، ومعها بيانات الكتاب، في جهازك وحده، في الملف originals.db. منها يعيد التحليل ومنها يرسل الكتب. وإن ضاع library.db فأضف originals.db بزر «أضف مكتبة» تعد كتبك ببياناتها.
- **النوع والسنوات من الملف:** يقرأ البرنامج النوع وسنة التأليف وسنة وفاة المؤلف من وسوم EPUB وكلمات Word المفتاحية، مثل «رواية» و«كُتب 1926م» و«توفي 1937م»، فلا تكتبها كتابًا كتابًا. والتفصيل في الدليل.
- **سنة لا تصلح** في كتاب واحد، مثل 1937هـ، لم تعد تمنع ظهور قائمة الأسماء في المقارنة والوصف.
- **دواوين الشعر والمسرحيات:** كان خطأ منذ الإصدار الأول يُسقط أبياتها من العدّ، ويرفض الديوان بحجة أنه قصير. صُحّح، **فأعد تحليل ما عندك من نوع «شعر» و«مسرحية»، وأضف ما رُفض مرة أخرى.**
- **عدد الكلمات في النصوص المشكولة:** كان البرنامج يعدّ الكلمة المشكولة كلمتين أو أكثر، فيزيد العدد نحو 12٪ في كتب هنداوي، وقد يبلغ ثلاثة أضعاف في النص المشكول كله. يُصحَّح العدد في مكتبتك وحده عند أول تشغيل. ولم تتأثر الأوزان ولا المفردات ولا المقارنات، أما الاقتباس في كل ألف كلمة فكان أقل من حقيقته في هذه الكتب. وكانت مقاطعها أقصر من المقصود، ويصلحها «أعد التحليل».
- **كتاب كُتب بين زمنين،** مثل 1790–1810م، يظهر الآن في مجموعات القرن الهجري والقرن الميلادي معًا. كان يظهر في الهجري وحده.
- **النصوص الخالية من علامات الترقيم،** كبعض الكتب الممسوحة ضوئيًّا: كانت الفقرة الطويلة منها تبقى مقطعًا واحدًا مهما طالت، وصارت تُقسم كغيرها. وهذا في الكتب التي تضيفها بعد التحديث.
- **الكتاب نفسه** لا يُضاف مرتين إذا وصل طلبان في اللحظة نفسها.
- **دقة الإحصاء:** النص المخفي في الاختبار لم يعد له أي أثر في اختيار الخصائص التي تُقاس، وصُحّح حساب حجم الفرق (d)، وكان يزيد قليلًا على حقيقته. وتتغير الأرقام في المقارنات تغيرًا يسيرًا: دون 1٪ في الكتب الطويلة، وأكثر من ذلك في النصوص القصيرة. ولا يلزم تحليل الكتب من جديد، بل إعادة التقرير.
- **أضف مكتبة:** صار البرنامج يعدّ الخصائص بنفسه من كلمات الكتاب المنقول، ولا يأخذ الأعداد من الملف، ويتأكد أن التحليل تحليل هذا النص. فلا تدخل أرقام تالفة أو مصنوعة في نتائجك. ويستغرق النقل وقتًا أطول قليلًا.
- **امتلاء القرص** في أثناء نقل مكتبة يظهر الآن برسالة واضحة، ولا يبقى الملف الناقص في جهازك.

| | |
|---|---|
| **ويندوز** | نزّل `AlQaif-0.5.0-Windows-Setup.exe` وافتحه. إن ظهرت رسالة «Windows protected your PC» فاضغط More info ثم Run anyway، لأن البرنامج غير موقّع بشهادة تجارية. |
| **لينكس** | نزّل `AlQaif-0.5.0-Linux-x86_64.tar.gz`، فكّه، ثم شغّل `./install.sh`. يحتاج ذلك كله إلى نحو 1.5 غيغابايت، ويتأكد المثبّت من سلامة الملفات قبل التثبيت. |
| **الدليل** | `AlQaif-0.5.0-Manual-Arabic.pdf`، وفيه شرح الطرق الإحصائية. وهو في البرنامج أيضًا. |

- المكتبة فارغة: تضيف كتبك أنت (نص، أو Word، أو EPUB، أو OpenITI).
- الإعراب من عمل البرنامج: يصيب في نحو 9 كلمات من كل 10، ولم يُقَس بعد على نثر التراث.
- في كتب الشعر يُعامل الشعر معاملة النثر، بلا وزن ولا قافية.
- **النماذج المرفقة للاستعمال غير التجاري وحده** (CC BY-NC-SA 4.0). شيفرة البرنامج حرة (GPL-2.0-or-later)، والمعجم برخصة GPL-2.0.

</div>

---

The fifth release of **Al-Qaif** (القائف, “the tracker”), a program for Arabic stylometrics that runs on your own computer. **This version does not open a library of an earlier version as it is.** If you have one, move library.db and originals.db from its folder to another, open the program, and add that library.db with «أضف مكتبة»: your books come back with their analysis, and nothing is analysed again. Groups and the samples you reviewed do not come with it. Plays arrive under «نوع آخر» (other), so choose their genre again.

**New in 0.5.0**

- **Descriptive comparison («مقارنة وصفية»):** a new kind of comparison that sets two to five writers in one table, with the same rows for all, so you see in what they agree and in what they differ. Under each figure stand its lowest and highest in the writer's own books, or in the passages of the book when there is only one, and you can add a word, root, wazn or syntactic function to be counted in the whole of the texts. The program gives no verdict here. **The old comparison is now called «مقارنة تحليلية» (analytical).**
- **Verbs, nouns and adjectives** now have a list each among the long lists, with the 100 commonest words and their rate per thousand, in place of one mixed list. This is so in the style portrait and the descriptive comparison.
- **Verbs for each naʿt:** a new figure in the style portrait and in both kinds of comparison, a first form of Busemann's ratio as Saʿd Maṣlūḥ applied it to Arabic. The manual says where the two counts differ.
- **The style portrait** now describes a writer by himself; no other book of your library enters into it. «ما يميزه عن بقية مكتبتك» (what sets him apart from the rest of your library), his place in the library for variety of vocabulary, and the library's rates of quotation are gone. They changed with whatever books you added: a modern writer in a library of mostly classical books looked different in everything.
- **What sets a writer apart** is now found by comparison alone, where you choose whom to measure him against. A button above every portrait, «قارنه بغيره», opens the comparison with him on its first side.
- **Sentence length** is gone from the program. It was counted by the punctuation, which in classical books is the editor's, so it said little of the writer's style.
- **Clauses in «راجع عيّنة»:** under the first word of a clause you see its function (خبر, صفة, حال…) and judge it, together with the reading and the iʿrāb in one sample. At the result you take out what you did not look at. The program learnt this from the Qur'an alone, and its accuracy on prose has not been measured, so it does not enter the reports. Your reviews help us measure it.
- **Faster analysis:** the maths library (numpy) kept the whole processor busy to no purpose and got in the way of the analysis. On a computer with a Core i5-1135G7 the speed is now 448 words a second, up from about 256. The results are the same.
- **Verse plays and prose plays** are now two genres in place of «مسرحية». Only what the characters say is counted in them: the speakers' names and the stage directions stay in their places, outside the counts.
- **Verse in Hindawi's EPUB files** was mostly read as prose, because each hemistich stands on its own line. The program now knows it, so verse quoted in prose books is left out of the counts as it is in other files. **Analyse your books from Hindawi again.**
- **The usual difference, from your own books:** in the settings you choose the books that the limit for richness of vocabulary is worked out from, and they are listed at the head of the analytical comparison. The manual has the equation and the rules for choosing.
- **Examples in the manual's section on statistical methods:** a worked example for every method, most of them from a comparison of al-Jāḥiẓ with al-Tawḥīdī.
- **Name of the work:** a field in a book's details that makes the volumes of one work a single book in this calculation.
- **The year of writing:** if you type a year after the author's death, the program now says that it wants the year of writing, not of publication, and what to do with a posthumous book.
- **A book's samples together:** all the samples of a book add up to one result, which now also appears under the result of each sample.
- **The whole library** («المكتبة كلها») is now a name in equations, so you can write «المكتبة كلها − طه حسين» (everyone except Ṭāhā Ḥusayn). The manual shows how to compare him with writers of his genre or his time.
- **Five kinds in every report:** particles and pronouns, awzān, syntactic functions, constructions, and vocabulary, the same in the tables, the lists, the test and «من الكاتب؟». There were seven, which repeated each other: particles were counted again in the vocabulary, and every link twice.
- **Syntactic functions** have a table of their own, which takes in attached pronouns: the هاء of «رأيته» is a مفعول به. Until now the reports counted only about half of the مفعول به. The فاعل has three rows: noun, attached pronoun and hidden pronoun.
- **The percentages of comparisons and of «من الكاتب؟» differ from your older reports** for this reason. Books need no new analysis. Do not compare a percentage from 0.4.0 with one from 0.5.0.
- **The portrait's order** is new: style first, and the vocabulary that follows the subject last.
- **Does the group have anything in common?** This question has moved from the portrait of a group to the comparison. It is now answered against the writers of the other side, not the whole library, **so the answer may differ from your older reports.**

**New in 0.4.0**

**Some figures may differ from your older reports:** verse in books of poetry and plays, quotations per thousand words, word counts of vowelled texts, the size of a difference, and when “Who wrote it?” declines to answer. Each is explained below. If you are writing a paper, state the version you used.

- **Sending books:** tick books in the library and press «أرسلها». The program writes a file with those books alone and their details, without your groups or reviews. You choose the texts only, a small file whose books are analysed on the receiver's computer, or the texts with their analysis, a much larger file whose books are ready at once. The receiver adds it with «أضف مكتبة», **and needs this version.**
- **Updating an analysis from a file:** if you already have a book and its analysis in the file is newer, or yours is not finished, «أضف مكتبة» offers to update the analysis alone; the book keeps its details and groups. So you can analyse on a fast computer and carry the analysis to a slower one.
- **Large libraries:** books are shown fifty to a page, in your library and while you add new ones, so typing no longer lags when you add hundreds together. The library has a search box, and a tab of its own for groups.
- **Lighter while it works:** every two and a half seconds the program went through nearly the whole library file to see what was finished. It now reads a small index, added once when you first open it. Your books and results do not change.
- **Files it cannot read:** the program used to accept files that are not text, such as Kindle books, images and compressed files, and analyse them as if they were books, a long analysis for nothing. It now looks at what is inside a file, refuses it, and says what it is and what to do. **If your library has a book of meaningless words, delete it.** Web pages (html) are no longer accepted.
- **Report a problem:** a button in the settings («تقرير عن مشكلة») writes a file that helps us understand a slow or broken program: the computer, its memory, the number of books, and what was slow in the page. It has no titles and no text from your books. You read it and send it yourself; the program sends nothing.
- **Who wrote it?** If the writer closest to the text is one you set to comparison only, the report now names him, and shows his scores under the candidates.
- **Proverbs:** chapter headings such as «الباب التاسع عشر» are no longer counted as proverbs. Your books are corrected by themselves when you ask for a report.
- **The long lists in the portrait of a group** now follow the rate shown beside each entry, in which every author weighs the same. They followed the number of occurrences, where the author with the most text prevailed. The figures themselves are the same.
- **Spelling (in books you add after the update, or analyse again):** the program no longer splits a word in two. It looks at the spelling of the whole book, not of each passage alone, and writes شىء as شيء. A word that cannot be read as printed, such as «الاسلام» in a book that writes its hamzas, is corrected, but not in books whose spelling is sound.
- **Quotation:** the report no longer divides quotations into outright (صريح) and woven in (منسوج). The division followed length and punctuation more than the writer's manner, **so do not rely on it in your older reports.** The counts themselves stay.
- **Analyse again («أعد التحليل»):** a new button in the library analyses your books anew when the program has got better. It does not ask for their files, and keeps their details and groups. It first reads the copies it kept of the files; if that changes a book's text, the book has no results until its analysis is finished. Otherwise the old results stay until the new ones are ready. It never starts by itself. **What your books gain from it now is the spelling corrections.**
- **Adding a book's file again** puts its text in place of the old one and no longer deletes the samples you reviewed. The program says which books added before 0.3 need it.
- **Original files:** the program keeps a compressed copy of the text of every file you add, with the book's details, on your computer only, in originals.db. Analysing again and sending books start from it. If library.db is lost, add originals.db with «أضف مكتبة», and your books come back with their details.
- **Genre and years from the file:** the program reads the genre, the year of writing and the author's year of death from the tags of an EPUB or the keywords of a Word file, such as «رواية», «كُتب 1926م» and «توفي 1937م», so you need not type them book by book. The manual has the details.
- **An impossible year** in one book, such as 1937 AH, no longer empties the list of names in comparisons and descriptions.
- **Books of poetry and plays:** since the first version a fault left their lines of verse out of the counts, and refused a dīwān as too short. It is fixed. **Analyse your books of the genres «شعر» and «مسرحية» again, and add again any that were refused.**
- **Word counts of vowelled texts:** a word with vowel marks was counted as two or more. The figure was about 12% too high in books from Hindawi, and could be three times too high in a fully vowelled text. The counts in your library are corrected by themselves when you first open it. Awzān, vocabulary and comparisons were not affected, but quotations per thousand words came out too low in these books. Their passages were also shorter than intended, which analysing again puts right.

**Files**

- **Windows:** download `AlQaif-0.5.0-Windows-Setup.exe` and open it. If Windows shows “Windows protected your PC”, choose More info, then Run anyway: the program has no commercial signature.
- **Linux:** unpack `AlQaif-0.5.0-Linux-x86_64.tar.gz` and run `./install.sh`. This needs about 1.5 GB in all, and the installer checks that the files are whole before it installs them. It includes a command line, `alqaif`.
- **Manual:** `AlQaif-0.5.0-Manual-English.pdf`, with an explanation of the statistical methods.
- The library starts empty; you add your own books (plain text, Word, EPUB, OpenITI).
- The iʿrāb is automatic: right for about 9 words in 10, and not yet measured on classical prose.
- **The models inside are for non-commercial use only** (CC BY-NC-SA 4.0). The code is GPL-2.0-or-later, and the dictionary is GPL-2.0.

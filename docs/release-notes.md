الإصدار الثاني من **القائف: المحلل الأسلوبي الإحصائي**. إن كان عندك الإصدار الأول فثبّت هذا فوقه: مكتبتك وتحليلها يبقيان كما هما.

**ما أصلحه 0.2.1:** صارت سنة وفاة المؤلف تُكتب بالهجري أو الميلادي. وكانت في 0.2.0 لا تقبل إلا الهجري. وصار البرنامج يطلب من ويندوز ألا يبطئه أثناء التحليل، وصار يعرض مدة التحليل، وصار تقديره للوقت الباقي أدق.

**الجديد في 0.2**

- **راجع عيّنة:** يخرج لك البرنامج قطعًا من مواضع متفرقة في كتابك، فتعلّم على ما أخطأ فيه، ويخبرك كم يصيب في هذا الكتاب، ومعه هامش الخطأ. ثم تحفظ المراجعة صفحة، ويمكنك أن ترسلها إلينا لنحسّن البرنامج.
- **تنبيه إلى النصوص التي لا يعرف البرنامج كثيرًا من كلماتها:** أخطاء مسح ضوئي، أو حوار بالعامية، فهو لا يحلل إلا الفصحى.
- **سنة التأليف** لكل كتاب، بالهجري أو الميلادي. تظهر في التقارير، ولا تدخل في الحساب بعد.
- **في ويندوز:** إن لم يفتح البرنامج ظهرت نافذة فيها السبب وما تفعله.
- ذكر نموذج CAMeLBERT-CA، من مختبر CAMeL في جامعة نيويورك أبوظبي، وهو الأصل الذي بُنيت عليه نماذجنا. وقد فاتنا ذكره في الإصدار الأول.

| | |
|---|---|
| **ويندوز** | نزّل `AlQaif-0.2.1-Windows-Setup.exe` وافتحه. إن ظهرت رسالة «Windows protected your PC» فاضغط More info ثم Run anyway، لأن البرنامج غير موقّع بشهادة تجارية. |
| **لينكس** | نزّل `AlQaif-0.2.1-Linux-x86_64.tar.gz`، فكّه، ثم شغّل `./install.sh`. |
| **الدليل** | `AlQaif-0.2.1-Manual-Arabic.pdf`، وفيه شرح الطرق الإحصائية. وهو في البرنامج أيضًا. |

- المكتبة فارغة: تضيف كتبك أنت (نص، أو Word، أو EPUB، أو OpenITI).
- الإعراب من عمل البرنامج: يصيب في نحو 9 كلمات من كل 10، ولم يُقَس بعد على نثر التراث.
- الشعر يُعامل معاملة النثر، بلا وزن ولا قافية.
- **النماذج المرفقة للاستعمال غير التجاري وحده** (CC BY-NC-SA 4.0). شيفرة البرنامج حرة (GPL-2.0-or-later)، والمعجم برخصة GPL-2.0.

---

The second release of **Al-Qaif** (القائف, “the tracker”), a program for Arabic stylometrics that runs on your own computer. If you have the first version, install this one over it: your library and its analysis stay as they are.

**Fixed in 0.2.1:** the author's year of death can be given in AH or CE. In 0.2.0 only AH was accepted. The program now asks Windows not to slow it down during an analysis, shows how long an analysis takes, and estimates the time left more accurately.

**New in 0.2**

- **Review a sample:** the program draws pieces from different parts of your book, you mark what it got wrong, and it tells you how often it is right in that book, with a margin of error. You can save the review as a page and send it to us to help improve the program.
- **A warning for texts with many unknown words:** scanning errors, or dialogue in dialect (the program analyses only fuṣḥā).
- **The year of writing** for each book, AH or CE. It appears in the reports and is not yet used in any calculation.
- **On Windows,** if the program cannot open, a window says why and what to do.
- Credit to CAMeLBERT-CA, by the CAMeL Lab at NYU Abu Dhabi, the model ours were built from. The first release failed to name it.

**Files**

- **Windows:** download `AlQaif-0.2.1-Windows-Setup.exe` and open it. If Windows shows “Windows protected your PC”, choose More info, then Run anyway: the program has no commercial signature.
- **Linux:** unpack `AlQaif-0.2.1-Linux-x86_64.tar.gz` and run `./install.sh`. It includes a command line, `alqaif`.
- **Manual:** `AlQaif-0.2.1-Manual-English.pdf`, with an explanation of the statistical methods.
- The library starts empty; you add your own books (plain text, Word, EPUB, OpenITI).
- The iʿrāb is automatic: right for about 9 words in 10, and not yet measured on classical prose.
- **The models inside are for non-commercial use only** (CC BY-NC-SA 4.0). The code is GPL-2.0-or-later, and the dictionary is GPL-2.0.

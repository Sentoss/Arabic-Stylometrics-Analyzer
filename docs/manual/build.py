"""The manual (ar.html, en.html) → the program's own pages (app/web/manual*.html) and, with --pdf,
the two PDF files of the release. usage: python docs/manual/build.py [--pdf]"""
import re
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parent.parent
sys.path.insert(0, str(ROOT))
from app import __version__  # noqa: E402
from app import cli  # noqa: E402
from html import escape  # noqa: E402

WEB = ROOT / "app" / "web"
MEM = {"ar": "غيغابايت ونصف في أثناء التحليل، وتزيد في العمل الطويل ما لم تضع لها حدًّا", "en": "1.5 GB during the analysis, and more in a long one unless you set a limit"}
ALT = {"ar": ("شاشة المكتبة وفيها جدول الكتب", "جزء من تقرير مقارنة بين كاتبين", "قطعة من عيّنة، وتحت كل كلمة قراءتها وإعرابها، وتحت أول الجملة وظيفتها",
              "معادلة من ثلاثة أسماء، وتحتها العلامات وخانة البحث والقائمة", "جدول الاقتباس في مقارنة بين كاتبين",
              "كتاب مفتوح في موقع تراث، وقائمة الترس الذي تحت النص، وفي آخرها تنزيل EPUB"),
       "en": ("The library screen with its table of books", "Part of a report comparing two writers", "A piece of a sample, with the reading and iʿrāb under each word, and the function of a clause under its first word",
              "An equation of three names, with the signs, the search box and the list below it", "The table of quotations in a comparison of two writers",
              "A book open on the Turath site, with the menu of the gear under the text and the EPUB download at its end")}
CAP = {"ar": "الكتب في الصورة مثال أضفناه للشرح، وليست مع البرنامج.",
       "en": "The books in the picture are an example added for illustration. They do not come with the program."}
for lang, out in (("ar", "manual.html"), ("en", "manual-en.html")):
    s = (D / f"{lang}.html").read_text(encoding="utf-8")
    s = s.replace("{V}", __version__).replace("{MEM}", MEM[lang]).replace("{CLI}", escape(cli.__doc__.split("\n\n", 1)[1].strip("\n")))
    for i in (1, 2, 3, 4, 5, 6):
        s = s.replace("{IMG%d}" % i, f'<img src="manual/{i}.png" alt="{ALT[lang][i - 1]}">'
                      + (f'<p class="cap">{CAP[lang]}</p>' if i == 1 else ""))
    title = {"ar": "القائف: دليل الاستعمال", "en": "Al-Qaif: manual"}[lang]
    (WEB / out).write_text(
        f'<!DOCTYPE html>\n<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="icon" href="icon.svg">'
        '<link rel="stylesheet" href="report.css"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="manual.css"></head>'
        f'<body class="manual"><main>{s}</main></body></html>\n', encoding="utf-8")
(WEB / "manual.css").write_text((D / "manual.css").read_text(encoding="utf-8"), encoding="utf-8")
if "--pdf" in sys.argv:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page()
        for lang, out, name in (("ar", "manual.html", "Manual-Arabic"), ("en", "manual-en.html", "Manual-English")):
            g.goto((WEB / out).as_uri())
            g.wait_for_timeout(500)
            g.pdf(path=str(D / f"AlQaif-{__version__}-{name}.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()

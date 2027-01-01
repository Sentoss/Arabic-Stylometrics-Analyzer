"""The results of app/measures.py as Arabic HTML: the same markup on the screen and in the
exported file. Everything that comes from a text is escaped."""
import csv
import io
import re
from html import escape as e

from app.arabic import FAMILY, MEASURE, PARTS, count, feature, n_authors, n_books, n_words
from app import usual
from app.library import died, period
from app.scheme import GROUPS, LISTED

NOTE_IRAB = ("الإعراب هنا من عمل البرنامج، لا من عمل نحوي: يصيب في وظيفة الكلمة في نحو 9 من كل 10 كلمات. "
             "فانظر في الأمثلة قبل أن تبني على صف من هذه الصفوف.")

NOTE_ROLE = "وظائف الكلمات والضمائر المتصلة بها: في «رأيته» فعل ماض، وفاعل ضمير متصل، ومفعول به. ولا تدخل وظائف الجمل."
NOTE_FRAME = "كلمتان متجاورتان بوظيفتيهما (مبتدأ + خبر)، وما ترتبط به الكلمة (نعت لـ«فاعل»)."


def num(x, d=1):
    return "–" if x is None else f"{x:,.{d}f}"


def pct(x, d=0):
    return "–" if x is None else f"{100 * x:.{d}f}٪"


def score(x):
    """Nearness, in hundredths: easier to read than 0.47."""
    return f"<bdi>{100 * x:.0f}</bdi>"


def warn(ws):
    return "".join(f'<p class="warn">{e(w)}</p>' for w in ws)


def quote(ex, dots=True):
    words = "".join((f"<mark>{e(w)}</mark>" if hit else e(w)) + " " for w, hit in ex["words"])
    where = ex["title"] + (f"، {place(ex['page'])}" if ex.get("page") else "")
    return (f'<q>… {words.strip()} …</q>' if dots else f"<q>{words.strip()}</q>") + f' <cite>{e(where)}</cite>'


def place(page):
    """«ص 45»، «ج 2 ص 45»: OpenITI writes V02P045."""
    m = re.fullmatch(r"V(\d+)P(\d+)", str(page))
    return (f"ج {int(m[1])} " if int(m[1]) else "") + f"ص {int(m[2])}" if m else f"ص {page}"


def table(head, rows, cls=""):
    head = [x or '<span class="sr">النوع</span>' for x in head]
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f'<td data-l="{e(re.sub("<[^>]+>", "", str(head[i])))}">{c}</td>' for i, c in enumerate(r)) + "</tr>"
                for r in rows)
    return f'<div class="scroll"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def bar(x, top):
    return f'<span class="bar"><i style="width:{100 * x / top if top else 0:.0f}%"></i></span>'


def meta_line(b):
    from app.review import line
    bits = [b["author"] or "مؤلف غير مذكور", b["genre"], died(b), period(b), n_words(b["words"])]
    seen = line(b.get("review"))
    return (f"<li><b>{e(b['title'])}</b> <span>{e('، '.join(x for x in bits if x))}</span>"
            + (f"<br><span>{e(seen)}</span>" if seen else "") + "</li>")


def strength(d):
    d = abs(d)
    return "كبير" if d >= 0.8 else "متوسط" if d >= 0.5 else "صغير"


def books_list(books, most=6):
    """The books of a side; a long list is closed until the reader opens it."""
    ul = f"<ul class='books'>{''.join(meta_line(b) for b in books)}</ul>"
    k = len({b["author"] or b["title"] for b in books})
    return ul if len(books) <= most else f"<details class='books'><summary>{n_books(len(books))} {lam(n_authors(k, True))}</summary>{ul}</details>"


def lam(t):
    """«لكاتب واحد»، «لـ5 كتّاب»"""
    return ("لـ" if t[:1].isdigit() else "ل") + t


def spread(r):
    """«عند 6 من 7 كتّاب»: is a feature the group's or one author's?"""
    k, n = r["units"]
    who, part = r["first"]
    return (f"عند {k} من {n_authors(n, True)}" if n > 1 else "") + (f"، وأكثره من {e(str(who))}" if n >= 3 and part > 0.5 else "")


def features_html(features, sides, irab_note=True, tested=True, groups=()):
    out = []
    a, b = sides
    for fam in GROUPS:
        by = features[fam]
        if not any(by.values()):
            continue
        out.append(f"<section><h3>{FAMILY[fam]}</h3>")
        if irab_note and fam in ("role", "frame"):
            out.append(f'<p class="note">{NOTE_ROLE if fam == "role" else NOTE_FRAME} {NOTE_IRAB}</p>')
        out.append('<div class="pair">')
        for k, s in enumerate(sides):
            rows = by[s]
            out.append(f'<div class="side s{k}"><h4>أكثر عند: {e(s)}</h4>')
            if not rows:
                out.append("<p>لا فرق يستحق الذكر.</p></div>")
                continue
            top = max(max(r["rate_a"], r["rate_b"]) for r in rows)
            for r in rows:
                notes = ([spread(r)] if s in groups else []) + ([f"الفرق {strength(r['d'])}"] if tested else [])
                small = 2 if max(r["rate_a"], r["rate_b"]) < 1 else 1        # 0.03 and not 0.0
                line = (f'<div class="f"><div class="n"><b>{e(feature(fam, r["key"]))}</b>'
                        + (f'<small>{"، ".join(x for x in notes if x)}</small></div>' if notes else "</div>") +
                        f'<div class="r"><span>{e(a)}</span>{bar(r["rate_a"], top)}<em>{num(r["rate_a"], small)}</em></div>'
                        f'<div class="r"><span>{e(b)}</span>{bar(r["rate_b"], top)}<em>{num(r["rate_b"], small)}</em></div>')
                if r.get("words"):
                    ws = list(dict.fromkeys(r["words"].get(s, [])))
                    if ws:
                        line += f'<p class="eg">مثل: {e("، ".join(ws))}</p>'
                for x in (r.get("examples") or [])[:2]:
                    line += f'<p class="eg">{quote(x)}</p>'
                out.append(line + "</div>")
            out.append("</div>")
        out.append("</div></section>")
    return "".join(out)


RATES = ("الأرقام أمام كل اسم: عدد المرات في كل ألف من نوعه (ألف مفردة، أو ألف كلمة موزونة). والمقارنة بين متوسطات المقاطع؛ "
         "و«كبير» أن يزيد الفرق على 0.8 من مقدار التفاوت المعتاد بين المقاطع. "
         "تعرض الصفحة أبرز الخصائص التي تكررت في خمسة مقاطع على الأقل، وتجد كل ما قيس، ومنه أكثر 300 مفردة، في آخر التقرير.")


def everything(c):
    """Every feature that was measured, side by side, closed until the reader opens a kind."""
    sides, tested = c["sides"], c.get("tested", True)
    out = ["<section class='all'><h3>كل ما قيس</h3><p class='note'>افتح النوع الذي تريده. الترتيب بحسب حجم الفرق، من الأكبر إلى الأصغر"
           + (": شريط ممتلئ يعني فرقًا كبيرًا جدًّا (ضعف التفاوت المعتاد بين المقاطع)." if tested else ".")
           + " وما قارب الصفر في آخر القائمة لا يفرّق بين الطرفين. والأرقام في كل ألف من النوع نفسه.</p>"]
    for fam in GROUPS:
        by = c["all"][fam]
        n = sum(len(v) for v in by.values())
        if not n:
            continue
        out.append(f"<details><summary>{FAMILY[fam]} <small>{n:,}</small></summary><div class='pair'>")
        for k, s in enumerate(sides):
            rows = "".join(
                f'<tr><td>{i}</td><td><b>{e(feature(fam, x["key"]))}</b></td><td>{num(x["rate_a"], 2)}</td><td>{num(x["rate_b"], 2)}</td>'
                + (f'<td>{bar(min(abs(x["d"]), 2), 2)}</td>' if tested else "") + "</tr>" for i, x in enumerate(by[s], 1))
            out.append(f'<div class="side s{k}"><h4>أكثر عند: {e(s)}</h4><table class="tight"><thead><tr><th><span class="sr">الترتيب</span></th><th>الخاصة</th>'
                       f'<th>{e(sides[0])}</th><th>{e(sides[1])}</th>{"<th>الفرق</th>" if tested else ""}</tr></thead><tbody>{rows}</tbody></table></div>')
        out.append("</div></details>")
    return "".join(out) + "</section>"


KINDS_OF_QUOTE = {"Q": "القرآن", "H": "الحديث", "M": "الأمثال", "V": "الشعر"}


def quotes_html(sides):
    """What is quoted. sides: {name: quotes.measure()}."""
    names = list(sides)
    out = ["<section><h3>الاقتباس</h3><p class='note'>آيات وأحاديث وأمثال وجدها البرنامج بمقارنة ألفاظ النص بالقرآن وكتب الحديث التسعة وثلاثة من كتب الأمثال. "
           "العدد هو عدد المرات في كل ألف كلمة. "
           "وقد يفوته ما نُقل بالمعنى أو بلفظ مختلف، وقد يعدّ عبارة شائعة اقتباسًا، فانظر في الأمثلة. وكلمات الاقتباس محسوبة في بقية التقرير من كلام الكاتب.</p>"]
    rows = []
    for k, h in KINDS_OF_QUOTE.items():
        row, eg = [f"<b>{h}</b>"], []
        for s in names:
            m = sides[s]
            c, v = m["kinds"][k], m["verse"]
            if k == "V" and v["in_text"] == m["of"]:
                row.append("محسوب في النص")
                continue
            line = f"<b>{num(c['per_1000'], 2)}</b>"
            if k == "V":
                line += f"<br><small>{c['n']:,} {'سطرًا' if c['n'] > 10 else 'أسطر'}" + (f"، {pct(c['share'], 1)} من كلام الكتاب" if c["share"] else "") + "</small>" if c["n"] else ""
            elif c["n"]:
                line += f"<br><small>{count(c['n'], 'مرة', 'مرتان', 'مرات', 'مرة')}" + (f"؛ في {c['books']} من {n_books(m['of'], True)}" if m["of"] > 1 else "") + "</small>"
            row.append(line)
            eg += [quote(x, k != "V") for x in c["examples"]]
        rows.append(row + ["<br>".join(eg)])
    out.append(table(["", *([e(n) for n in names] if len(names) > 1 else ["في كل ألف كلمة"]), "أمثلة"], rows, "quotes"))
    return "".join(out) + "</section>"


def cohesion_html(by):
    """Have the writers of a group anything in common? Asked against the writers of the other side."""
    out = []
    for s, c in (by or {}).items():
        k, n = sum(c["near"].values()), len(c["near"])
        far = [a for a, x in c["near"].items() if not x]
        sure = c["p"] < 0.05
        out.append(f"<p><b>{e(s)}: {'نعم' if sure else 'لم يثبت ذلك'}.</b> أخفينا كل كاتب منها ثم قارناه ببقية مجموعته وبكتّاب الطرف الآخر، "
                   f"فكان {k} من {n_authors(n, True)} أقرب إلى مجموعته" + (f" (والأبعد عنها: {e('، '.join(far))})" if far else "") + ". "
                   + ("وكتّابها أقرب بعضهم إلى بعض من كتّاب نختارهم من الطرفين بلا قصد." if sure else
                      "وليس كتّابها أقرب بعضهم إلى بعض من كتّاب نختارهم من الطرفين بلا قصد، فلا تجعل ما يلي سمات للمجموعة كلها إلا ما كثر أصحابه.") + "</p>")
    return ("<section class='short'><h3>هل تجمع المجموعةَ سمات مشتركة؟</h3>" + "".join(out)
            + "<p class='note'>وقد يكون سبب القرب نوع الكتب أو زمنها لا ما جمعتها عليه.</p></section>") if out else ""


NAAT = ("«الأفعال لكل نعت» عدد الأفعال مقسومًا على عدد النعوت. وهو صورة أولى من معادلة بوزيمان كما طبّقها سعد مصلوح على العربية: "
        "يرتفع في السرد والكلام المنطوق، وينخفض في النثر العلمي. ولا تدخل فيه كان وأخواتها ولا أفعال المقاربة. "
        "وبينه وبين عدّ مصلوح فروق، فلا تقارنه بأرقامه: انظرها في الدليل.")
PARTS_BY = ("والقسمة إلى أفعال وأسماء وصفات من نوع الكلمة في المعجم، لا من وظيفتها في الجملة: "
              "فمن الأعداد ما يقع في الصفات، ومن النعوت ما يقع في الأسماء.")


RANGE = {"passages": "في مقاطع الكتاب، وكل مقطع نحو 2,000 كلمة", "books": "في كتب الكاتب", "writers": "عند كتّاب المجموعة"}


def ranges(kinds, where="تحت كل رقم"):
    """What the small figures under a value are. kinds: the kinds of pieces() of the columns that have a range."""
    kinds = [k for k in RANGE if k in kinds]
    if not kinds:
        return ""
    if len(kinds) == 1:
        return f"و{where} أقل ما بلغه وأكثره {RANGE[kinds[0]]}. "
    return (f"و{where} أقل ما بلغه وأكثره: " + "؛ ".join({"passages": "من كان له كتاب واحد ففي مقاطعه، وكل مقطع نحو 2,000 كلمة", "books": "ومن كانت له كتب ففي كتبه",
                                                      "writers": "والمجموعة عند كتّابها"}[k] for k in kinds).lstrip("و")
            + ". ولا تقارن مدى المقاطع بمدى الكتب: فكلما قصرت القطعة اتسع المدى. " * ("passages" in kinds))


def spanned(x):
    """«7.9» and under it «6.4 إلى 12.4»"""
    return "–" if x["value"] is None else f"<b>{num(x['value'])}</b>" + (
        f"<small><bdi>{num(x['low'])}</bdi> إلى <bdi>{num(x['high'])}</bdi></small>" if x["high"] is not None else "")


def counts(r, top=300):
    """The commonest words, awzan and constructions of a portrait, well past those on the page."""
    out = ["<section class='all'><h3>القوائم الطويلة</h3><p class='note'>أكثر ما ورد في هذا الأسلوب، حتى 300 من كل نوع، و100 من الأفعال ومثلها من الأسماء ومن الصفات. أمام كل واحد عدد مراته في النص، "
           "ثم عدده في كل ألف من نوعه، والأفعال والأسماء والصفات في كل ألف كلمة من النص. " + PARTS_BY + " " + ("والترتيب بحسب هذا المعدل، وفيه لكل كاتب وزن واحد، لا بحسب عدد المرات. " if len(r["authors"]) > 1 else "") + "وملف «احفظ الأرقام» فيه كل ما ورد بلا حد.</p>"]
    for fam, (_, rows) in r["counts"].items():
        rate = r["rates"][fam]
        name = FAMILY[fam]
        items = "".join(f'<li><b>{e(feature(fam, n))}</b><span>{x:,}</span><span>{num(rate[n], 2)}</span></li>'
                        for n, x in rows[:top])
        more = f" من {len(rows):,}" if len(rows) > top else ""
        out.append(f'<details><summary>{name} <small>{min(top, len(rows)):,}{more}</small></summary><ol class="long">{items}</ol></details>')
    for p, x in r["parts"].items():
        rows = x["rows"]
        items = "".join(f'<li><b>{e(feature("parts", w))}</b><span>{n:,}</span><span>{num(rate, 2)}</span></li>' for w, n, rate in rows[:LISTED])
        more = f" من {len(rows):,}" if len(rows) > LISTED else ""
        out.append(f'<details><summary>{PARTS[p]} <small>{min(LISTED, len(rows)):,}{more}، في كل ألف كلمة</small></summary><ol class="long">{items}</ol></details>')
    return "".join(out) + "</section>"


WEIGHED = "لكل كاتب في المجموعة وزن واحد، كثرت كتبه عندك أو قلّت، إلا من كان له أقل من نحو 20 ألف كلمة فوزنه على قدر كلامه."
EQUAL = (WEIGHED + " وأمام كل خاصة عدد الكتّاب الذين تكثر عندهم: ما كان عند أكثرهم فهو للمجموعة، وما كان عند واحد فهو له.")


def recipe(formula, name):
    return f'<p class="recipe"><bdi>{e(formula)}</bdi></p>' if formula and formula != name else ""


# ------------------------------------------------------------------ portrait
def describe(r):
    name = r.get("name") or "، ".join(f"«{b['title']}»" for b in r["books"])
    many = len(r["authors"]) > 1
    out = [f"<h2>وصف أسلوب {e(name)}</h2>", recipe(r.get("formula"), name), books_list(r["books"]), warn(r["warnings"])]
    if many:
        out.append(f'<p class="note">في المجموعة {n_authors(len(r["authors"]))}. {WEIGHED}</p>')
    facts = []
    if r["richness"]:
        v, ci = r["richness"]["mattr"]
        facts.append((pct(v), "من الكلمات مختلف في كل 500 كلمة", "تنوّع المفردات"))
        facts.append((num(r["richness"]["mtld"][0], 0), "كلمة قبل أن تبدأ المفردات بالتكرار", "طول التجدد"))
    t = max(r["tenses"], key=r["tenses"].get)
    facts.append((pct(r["tenses"][t]), f"من الأفعال {({'فعل ماض': 'ماضية', 'فعل مضارع': 'مضارعة', 'فعل أمر': 'أفعال أمر'})[t]}", "زمن الأفعال"))
    out.append('<div class="facts">' + "".join(f"<div><strong>{a}</strong><span>{b}</span></div>" for a, b, _ in facts) + "</div>")
    out.append("<p class='note'>هذا وصف الأسلوب في نفسه: أكثر ما فيه ورودًا، لا ما ينفرد به. فكثير من الشائع هنا شائع عند غيره. "
               "ولتعرف ما يميزه ضعه في «مقارنة» أمام كتّاب من نوعه وعصره.</p>")
    more = []
    for m, v in r["richness"].items():
        f = (lambda x: pct(x, 1)) if m in ("mattr", "hapax") else (lambda x: num(x))
        more.append([f"{MEASURE[m][0]} <small>{MEASURE[m][1]}</small>", f(v[0]) + (f" <small>± {f(v[1])}</small>" if v[1] else "")])
    if more:
        out.append("<section><h3>ثراء المفردات</h3>" + table(["المقياس", "القيمة"], more) + "</section>")
    if not r["richness"]:
        out.append('<p class="note">لم نقس ثراء المفردات: يحتاج إلى مقطع لا يقل عن 1500 كلمة.</p>')
    out.append("<section><h3>الأفعال</h3>" + table(["المقياس", "القيمة"], [
        ["الأفعال من كل الكلمات", pct(r["verbs"])], *([{"فعل ماض": "الماضي", "فعل مضارع": "المضارع", "فعل أمر": "الأمر"}[k] + " من الأفعال", pct(v)] for k, v in r["tenses"].items()),
        ["الأفعال التي فاعلها ضمير مستتر", pct(r["hidden"])], ["الأفعال لكل نعت", spanned(r["ratio"]).replace("<b>", "").replace("</b>", "").replace("<small>", " <small>(من ").replace("</small>", ")</small>")]]) + f"<p class='note'>{NAAT} {ranges([r['ratio']['of']] if r['ratio']['high'] is not None else [], 'بين القوسين')}</p><p class='note'>{NOTE_IRAB}</p></section>")
    bars = lambda rows: "<div class='cols'>" + "".join(f'<div class="r"><span>{e(w)}</span>{bar(n, rows[0][1])}<em>{num(n)}</em></div>' for w, n in rows) + "</div>"
    out.append("<section><h3>أكثر الأدوات والضمائر</h3><p class='note'>حروف العطف والجر والنفي ونحوها، وما اتصل بالكلمات: عدد المرات في كل ألف كلمة. "
               "وهي أقل أجزاء الكلام تأثرًا بالموضوع.</p>" + bars([(feature("function", w), n) for w, n in r["tools"]]).replace("class='cols'", "class='cols wide'", 1) + "</section>")
    out.append("<section><h3>أكثر الأوزان</h3><p class='note'>الوزن الصرفي للكلمة نفسها، بلا ضمائر ولا علامات تثنية وجمع سالم. النسبة من أفعال النص أو أسمائه أو صفاته.</p><div class='three'>")
    for pos, h in (("verb", "الأفعال"), ("noun", "الأسماء"), ("adj", "الصفات")):
        rows = r["awzan"][pos][:10]
        out.append(f"<div><h4>{h}</h4>" + table(["الوزن", "النسبة", "أمثلة من النص"],
                   [[f"<b>{e(w)}</b>", pct(s, 1), e("، ".join(x))] for w, s, x in rows]) + "</div>")
    out.append("</div></section>")
    out.append(f"<section><h3>الوظائف النحوية</h3><p class='note'>{NOTE_ROLE} عدد المرات في كل ألف كلمة. {NOTE_IRAB}</p>"
               + bars([(feature("role", w), n) for w, n in r["roles"]]) + "</section>")
    out.append(f"<section><h3>أكثر التراكيب</h3><p class='note'>{NOTE_FRAME} عدد المرات في كل ألف كلمة.</p>"
               + table(["التركيب", "في الألف", "أمثلة"], [[f"<b>{e(feature('frame', n))}</b>", num(x), "<br>".join(quote(y) for y in ex)]
                                                         for n, x, ex in r["frames"][:12]]) + "</section>")
    out.append(quotes_html({"": r["quotes"]}))
    out.append("<section><h3>أكثر المفردات</h3><p class='note'>الأسماء والأفعال والصفات، مردودة إلى مداخلها المعجمية: عدد المرات في كل ألف كلمة. "
               "وهي أكثر ما في التقرير تأثرًا بموضوع الكتاب. " + "، و".join(f"{PARTS[p]} كلها {num(x['all'])}" for p, x in r["parts"].items())
               + " في كل ألف كلمة، وقائمة كل منها في القوائم الطويلة.</p>" + bars(r["lemmas"]) + "</section>")
    out.append(counts(r))
    return "".join(out)


# ------------------------------------------------------------------ comparison
def usual_line(u):
    """Which books «المعتاد من الفرق» was learnt from, and what it comes to: at the head of a comparison, and in the settings."""
    came = f"رقم البرنامج، من {n_books(60)} {lam(n_authors(19, True))}" if u["ours"] else f"كتب اختيرت في الإعدادات، وهي {n_books(u['books'])} {lam(n_authors(u['writers'], True))}"
    out = (f"<p class='note'><b>المعتاد من الفرق في ثراء المفردات</b> من {came}. تختلف كتب الكاتب الواحد في تنوّع المفردات بنحو {num(100 * u['s']['mattr'][0])}، "
           f"فالحد بين كتابين منفردين {num(100 * usual.pair(u))}."
           + (f" أما المجموعات فحدّها من رقم البرنامج، لأن كتّاب هذه الكتب أقل من {usual.LEAST + 2}." if u["s"]["mattr"][1] is None else "") + "</p>")
    if u.get("why"):
        out = warn(["لم يُؤخذ المعتاد من الفرق من الكتب المختارة في الإعدادات. " + u["why"]]) + out
    if not u["ours"]:
        by = {}
        for a, t in u["titles"]:
            by.setdefault(a, []).append(t)
        out += (f"<details class='books'><summary>الكتب التي أُخذ منها</summary>{recipe(u['formula'], '')}<ul class='books'>"
                + "".join(f"<li><b>{e(a)}</b> <span>{e('، '.join(ts))}</span></li>" for a, ts in by.items()) + "</ul></details>")
    return out


def compare(r):
    a, b = r["sides"]
    out = [f"<h2>{e(a)} و{e(b)}</h2>", '<div class="pair heads">' + "".join(
        f'<div class="side s{k}"><h4 role="heading" aria-level="3">{e(s)}</h4>{recipe(r.get("formulas", ["", ""])[k], s)}{books_list(r["books"][s])}</div>'
        for k, s in enumerate(r["sides"])) + "</div>", warn(r["warnings"]), usual_line(r["usual"]) if r.get("richness") else ""]
    if r["groups"]:
        out.append(f'<p class="note">{EQUAL}</p>')
        out.append(apart_html(r["separability"], r))
        out.append(cohesion_html(r.get("cohesion")))
    out.append(f'<p class="note">{RATES}</p>')
    out.append(features_html(r["features"], r["sides"], tested=r["tested"], groups=r["groups"]))
    out.append(quotes_html(r["quotes"]))
    wide = [v["of"] for v in r["naat"].values() if v["high"] is not None]
    out.append(f"<section><h3>الأفعال لكل نعت</h3><p class='note'>{NAAT} {ranges(wide)}" + ("فإن تداخل المديان فلا تبنِ على الفرق وحده. " if len(wide) > 1 else "") + "ولم يختبر البرنامج هذا الفرق، ولا يدخل في الحكم على الطرفين.</p>"
               + table(["المقياس", e(a), e(b)], [["<b>الأفعال لكل نعت</b>", spanned(r["naat"][a]), spanned(r["naat"][b])]], "beside n2") + "</section>")
    if r.get("richness"):
        rows = []
        for m, v in r["richness"].items():
            f = (lambda x: pct(x, 1)) if m in ("mattr", "hapax") else (lambda x: num(x))
            usual = num(100 * v["usual"] if m in ("mattr", "hapax") else v["usual"])
            rows.append([f"<b>{MEASURE[m][0]}</b><br><small>{MEASURE[m][1]}</small>", f(v[a][0]), f(v[b][0]), f"حتى {usual}",
                         "النص أقصر من أن نحكم" if v["beyond"] is None else "<b>أكبر من المعتاد</b>" if v["beyond"] else "في حدود المعتاد"])
        out.append(f"<section><h3>ثراء المفردات</h3><p class='note'>بلا أسماء الأعلام، في مقاطع متساوية الطول، فلا أثر لطول الكتاب."
                   f"{' ولكل كاتب في المجموعة قيمة واحدة هي متوسط مقاطعه.' if r['groups'] else ''} وكتب الكاتب الواحد نفسها تختلف في الثراء: "
                   "عمود «المعتاد» مقدار الفرق الذي نجده كثيرًا ولا يدل على شيء، ويضيق كلما زادت الكتب في الطرفين. فما دونه لا يُبنى عليه، وما فوقه يستحق النظر."
                   f"</p>{table(['المقياس', e(a), e(b), 'المعتاد من الفرق', 'الحكم'], rows)}</section>")
    s = r["separability"]
    if s and not r["groups"]:
        x = s["accuracy"]
        word = clear(x)
        how = "أخفينا كل كتاب عن البرنامج ثم سألناه من أي الطرفين هو" if s["by_book"] else "أخفينا كل قسم من الكتابين ثم سألناه من أيهما هو"
        ok = sum(v["truth"] == v["verdict"] for v in s["folds"])
        out.append(f"<section class='short'><h3>هل الفرق بينهما ثابت؟</h3><p>الفرق <b>{word}</b>: {how}، فأصاب في {pct(x)} من المقاطع "
                   f"(والتخمين وحده يصيب 50٪)"
                   + (f"، وفي {ok} من {len(s['folds'])} كتب إذا حكم على الكتاب كله" if s["by_book"] else "") + ".</p>"
                   + ("" if s["by_book"] else "<p>هذا يقول إن الكتابين مختلفان، ولا يقول إن الكاتبين مختلفان: كتابان لمؤلف واحد يفترقان غالبًا بمثل هذه النسبة.</p>")
                   + "</section>")
    out.append(everything(r))
    return "".join(out)


def clear(x):
    return "واضح جدًّا" if x >= .95 else "واضح" if x >= .85 else "متوسط" if x >= .7 else "ضعيف"


def apart_html(s, r):
    """Is there a difference between the groups, or only between some of their authors?"""
    if not s:
        return ('<section class="short"><h3>هل الفرق بين الطرفين ثابت؟</h3><p>لم نستطع اختباره: يحتاج كل طرف إلى أربعة مقاطع على الأقل '
                "(نحو 8,000 كلمة)، وأن يبقى فيه نص بعد إخفاء كل كاتب.</p></section>")
    x, f = s["accuracy"], s["folds"]
    ok = [v for v in f if 2 * v["right"] > v["chunks"]]
    wrong = [v["title"] for v in f if v not in ok and v["author"]]
    out = (f"<section class='short'><h3>هل الفرق بين الطرفين ثابت؟</h3><p>الفرق <b>{clear(x)}</b>: أخفينا كل كاتب بكتبه كلها، ثم سألنا البرنامج من أي الطرفين هو وهو لا يعرفه، "
           f"فأصاب في {pct(x)} من المقاطع (والتخمين وحده يصيب 50٪).")
    au = [v for v in f if v["author"]]
    out += f" وإذا حُكم على الكاتب كله أصاب في {sum(v in ok for v in au)} من {len(au)}" + (f"، وأخطأ في: {e('، '.join(dict.fromkeys(wrong)))}" if wrong else "") + "."
    if x < .7:
        out += " فلا تبنِ على الفروق أدناه حكمًا على الطرفين كليهما: أكثرها يرجع إلى كتّاب بأعيانهم."
    return out + "</p></section>"


# ------------------------------------------------------------------ search
KIND = {"word": "الكلمة", "lemma": "المدخل المعجمي", "root": "الجذر", "wazn": "الوزن", "function": "الوظيفة النحوية"}


def hits(r):
    rows = []
    for h in r["hits"]:
        info = " · ".join(e(x) for x in (h["lemma"], h["root"], h["wazn"], h["function"]) if x)
        page = e(place(h["page"])) if h["page"] else f"المقطع {h['passage']}"
        rows.append(f'<li><p><span>{e(h["before"])}</span> <mark>{e(h["word"])}</mark> <span>{e(h["after"])}</span></p>'
                    f'<small>{e(r["titles"][h["book"]])}، {page}<i>{info}</i></small></li>')
    return "".join(rows)


def search(r):
    if not r["total"]:
        return f'<h2>لم نجد «{e(r["query"])}»</h2><p class="note">بحثنا في {n_books(r["searched"])}. جرّب البحث بالجذر، أو اكتب الكلمة بلا حركات.</p>'
    top = max(b["rate"] for b in r["books"])
    n = len(r["hits"])
    part = "" if n >= r["total"] else (f" تعرض الصفحة أول {n:,} موضع. «احفظ التقرير» يحفظ حتى 5,000، و«احفظ الأرقام» يحفظها كلها." if n < 5000
                                       else f" في هذا الملف أول {n:,} موضع، و«احفظ الأرقام» يحفظها كلها.")
    return (f'<h2>{KIND[r["kind"]]} «{e(r["query"])}»: {r["total"]:,}</h2><p class="note">في {n_books(len(r["books"]))} من {r["searched"]}. '
            f"العدد في كل ألف كلمة يصلح للمقارنة بين كتب مختلفة الطول.{part}</p><div class='cols'>"
            + "".join(f'<div class="r"><span>{e(b["title"])} <small>{b["n"]:,}</small></span>{bar(b["rate"], top)}<em>{num(b["rate"], 2)}</em></div>'
                      for b in r["books"][:30])
            + f'</div><ol class="hits" start="{r["offset"] + 1}">{hits(r)}</ol>')


# ------------------------------------------------------------------ several side by side
VERB_ROW = {"all": "الأفعال من كل الكلمات", "فعل ماض": "الماضي من الأفعال", "فعل مضارع": "المضارع من الأفعال", "فعل أمر": "الأمر من الأفعال",
            "hidden": "الأفعال التي فاعلها ضمير مستتر", "naat": "الأفعال لكل نعت"}
POS_NAME = {"verb": "أوزان الأفعال", "noun": "أوزان الأسماء", "adj": "أوزان الصفات"}


def plain(x):
    """12.3, 1.23, 0: as many digits as can be read at a glance."""
    return "0" if x == 0 else num(x, 1 if x >= 10 else 2)


def beside_row(key):
    """(the row's name, how its figure is written)"""
    fam, k = key
    share = lambda x: pct(x, 1)
    if fam == "rich":
        return MEASURE[k][0], share if k in ("mattr", "hapax") else num
    if fam == "verb":
        return VERB_ROW[k], num if k == "naat" else share
    if fam == "total":
        return f"كل {PARTS[k]}", num
    if fam == "quote":
        return KINDS_OF_QUOTE[k], plain
    if fam == "pattern":
        return k.split(":", 1)[1], share
    return feature(fam, k), plain


def beside(r):
    cols = r["cols"]
    names = [e(c["name"]) for c in cols]
    n = len(cols)

    def cells(got, form, bars, extra=None, none="–"):
        top = max((v[0] or 0 for v in got), default=0)
        out = []
        for j, (v, lo, hi) in enumerate(got):
            t = f"<b>{form(v)}</b>" if v is not None else none
            if bars and v:
                t += bar(v, top)
            if hi:
                t += f"<small><bdi>{form(lo)}</bdi> إلى <bdi>{form(hi)}</bdi></small>"
            if extra:
                t += f"<small>{count(extra[j], 'مرة', 'مرتان', 'مرات', 'مرة') if extra[j] else 'لم يرد'}</small>"
            out.append(t)
        return out

    def part(title, rows, note="", bars=True, head="", level="h3"):
        if not rows:
            return ""
        body = []
        for key, got in rows:
            name, form = beside_row(key)
            body.append([f"<b>{e(name)}</b>" + (f"<small>{MEASURE[key[1]][1]}</small>" if key[0] == "rich" else ""), *cells(got, form, bars, none="محسوب في النص" if key == ("quote", "V") else "–")])
        return (f"<{level}>{title}</{level}>" if title else "") + (f"<p class='note'>{note}</p>" if note else "") + table([head or "الخاصة", *names], body, f"beside n{n}")

    sec = lambda x: f"<section>{x}</section>" if x else ""
    out = [f"<h2>مقارنة وصفية: {'، '.join(names)}</h2>", f"<div class='heads beside n{n}'>" + "".join(
        f'<div class="side"><h4 role="heading" aria-level="3">{e(c["name"])}</h4>{recipe(c.get("formula"), c["name"])}'
        f'{books_list(c["books"], 2)}</div>' for c in cols) + "</div>", warn(r["warnings"])]
    ranged = [c for c in cols if c["parts"] > 1]
    out.append("<p class='note'>الصفوف واحدة لكل الأعمدة، فترى فيمَ يتفقون وفيمَ يختلفون. ولا يحكم البرنامج هنا على شيء: "
               "لتعرف أثابت الفرق بين اثنين منهم فاجعلهما في «مقارنة تحليلية». "
               + (ranges([c["of"] for c in ranged]) + "فإن تداخل المديان في عمودين فلا تبنِ على الفرق بينهما وحده." if ranged else "") + "</p>")
    if any(c["group"] for c in cols):
        out.append(f"<p class='note'>{WEIGHED}</p>")
    if r["shared"]:
        out.append(f"<p class='note'>في أكثر من عمود: {n_books(r['shared'])}. وهذا يقرّب بين أرقام هذه الأعمدة.</p>")
    if r["own"]:
        rows = [[f"<b>{e(q)}</b><small>{KIND[k]}</small>", *cells(got, plain, True, times)] for (k, q), got, times in r["own"]]
        out.append(sec("<h3>ما سألت عنه</h3><p class='note'>في كل ألف كلمة، بعد البحث في نصوصهم كلها.</p>" + table(["الخاصة", *names], rows, f"beside n{n}")))
    out.append(sec(part("ثراء المفردات", r["richness"], bars=False, head="المقياس")))
    out.append(sec(part("الأفعال", r["verbs"], NAAT, bars=False, head="المقياس")))
    out.append(sec(part("الأدوات والضمائر", r["function"], "أكثرها ورودًا عند كل واحد منهم، مجموعة في جدول واحد. في كل ألف كلمة.")))
    out.append(sec("<h3>الأوزان</h3><p class='note'>النسبة من أفعال النص أو أسمائه أو صفاته.</p>"
                   + "".join(part(POS_NAME[p], rows, level="h4", head="الوزن") for p, rows in r["awzan"].items())))
    out.append(sec(part("الوظائف النحوية", r["role"], f"{NOTE_ROLE} في كل ألف كلمة. {NOTE_IRAB}", head="الوظيفة")))
    out.append(sec(part("التراكيب", r["frame"], f"{NOTE_FRAME} في كل ألف كلمة.", head="التركيب")))
    out.append(sec(part("الاقتباس", r["quotes"], "عدد المرات في كل ألف كلمة. ولتقرأ أمثلته افتح وصف أسلوب كل واحد.", head="المصدر")))
    out.append(sec(part("المفردات", r["content"], "الأسماء والأفعال والصفات، في كل ألف كلمة. وهي أكثر ما في التقرير تأثرًا بموضوع الكتب.")))
    out.append("<section class='all'><h3>القوائم الطويلة</h3><p class='note'>حتى 300 من كل نوع، و100 من الأفعال ومثلها من الأسماء ومن الصفات، بالمعدلات التي في الجداول. " + PARTS_BY + " والصفر معناه أن البرنامج لم يجده في النص كله. "
               "وملف «احفظ الأرقام» فيه كل ما ورد بلا حد.</p>")
    for fam, rows in r["all"].items():
        name, top = (PARTS[fam], LISTED) if fam in PARTS else (FAMILY[fam], 300)
        body = []
        for i, (key, got) in enumerate(rows[:top], 1):
            label, form = beside_row(key)
            label = feature("pattern", key[1]) if fam == "pattern" else label
            body.append(f"<tr><td>{i}</td><td><b>{e(label)}</b></td>" + "".join(f"<td>{form(v[0])}</td>" for v in got) + "</tr>")
        more = f" من {len(rows):,}" if len(rows) > top else ""
        out.append(f"<details><summary>{name} <small>{min(top, len(rows)):,}{more}</small></summary><div class='scroll'><table class='tight'><thead><tr>"
                   f"<th><span class='sr'>الترتيب</span></th><th>الخاصة</th>{''.join(f'<th>{x}</th>' for x in names)}</tr></thead><tbody>{''.join(body)}</tbody></table></div></details>")
    return "".join(out) + "</section>"


# ------------------------------------------------------------------ attribution
def likeness(x):
    """The share of rounds in words: «100٪» reads as a judgement that he wrote it, and it only says that he
    comes before the others in this library (user, 28 Dec 2026). The table for a spreadsheet keeps the figure."""
    return ("أقرب من غيره" if x >= .9 else "أقرب في الغالب" if x >= .5 else "أقرب أحيانًا" if x >= .1 else "أقرب نادرًا" if x > 0
            else "غيره أقرب")


def who(r):
    n = len(r["tests"])
    near = next(c for c in r["candidates"] if c["author"] == r["nearest"])
    head = (f"<h2>أقرب الكتّاب إلى «{e(r['book']['title'])}»: {e(r['answer'])}</h2>" if r["answer"] else
            f"<h2>«{e(r['book']['title'])}»: لا نستطيع أن ننسبه إلى أحد من هؤلاء</h2>")
    why = (f"أقربهم {e(r['nearest'])}، ودرجة قربه من النص {score(near['near'])}، والحد الذي لا نقبل دونه {score(r['limit'])}. "
           + ("" if r["answer"] or r["closer"] else "قد يكون لكاتب ليس في مكتبتك، أو يكون النص أقصر من أن يُحكم عليه."))
    out = [head, f"<p>{why}</p>", warn(r["warnings"])]
    if r["closer"]:
        out.append(f"<p>أقرب الكتّاب كلهم إلى النص <b>{e(r['closer'])}</b>، وليس من المرشحين، ولذلك لا ننسب النص إلى أحد منهم. "
                   "وليس معنى هذا أنه كاتب النص، بل أن في المكتبة من هو أشبه به منهم.</p>")
    if r["note"]:
        out.append(warn([r["note"]]) if not r["same_genre"] else f"<p class='note'>{e(r['note'])}</p>")
    elif not r["same_genre"]:
        out.append(warn(["بعض المرشحين ليس له في مكتبتك كتاب من نوع هذا النص. النسبة بين الأنواع المختلفة أضعف كثيرًا."]))
    out.append(f"<section class='short'><h3>كم يصيب البرنامج في مكتبتك؟</h3><p>جرّبناه على {n_books(n)} من مكتبتك نعرف أصحابها، نخفي كل كتاب ثم نسأله عنه: "
               f"أصاب في <b>{r['right']} من {n}</b>. "
               + f"ولو كان صاحب الكتاب غائبًا عن المكتبة لنسبه خطأ إلى غيره في {pct(r['accepted_strangers'])} من الحالات. "
               + "وقد يكون أكثر من ذلك: بلغ في تجربتنا على 67 كتابًا مرة ونصفًا إلى مرتين ونصف من هذا التقدير. "      # reports/attribution
               + f"وحين كان صاحب الكتاب في المكتبة سمّاه واطمأن إلى جوابه في {pct(r['accepted_genuine'])} من الحالات.</p></section>")
    out.append("<section><h3>المرشحون</h3>" + table(["الكاتب", "كتبه عندك", "المقاطع الأقرب إليه من بين المرشحين", "الشبه", "درجة القرب"],
               [[f"<b>{e(c['author'])}</b>", c["books"], pct(c["share"]), likeness(c["likeness"]), score(c["near"])] for c in r["candidates"]]
               + [[f"{e(c['author'])} <small>(للمقارنة فقط)</small>", c["books"], "—", likeness(c["likeness"]), score(c["near"])]
                  for c in r["rivals"][:5]])
               + (f"<p class='note'>شاركوا في المقارنة وليسوا مرشحين: {e('، '.join(r['compared']))}.</p>" if r["compared"] else "")
               + (f"<p class='note'>مستبعدون من المقارنة: {e('، '.join(r['left_out']))}.</p>" if r["left_out"] else "")
               + "<p class='note'>الشبه: لكل مرشح مئة جولة. في كل جولة نأخذ نصف الخصائص عشوائيًّا وعشرة كتّاب غيره على الأكثر، وننظر: هل هو أقرب إلى النص منهم جميعًا؟ والوصف بحسب ما فاز به من الجولات: «أقرب من غيره» تسعون جولة فأكثر، و«في الغالب» خمسون فأكثر، و«أحيانًا» عشر فأكثر، و«نادرًا» دون ذلك، و«غيره أقرب» لم يفز بشيء. وهو ترتيب بين كتّاب مكتبتك وحدهم، وليس حكمًا بأنه الكاتب. ودرجة القرب: كم يزيد قرب النص من المرشح على قربه من بقية الكتّاب في المتوسط، وبها نقبل الجواب أو نمتنع.</p></section>")
    out.append("<section><h3>التجربة على كتب مكتبتك</h3>" + table(["الكتاب", "صاحبه", "جواب البرنامج"],
               [[e(t["title"]), e(t["truth"]), ("✓ " if t["ok"] else "✗ ") + e(t["answer"])] for t in r["tests"]]) + "</section>")
    out.append('<p class="warn">هذا قرينة من الأسلوب وليس دليلًا قاطعًا. لا تُبنى عليه نسبة كتاب وحده، بل يُضم إلى أدلة المخطوطات والأخبار.</p>')
    return "".join(out)


VIEWS = {"describe": describe, "compare": compare, "beside": beside, "search": search, "who": who}


# ------------------------------------------------------------------ export
def page(title, body, css):
    return (f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{e(title)}</title><style>{css}</style></head><body class='export'><main><article class='report'>{body}</article>"
            "<footer>أعدّه القائف، المحلل الأسلوبي الإحصائي، الإصدار "
            f"{version()}. النماذج للاستعمال غير التجاري.</footer></main></body></html>")


def version():
    from app import __version__
    return __version__


def to_csv(kind, r):
    """The figures behind a report, for a spreadsheet (UTF-8 with a mark, so that Excel reads the Arabic)."""
    f = io.StringIO()
    w = csv.writer(f)
    if kind == "search":
        w.writerow(["الكتاب", "الصفحة", "ما قبلها", "الكلمة", "ما بعدها", "المدخل", "الجذر", "الوزن", "الوظيفة"])
        for h in r["hits"]:
            w.writerow([safe(x) for x in (r["titles"][h["book"]], h["page"] or f"المقطع {h['passage']}", h["before"], h["word"], h["after"],
                                          h["lemma"], h["root"], h["wazn"], h["function"])])
    elif kind == "beside":
        names = [c["name"] for c in r["cols"]]
        w.writerow(["النوع", "الخاصة", *(safe(f"{n}{x}") for n in names for x in ("", ": الأقل", ": الأكثر", ": عدد المرات"))])
        put = lambda kind_, name, got, times=None: w.writerow([safe(kind_), safe(name), *(
            x for j, v in enumerate(got) for x in (*("" if y is None else round(y, 5) for y in v), "" if times is None else times[j]))])
        for (k, q), got, times in r["own"]:
            put("ما سألت عنه: " + KIND[k], q, got, times)
        for title, rows in (("ثراء المفردات", r["richness"]), ("الأفعال", r["verbs"]), ("الاقتباس في كل ألف كلمة", r["quotes"])):
            for key, got in rows:
                put(title, beside_row(key)[0], got)
        for fam, rows in r["all"].items():
            title = (PARTS.get(fam) or FAMILY[fam]) + (": النسبة من قسمها" if fam == "pattern" else ": في كل ألف كلمة")
            for key, got in rows:
                put(title, feature(key[0], key[1]), got, [c[key[0]][key[1]] for c in r["raw"]])
    elif kind == "who":
        w.writerow(["الكاتب", "كتبه", "نسبة المقاطع", "نسبة الجولات التي فاز بها", "درجة القرب", "الدور"])
        for c in r["candidates"]:
            w.writerow([safe(c["author"]), c["books"], round(c["share"], 3), round(c["likeness"], 3), round(100 * c["near"], 1), "مرشح"])
        for c in r["rivals"]:
            w.writerow([safe(c["author"]), c["books"], "", round(c["likeness"], 3), round(100 * c["near"], 1), "للمقارنة فقط"])
        w.writerow([])
        w.writerow(["الكتاب", "صاحبه", "جواب البرنامج"])
        for t in r["tests"]:
            w.writerow([safe(t["title"]), safe(t["truth"]), safe(t["answer"])])
    else:
        c = r if kind == "compare" else None
        if c:                                       # every feature measured, not only those on the page
            sides, tested = c["sides"], c.get("tested", True)
            w.writerow(["النوع", "الخاصة", "أكثر عند", "حجم الفرق (d)", f"في الألف: {safe(sides[0])}", f"في الألف: {safe(sides[1])}",
                        "في التقرير", "أمثلة", "عند كم منهم", "من كم", "أكثرهم استعمالًا له"])
            for fam in GROUPS:
                shown = {x["key"]: x for s in sides for x in c["features"].get(fam, {}).get(s, [])}
                for s in sides:
                    for x in c["all"][fam][s]:
                        y = shown.get(x["key"], {})
                        eg = "، ".join(y["words"].get(s, [])) if y.get("words") else " / ".join(
                            " ".join(t for t, _ in g["words"]) for g in y.get("examples") or [])
                        w.writerow([safe(v) for v in (FAMILY[fam], feature(fam, x["key"]), s, abs(x["d"]) if tested else "",
                                                      x["rate_a"], x["rate_b"], "نعم" if y else "", eg,
                                                      *(x["units"] + [x["first"][0]] if s in c.get("groups", ()) else ["", "", ""]))])
        if c:
            w.writerow([])
            w.writerow(["الأفعال لكل نعت", "النسبة", "أقل ما بلغته", "أكثره"])
            for s in sides:
                w.writerow([safe(s), *("" if (x := c["naat"][s][k]) is None else round(x, 3) for k in ("value", "low", "high"))])
        if kind == "describe":
            w.writerow([])
            w.writerow(["الأفعال لكل نعت", "أقل ما بلغته", "أكثره"])
            w.writerow(["" if (x := r["ratio"][k]) is None else round(x, 3) for k in ("value", "low", "high")])
            w.writerow([])
            w.writerow(["كل ما ورد في هذا الأسلوب", "الخاصة", "العدد", "في الألف من نوعه"])
            for fam, (_, rows) in r["counts"].items():
                for n, x in rows:
                    w.writerow([safe(v) for v in (FAMILY[fam],
                                                  feature(fam, n), x, round(r["rates"][fam][n], 3))])
            for p, x in r["parts"].items():
                for n, times, rate in x["rows"]:
                    w.writerow([safe(v) for v in (PARTS[p] + " (في كل ألف كلمة)", feature("parts", n), times, round(rate, 3))])
        w.writerow([])
        w.writerow(["الاقتباس", "الطرف", "عدد المرات", "في كل ألف كلمة", "في كم كتاب", "عدد كلماته"])
        for s, m in (r["quotes"].items() if kind == "compare" else [("", r["quotes"])]):
            for k, h in KINDS_OF_QUOTE.items():
                x = m["kinds"][k]
                w.writerow([h, safe(s), x["n"], round(x["per_1000"], 3), x["books"], x["words"] or ""])
    return "\ufeff" + f.getvalue()


def safe(x):
    """A text cell that starts like a formula is not one."""
    return "'" + x if isinstance(x, str) and x and x[0] in "=+-@" else x

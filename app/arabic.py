"""Features and measures in the grammarians' words, for the Arabic reports."""
import re

from stylometry.profile import POS_AR

FAMILY = {"function": "الأدوات والضمائر", "pattern": "الأوزان", "role": "الوظائف النحوية", "frame": "التراكيب",
          "content": "المفردات: الأسماء والأفعال والصفات"}
PARTS = {"verb": "الأفعال", "noun": "الأسماء", "adj": "الصفات"}
SUBJECT = {"فاعل:ظاهر": "فاعل: اسم ظاهر", "فاعل:متصل": "فاعل: ضمير متصل", "فاعل:مستتر": "فاعل: ضمير مستتر"}
CLASS = {"noun": "اسم", "adj": "صفة", "verb": "فعل", "adv": "ظرف"}
LINK = {"نعت": "نعت لـ", "تعلق": "متعلق بـ", "عطف": "معطوف على ", "عطف جملة": "جملة معطوفة على ",
        "بدل": "بدل من ", "عطف بيان": "عطف بيان لـ", "توكيد": "توكيد لـ", "حال": "حال من "}
MEASURE = {
    "mattr": ("تنوّع المفردات", "نسبة الكلمات المختلفة في كل 500 كلمة متتابعة. الأعلى أغنى."),
    "mtld": ("طول التجدد", "متوسط عدد الكلمات التي يكتبها المؤلف قبل أن تبدأ مفرداته بالتكرار. الأعلى أغنى."),
    "yule_k": ("تركّز المفردات (K)", "مقدار اعتماد النص على كلمات قليلة تتكرر. الأقل أغنى."),
    "hapax": ("ما ورد مرة واحدة", "نسبة الكلمات التي لم ترد إلا مرة في كل 1500 كلمة.")}


SPELL = {"منادي": "منادى", "مستثني": "مستثنى"}         # as the grammarians write them


def spell(f):
    return re.sub("|".join(SPELL), lambda m: SPELL[m[0]], f or "")


def feature(fam, name):
    return spell(_feature(fam, name).replace("ٱ", "ا"))


def link(rel, to):
    """متعلق بالكلمة…، نعت للكلمة…، متعلق بـ«فاعل»"""
    r = LINK.get(rel, rel + " ")
    if to[0] == "«" or r[-1] != "ـ":
        return r + to
    return r[:-1] + (to[1:] if r.endswith("لـ") and to.startswith("ال") else to)


def _feature(fam, name):
    if fam == "function":
        if name.startswith("PRC:"):
            return f"«{name[4:]}» المتصلة بأول الكلمة"
        if name.startswith("ENC:"):
            return f"الضمير المتصل «ـ{name[4:]}»"
        w = name[2:]
        return {"ب": "الباء مع ضمير (به، بها)", "ل": "اللام مع ضمير (له، لها)", "ك": "الكاف منفصلة", "و": "الواو منفصلة",
                "ف": "الفاء منفصلة"}.get(w, w)
    if fam == "content":
        return name
    if fam == "parts":
        return name.split(":", 1)[1]
    if fam == "role":
        return SUBJECT.get(name, name)
    if fam == "pattern" and ":" in name:
        pos, w = name.split(":", 1)
        return f"{w} ({CLASS.get(pos, re.sub(' .*', '', POS_AR.get(pos, pos)))})"
    if "→" in name:
        rel, t = name.split("→", 1)
        return link(rel, f"«{t}»")
    return name.replace(">", " + ")


def bare(s):
    return re.sub("[ً-ْٰـ]", "", s or "")


def fold(s):
    """For searching: no vowels, one alif, ى with ي, ة with ه."""
    s = bare(s)
    for a, b in (("[أإآٱ]", "ا"), ("ى", "ي"), ("ة", "ه"), ("ؤ", "و"), ("ئ", "ي")):
        s = re.sub(a, b, s)
    return s


def count(n, one, two, few, many):
    """كتاب واحد، كتابان، 3 كتب، 11 كتابًا"""
    if n == 1:
        return f"{one} {'واحدة' if one[-1:] == 'ة' else 'واحد'}"
    if n == 2:
        return two
    return f"{n:,} {few if 3 <= n % 100 <= 10 else many if 11 <= n % 100 <= 99 else one}"


def n_books(n, after=False):
    """after: the word follows a preposition (من كتابين)."""
    return count(n, "كتاب", "كتابين" if after else "كتابان", "كتب", "كتابًا")


def n_words(n):
    return count(n, "كلمة", "كلمتان", "كلمات", "كلمة")


def n_passages(n):
    return count(n, "مقطع", "مقطعان", "مقاطع", "مقطعًا")


def n_authors(n, after=False):
    """after: the word follows a preposition (من كاتبين)."""
    return count(n, "كاتب", "كاتبين" if after else "كاتبان", "كتّاب", "كاتبًا")

"""Features and measures in the grammarians' words, for the Arabic reports."""
import re

from stylometry.profile import POS_AR

FAMILY = {"function": "الأدوات والضمائر المتصلة", "lemma": "المفردات", "pattern": "الأوزان",
          "nfunc": "التراكيب: الوظائف النحوية (كلمة، أو كلمتان متجاورتان)",
          "nlink": "التراكيب: ارتباط الكلمات بعضها ببعض", "pos": "أقسام الكلم المتتابعة", "nrole": "المواقع الإعرابية"}
SETS = {"function words + clitics": "الأدوات والضمائر", "lemmas": "المفردات", "POS 1-3-grams": "تتابع أقسام الكلم",
        "awzān": "الأوزان", "iʿrāb (functions, links, roles)": "الإعراب",
        "lemma + function + POS + awzān": "المفردات والأدوات والأقسام والأوزان معًا",
        "all of the above + iʿrāb": "كل ما سبق مع الإعراب"}
CLASS = {"noun": "اسم", "adj": "صفة", "verb": "فعل", "adv": "ظرف"}
LINK = {"نعت": "نعت لـ", "تعلق": "متعلق بـ", "عطف": "معطوف على ", "عطف جملة": "جملة معطوفة على ",
        "بدل": "بدل من ", "عطف بيان": "عطف بيان لـ", "توكيد": "توكيد لـ", "حال": "حال من "}
WHERE = {"-1": "الكلمة التي قبله مباشرة", "+1": "الكلمة التي بعده مباشرة", "-2-3": "كلمة قبله بكلمتين أو ثلاث",
         "+2-3": "كلمة بعده بكلمتين أو ثلاث", "-4-7": "كلمة قبله بأربع كلمات إلى سبع",
         "+4-7": "كلمة بعده بأربع كلمات إلى سبع", "-8+": "كلمة قبله بثماني كلمات أو أكثر",
         "+8+": "كلمة بعده بثماني كلمات أو أكثر"}
MEASURE = {
    "mattr": ("تنوّع المفردات", "نسبة الكلمات المختلفة في كل 500 كلمة متتابعة. الأعلى أغنى."),
    "mtld": ("طول التجدد", "متوسط عدد الكلمات التي يكتبها المؤلف قبل أن تبدأ مفرداته بالتكرار. الأعلى أغنى."),
    "yule_k": ("تركّز المفردات (K)", "مقدار اعتماد النص على كلمات قليلة تتكرر. الأقل أغنى."),
    "hapax": ("ما ورد مرة واحدة", "نسبة الكلمات التي لم ترد إلا مرة في كل 1500 كلمة.")}


ROLE = {
    "PREP": "حرف جر", "PREP_OBJ": "اسم مجرور", "GEN_CONS": "مضاف إليه", "OBJ": "مفعول به", "AGNT": "فاعل",
    "NON_INFLECT": "فعل ماض أو حرف لا محل له", "IV": "فعل مضارع", "CV": "فعل أمر", "CONJ": "معطوف أو مستأنف بحرف عطف",
    "SUBJ": "مبتدأ", "CONJ_N": "اسم معطوف", "ADJ": "نعت", "PRED": "خبر", "ADV_TIME": "ظرف زمان", "ADV_PLCE": "ظرف مكان",
    "APPOS": "بدل", "SUBJ_COP_V": "اسم فعل ناسخ", "V_COP_PRED": "خبر فعل ناسخ", "ANNUL_PART": "حرف ناسخ",
    "SUBOR_ANN_CONJ": "أنّ المصدرية", "SUBJ_COP_PART": "اسم حرف ناسخ", "PART_COP_PRED": "خبر حرف ناسخ",
    "PART_CONDITION": "حرف شرط أو تفصيل", "PASS_SUBJ": "نائب فاعل", "CERT_PART": "حرف تحقيق (قد)", "PART_JUSSIVE": "حرف جزم",
    "SUBOR_CONJ": "أنْ المصدرية", "SUBJ_DELA": "مبتدأ مؤخر", "CIRCUM": "حال", "VOC_PART": "حرف نداء", "VOC": "منادى",
    "COGN": "مفعول مطلق", "IV_PASS": "فعل مضارع مبني للمجهول", "IV_COP": "فعل مضارع ناسخ", "ACC_SPECIF": "تمييز",
    "COMPL": "كما وما أشبهها", "SUBJ_NEG_CAT": "اسم لا النافية للجنس", "NEG_CAT": "لا النافية للجنس",
    "PART_PREV": "إنما وكأنما (كافة ومكفوفة)", "PART_INTERROG": "حرف استفهام", "INTENCIF": "توكيد", "PURP": "مفعول لأجله",
    "PART_EXCEPT": "أداة استثناء", "EXPLET": "ضمير فصل", "EXCP": "مستثنى", "SUBJUNC_PART": "حرف نصب", "NEG_MAA": "ما النافية",
    "CV_COP": "فعل أمر ناسخ", "ACRON": "حروف مفردة", "INTERJ_CV": "اسم فعل أمر", "INTERJ_IV": "اسم فعل مضارع",
    "INTERJ_PV": "اسم فعل ماض", "SUBS_COG_ACC": "نائب عن المفعول المطلق", "COMIT": "مفعول معه", "NEG": "حرف نفي",
    "NOUN_CONS": "مضاف", "PART_INHIB": "حرف كاف", "NEG_PROH": "لا الناهية", "NUM_COMP": "عدد مركب"}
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
    if fam == "nrole":
        parts = [ROLE.get(x, x) for x in name.removeprefix("R:").split(">")]
        return " + ".join(parts)
    if fam == "pattern" and ":" in name:
        pos, w = name.split(":", 1)
        return f"{w} ({CLASS.get(pos, re.sub(' .*', '', POS_AR.get(pos, pos)))})"
    if fam == "pos":
        return " + ".join(re.sub(r" \(.*\)", "", POS_AR.get(t, t)) for t in name.split())
    if name.startswith(("F:", "R:")):
        return name[2:]
    if name.startswith("hidden:"):
        return "فعل فاعله ضمير مستتر" if name.endswith("yes") else "فعل فاعله ظاهر"
    if "→" in name:
        rel, t = name.split("→", 1)
        return link(rel, f"«{t}»")
    if fam == "nlink" and ":" in name:
        rel, d = name.split(":", 1)
        return link(rel, WHERE.get(d, d))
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

"""Recognising the Qur'an, hadith and proverbs in a text, by their wording. Used by app/quotes.py.

  Q  Qur'an   word 4-grams shared with the Qur'an
  H  hadith   word 5-grams shared with nine hadith collections (isnad and formula words are not indexed, only matn)
  M  proverb  whole proverbs from three proverb books

corpus/fingerprints.py packs these reference lists into app/quotes.bin.
find_isnads, a hand-written rule for chains of transmission, is used by nothing now. Checked against 100 passages marked by
hand it found about 3/4 of the chains, with loose boundaries; it stays until a trained detector replaces it.
"""
import hashlib
import re
from collections import defaultdict
from pathlib import Path

from corpus.openiti import parse_markdown

# ---------------------------------------------------------------- normalizing
MARKS = re.compile(r"[ً-ْٰـ]")
TOKEN = re.compile(r"[ء-يً-ْٰـ]+|[.؟?!:؛;\n«»﴿﴾]")
BOUNDARY = set(".؟?!:؛;\n«»﴿﴾")
def norm_word(w):
    w = MARKS.sub("", w)
    w = re.sub("[أإآ]", "ا", w)
    return w.replace("ى", "ي").replace("ة", "ه")


def tokenize(text):
    """[(norm, start, end, is_word)]"""
    out = []
    for m in TOKEN.finditer(text):
        s = m.group(0)
        if s in BOUNDARY:
            out.append((s, m.start(), m.end(), False))
        else:
            out.append((norm_word(s), m.start(), m.end(), True))
    return out


def words_of(text):
    return [norm_word(w) for w in re.findall(r"[ء-يً-ْٰـ]+", text)]


# ---------------------------------------------------------------- references
# words that frame or transmit a report; hadith shingles containing them are
# not indexed (they would match isnads and formulas, not the Prophet's words)
FRAME = {norm_word(w) for w in """حدثنا حدثني حدثناه أخبرنا أخبرني أخبرناه ثنا نا أنا أنبأنا
أنبأني سمعت سمعنا عن بن ابن بنت أبو أبي أبا صلى وسلم رسول النبي قال قالت يقول""".split()}

Q_N, H_N = 4, 5

# Shared formulas of the period (dates, piety, letter openings): a hadith
# shingle made mostly of these is convention, not quotation.
FORMULA = {norm_word(w) for w in """الله بالله لله تعالى عز وجل سبحانه رضي عنه عنها عنهم صلى عليه
وسلم آله رحمه رحمة إله إلا هو حول ولا قوة حمد فحمد وأثنى أثنى بسم الرحمن الرحيم من في سنة
شهر ليلة ليال خلت بقيت يوم المحرم صفر ربيع الأول الآخر جمادى الأولى رجب شعبان رمضان شوال
القعدة الحجة عشرة عشر""".split()}
BASMALA = " ".join(norm_word(w) for w in "بسم الله الرحمن الرحيم".split())


def fp(g):
    """A phrase's fingerprint: 40 bits, the same on every computer and at every start."""
    return int.from_bytes(hashlib.blake2b(g.encode(), digest_size=5).digest(), "big")


def shingles(ws, n):
    for i in range(len(ws) - n + 1):
        yield i, " ".join(ws[i:i + n])


def load_reference_paras(path):
    return parse_markdown(Path(path).read_text(encoding="utf-8"))


def build_quran(refs):
    s = set()
    for p in load_reference_paras(refs / "raw/0001Quran.Mushaf.mARkdown"):
        if p["type"] == "heading":
            continue
        ws = words_of(re.sub(r"\(\s*\d+\s*\)", " ", p["text"]))
        s.update(fp(g) for _, g in shingles(ws, Q_N) if g != BASMALA)
    return s


HADITH = ["0256Bukhari.Sahih", "0261Muslim.Sahih", "0275AbuDawudSijistani.Sunan",
          "0279Tirmidhi.Sunan", "0303Nasai.SunanSughra", "0273IbnMaja.Sunan",
          "0179MalikIbnAnas.Muwatta", "0241IbnHanbal.Musnad", "0255CabdAllahDarimi.Sunan"]


def build_hadith(refs, skip=frozenset()):
    """skip: phrases with one of these words are left out too."""
    s, bad = set(), FRAME | skip
    for b in HADITH:
        for p in load_reference_paras(refs / f"raw/{b}.mARkdown"):
            if p["type"] != "prose":
                continue
            ws = words_of(p["text"])
            for i, g in shingles(ws, H_N):
                win = ws[i:i + H_N]
                if not bad.intersection(win) and sum(w in FORMULA for w in win) < 3:
                    s.add(fp(g))
    return s


PROVERB_END = re.compile(r"\s(?:قال|قاله|ويروى|يروى|يقال|يضرب|أي|وهو|وهي|وذلك|يريد|يعني|"
                         r"أصله|وأصله|معناه|ومعناه|المثل|بلد|اسم|موضع|رجل|حكاه)\s|\sهو من\s|[،,.:؛|]")


# al-Maydānī's chapter headings, marked like his proverbs: «الباب التاسع عشر», «ما جاء على أفعل من هذا الباب»
HEADING = re.compile(r"\s*(?:الباب\s+(?:الأول|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن|التاسع|العاشر|الحادي|العشرون)\b"
                     r"|ما\s+(?:جاء\s+)?على\s+(?:ما\s+)?أفعل)")


def build_proverbs(refs):
    """Proverb headwords only; the books' explanations are not indexed."""
    provs = set()
    raw = []
    may = (refs / "raw/0518IbnMuhammadMaydaniNaysaburi.MajmacAmthal.mARkdown").read_text(encoding="utf-8")
    raw += [m.group(1) for m in re.finditer(r"^# \|\s*(.+)$", may, re.M)]
    abu = (refs / "raw/0224QasimIbnSallam.Amthal.mARkdown").read_text(encoding="utf-8")
    raw += [m.group(1) for m in re.finditer(r"^### \|\s*(?!باب)(.+)$", abu, re.M)]
    zam = (refs / "raw/0538JarAllahZamakhshari.MustaqsaFiAmthal.mARkdown").read_text(encoding="utf-8")
    raw += [m.group(1) for m in re.finditer(r"^# [0-9]+\s*[-–]\s*(.+)$", zam, re.M)]
    for r in raw:
        r = re.sub(r"ms\d+|PageV\d+P\d+", " ", r)
        if HEADING.match(r):
            continue
        provs.add(PROVERB_END.split(" " + r + " ", 1)[0])   # cut at the first explanatory word
    index = defaultdict(list)
    n = 0
    for p in provs:
        ws = words_of(p)
        if 3 <= len(ws) <= 10 and sum(w in FORMULA for w in ws) * 2 < len(ws):
            index[(ws[0], ws[1])].append(tuple(ws))
            n += 1
    return index, n


# ---------------------------------------------------------------- isnad
TRANSMIT = {norm_word(w) for w in """حدثنا حدثني حدثناه حدثنيه حدثه حدثهم أخبرنا أخبرني أخبرناه
أخبره ثنا نا أنبأنا أنبأني أنبأه سمعت سمعنا""".split()}
NAME_LINK = {"بن", "ابن", "بنت", "ابو", "ابي", "ابا", "عبد", "ام"}
SAYS = {"قال", "قالت", "قالا", "قالوا", "يقول", "فقال"}


def is_transmit(w):
    return w in TRANSMIT or (w[:1] in "وف" and w[1:] in TRANSMIT)


def find_isnads(ws):
    """Spans [i, j) of transmission chains. A chain starts at a transmission
    verb and continues while another transmission word, عن, or a name link
    (بن, أبي, عبد ...) follows within 5 words; it ends before the reporter's
    قال / أن or after a short name tail."""
    spans, i, n = [], 0, len(ws)
    while i < n:
        if not is_transmit(ws[i]):
            i += 1
            continue
        start, last = i, i
        j = i + 1
        while j < n and j - last <= 5:
            if (ws[j] in SAYS and not (j + 1 < n and is_transmit(ws[j + 1]))) \
                    or ws[j] in ("ان", "انه", "انها"):
                break                     # the report itself begins
            if is_transmit(ws[j]) or ws[j] == "عن" or ws[j] in NAME_LINK:
                last = j
            j += 1
        end = last + 1
        while end < n and end - last <= 5 and ws[end] not in SAYS | {"ان", "انه", "انها"}:
            end += 1
        links = sum(1 for w in ws[start:end] if is_transmit(w) or w == "عن")
        has_name = any(w in NAME_LINK for w in ws[start:end])
        if links >= 2 or has_name:        # not "سمعت أعرابيا": a chain, or a named transmitter
            spans.append((start, end))
        i = end
    return spans


# ---------------------------------------------------------------- classify
FRAMING = {norm_word(w) for w in """قال قالت فقال وقال يقول قوله وقوله كقوله تعالى الله عز وجل
سبحانه رسول النبي صلى عليه وسلم الحديث وفي في المثل يقال قيل وقيل كما ومن أمثالهم ذلك
لقوله وذلك فنزلت نزلت الآيه""".split()}


def classify(span, toks):
    kind, a, b = span
    if kind == "I":
        return "isnad"
    if b - a >= 12:
        return "block"
    # sentence around the span, in word positions
    word_pos = [i for i, t in enumerate(toks) if t[3]]
    ta, tb = word_pos[a], word_pos[b - 1]
    s = ta
    while s > 0 and toks[s - 1][0] not in BOUNDARY:
        s -= 1
    e = tb
    while e + 1 < len(toks) and toks[e + 1][0] not in BOUNDARY:
        e += 1
    outside = [toks[i][0] for i in range(s, e + 1)
               if toks[i][3] and not (ta <= i <= tb) and toks[i][0] not in FRAMING]
    return "block" if len(outside) <= 2 else "embedded"

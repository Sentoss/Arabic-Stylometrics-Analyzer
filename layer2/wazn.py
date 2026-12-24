"""The grammarians' wazn (الميزان الصرفي) of a word or a stem, from its full root.

    قالَ → فَعَلَ      يَقُول → يَفْعُل      قُلْ → فُلْ       دَعا → فَعَلَ
    شَدَّ → فَعَلَ      يَشُدّ → يَفْعُل      مَقام → مَفْعَل    اِسْتَقامَ → اِسْتَفْعَلَ
    قاضٍ → فاعٍ       مِيعاد → مِفْعال    اِتَّصَلَ → اِفْتَعَلَ    ماء → فَعَل

The form is weighed letter by letter. A root letter is replaced by ف / ع / ل (a
fourth root letter by a second ل) and keeps its vowel; every other letter is kept.
What the grammarians weigh by the letter's origin:

  changed letter    a weak or hamza root letter that became another letter is weighed
                    as the root letter, with its original vowel:
                      - ا / ى for a weak ع or ل: قال (قَوَلَ) → فَعَلَ, دَعا → فَعَلَ,
                        مَقام (مَقْوَم) → مَفْعَل;
                      - the long vowel of نقل (the vowel of ع moved to ف): يَقُول
                        (يَقْوُل) → يَفْعُل, يُقِيم → يُفْعِل, مُقِيم → مُفْعِل;
                      - ي / و after a matching vowel with no vowel of its own: دِين → فِعْل,
                        مِيعاد → مِفْعال, يَدْعُو → يَفْعُل;
                      - a hamza for a weak letter: قائِل → فاعِل, سَماء → فَعال;
                      - ت for a weak ف in افتعل: اِتَّصَلَ, اِتَّخَذَ → اِفْتَعَلَ;
                      - a hamza for ه in ماء (مَوَه) → فَعَل (from the root م.و.ه).
  deleted letter    is left out: قُلْ → فُلْ, يَعِد → يَعِل, عِدَة → عِلَة, قاضٍ → فاعٍ.
  merged letters    a doubled root written once with shadda is weighed as two letters,
                    ع with its original vowel: شَدَّ (شَدَدَ) → فَعَلَ, مَدّ → فَعْل,
                    يَشُدّ (يَشْدُد) → يَفْعُل, أَحَبَّ → أَفْعَلَ, اِمْتَدَّ → اِفْتَعَلَ.
  the افتعل ت      in its ط / د forms is weighed ت: اِصْطَبَرَ → اِفْتَعَلَ, اِزْدَحَمَ → اِفْتَعَلَ,
                    اِدَّعَى → اِفْتَعَلَ.

The vowel of a base verb's ع in the perfect (قال: قَوَلَ or قَوِلَ?) comes from its
imperfect (باب): imperfect with a → فَعِلَ (خاف يَخاف, مَلَّ يَمَلّ, هاب يَهاب), otherwise
فَعَلَ; فَعُلَ only for the verbs in FAUL. The imperfect vowel is read from CAMeL's and
the Lane/Arramooz databases (bab()).

Real disputes among the grammarians follow Sibawayh by default (DEFAULT); the other
view can be chosen per call:

  maful_hollow  مَقُول, مَبِيع: Sibawayh and al-Khalil delete the واو of مفعول, so the
                remaining letter is ع → مَفُعْل, مَفِعْل; al-Akhfash deletes ع → مَفُول, مَفِيل
                (السيرافي، شرح كتاب سيبويه 5/245-246).
  ifala         the masdars إِفْعال / اِسْتِفْعال of hollow roots (إِقامة, إِجابة, اِسْتِجابة,
                not مَقامة): for al-Khalil and Sibawayh the deleted letter is the alif of
                إفعال (the ة replaces it) and the alif left is ع, quiescent after the fatha
                it gave to ف → إِفَعْلة, اِسْتِفَعْلة; for al-Akhfash it is ع → إِفالة, اِسْتِفالة
                (ابن جني، الخصائص 2/307).
  ashyaa        أَشْياء: Sibawayh, a لَفْعاء with its ل moved to the front; al-Kisa'i, an أَفْعال
                (الرضي، شرح الشافية 1/29).

Words with no wazn (particles, built nouns, frozen verbs; layer2.stem_pattern
NO_WAZN_POS / FROZEN) get "-". None means the form could not be weighed (no full
root, or the form does not fit the root).

Final vowels: the case and mood vowel of the last letter is dropped (يَقُولُ → يَفْعُل)
unless keep_final; the perfect's final fatha is kept (قالَ → فَعَلَ). In stem mode
nothing after the stem is weighed.
"""
import re
from functools import lru_cache

SHORT = "\u064E\u064F\u0650"           # fatha damma kasra
SUKUN, SHADDA = "\u0652", "\u0651"
TANWIN = "\u064B\u064C\u064D"
MARKS = SHORT + SUKUN + SHADDA + TANWIN + "\u0670"
HAMZAS = set("ءأإؤئآ")
WEAK = set("وي")
LONG = {"\u064E": "اى", "\u064F": "و", "\u0650": "ي"}
F = "فعلل"
DEFAULT = {"maful_hollow": "sibawayh", "ifala": "sibawayh", "ashyaa": "sibawayh"}
# words whose letters were moved (القلب المكاني), weighed in their moved order
MAQLUB = {"ه.و.ر": ({"هار", "هاري", "الهار", "الهاري"}, "فالٍ")}   # هارٍ from هائِر (لسان العرب 15/281, الأزهري)
FAUL = {"طال"}          # base hollow verbs of the فَعُلَ class: طال (أصل طال فَعُلَ, لسان العرب 11/410
                        # https://shamela.ws/book/1687/5588, citing the grammarians and Sibawayh's طُلْتُ)
PREFIXES = set("أإاٱتيمنس")  # letters that can stand before ف in a pattern


def units(form):
    """[letter, marks] per letter."""
    out = []
    for ch in form or "":
        if ch in MARKS:
            if out:
                out[-1][1] += ch
        else:
            out.append([ch, ""])
    return out


def vowel(marks):
    for m in marks:
        if m in SHORT:
            return m
    return ""


def seat(ch):
    return ch in HAMZAS


@lru_cache(maxsize=None)
def bab_table():
    """{unvowelled lemma: set of imperfect vowels of its ع} for base verbs, from the dictionaries."""
    import sys
    from pathlib import Path
    here = Path(__file__).resolve().parent
    ready = here / "resources" / "bab_vowels.tsv"
    if ready.exists():                       # delete the file to build it anew from the dictionaries
        marks = {"a": "\u064E", "u": "\u064F", "i": "\u0650"}
        rows = (l.rstrip("\n").split("\t") for l in open(ready, encoding="utf-8") if not l.startswith("#"))
        return {k: {marks[v] for v in vs} for k, vs in rows if k != "lemma"}
    sys.path[:0] = [str(here.parent), str(here)]
    from camel_tools.morphology.database import MorphologyDB
    from layer2.lane.lexicon_db import STEMS, lane_db
    out = {}
    for db in (MorphologyDB.builtin_db(), lane_db(stems=STEMS)):
        for _, lst in db.stem_hash.items():
            for _, a in lst:
                if a.get("pos") != "verb" or a.get("asp") != "i" or a.get("vox") != "a":
                    continue
                stem = a.get("diac") or ""
                u = units(stem)
                if not (2 <= len(u) <= 3):
                    continue
                v = vowel(u[0][1]) or vowel(u[1][1]) if len(u) == 3 else vowel(u[0][1])
                if len(u) >= 2 and u[1][0] in "اوي" and not u[1][1]:
                    v = {"ا": "\u064E", "و": "\u064F", "ي": "\u0650"}[u[1][0]]
                lex = re.sub("_\\w+$", "", a.get("lex", ""))
                if v:
                    out.setdefault(re.sub(f"[{MARKS}]", "", lex), set()).add(v)
    return out


def bab(lemma):
    """The imperfect vowel of a base verb's ع: 'a', 'u', 'i', or '' if not known."""
    vs = bab_table().get(re.sub(f"[{MARKS}]", "", lemma or ""), set())
    names = {"\u064E": "a", "\u064F": "u", "\u0650": "i"}
    if len(vs) == 1:
        return names[next(iter(vs))]
    if vs and "\u064E" not in vs:
        return "u"      # u or i: both give فَعَلَ
    return ""


def align(us, radicals, imperfect=False):
    """The alignment that leaves out the fewest root letters; on a tie, the one whose
    first strong letter is latest (مُؤْمِن, مَمْلُوك, تَتَبَّعَ: the first letters are the pattern's)."""
    strong = [r for r in radicals if r not in WEAK and r != "ء"]
    starts = [j for j, u in enumerate(us) if strong and u[0] == strong[0]] or [0]
    best = None
    for s in starts:
        idx = align_from(us, radicals, imperfect, s)
        if idx is None:
            continue
        score = (sum(x is None for x in idx), sum(x == "merged" for x in idx), -s)   # يَمامة: not a merged م
        if best is None or score < best[0]:
            best = (score, idx)
    return best[1] if best else None


def align_from(us, radicals, imperfect, start):
    """Index of each root letter's unit in us (None if deleted), left to right.
    A weak or hamza root letter takes the first unit in its gap that can stand for it."""
    n = len(radicals)
    idx = [None] * n
    # strong letters first, in order
    pos = start
    for i, r in enumerate(radicals):
        if r in WEAK or r == "ء":
            continue
        if r == "ه" and r not in [u[0] for u in us[pos:]]:
            continue                        # ماء: the ه became a hamza; found in the gap
        j = pos
        while j < len(us) and us[j][0] != r:
            j += 1
        if j == len(us):
            if i > 0 and radicals[i - 1] == r and idx[i - 1] is not None:
                idx[i] = "merged"           # doubled letter written once
                continue
            return None
        idx[i] = j
        pos = j + 1
    # weak and hamza letters: look in the gap between the neighbours, last letter first
    # (ماء: the hamza is the ل, so the alif is left for ع)
    for i in range(n - 1, -1, -1):
        r = radicals[i]
        if idx[i] is not None:
            continue
        lo = next((idx[k] for k in range(i - 1, -1, -1) if isinstance(idx[k], int)), -1) + 1
        hi = next((idx[k] for k in range(i + 1, n) if isinstance(idx[k], int)), len(us))
        gap = [j for j in range(lo, hi) if j not in idx]
        if i == 0 and imperfect:
            gap = [j for j in gap if j > 0]    # يَعِد: the ي is the prefix
        if i == 0:
            gap = [j for j in gap if not (j == 0 and us[j][0] == "ا")]   # hamzat al-wasl
        cand = None
        consonant = lambda j: us[j][0] in WEAK and (vowel(us[j][1]) or SUKUN in us[j][1] or SHADDA in us[j][1])
        tests = (lambda j: seat(us[j][0]) or consonant(j),          # a written root letter
                 lambda j: r in WEAK and us[j][0] in WEAK,           # a long vowel for it
                 lambda j: r in WEAK and i > 0 and us[j][0] in "اى",  # alif for ع / ل
                 lambda j: r == "ء" and us[j][0] in WEAK)            # a hamza made و / ي: نَبِيّ, إِيمان
        no_seat = not any(seat(us[j][0]) for j in gap)
        # (إِيمان, أُوتِيَ: the hamza ف after the pattern's hamza became a long vowel)
        lengthened = lambda j: i == 0 and j == 1 and seat(us[0][0]) and not vowel(us[1][1]) and SUKUN not in us[1][1]
        ok = lambda j: (r != "ء" or seat(us[j][0]) or ((no_seat or lengthened(j)) and us[j][0] in WEAK)) \
            and (r != "ه" or seat(us[j][0]))
        if i == 0:
            hits = [j for j in gap if ok(j) and any(tst(j) for tst in tests)]
            if hits:
                cand = hits[-1]                 # أَوْفَق, أَيْدٍ: the hamza before it is the pattern's
        else:
            # by the tests' order, the first candidate that leaves a candidate for each weak
            # or hamza root letter still open before it (عَلَوِيّ: و; قَوِيّ, رَأَى: the last;
            # تَأْوِيل: ع is the و, so the hamza is left for ف)
            open_before = [(k, radicals[k]) for k in range(i) if idx[k] is None and radicals[k] in WEAK | {"ء"}]
            def leaves(h):
                left = [j for j in range(0, h) if j not in idx]
                for k0, r0 in open_before:
                    # (a weak ف may be written ت: تَقْوَى, تَقِيَّة)
                    fit = [j for j in left if seat(us[j][0]) or (r0 in WEAK and (us[j][0] in WEAK or us[j][0] in "اى"))
                           or (k0 == 0 and r0 in WEAK and us[j][0] == "ت")]
                    if not fit:
                        return False
                    left.remove(fit[-1])
                return True
            for tst in tests:
                for h in [j for j in gap if tst(j) and ok(j)]:
                    if leaves(h):
                        cand = h
                        break
                if cand is not None:
                    break
            if cand is None and i == n - 1:     # يَرَى: the hamza ع is deleted, ى is ل
                # (but a hamza seat stays for an open hamza root letter: مِئَة → فِعَة)
                # (but not a letter an open root letter before it needs: مِئَة → فِعَة, اِسْتَوَوْا → اِفْتَعَوْا)
                usable = lambda j: (seat(us[j][0]) and any(r0 == "ء" for _, r0 in open_before)) or \
                    (any(r0 in WEAK for _, r0 in open_before) and (us[j][0] in WEAK or us[j][0] in "اى"))
                cand = next((j for tst in tests for j in gap if tst(j) and ok(j) and not usable(j)), None)
        if cand is None and i == 0 and r in WEAK | {"ء"}:
            t = [j for j in gap if us[j][0] == "ت"]
            if t:
                cand = t[0]                    # اِتَّصَلَ, تَقْوَى
        if cand is not None and r in WEAK and us[cand][0] in WEAK and i > 0:
            # a long vowel right after the preceding root letter may be a pattern letter
            # (فَعِيل, فُعُول) only if the root letter is accounted for elsewhere; keep it
            pass
        idx[i] = cand
    return idx


def traditional_wazn(form, full_root, pos="", lemma="", asp="", vox="", stem=False,
                     keep_final=False, disputes=None):
    """The wazn of a vowelled form (no clitics) whose full root is e.g. 'ق.و.ل'."""
    disputes = {**DEFAULT, **(disputes or {})}
    if not full_root or "." not in full_root or "#" in full_root:
        return None
    if full_root == "ش.ي.ء" and re.sub(f"[{MARKS}]", "", form or "") == "أشياء" and disputes["ashyaa"] == "sibawayh":
        return "لَفْعاء"
    # أَوَّل is أَفْعَل with a و for both ف and ع (Sibawayh and the Basrans: أوّل من كذا, feminine أُولَى;
    # لسان العرب 11/717, https://shamela.ws/book/1687/5894; المقتضب 1/126); the dictionaries list it under ء.و.ل
    if full_root in ("ء.و.ل", "و.و.ل") and pos != "verb":
        b = re.sub(f"[{MARKS}]", "", form or "")
        if b == "أول" and "\u0651" in form:
            return "أَفْعَل"
        if b in ("أوائل", "أوايل"):
            return "أَفاعِل"
    if full_root in MAQLUB and re.sub(f"[{MARKS}]", "", form or "") in MAQLUB[full_root][0]:
        return MAQLUB[full_root][1]
    radicals = full_root.split(".")
    if not 3 <= len(radicals) <= 4:
        return None
    if full_root == "م.ء.ي":
        form = re.sub("^(م[\u0650]?)ا(ئ)", r"\1\2", form or "")     # مائة / مِائَة: the alif is spelling only
    us = [list(u) for u in units(form)]
    if not us:
        return None
    for j in range(1, len(us)):                 # قال, دَعا: the fatha before alif is not always written
        if us[j][0] == "ا" and not us[j][1] and not vowel(us[j - 1][1]) and SUKUN not in us[j - 1][1]:
            us[j - 1][1] += "\u064E"
    idx = align(us, radicals, imperfect=pos == "verb" and asp == "i" and not stem)   # a stem has no prefix
    if idx is None:
        return None
    n = len(radicals)
    names = list(F[:n]) if n == 4 else list("فعل")
    first = next((x for x in idx if isinstance(x, int)), None)
    prefixed = first is not None and any(us[j][0] in PREFIXES for j in range(first))
    verb = pos == "verb"
    out = {}          # unit index -> replacement text
    extra = {}        # unit index -> text inserted after it (a merged doubled letter)

    # passive participle of a hollow root: مَقُول / مَبِيع
    if (pos in ("adj", "noun") and n == 3 and radicals[1] in WEAK and isinstance(idx[0], int)
            and idx[0] >= 1 and us[0][0] == "م" and vowel(us[0][1]) == "\u064E" and isinstance(idx[2], int)
            and idx[2] == idx[0] + 2 and us[idx[0] + 1][0] in WEAK and vowel(us[idx[0]][1]) in "\u064F\u0650"
            and not vowel(us[idx[0] + 1][1])):
        v = vowel(us[idx[0]][1])
        if disputes["maful_hollow"] == "sibawayh":     # the remaining letter is ع
            out[idx[0]] = "ف" + v
            out[idx[0] + 1] = "ع" + SUKUN
        else:                                           # al-Akhfash: ع deleted
            out[idx[0]] = "ف" + v
            out[idx[0] + 1] = us[idx[0] + 1][0]
        idx[1] = "done"

    if (verb and vox == "p" and asp in ("", "p") and not prefixed and n == 3 and radicals[1] in WEAK
            and idx[0] == 0 and isinstance(idx[1], int) and idx[1] == 1 and us[1][0] == "ي" and not vowel(us[1][1])):
        out[0] = "ف\u064F"
        out[1] = "ع\u0650"
        idx[0] = idx[1] = "done"
    # فَيْعِل: طَيِّب, سَيِّد, مَيِّت (the first ي of the shadda is the pattern's)
    if (not verb and not prefixed and n == 3 and radicals[1] in WEAK and isinstance(idx[1], int)
            and us[idx[1]][0] == "ي" and SHADDA in us[idx[1]][1] and vowel(us[idx[1]][1]) == "\u0650"):
        out[idx[1]] = "يْع\u0650"
        idx[1] = "done"
    # مَفْعُول of a root with weak ل: مَرْمِيّ (مَرْمُوي), مَدْعُوّ
    if (not verb and n == 3 and radicals[2] in WEAK and us[0][0] == "م" and isinstance(idx[1], int)
            and isinstance(idx[2], int) and idx[2] == idx[1] + 1 and SHADDA in us[idx[2]][1]
            and us[idx[2]][0] == "ي" and vowel(us[idx[1]][1]) == "\u0650" and isinstance(idx[0], int)
            and SUKUN in us[idx[0]][1]):
        out[idx[1]] = "ع\u064F"
        out[idx[2]] = "ول" + us[idx[2]][1].replace(SHADDA, "").replace("\u0650", "")
        out[idx[0]] = "فْ"
        idx[0] = idx[1] = idx[2] = "done"
    # the masdars إِقامة, اِسْتِقامة (see DEFAULT["ifala"]): only إ / اِسْت + ف + ا + ل + ة
    if (not verb and n == 3 and radicals[1] in WEAK and isinstance(idx[0], int) and isinstance(idx[2], int)
            and idx[2] == idx[0] + 2 and us[idx[0] + 1][0] == "ا"
            and (idx[2] == len(us) - 2 and us[-1][0] == "ة" or idx[2] == len(us) - 1)   # a stem leaves ة out
            and "".join(u[0] for u in us[:idx[0]]) in ("إ", "است", "ٱست", "إست")):
        if disputes["ifala"] == "sibawayh":
            out[idx[0]] = "ف\u064E"
            out[idx[0] + 1] = "ع" + SUKUN                # إِفَعْلة
        else:
            out[idx[0]] = "ف\u064E"
            out[idx[0] + 1] = "ا"                         # إِفالة
        idx[0] = idx[1] = "done"
    # آ for a hamza ف: آخَر, آمَنَ, آثار (أَأْ → أَفْ); آخِذ, آكِل (ءا → فا)
    if isinstance(idx[0], int) and us[idx[0]][0] == "آ" and radicals[0] == "ء":
        nxt = us[idx[0] + 1][1] if idx[0] + 1 < len(us) else ""
        if radicals[1] in WEAK | {"ه"} and idx[1] is None:
            out[idx[0]] = "فَعْ"                # آل (أَهْل → أَأْل) → فَعْل
            idx[1] = "done"
        else:
            out[idx[0]] = "فا" if vowel(nxt) == "\u0650" else "أَفْ"
        idx[0] = "done"
    for i, r in enumerate(radicals):
        j = idx[i]
        name = names[i]
        if j in ("done",):
            continue
        if j is None:
            continue                                    # deleted: left out
        if j == "merged":
            # doubled root written once: the shadda letter is ع; ل follows with its vowel
            k = idx[i - 1]
            ch, marks = us[k]
            after = marks.replace(SHADDA, "")
            v_ain = ain_vowel(us, idx, k, radicals, i - 1, pos, lemma, asp, vox, prefixed, merged=True)
            out[k] = names[i - 1] + v_ain
            if i >= 2 and isinstance(idx[i - 2], int) and idx[i - 2] == k - 1 and transfer(us, idx, i - 1, prefixed, verb, asp):
                out[k - 1] = names[i - 2] + SUKUN       # يَشُدّ (يَشْدُد) → يَفْعُل, أَحَبَّ → أَفْعَلَ
            extra[k] = name + after
            continue
        ch, marks = us[j]
        if i == 0 and ch == "ت" and r in WEAK | {"ء"} and SHADDA in marks:
            out[j] = name + SUKUN + "ت" + marks.replace(SHADDA, "")      # اِتَّصَلَ: فْتَ
            continue
        if ch in "اى" and not marks:                     # a weak ع or ل became alif
            prev = j - 1
            if i == n - 1:
                out[j] = name + ("\u064E" if verb and not stem else "")
            else:
                v = ain_vowel(us, idx, prev, radicals, i, pos, lemma, asp, vox, prefixed)
                out[j] = name + v
                if prev >= 0 and prev == idx[i - 1] and transfer(us, idx, i, prefixed, verb, asp):
                    out[prev] = names[i - 1] + SUKUN
            continue
        if ch in WEAK and not vowel(marks) and SHADDA not in marks and SUKUN not in marks:
            # a long vowel standing for the root letter
            prev = j - 1
            pv = vowel(us[prev][1]) if prev >= 0 else ""
            if 0 < i < n - 1 and prev == idx[i - 1] and transfer(us, idx, i, prefixed, verb, asp):
                out[prev] = names[i - 1] + SUKUN         # يَقُول: يَفْعُل
                out[j] = name + pv
            elif i == n - 1 and j == len(us) - 1:
                out[j] = name                            # يَدْعُو → يَفْعُل
            else:
                out[j] = name + SUKUN                    # دِين → فِعْل, مِيعاد → مِفْعال
            continue
        if SHADDA in marks and ch in WEAK and i < n - 1 and idx[i + 1] is None:
            if not verb and radicals[i + 1] in WEAK:
                out[j] = name + SUKUN + names[i + 1] + marks.replace(SHADDA, "")   # قُوَّة (قُوْوَة) → فُعْلة
            else:
                out[j] = name + marks                    # يُقَوِّ: فَعِّل with its ل deleted
            continue
        if SHADDA in marks and i + 1 < n and radicals[i + 1] == r and idx[i + 1] != "merged":
            pass
        if SHADDA in marks and i == n - 1 and ch in WEAK and radicals[i - 1] in WEAK and idx[i - 1] is None:
            out[j] = names[i - 1] + SUKUN + name + marks.replace(SHADDA, "")   # قُوَّة (قُوْوَة) → فُعْلة
            continue
        if SHADDA in marks and i == n - 1 and ch in WEAK:
            # قَوِيّ, عَلِيّ: the shadda is a pattern ي merged with the root letter
            out[j] = ch + name + marks.replace(SHADDA, "")
            continue
        if i == 0 and SHADDA in marks and j + 1 < len(us) and n == 3 and isinstance(idx[1], int) and idx[1] == j + 1 \
                and j >= 1 and us[j - 1][0] in "اإٱ":
            out[j] = name + SUKUN + "ت" + marks.replace(SHADDA, "")     # اِدَّعَى, اِطَّلَعَ: فْتَ
            continue
        out[j] = name + marks
    # the ت of افتعل in its ط / د forms
    if n == 3 and isinstance(idx[0], int) and isinstance(idx[1], int) and idx[1] == idx[0] + 2 \
            and us[idx[0] + 1][0] in "طد" and idx[0] >= 1 and us[idx[0] - 1][0] in "اإٱ" and SUKUN in us[idx[0]][1]:
        out[idx[0] + 1] = "ت" + us[idx[0] + 1][1]
    # build
    res = []
    for j, (ch, marks) in enumerate(us):
        res.append(out.get(j, ch + marks))
        if j in extra:
            res.append(extra[j])
    w = "".join(res)
    return final(w, verb, asp, keep_final, stem)


def transfer(us, idx, i, prefixed, verb, asp):
    """Was the vowel of root letter i moved to the letter before it (نقل)? Yes in
    prefixed words and in the imperfect or imperative of base verbs (يَقُول, قُومُوا)."""
    if form_vii(us, idx):
        return False                            # اِنْقَضَّ، مُنْقَضّ: ف had its own fatha
    if prefixed:
        return True
    return verb and asp in ("i", "c")


def form_vii(us, idx):
    """اِنْفَعَلَ and its derivatives: a ن with sukun right before ف."""
    f = idx[0] if idx and isinstance(idx[0], int) else None
    return f is not None and f >= 1 and us[f - 1][0] == "ن" and SUKUN in us[f - 1][1] and f >= 2


def ain_vowel(us, idx, prev, radicals, i, pos, lemma, asp, vox, prefixed, merged=False):
    """The original vowel of ع when it is not written (قال, شَدَّ, يَشُدّ, مَقام)."""
    pv = vowel(us[prev][1]) if prev >= 0 else ""
    verb = pos == "verb"
    if merged:
        k = prev
        before = k - 1
        if before >= 0 and before == idx[i - 1] if i > 0 else False:
            pass
        # transfer: the letter before the shadda letter is ف with the moved vowel
        if i > 0 and isinstance(idx[i - 1], int) and idx[i - 1] == k - 1 and transfer(us, idx, i, prefixed, verb, asp):
            return vowel(us[k - 1][1]) or "\u064E"
        if verb and not prefixed and asp in ("", "p") and vox != "p":
            return {"a": "\u0650"}.get(bab(lemma), "\u064E")    # شَدَّ فَعَلَ, مَلَّ فَعِلَ
        if verb and vox == "p":
            return "\u0650"
        if not verb and form_vii(us, idx):
            return "\u0650"                                   # مُنْقَضّ (مُنْقَضِض): the active participle
        if not verb and k >= 1 and us[k - 1][0] == "ا":
            return "\u0650"                                   # عامّ, حارّ, دابّة → فاعِل
        if not verb and not prefixed:
            return SUKUN                                       # مَدّ → فَعْل
        return derived_ain(us, idx, pos, asp, vox)
    # ا standing for ع
    if verb and not prefixed and asp in ("", "p"):
        if vox == "p":
            return "\u0650"
        if re.sub(f"[{MARKS}]", "", lemma or "") in FAUL:
            return "\u064F"
        return {"a": "\u0650"}.get(bab(lemma), "\u064E")
    if not verb and not prefixed:
        return "\u064E"                                         # باب → فَعَل
    if pv == "\u064E" and prefixed and i > 0 and isinstance(idx[i - 1], int) and idx[i - 1] == prev:
        return derived_ain(us, idx, pos, asp, vox) if verb or asp else "\u064E"   # مَقام → مَفْعَل
    return derived_ain(us, idx, pos, asp, vox)


def derived_ain(us, idx, pos, asp, vox):
    """ع's vowel in a derived form whose ع is not written: kasra in the active imperfect
    and in active participles of اِنفعل / اِفتعل / اِستفعل (يَخْتار, مُنْقاد are left at
    fatha when the voice is not known), fatha otherwise."""
    if pos == "verb" and asp == "i" and vox == "a":
        return "\u0650"
    if pos == "verb" and asp == "c":
        return "\u0650"
    return "\u064E"


def final(w, verb, asp, keep_final, stem):
    """Drop the case / mood vowel of the last letter (not tanwin, not the perfect's fatha)."""
    w = w.replace("\u064Eا", "ا")             # فاعِل, not فَاعِل
    if keep_final:
        return w
    if stem:
        return re.sub(f"[{SHORT}]$", "", w)
    if verb and asp in ("p",) or verb and not asp and w.endswith("\u064E") and not w[:1] in "يتنأ":
        return w
    return re.sub(f"[{SHORT}]$", "", w)


# built nouns and adverbs whose root has no # (so they are not in the table): no wazn
NO_WAZN_LEMMAS = {"ثم", "ثمة", "ثمت"}      # by letters: ثَمَّ، ثَمَّةَ، ثَمَّتَ (adverbs only, see full_root_of)

TABLE_OK = {"agreed", "one_source", "written_hamza", "settled_by_claude", "dispute", "both_attested",
            "two_lemmas", "two_roots_by_meaning"}


@lru_cache(maxsize=None)
def full_root_table(path=None):
    """key (layer2.full_roots.key) -> (full root(s), status), from the table full_roots.py writes."""
    import csv
    from pathlib import Path
    path = Path(path or Path(__file__).resolve().parent / "resources" / "full_roots.tsv")
    out = {}
    if path.exists():
        for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"):
            out[(r["lemma_letters"], r["class"], r["camel_root"])] = (r["full_root"], r["status"])
    return out


def full_root_of(lex, pos, camel_root, table=None):
    """The full root for a reading, or several ('ص.و.ر/ص.ي.ر'), '-' for no wazn, None if open."""
    if not camel_root or "." not in camel_root:
        return None
    if pos in ("adv", "pron_dem") and re.sub(f"[{MARKS}]", "", re.sub("_\\d+$", "", lex or "")) in NO_WAZN_LEMMAS:
        return "-"
    if "#" not in camel_root:
        return camel_root
    from layer2.full_roots import key
    full, status = (table or full_root_table()).get(key(lex, pos, camel_root), ("", ""))
    if status == "no_wazn":
        return "-"
    if status in TABLE_OK and full:
        if status == "two_lemmas" and "/" not in full:
            return None
        return full
    return None


def weigh_reading(form, lex, pos, camel_root, asp="", vox="", stem=False, table=None, **kw):
    """traditional_wazn with the root from the table. Two possible roots (صار: ص.و.ر / ص.ي.ر)
    give a wazn only when both give the same one, or when the form itself shows its
    weak letter (يَصِير)."""
    full = full_root_of(lex, pos, camel_root, table)
    if full in (None, "-"):
        return full
    ws = {traditional_wazn(form, f, pos=pos, lemma=lex, asp=asp, vox=vox, stem=stem, **kw) for f in full.split("/")}
    ws.discard(None)
    return ws.pop() if len(ws) == 1 else None


def pattern_to_wazn(camel_pattern, full_root, **kw):
    """The wazn from a CAMeL stem pattern (digits for strong root letters, weak and hamza
    letters written; layer2.stem_pattern), by putting the root's letters back first."""
    if not camel_pattern or camel_pattern == "-" or not full_root or "." not in full_root:
        return None
    rad = full_root.split(".")
    form = re.sub(r"\d", lambda m: rad[int(m.group()) - 1] if int(m.group()) <= len(rad) else m.group(), camel_pattern)
    return traditional_wazn(form, full_root, **kw)


if __name__ == "__main__":
    tests = [("قالَ", "ق.و.ل", "verb", "قال", "p"), ("يَقُول", "ق.و.ل", "verb", "قال", "i"),
             ("قُلْ", "ق.و.ل", "verb", "قال", "c"), ("دَعا", "د.ع.و", "verb", "دعا", "p"),
             ("شَدَّ", "ش.د.د", "verb", "شد", "p"), ("يَشُدّ", "ش.د.د", "verb", "شد", "i"),
             ("خافَ", "خ.و.ف", "verb", "خاف", "p"), ("مَلَّ", "م.ل.ل", "verb", "مل", "p"),
             ("مَقام", "ق.و.م", "noun", "", ""), ("اِسْتَقامَ", "ق.و.م", "verb", "", "p"),
             ("يُقِيم", "ق.و.م", "verb", "", "i"), ("قاضٍ", "ق.ض.ي", "noun", "", ""),
             ("مِيعاد", "و.ع.د", "noun", "", ""), ("اِتَّصَلَ", "و.ص.ل", "verb", "", "p"),
             ("ماء", "م.و.ه", "noun", "", ""), ("يَعِد", "و.ع.د", "verb", "", "i"),
             ("مَقُول", "ق.و.ل", "adj", "", ""), ("مَبِيع", "ب.ي.ع", "adj", "", ""),
             ("دِين", "د.ي.ن", "noun", "", ""), ("باب", "ب.و.ب", "noun", "", ""),
             ("قائِل", "ق.و.ل", "adj", "", ""), ("سَماء", "س.م.و", "noun", "", ""),
             ("يَدْعُو", "د.ع.و", "verb", "دعا", "i"), ("أَحَبَّ", "ح.ب.ب", "verb", "", "p"),
             ("مَدّ", "م.د.د", "noun", "", ""), ("اِصْطَبَرَ", "ص.ب.ر", "verb", "", "p"),
             ("رَمَى", "ر.م.ي", "verb", "رمى", "p"), ("قِيلَ", "ق.و.ل", "verb", "قال", "p"),
             ("طَوِيل", "ط.و.ل", "adj", "", ""), ("قَوِيّ", "ق.و.ي", "adj", "", ""),
             ("اِمْتَدَّ", "م.د.د", "verb", "", "p"), ("كَتَبَ", "ك.ت.ب", "verb", "", "p"),
             ("رَأَى", "ر.ء.ي", "verb", "", "p"), ("يَرَى", "ر.ء.ي", "verb", "", "i"),
             ("مُؤْمِن", "ء.م.ن", "noun", "", ""), ("أَوْفَق", "و.ف.ق", "noun", "", ""),
             ("طَيِّب", "ط.ي.ب", "adj", "", ""), ("مَرْمِيّ", "ر.م.ي", "adj", "", ""),
             ("عَلَوِيّ", "ع.ل.و", "adj", "", ""), ("مُصِيب", "ص.و.ب", "noun", "", ""),
             ("آخَر", "ء.خ.ر", "noun", "", ""), ("آخِذ", "ء.خ.ذ", "adj", "", ""),
             ("مَمْلُوك", "م.ل.ك", "adj", "", ""), ("تَأْوِيل", "ء.و.ل", "noun", "", ""),
             ("مِائَة", "م.ء.ي", "noun", "", ""), ("إِقامَة", "ق.و.م", "noun", "", ""),
             ("اِسْتِجابَة", "ج.و.ب", "noun", "", ""), ("مَقامَة", "ق.و.م", "noun", "", ""),
             ("عامّة", "ع.م.م", "adj", "", ""), ("قُوَّة", "ق.و.ي", "noun", "", ""),
             ("آل", "ء.ه.ل", "noun", "", ""), ("أَوَّل", "ء.و.ل", "adj", "", ""), ("أَوائِل", "ء.و.ل", "noun", "", ""), ("أَشْياء", "ش.ي.ء", "noun", "", ""),
             ("اِدَّعَى", "د.ع.و", "verb", "", "p"), ("طالَ", "ط.و.ل", "verb", "طال", "p"),
             ("مُنْقَضّ", "ق.ض.ض", "noun", "", ""), ("اِنْقَضَّ", "ق.ض.ض", "verb", "", "p"),
             ("مائِدَة", "م.ي.د", "noun", "", ""), ("نَبِيّ", "ن.ب.ء", "adj", "", ""),
             ("إِيمان", "ء.م.ن", "noun", "", ""), ("يَمامَة", "ي.م.م", "noun", "", ""),
             ("تَقْوَى", "و.ق.ي", "noun", "", ""), ("تَقِيَّة", "و.ق.ي", "noun", "", ""),
             ("هارٍ", "ه.و.ر", "adj", "", "")]
    for f, r, p, lem, asp in tests:
        vox = "p" if f == "قِيلَ" else "a"
        print(f, r, "→", traditional_wazn(f, r, pos=p, lemma=lem, asp=asp, vox=vox))
    print("al-Akhfash:", traditional_wazn("مَقُول", "ق.و.ل", pos="adj", disputes={"maful_hollow": "akhfash"}),
          traditional_wazn("إِقامَة", "ق.و.م", pos="noun", disputes={"ifala": "akhfash"}),
          traditional_wazn("اِسْتِجابَة", "ج.و.ب", pos="noun", disputes={"ifala": "akhfash"}),
          traditional_wazn("مَقامَة", "ق.و.م", pos="noun", disputes={"ifala": "akhfash"}),
          "al-Kisa'i:", traditional_wazn("أَشْياء", "ش.ي.ء", pos="noun", disputes={"ashyaa": "kisai"}))

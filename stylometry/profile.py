"""Names for the features, as the reports show them: parts of speech in Arabic, awzān written with ف ع ل.
"""
import re



LABEL = {"function": "Function words and clitics", "lemma": "Lemmas",
         "pos": "Part-of-speech sequences (أقسام الكلم)", "pattern": "Patterns (awzan)"}
ROOT_SLOTS = {"1": "ف", "2": "ع", "3": "ل", "4": "ل"}
# CAMeL's part-of-speech tags in the terms of naḥw. CAMeL's classes do not map
# one to one onto the grammarians' (its "adv" covers ظروف and some adverbial
# nouns; "conj_sub" covers أنْ، أنّ، إنْ، لو، كي), so the closest term is used.
POS_AR = {"noun": "اسم", "noun_prop": "علم", "noun_quant": "اسم كمّ (كل، بعض)", "adj": "صفة",
          "verb": "فعل", "verb_pseudo": "حرف ناسخ (إنّ وأخواتها)", "adv": "ظرف",
          "adv_interrog": "ظرف استفهام (أين، متى، كيف)", "adv_rel": "ظرف ربط (حيث، حين)",
          "prep": "حرف جر", "conj": "حرف عطف", "conj_sub": "أداة مصدرية أو شرطية (أنْ، أنّ، إنْ، لو)",
          "pron": "ضمير", "pron_dem": "اسم إشارة", "pron_rel": "اسم موصول",
          "pron_interrog": "اسم استفهام", "pron_exclam": "ما التعجبية", "part": "حرف",
          "part_neg": "حرف نفي", "part_verb": "حرف داخل على الفعل (قد)", "part_fut": "حرف استقبال (سـ، سوف)",
          "part_interrog": "حرف استفهام (هل، أ)", "part_voc": "حرف نداء", "part_det": "أداة تعريف",
          "part_focus": "أداة تخصيص", "part_restrict": "أداة حصر", "part_emphatic": "حرف توكيد",
          "interj": "أداة تنبيه أو صوت", "punc": "علامة ترقيم", "abbrev": "اختصار", "UNK": "غير معروف"}


def readable(fam, name):
    """Show features the way a grammarian would write them."""
    if fam == "function":
        if name.startswith("W:"):
            return name[2:]
        if name.startswith("PRC:"):
            return name[4:] + "ـ (proclitic)"
        if name.startswith("ENC:"):
            return "ـ" + name[4:] + " (suffix)"
    if fam == "pattern" and ":" in name:
        pos, pat = name.split(":", 1)
        short = {"noun": "اسم", "adj": "صفة", "verb": "فعل", "adv": "ظرف"}.get(pos, POS_AR.get(pos, pos))
        return f"{re.sub('[1-4]', lambda m: ROOT_SLOTS[m.group()], pat)} ({short})"
    if fam == "pos":
        tags = name.split()
        if len(tags) == 1:
            return POS_AR.get(tags[0], tags[0])
        # in sequences, the short name (examples dropped)
        return " + ".join(re.sub(r" \(.*\)", "", POS_AR.get(t, t)) for t in tags)
    return name

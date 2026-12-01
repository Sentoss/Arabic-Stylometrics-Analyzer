"""The pattern (وزن) of a reading's stem, in CAMeL's notation, for 2a's pattern head.

Each strong root letter in the vowelled stem is replaced by its position in the
root (1-4); weak and hamza root letters (# in CAMeL's roots) stay as letters, so
the vowels inside the word are kept:

    دَيْن  (د.#.ن)  -> 1َيْ3        دِين  (د.#.ن)  -> 1ِي3
    ضَمِّن (ض.م.ن)  -> 1َ2ِّ3       مَفاتِيح (ف.ت.ح) -> مَ1ا2ِي3
    قال   (ق.#.ل)  -> 1ا3

Prefixes and suffixes (ال، يُ، ـهم، the case vowel) are not part of the stem.
Words without a usable root (particles, pronouns, foreign names) get "-".
The root can be read back from the pattern and the word: each digit points at a
letter; a missing digit is a weak or hamza letter (#).
"""
NONE = "-"
WEAK = set("ويىاءأإآؤئ#")


def stem_pattern(stem, root):
    if not stem or not root or "." not in root:
        return NONE
    rad = root.split(".")
    chars = list(stem)
    pos = 0
    for i, r in enumerate(rad):
        if r in WEAK:
            continue
        j = pos
        while j < len(chars) and chars[j] != r:
            j += 1
        if j == len(chars):
            if i > 0 and rad[i - 1] == r:      # doubled root letter written once, with shadda
                continue
            return NONE
        chars[j] = str(i + 1)
        pos = j + 1
    pat = "".join(chars)
    return pat if any(ch.isdigit() for ch in pat) else NONE


if __name__ == "__main__":
    for s, r in (("دَيْن", "د.#.ن"), ("دِين", "د.#.ن"), ("ضَمِّن", "ض.م.ن"), ("مَفاتِيح", "ف.ت.ح"),
                 ("قال", "ق.#.ل"), ("مَدّ", "م.د.د"), ("اِضْطِجاع", "ض.ج.ع"), ("إِمّا", "#.م.م"), ("في", "")):
        print(s, r, stem_pattern(s, r))

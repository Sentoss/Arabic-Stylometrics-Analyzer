"""Roots in CAMeL's notation, for the entries we add from Lane and Arramooz.

CAMeL's database writes every weak or hamza radical as # (قال ق.#.ل، رمى ر.م.#،
وعد #.ع.د، سأل س.#.ل، أكل #.ك.ل) and a doubled root with all three letters
(مدّ م.د.د). Lane writes hamza as ا or ء (ا.ب.د، ه.ر.ا), a hollow radical as ا
(ح.ا.ج), a final weak one as ى (ا.ت.ى), and a doubled root with two letters (م.د).
camel_root() turns Lane's form into CAMeL's, so every source labels roots alike;
the Lane form is kept in resources/lane_roots_original.tsv.
"""
WEAK = set("اأإآءئؤوىي")


def camel_root(root):
    """'ا.ب.د' -> '#.ب.د', 'ح.ا.ج' -> 'ح.#.ج', 'م.د' -> 'م.د.د'. Empty or one-letter roots unchanged."""
    rad = [c for c in root.split(".") if c]
    if len(rad) < 2:
        return root
    if len(rad) == 2:                      # doubled root written once: مدّ = م.د.د
        rad = rad + [rad[1]]
    return ".".join("#" if c in WEAK else c for c in rad)

"""Build app/quotes.bin: the fingerprints by which the program knows a quotation.

The program does not carry the Qur'an, the nine hadith collections or the proverb books; it
carries 40-bit fingerprints of their phrases (Qur'an 4 words, hadith 5 words, whole proverbs).
A phrase of the user's text can be looked up in them, and no text can be read out of them.
Source texts: OpenITI (CC BY-NC-SA 4.0); the file is under the same licence.

usage: python -m corpus.fingerprints REFS_DIR COMMON.txt OUT
COMMON.txt: hadith phrases that are ordinary speech, one a line (resources/common_hadith_phrases.txt)
"""
import lzma
import struct
import sys
from pathlib import Path

import numpy as np

from corpus.quotations import build_hadith, build_proverbs, build_quran, fp, words_of

MAGIC = b"QF1\n"
# the narrator's words inside a hadith: with them a phrase is any story's, not the hadith's own
TELLING = frozenset("فقال فقالت فقلت قلت فقالوا قالوا فقلنا فقيل قيل بينما بينا امير".split())
# a proverb cut short by the book's explanation, or a name
OPEN_END = frozenset("يا من في علي الي عن بن ابن ابي ان لا ما او".split())


def pack(sets):
    """Each set sorted, as differences, the five bytes of each apart (they compress better so)."""
    out = MAGIC + struct.pack("<B", len(sets))
    for s in sets:
        a = np.sort(np.fromiter(s, dtype=np.uint64))
        d = np.diff(a, prepend=np.uint64(0))
        out += struct.pack("<I", len(a)) + b"".join(((d >> np.uint64(8 * i)) & np.uint64(255)).astype(np.uint8).tobytes() for i in range(5))
    return lzma.compress(out, preset=9)


def unpack(data):
    data = lzma.decompress(data)
    if not data.startswith(MAGIC):
        raise ValueError("not a fingerprint file")
    k, at, out = data[4], 5, []
    for _ in range(k):
        n = struct.unpack_from("<I", data, at)[0]
        at += 4
        d = np.zeros(n, np.uint64)
        for i in range(5):
            d |= np.frombuffer(data, np.uint8, n, at).astype(np.uint64) << np.uint64(8 * i)
            at += n
        out.append(np.cumsum(d))
    return out


def main(refs, common, out):
    refs = Path(refs)
    quran, hadith = build_quran(refs), build_hadith(refs, TELLING)
    ordinary = [" ".join(words_of(x)) for x in Path(common).read_text(encoding="utf-8").splitlines() if x.strip()]
    hadith -= {fp(x) for x in ordinary}
    index = {k: [p for p in ps if p[-1] not in OPEN_END and "بن" not in p] for k, ps in build_proverbs(refs)[0].items()}
    whole = {fp(" ".join(p)) for ps in index.values() for p in ps}
    first = {fp(" ".join(k)) for k, ps in index.items() if ps}
    Path(out).write_bytes(pack([quran, hadith, whole, first]))
    print(f"Qur'an {len(quran):,}, hadith {len(hadith):,}, proverbs {len(whole):,}: {Path(out).stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main(*sys.argv[1:4])

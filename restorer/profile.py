"""Layer 1b: detect a source's printing conventions.

Each convention is measured on diagnostic words whose standard spelling
is unambiguous. A convention is switched on only if the source actually
uses it, so carefully spelled sources pass through untouched.
"""
from collections import Counter
from dataclasses import dataclass, field, asdict

from .markup import UTHMANI_MARKS, clean, tokenize
from .text import bare

# convention -> list of (standard form, non-standard variants)
DIAGNOSTICS = {
    # Egyptian print convention: final ي written ى
    "final_ya_as_alif_maqsura": [
        ("في", ["فى"]), ("الذي", ["الذى"]), ("التي", ["التى"]),
        ("أبي", ["أبى", "ابى"]), ("بني", ["بنى"]), ("النبي", ["النبى"]),
        ("هي", ["هى"]), ("فهي", ["فهى"]), ("يعني", ["يعنى"]),
        ("الراضي", ["الراضى"]), ("القاضي", ["القاضى"]), ("وفي", ["وفى"]),
        ("الأصفهاني", ["الأصفهانى", "الاصفهانى"]), ("نفسي", ["نفسى"]),
    ],
    # The reverse: final ى written ي
    "alif_maqsura_as_final_ya": [
        ("حتى", ["حتي"]), ("متى", ["متي"]), ("موسى", ["موسي"]),
        ("عيسى", ["عيسي"]), ("مصطفى", ["مصطفي"]), ("يحيى", ["يحيي"]),
        ("مستشفى", ["مستشفي"]), ("أولى", ["أولي"]),
    ],
    # Hamza on alif left out
    "hamza_dropped_on_alif": [
        ("إلى", ["الى"]), ("إذا", ["اذا"]), ("إنما", ["انما"]),
        ("أيضا", ["ايضا"]), ("أبو", ["ابو"]), ("أحمد", ["احمد"]),
        ("الأمير", ["الامير"]), ("أمير", ["امير"]), ("أن", ["ان"]),
        ("إن", ["ان"]), ("أو", ["او"]), ("إليه", ["اليه"]),
        ("الإسلام", ["الاسلام"]), ("أصحاب", ["اصحاب"]), ("الأرض", ["الارض"]),
    ],
    # Final ة written ه
    "ha_for_ta_marbuta": [
        ("الصلاة", ["الصلاه"]), ("الزكاة", ["الزكاه"]), ("القضاة", ["القضاه"]),
        ("المدينة", ["المدينه"]), ("الجنة", ["الجنه"]), ("الدولة", ["الدوله"]),
        ("الخلافة", ["الخلافه"]), ("قصيدة", ["قصيده"]), ("طويلة", ["طويله"]),
        ("سنة", ["سنه"]), ("الشرطة", ["الشرطه"]), ("زيادة", ["زياده"]),
    ],
    # Hamza seated on ya left out (قايل for قائل)
    "ya_for_hamza_seat": [
        ("قائل", ["قايل"]), ("مسائل", ["مسايل"]), ("رسائل", ["رسايل"]),
        ("فوائد", ["فوايد"]), ("عجائب", ["عجايب"]), ("سائر", ["ساير"]),
        ("جائز", ["جايز"]), ("الطائف", ["الطايف"]),
    ],
}

WATCHED = frozenset(w for pairs in DIAGNOSTICS.values() for s, vs in pairs for w in (s, *vs))
THRESHOLD = 0.15     # share of non-standard spellings that switches a convention on
MIN_EVIDENCE = 4     # diagnostic hits needed before we trust the ratio
# A book has odd spellings when 1 in 200 of the diagnostic words does. Of 195 books (27 Dec 2026) this holds
# for 2 of Hindawi's 33, both really mixed, and for half of the others.
ODD, ODD_HITS = 0.005, 4


@dataclass
class SourceProfile:
    conventions: dict = field(default_factory=dict)   # name -> bool
    evidence: dict = field(default_factory=dict)      # name -> (nonstd, total, ratio)
    odd: bool = False      # some odd spellings, whether or not they are a habit
    diacritized_ratio: float = 0.0
    uthmani: bool = False
    notes: list = field(default_factory=list)

    def on(self, name):
        return self.conventions.get(name, False)

    def to_dict(self):
        return asdict(self)


def judge(counts, prof):
    for name, pairs in DIAGNOSTICS.items():
        std = sum(counts[s] for s, _ in pairs)
        # a variant shared by two standard forms (ان) is counted once
        variants = {v for _, vs in pairs for v in vs}
        nonstd = sum(counts[v] for v in variants)
        total = std + nonstd
        ratio = nonstd / total if total else 0.0
        prof.evidence[name] = (nonstd, total, round(ratio, 3))
        if total >= MIN_EVIDENCE:
            prof.conventions[name] = ratio >= THRESHOLD
        else:
            prof.conventions[name] = nonstd >= 2   # sparse evidence: need repeated sightings
            if nonstd:
                prof.notes.append(f"{name}: little evidence ({nonstd}/{total})")


def is_odd(prof):
    hits, total = (sum(e[i] for e in prof.evidence.values()) for i in (0, 1))
    return any(prof.conventions.values()) or hits >= ODD_HITS and hits >= ODD * total


def book_habits(texts):
    """The habits of a whole book, from its passages one by one: {"on": [convention], "odd": bool},
    for Restorer.run(book=...)."""
    counts = Counter()
    for t in texts:
        counts.update(w for w in (bare(x.text) for x in tokenize(clean(t)) if x.kind == "ar") if w in WATCHED)
    prof = SourceProfile()
    judge(counts, prof)
    return {"on": [k for k, v in prof.conventions.items() if v], "odd": is_odd(prof)}


def detect(tokens, overrides=None) -> SourceProfile:
    words = [t.text for t in tokens if t.kind == "ar"]
    prof = SourceProfile()
    judge(Counter(bare(w) for w in words), prof)
    prof.odd = is_odd(prof)
    marked = sum(1 for w in words if w != bare(w))
    prof.diacritized_ratio = round(marked / len(words), 3) if words else 0.0
    prof.uthmani = any(UTHMANI_MARKS.search(w) for w in words)
    if prof.uthmani:
        prof.notes.append("Uthmani marks found: convert to imla'i first; results unreliable")
    for k, v in (overrides or {}).items():
        prof.conventions[k] = v
        prof.notes.append(f"{k} forced to {v}")
    return prof

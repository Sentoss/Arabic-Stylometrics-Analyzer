"""CAMeL's MSA morphology database with Lane's stems added.

The merged database is built once from calima-msa-r13 (downloaded by CAMeL
Tools) and `layer2/resources/lane_stems.tsv`, and cached under
~/.cache/arabic_stylometrics/. Neither CAMeL's database nor the merged copy is
stored in the repository.

    from layer2.lane.lexicon_db import lane_db
    from camel_tools.morphology.analyzer import Analyzer
    an = Analyzer(lane_db(), backoff="ADD_PROP")
"""
import hashlib
import sys
from pathlib import Path

from camel_tools.morphology.database import MorphologyDB

BASE = Path.home() / ".camel_tools/data/morphology_db/calima-msa-r13/morphology.db"
RES = Path(__file__).resolve().parents[1] / "resources"
STEMS = (RES / "lane_stems.tsv", RES / "lane_verbs.tsv", RES / "arramooz_stems.tsv", RES / "lane_names.tsv",
         RES / "fused_words.tsv")
# enclitic values the hand-entered fused words use and CAMeL's database lacks
NEW_ENC0 = ("mA_kaffa", "mA_zaid", "lA_proh")
VERSION = b"enc0-v1"                 # part of the cache key: bump when the patching below changes
RARE_TRIAL = RES / "lane_rare_trial.tsv"                         # trial: rare competing words, low prior
CACHE = Path.home() / ".cache" / "arabic_stylometrics"


# the released program ships the merged database ready-made (GPL v2, like CAMeL's own)
SHIPPED = RES.parents[1] / "models" / "dictionary.db"


def merged_path(stems=STEMS):
    if stems == STEMS and SHIPPED.exists():
        return SHIPPED
    stems = [Path(x) for x in ([stems] if isinstance(stems, (str, Path)) else stems) if Path(x).exists()]
    h = hashlib.sha1(VERSION + b"".join(x.read_bytes() for x in stems)).hexdigest()[:10]
    out = CACHE / f"calima-msa-r13+lane-{h}.db"
    if out.exists():
        return out
    CACHE.mkdir(parents=True, exist_ok=True)
    rows = []
    for f in stems:
        for line in open(f, encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            if len(p) >= 3 and not line.startswith("#"):
                rows.append("\t".join(p[:3]) + "\n")
    import os
    tmp = out.with_suffix(f".{os.getpid()}.tmp")          # several processes may build it at once
    with open(BASE, encoding="utf-8") as src, open(tmp, "w", encoding="utf-8") as dst:
        for line in src:
            if line.startswith("###TABLE AB###"):
                dst.writelines(rows)          # end of the STEMS section
            if line.startswith("DEFINE enc0 "):
                line = line.rstrip("\n") + "".join(f" enc0:{v}" for v in NEW_ENC0) + "\n"
            dst.write(line)
    os.replace(tmp, out)
    return out


# what no layer of the program reads: the word cut up in nine ways (its prefixes and suffixes have
# fields of their own), its sounds, the labels of two other schemes, and the English meaning
UNREAD = {"d1tok", "d2tok", "d3tok", "atbtok", "bwtok", "d1seg", "d2seg", "d3seg", "atbseg",
          "caphi", "catib6", "ud", "gloss", "stemgloss"}


class SmallDB(MorphologyDB):
    """The same words without the fields of UNREAD, and each repeated value kept once:
    about 120 MB instead of 410, and each word is put together with less work."""

    def __init__(self, path, flags):
        super().__init__(path, flags)
        for f in UNREAD:
            self.defines.pop(f, None)
        for d in self.defaults.values():
            for f in UNREAD - {"gloss"}:
                d.pop(f, None)

    def _parse_analysis_line_toks(self, toks):
        keep = [t for t in toks if t.split(":", 1)[0] not in UNREAD or t == "gloss:NO_ANALYSIS"]      # CAMeL asks for that one
        return {sys.intern(k): sys.intern(v) for k, v in super()._parse_analysis_line_toks(keep).items()}

    def _parse_defaults_line_toks(self, toks):
        return {k: v for k, v in super()._parse_defaults_line_toks(toks).items() if k not in UNREAD}


def lane_db(flags="a", stems=STEMS, small=False):
    """stems: one TSV or a list of TSVs of stem lines (stem, category, features …)."""
    return (SmallDB if small else MorphologyDB)(str(merged_path(stems)), flags)

"""Review table: QAC words made of two stems (مِمّا = مِن + ما …), their parts, and the
readings our 2a dictionary already has."""
import json, re, collections, sys
sys.path.insert(0, "/home/claude/arabic_stylometrics"); sys.path.insert(0, "/home/claude/arabic_stylometrics/layer2")
from camel_tools.utils.charmap import CharMapper
from camel_tools.morphology.analyzer import Analyzer
from layer2.lane.lexicon_db import STEMS, lane_db
bw2ar = CharMapper.builtin_mapper("bw2ar")
QAC = "/home/claude/data_ext/qac/quranic-corpus-morphology-0.4.txt"
TAG = {"P": "حرف جر", "REL": "اسم موصول", "SUB": "حرف مصدري", "NEG": "حرف نفي", "ACC": "حرف ناسخ",
       "PREV": "ما الكافة", "CONJ": "حرف عطف", "COND": "شرط", "SUP": "زائد", "INT": "تفسير", "PRO": "نهي",
       "V": "فعل", "INTG": "استفهام", "PRON": "ضمير", "N": "اسم", "T": "ظرف زمان", "LOC": "ظرف مكان",
       "DEM": "اسم إشارة", "EXP": "استثناء", "RES": "حصر", "CERT": "تحقيق", "AMD": "استدراك", "ANS": "جواب",
       "EXH": "تحضيض", "INC": "ابتداء", "RET": "إضراب", "SUR": "فجاءة", "FUT": "استقبال", "EQ": "تسوية",
       "EXL": "تفصيل", "AVR": "ردع", "CAUS": "سببية", "REM": "استئنافية", "RSLT": "واقعة في جواب الشرط",
       "IMPN": "اسم فعل", "EMPH": "توكيد", "VOC": "نداء", "INL": "حروف مقطعة", "PN": "علم", "ADJ": "صفة",
       "CIRC": "حالية", "COM": "معية", "PRP": "تعليل", "SUP": "زائد", "IMPV": "أمر"}
EXPECT = {("REL", "maA"): {"mA_rel", "ma_rel"}, ("REL", "man"): {"man_rel"}, ("SUB", "maA"): {"mA_sub", "ma_sub"},
          ("INTG", "maA"): {"mA_interrog", "ma_interrog"}, ("INTG", "man"): {"man_interrog"}, ("NEG", "laA"): {"lA_neg"}}
POS_EXPECT = {"REL": {"pron_rel"}, "INTG": {"part_interrog", "pron_interrog"}, "SUB": {"conj_sub", "part"}, "NEG": {"part_neg"}}

segs = collections.defaultdict(list)
for line in open(QAC, encoding="utf-8"):
    m = re.match(r"\((\d+):(\d+):(\d+):\d+\)\t([^\t]*)\t([^\t]+)\t(\S+)", line)
    if m:
        f = m.group(6).split("|")
        lem = next((x[4:] for x in f if x.startswith("LEM:")), None)
        segs[tuple(map(int, m.groups()[:3]))].append({"form": m.group(4), "tag": m.group(5), "kind": f[0], "lem": lem})
fused = {k: v for k, v in segs.items() if sum(s["kind"] == "STEM" for s in v) > 1}

# QAC word -> Wikisource word (written form, vowelled form)
where = {}
for l in open("/home/claude/data_ext/wikisource_quran/aligned.jsonl", encoding="utf-8"):
    r = json.loads(l); s, v = map(int, r["loc"].split(":"))
    for i, qs in enumerate(r["align"]):
        for q in qs:
            where[(s, v, q)] = (r["words"][i], r["diac"][i])

an = Analyzer(lane_db(stems=STEMS))
groups = collections.defaultdict(lambda: {"n": 0, "locs": [], "diac": collections.Counter()})
for k, ss in fused.items():
    if k not in where:
        continue
    w, d = where[k]
    stems = [s for s in ss if s["kind"] == "STEM"]
    pre = [s for s in ss if s["kind"] == "PREFIX"]
    key = (w, tuple((s["tag"], s["lem"]) for s in stems), tuple(s["tag"] for s in pre))
    g = groups[key]; g["n"] += 1; g["diac"][d] += 1
    if len(g["locs"]) < 3: g["locs"].append("%d:%d:%d" % k)
rows = []
for (w, stems, pre), g in sorted(groups.items(), key=lambda x: -x[1]["n"]):
    reads = an.analyze(w)
    readings = sorted({(a["diac"], a["lex"], a["pos"], a.get("prc1", "0"), a.get("enc0", "0")) for a in reads})
    second = stems[-1]
    exp = EXPECT.get(second)
    covered = any(r[4] in exp for r in readings) if exp else False
    if not covered:
        pe = POS_EXPECT.get(second[0])
        covered = bool(pe) and any(r[2] in pe and bw2ar(second[1] or "") in r[1] for r in readings)
    parts = " + ".join(f"{bw2ar(l or '')} ({TAG.get(t, t)})" for t, l in stems)
    if pre:
        parts = " + ".join(TAG.get(t, t) for t in pre) + " + " + parts
    rows.append({"id": f"r{len(rows)+1}", "w": w, "diac": g["diac"].most_common(1)[0][0], "parts": parts,
                 "pattern": " + ".join(t for t, _ in stems), "n": g["n"], "locs": g["locs"],
                 "label": sorted(exp)[0] if exp else None, "covered": covered,
                 "readings": [f"{d} — {lex} ({pos}{', ' + p1 if p1 not in ('0','na') else ''}{', + ' + e0 if e0 not in ('0','na') else ''})" for d, lex, pos, p1, e0 in readings][:8]})
json.dump(rows, open("rows.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
c = collections.Counter((r["pattern"], r["covered"]) for r in rows)
print(len(fused), "fused QAC words;", sum(g["n"] for g in groups.values()), "aligned;", len(rows), "rows (form × parts)")
for k, v in sorted(c.items(), key=lambda x: -x[1]): print(v, k)

"""Download OpenITI texts and convert mARkdown into labelled paragraphs.

Output per book: JSONL, one record per paragraph:
  {"type": "prose" | "poetry" | "heading", "page": "V01P015", "text": "..."}

What is removed: the #META# header, page markers (PageV01P015), milestones
(ms12), footnote markers («1»), editorial tags (@QB@ etc.).
What is labelled, not removed: headings (often editorial), poetry (%~%
hemistich separators), so later steps can decide what counts as the
author's own prose.
"""
import csv
import json
import re
import time
import urllib.request
from pathlib import Path

META_CSV = Path("/home/claude/data_ext/openiti/meta/output/OpenITI_Github_clone_metadata_light.csv")

PAGE = re.compile(r"PageV(\d+)P(\d+)")
MILESTONE = re.compile(r"\bms\d+\b")
FOOTNOTE = re.compile(r"«\s*\d+\s*»|\(\s*\d+\s*\)|\[\s*\d+\s*\]")
TAGS = re.compile(r"@[A-Z]{2,4}\d*@|@\w*\d+\b")
SPACES = re.compile(r"[ \t ]+")


def load_metadata(path=META_CSV):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def primary_version(rows, book_uri):
    cands = [r for r in rows if r["book"] == book_uri]
    pri = [r for r in cands if r["status"] == "pri"] or cands
    return max(pri, key=lambda r: int(r["tok_length"] or 0)) if pri else None


def download(url, dest, retries=3):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    for i in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                dest.write_bytes(r.read())
            return dest
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(3 * (i + 1))


AR_WORD = re.compile(r"[ء-ي]+")
OLD_VERSE = re.compile(r"^\s*\(?([^%()]+)%([^%()]*)\)?\s*$")     # ( hemistich % hemistich )
DOTS = re.compile(r"\s(?:\.\.\.|…)\s")


# What verse seldom has, and dialogue with «…» in it often does (checked on 100 lines marked by a
# reader, 26 Dec 2026: 86 of 96 right, against 63 with the dots alone).
PUNCT = re.compile(r"[:؟!«»؛]")
STOP = re.compile(r"[.،]\s*$")
REF = re.compile(r"[«(\[]\s*[\d٠-٩]+\s*[»)\]]")          # a footnote's number: «74», (3)
DASH = re.compile(r"^\s*[–—-]\s*[^\d\s]")
SAID = re.compile(r"(?:^|\s)[وف]?(?:قال|قلت|سأل|أجاب|صاح|هتف|قائل|تساءل|همس|يقول|تقول)[^:]*:")


def verse_level(line: str) -> int:
    """2: a line of verse. 1: verse only if it stands beside another. 0: not verse.
    Verse lines come in three notations: OpenITI %~%, older OpenITI '( a % b )', and
    Shamela-style 'a ... b' with two short hemistichs."""
    if "%~%" in line or OLD_VERSE.match(line):
        return 2
    line = REF.sub(" ", line).rstrip()
    parts = DOTS.split(line)
    if len(parts) != 2 or DASH.match(line):
        return 0
    a, b = (len(AR_WORD.findall(p)) for p in parts)
    if not (2 <= a <= 12 and 0 <= b <= 12):
        return 0
    if re.match(r"\s*\([^()]*\)\s*$", line):
        return 2
    even = b >= 2 and max(a, b) <= 8 and abs(a - b) <= 3
    if not PUNCT.search(line) and not STOP.search(line):
        return 2 if b >= 2 and abs(a - b) <= 4 else 1
    if STOP.search(line):
        return int(even)
    if even and "…" not in line and len(PUNCT.findall(line)) <= 1 and not SAID.search(parts[0]):
        return 2
    return 1


def verse_lines(lines):
    """Which of these consecutive lines are verse: the sure ones, and the doubtful ones beside them."""
    level = [verse_level(x) for x in lines]
    out = [x == 2 for x in level]
    for order in (range(1, len(out)), range(len(out) - 2, -1, -1)):
        for i in order:
            if level[i] == 1 and out[i - order.step]:
                out[i] = True
    return out


def is_verse(line: str) -> bool:
    return verse_level(line) == 2


def parse_markdown(raw: str):
    """Return labelled paragraphs from an OpenITI mARkdown file. Verse lines
    are split out of the paragraphs they sit in, so prose stays prose."""
    body = raw.split("#META#Header#End#", 1)[-1]
    paras, cur, cur_type, page = [], [], "prose", ""

    def flush():
        nonlocal cur
        if cur:
            text = " ".join(cur)
            text = FOOTNOTE.sub(" ", TAGS.sub(" ", MILESTONE.sub(" ", text)))
            text = SPACES.sub(" ", text).strip()
            if text:
                paras.append({"type": cur_type, "page": page, "text": text})
        cur = []

    lines = body.splitlines()
    full = [i for i, x in enumerate(lines) if x.strip() and not x.startswith(("#META#", "### ")) and PAGE.sub(" ", x).strip()]
    verses = dict(zip(full, verse_lines([MILESTONE.sub(" ", re.sub(r"^(# |~~)", "", PAGE.sub(" ", lines[i]).rstrip())) for i in full])))
    for n, line in enumerate(lines):
        m = PAGE.search(line)
        line_page = f"V{m.group(1)}P{m.group(2)}" if m else None
        line = PAGE.sub(" ", line).rstrip()
        if line.startswith("#META#") or not line.strip():
            if line_page:
                page = line_page
            continue
        if line.startswith("### "):                 # heading (### | title)
            flush()
            cur_type = "heading"
            cur.append(line.lstrip("#").lstrip(" |").strip())
            flush()
            cur_type = "prose"
        else:
            new_para = line.startswith("# ")
            text = line[2:] if (new_para or line.startswith("~~")) else line
            verse = verses.get(n, False)
            text = text.replace("%~%", " ... ").replace("%", " ... ")
            kind = "poetry" if verse else "prose"
            if new_para or kind != cur_type:
                flush()
                cur_type = kind
            cur.append(text)
        if line_page:
            page = line_page
    flush()
    return paras

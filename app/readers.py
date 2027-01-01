"""Reading a user's files: plain text, Word, EPUB and OpenITI.

read(path) -> Book(title, author, death, genre, source, paras), where each paragraph is
{"type": "prose" | "poetry" | "heading", "page": "", "text": ""}, and in a
play that marks them "label" (the speaker's name, which opens the text) and "aside" (a stage direction). The author's words are kept;
page numbers go to "page", and the editor's footnotes are left out where the file marks them
(their number is reported in `notes`).
"""
import html
import posixpath
import re
import zipfile
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree as ET

from app import filekind, plays
from corpus.openiti import FOOTNOTE, parse_markdown, verse_lines, words_in

AR = re.compile("[ء-ي]+")
KINDS = {".txt", ".text", ".md", ".docx", ".epub", ".markdown", ".completed", ".inprogress"}
OPENITI_NAME = re.compile(r"^(\d{4})([A-Za-z]+)\.([A-Za-z0-9]+)(?:\.|$)")
DIG = "0-9٠-٩"
# lines that only carry a page number, as Shamela's and Hindawi's exports write them
PAGE_LINE = re.compile(
    rf"^[\s\[\(<]*(?:(?:الجزء|ج)\s*[:.]?\s*([{DIG}]+)\s*[¦|،,\-/ ]*\s*)?(?:رقم\s+)?(?:الصفحة|صفحة|ص)\s*[:.]?\s*([{DIG}]+)[\s\]\)>]*$")
BARE_NUMBER = re.compile(rf"^\s*[\[\(\-–]?\s*[{DIG}]{{1,4}}\s*[\]\)\-–]?\s*$")
NOTE_LINE = re.compile(rf"^\s*[\(\[]\s*[{DIG}*]{{1,3}}\s*[\)\]]")
TO_ASCII = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


READER = 2                    # raise it when files are read better: «أعد التحليل» then reads the kept files anew


class Unreadable(Exception):
    """The file cannot be read; the message is for the user, in Arabic."""


@dataclass
class Book:
    title: str = ""
    author: str = ""
    death: int | None = None
    genre: str = ""
    source: str = ""
    paras: list = field(default_factory=list)
    notes: int = 0            # footnotes left out
    death_era: str = "هـ"
    written: str = ""         # as the user would type it: «1926», «1920-1935»
    era: str = ""
    about: int = 0
    cleaned: bool = False     # the editor's insertions are out of it already: a second time would take words with them

    @property
    def words(self):
        return sum(len(words_in(p["text"])) for p in self.paras if p["type"] != "heading")


def read(path):
    path = Path(path)
    try:
        data = path.read_bytes()
        kind = filekind.kind_of(data)                     # by what is in it: a name can be wrong
        if kind in filekind.WHAT:
            raise Unreadable(filekind.WHAT[kind])
        if kind == "broken" or kind == "text" and path.suffix.lower() in (".docx", ".epub"):
            raise zipfile.BadZipFile
        b = {"docx": read_docx, "epub": read_epub, "text": read_text}[kind](path)
    except (zipfile.BadZipFile, ET.ParseError, KeyError) as e:
        raise Unreadable("الملف تالف أو ليس بالصيغة التي يدل عليها اسمه.") from e
    except OSError as e:
        raise Unreadable("تعذّر فتح الملف.") from e
    todo = [p for p in b.paras if p["type"] is None]          # Word and EPUB: judged together, once all are read
    for p, v in zip(todo, verse_lines([p["text"] for p in todo])):
        p["type"] = "poetry" if v else "prose"
    if b.genre == plays.PLAY:
        b.genre = plays.kind(b.paras)
    b.title = b.title or re.sub(r"[_]+", " ", path.stem).strip()
    if not b.words:
        raise Unreadable("لم نجد في الملف نصًّا عربيًّا.")
    return b


# ------------------------------------------------------------------ tags
SAYS = re.compile(r"(?:(?P<w>كتبت?|سنة التأليف)|(?P<d>توفيت?|سنة الوفاة|ت(?=[\s\d:])))\s*:?\s*(?:(?:سنة|عام)\s+)?(?P<y>(?:نحو\s|حوالي\s)?.*)")


def from_tags(b, texts):
    """Genre and years from the tags of an EPUB or the keywords of a Word file, when they were written
    for this program: a genre of its list to the letter, «كُتب 1926م», «توفي 1937م». A year needs its
    calendar. Nothing else is guessed: a file's own date is the day the file was made."""
    from app.library import GENRES, death, year
    m = re.search(rf"\s*[\(\[]\s*(?:ت|المتوفى|توفي)\s*:?\s*(?:سنة\s+)?([{DIG}]{{2,4}})\s*(ه|م)[^)\]]*[\)\]]\s*$", b.author)      # after his name: (ت 255هـ)
    if m:
        try:
            y = death(m[1], "م" if m[2] == "م" else "هـ")
            b.death, b.death_era, b.author = y["death"], y["death_era"], b.author[:m.start()].strip()
        except ValueError:
            pass
    for t in (x for text in texts for x in re.split(r"[,،;؛\n]", text or "")):
        t = re.sub(r"\s+", " ", re.sub(r"[\u064B-\u0652\u0640\u200e\u200f]", "", t)).strip()
        if t in GENRES or t == plays.PLAY:
            b.genre = b.genre or t
            continue
        m = SAYS.fullmatch(t)
        try:
            if m and m["w"] and not b.written:
                y = year(m["y"])
                if y["written"]:
                    b.written = f"{y['written']}" + (f"-{y['written_to']}" if y["written_to"] else "")
                    b.era, b.about = y["era"], y["about"]
            elif m and m["d"]:
                y = death(m["y"])
                if y["death"]:
                    b.death, b.death_era = y["death"], y["death_era"]
        except ValueError:
            pass                                           # a tag that says something else


# ------------------------------------------------------------------ plain text and OpenITI
def read_text(path):
    data = path.read_bytes()
    raw = filekind.decode(data)
    if raw is None:                                       # letters of an unknown encoding, or no letters at all
        raise Unreadable(filekind.WHAT["data" if filekind.CONTROL.search(data[:20000].decode("latin-1")) else "garbled"])
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    if raw.lstrip().startswith("######OpenITI#") or "#META#Header#End#" in raw:
        return read_openiti(path, raw)
    b = Book(source="")
    lines = [l.strip() for l in raw.split("\n")]
    full = [l for l in lines if l]
    blanks = len(lines) - len(full)
    lens = sorted(len(l) for l in full) or [0]
    # a file wrapped at a fixed width: lines of one paragraph are joined, blank lines part paragraphs
    wrapped = blanks >= 0.03 * len(lines) and 45 <= lens[len(lens) // 2] <= 120 and lens[int(len(lens) * .95)] <= 160
    page, cur = "", []
    verse = dict(zip([i for i, l in enumerate(lines) if l], verse_lines(full)))

    def flush():
        if cur:
            add(b, " ".join(cur), page, "prose")
            cur.clear()

    for n, l in enumerate(lines):
        m = page_of(l)
        if m:
            page = m
            continue
        if not l:
            flush()
            continue
        if wrapped and not verse[n]:
            cur.append(l)
        else:
            flush()
            add(b, l, page, "poetry" if verse[n] else "prose")
    flush()
    return b


def page_of(line):
    m = PAGE_LINE.match(line)
    if not m:
        return ""
    vol, p = (x.translate(TO_ASCII) if x else "" for x in m.groups())
    return f"{vol}/{p}" if vol else p


LABEL = "\ue000"               # stands after a speaker's name while the file is read


def add(b, text, page="", kind=None):
    text = re.sub(r"\s+", " ", FOOTNOTE.sub(" ", text)).strip()
    label, _, said = text.partition(LABEL)
    text = label + said
    if not AR.search(text) or BARE_NUMBER.match(text):
        return
    p = {"type": None if kind in ("direction", "list") else kind, "page": page, "text": text.replace("%~%", " ... ")}
    if _ and label.strip():
        p["label"] = label.strip()
    elif kind in ("direction", "list"):
        p[{"direction": "aside", "list": "list"}[kind]] = True
    b.paras.append(p)


def split_name(uri):
    """0255JahizSomething -> 'Jahiz Something'"""
    return " ".join(re.findall(r"[A-Z][a-z]*|[a-z]+", uri))


def read_openiti(path, raw):
    head = raw.split("#META#Header#End#", 1)[0]
    b = Book(source="OpenITI: " + path.name)

    meta = {}
    for line in head.split("\n"):
        m = re.match(r"#META#\s*(?:\d+\.)?([^:]{1,40}?)\s*::?\s*(.+)", line)
        if m and AR.search(m.group(2)):
            meta.setdefault(m.group(1).strip().lower(), re.sub(r"\s+", " ", m.group(2).split("¶")[0]).strip())

    def first(*keys):
        return next((meta[k] for k in keys if k in meta), "")

    b.title = first("title", "booktitle", "الكتاب", "bk")
    b.author = re.sub(r"\s*[\(\[][^)\]]*[\)\]]\s*$", "", first("author", "authorname", "auth", "المؤلف", "authoraka"))
    m = OPENITI_NAME.match(path.name)
    if m:
        b.death = int(m.group(1))
        b.author = b.author or split_name(m.group(2))
        b.title = b.title or split_name(m.group(3))
    for p in parse_markdown(raw):
        g = re.match(r"V0*(\d+)P0*(\d+)$", p["page"] or "")
        if g:
            p["page"] = g.group(2) if g.group(1) in ("0", "") else f"{g.group(1)}/{g.group(2)}"
        b.paras.append(p)
    return b


# ------------------------------------------------------------------ Word
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read_docx(path):
    b, tags = Book(), []
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
        names = set(z.namelist())
        if "docProps/core.xml" in names:
            core = ET.fromstring(z.read("docProps/core.xml"))
            for el in core.iter():
                tag = el.tag.rsplit("}", 1)[-1]
                if tag == "title" and el.text and AR.search(el.text):
                    b.title = el.text.strip()
                if tag == "creator" and el.text and AR.search(el.text):
                    b.author = el.text.strip()
                if tag in ("keywords", "subject", "category"):
                    tags.append(el.text)
        if "word/footnotes.xml" in names:              # footnotes sit in a file of their own: left out
            notes = ET.fromstring(z.read("word/footnotes.xml"))
            b.notes = sum(1 for n in notes.iter(W + "footnote") if n.get(W + "type") is None)
    page = ""
    for p in root.iter(W + "p"):
        text = []
        for el in p.iter():
            if el.tag == W + "t":
                text.append(el.text or "")
            elif el.tag in (W + "tab", W + "br", W + "cr"):
                text.append("\n" if el.tag != W + "tab" else "\t")
        style = p.find(f"{W}pPr/{W}pStyle")
        heading = style is not None and re.match(r"(?i)heading|title|عنوان", style.get(W + "val") or "")
        for line in "".join(text).split("\n"):
            m = page_of(line.strip())
            if m:
                page = m
            else:
                add(b, line.replace("\t", " ... ") if line.count("\t") == 1 else line, page,
                    "heading" if heading else None)
    from_tags(b, tags)
    return b


# ------------------------------------------------------------------ EPUB
class _Page(HTMLParser):
    """The paragraphs of one EPUB page; the editor's footnotes set apart.

    Hindawi's files say what is what, and so it is taken: in `poetry_container` each child is a line of verse, and its
    own children are the hemistichs; a `dialogue` is a speech, which opens with the speaker in bold, to the colon."""
    BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "blockquote", "section", "article", "td"}
    SKIP = {"script", "style", "head", "nav", "svg", "sup"}
    NOTE = re.compile(r"(?i)foot-?note|\bnote|hamesh|hamish|حاشية|هامش")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.buf, self.stack, self.after_rule = [], [], [], False
        self.verse, self.halves, self.half = None, [], ""      # verse: how deep the container of the verse stands
        self.speech, self.naming, self.play = None, False, False      # speech: the same of the speech; naming: its speaker is being read

    def flush(self):
        t = "".join(self.buf)
        self.buf = []
        kinds = [k for _, k in self.stack]
        if self.verse is not None:
            if not {"skip", "note"} & set(kinds):
                self.half += t
            return
        t = t.strip()
        if t:
            kind = "skip" if "skip" in kinds else "note" if "note" in kinds else "heading" if "heading" in kinds else None
            if kind is None and self.after_rule and NOTE_LINE.match(t):
                kind = "note"                          # Shamela: a line, then (١) …
            tags = [x for x, _ in self.stack]
            if kind is None and "p" in tags:
                kind = "outside" if self.speech is None else "direction" if t.startswith("(") else None
            elif kind is None and "li" in tags:
                kind = "list"
            self.out.append((kind, t))

    def paragraphs(self):
        """[(kind, text)]. In a page of speeches the paragraphs between them are stage directions."""
        self.flush()
        return [(("direction" if self.play else None) if k == "outside" else k, t) for k, t in self.out]

    def end_half(self):
        if self.half.strip():
            self.halves.append(self.half.strip())
        self.half = ""

    def end_line(self):
        self.end_half()
        text = ""
        for h in self.halves:                          # a word that the metre cuts in two (السنيـ / ـن) is one word
            text = text[:-1] + h.lstrip("ـ") if text.endswith("ـ") else f"{text} … {h}" if text else h
        self.halves = []
        if text:
            self.out.append(("poetry", text))

    def handle_starttag(self, tag, attrs):
        if tag in ("br",):
            self.buf.append("\n")
            return
        if tag == "hr":
            self.flush()
            self.after_rule = True
            return
        if tag in ("img", "input", "meta", "link", "col"):
            return
        a = dict(attrs)
        kind = None
        if tag in self.SKIP:
            kind = "skip"
        elif self.NOTE.search(" ".join(str(a.get(k) or "") for k in ("epub:type", "class", "role"))):
            kind = "skip" if tag in ("a", "sup", "span") else "note"
        elif re.match(r"h[1-6]$", tag):
            kind = "heading"
        names = (a.get("class") or "").split()
        if tag in self.BLOCK or kind:
            if self.naming and "".join(self.buf).strip():      # a name without a colon
                self.buf.append(LABEL)
                self.naming = False
            self.flush()
        if self.verse is not None and tag in self.BLOCK:
            self.end_half()
            if len(self.stack) == self.verse + 1:
                self.end_line()
        if tag == "div" and "poetry_container" in names and self.verse is None:
            self.verse = len(self.stack)
        if tag == "div" and "dialogue" in names:
            self.speech, self.naming, self.play = len(self.stack), True, True
        self.stack.append((tag, kind))

    def handle_endtag(self, tag):
        if not any(t == tag for t, _ in self.stack):
            return
        if tag in self.BLOCK or any(k for t, k in self.stack[-1:]):
            self.flush()
        while self.stack:
            t, _ = self.stack.pop()
            if t == tag:
                break
        if tag == "b" and self.naming and "".join(self.buf).rstrip().endswith(":"):
            self.buf.append(LABEL)
            self.naming = False
        if self.verse is not None and tag in self.BLOCK:
            self.end_half()
            if len(self.stack) <= self.verse + 1:
                self.end_line()
            if len(self.stack) <= self.verse:
                self.verse = None
        if self.speech is not None and len(self.stack) <= self.speech:
            self.speech, self.naming = None, False

    def handle_data(self, data):
        self.buf.append(re.sub(r"[ \t\r\n]+", " ", data))


# The publisher's own pages: the title page, and the page of addresses, rights and ISBN
FRONT = re.compile(r"(?i)^(?:cover|title_?-?page|fp\d*|copyright|colophon)\b")
RIGHTS = re.compile(r"حقوق (?:النشر|الطبع)|الترقيم الدول|ISBN|hindawi\.org")


def publishers(name, out):
    text = " ".join(t for k, t in out if k not in ("skip", "note"))
    n = len(words_in(text))
    if re.match(r"\s*بطاقة الكتاب", text):          # al-Shāmila's card and contents, as in Turath's files
        return True
    if n < 200 and re.search(r"المؤلف\s*:", text) and re.search(r"(?:الناشر|المحقق|الطبعة)\s*:", text):      # al-Shāmila's card of the book
        return True
    return n < 150 and bool(RIGHTS.search(text)) or n < 40 and bool(FRONT.match(posixpath.basename(name)))


def read_epub(path):
    b, tags = Book(), []
    with zipfile.ZipFile(path) as z:
        cont = ET.fromstring(z.read("META-INF/container.xml"))
        opf = next(e.get("full-path") for e in cont.iter() if e.tag.endswith("rootfile"))
        pkg = ET.fromstring(z.read(opf))
        for el in pkg.iter():
            tag, t = el.tag.rsplit("}", 1)[-1], (el.text or "").strip()
            if tag == "title" and not b.title and AR.search(t):
                b.title = t
            if tag == "creator" and not b.author and AR.search(t):
                b.author = t
            if tag == "subject":
                tags.append(t)
        items = {e.get("id"): e for e in pkg.iter() if e.tag.endswith("}item")}
        page, names = "", set(z.namelist())
        for ref in (e for e in pkg.iter() if e.tag.endswith("}itemref")):
            it = items.get(ref.get("idref"))
            if it is None or "nav" in (it.get("properties") or ""):
                continue
            name = posixpath.normpath(posixpath.join(posixpath.dirname(opf), unquote(it.get("href") or "")))
            if name not in names:
                continue
            h = _Page()
            h.feed(z.read(name).decode("utf-8", "replace"))
            out = h.paragraphs()
            if publishers(name, out):
                said = re.search(rf"المؤلف\s*:[^\n]*?[\(\[]\s*(?:ت|المتوفى)\s*:?\s*([{DIG}]{{1,4}})\s*ه", "\n".join(t for _, t in out))
                if said and not b.death:
                    b.death = int(said.group(1).translate(TO_ASCII))
                continue
            for kind, text in out:
                if kind == "skip":
                    continue
                if kind == "note":
                    b.notes += 1
                    continue
                for line in text.split("\n"):
                    m = page_of(html.unescape(line).strip())
                    if m:
                        page = m
                    else:
                        add(b, line, page, kind)
    first = next((i for i, p in enumerate(b.paras) if "label" in p), 0)
    for i, p in enumerate(b.paras):
        if p.pop("list", False) and i < first:             # before the first speech: who is in the play
            p["aside"] = True
    from_tags(b, tags)
    return b


# ------------------------------------------------------------------ folders
def files_in(folder):
    """The readable files of a folder and its sub-folders."""
    out = []
    for p in sorted(Path(folder).rglob("*")):
        if p.is_file() and not p.name.startswith((".", "~$")) and p.name.lower() != "readme.md" and (
                p.suffix.lower() in KINDS or OPENITI_NAME.match(p.name) and p.suffix.lower() not in (".yml", ".json")):
            out.append(p)
    return out

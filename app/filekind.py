"""What a file is, by what is inside it and not by its name; and is it Arabic text at all?
Before 0.4.0 any unknown kind was read as an old Windows Arabic file (cp1256), an encoding in which almost
any data turns into Arabic letters: an image became a «book» of half a million words."""
import io
import re
import zipfile

from corpus.openiti import words_in

WORD = "احفظه بصيغة Word الحديثة ‏(docx) أو نصًّا عاديًّا ثم أضفه."
WHAT = {
    "pdf": "هذا ملف PDF، والبرنامج لا يقرؤه. ابحث عن الكتاب بصيغة EPUB أو Word أو نصًّا عاديًّا.",
    "doc": "هذا ملف Word قديم أو ما يشبهه. افتحه في Word و" + WORD,
    "rtf": "هذا ملف RTF. افتحه في Word و" + WORD,
    "odt": "هذا ملف LibreOffice. افتحه فيه و" + WORD,
    "office": "هذا جدول أو عرض، وليس كتابًا.",
    "kindle": "هذا كتاب كيندل. حوّله إلى EPUB ببرنامج مثل Calibre ثم أضفه.",
    "djvu": "هذا كتاب مصوّر (DjVu)، صفحاته صور لا نص. ابحث عنه بصيغة EPUB أو Word أو نصًّا عاديًّا.",
    "image": "هذه صورة وليست نصًّا.",
    "media": "هذا ملف صوت أو فيديو.",
    "packed": "هذا ملف مضغوط. فكّه أولًا، ثم أضف الكتب التي فيه.",
    "web": "هذه صفحة إنترنت، والبرنامج لا يقرؤها. إن كان فيها كتاب فابحث عنه بصيغة EPUB أو نصًّا عاديًّا.",
    "db": "هذا ملف بيانات. إن كان مكتبة من القائف فأضفه بزر «أضف مكتبة».",
    "data": "هذا الملف ليس نصًّا. الصيغ المقبولة: نص عادي (txt)، وWord ‏(docx)، وEPUB، وملفات OpenITI.",
    "garbled": "لم يستطع البرنامج أن يقرأ حروف هذا الملف. إن كان نصًّا فافتحه في محرّر نصوص واحفظه بترميز UTF-8 ثم أضفه.",
}
STARTS = [(b"%PDF", "pdf"), (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "doc"), (b"{\\rtf", "rtf"), (b"AT&TFORM", "djvu"), (b"SQLite format 3\0", "db"),
          (b"\xeaDRMION\xee", "kindle"), (b"TPZ", "kindle"), (b"CONT\x02\0", "kindle"),
          (b"\xff\xd8\xff", "image"), (b"\x89PNG", "image"), (b"GIF8", "image"), (b"II*\0", "image"), (b"MM\0*", "image"),
          (b"Rar!\x1a\x07", "packed"), (b"7z\xbc\xaf\x27\x1c", "packed"), (b"\x1f\x8b\x08", "packed"), (b"BZh", "packed"), (b"\xfd7zXZ\0", "packed"),
          (b"ID3", "media"), (b"OggS", "media"), (b"fLaC", "media"), (b"\x1aE\xdf\xa3", "media")]
CONTROL = re.compile("[\x00-\x08\x0e-\x1b]")
WEB = re.compile(rb"^\s*(?:<\?xml[^>]*>\s*)?(?:<!--.*?-->\s*)*<(?:!doctype\s+html|html|head|body)\b", re.I | re.S)
# words that no Arabic text of some length does without, however it is written
COMMON = {"من", "في", "فى", "على", "علي", "الى", "إلى", "إلي", "الي", "عن", "ما", "لا", "أن", "ان", "إن", "هو", "كل", "قد", "كان", "قال", "و", "يا", "لم", "هذا", "ذلك", "أو", "او", "بن", "ابن"}


def common(text):
    """The share of the common words among the words of a text: 0.05 and more in real ones, near 0 when
    the letters are read by a wrong encoding."""
    words = words_in(text)
    return sum(w in COMMON for w in words) / max(1, len(words))


def in_zip(data):
    """Word and EPUB files are zip archives, and so are others."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names = set(z.namelist())
            kind = z.read("mimetype")[:80] if "mimetype" in names and z.getinfo("mimetype").file_size < 200 else b""
    except (zipfile.BadZipFile, KeyError, OSError, RuntimeError, NotImplementedError):
        return "broken"
    if "word/document.xml" in names:
        return "docx"
    if "META-INF/container.xml" in names:
        return "epub"
    if b"opendocument.text" in kind or not kind and "content.xml" in names:
        return "odt"
    if b"opendocument" in kind or any(n.startswith(("xl/", "ppt/")) for n in names):
        return "office"
    return "packed"


def kind_of(data):
    """docx, epub or text; or a key of WHAT, for what the program does not read."""
    if data[:4] in (b"PK\x03\x04", b"PK\x05\x06"):
        return in_zip(data)
    for start, kind in STARTS:
        if data.startswith(start):
            return kind
    if data[60:68] in (b"BOOKMOBI", b"TEXtREAd"):
        return "kindle"
    if b"%PDF-" in data[:1024]:
        return "pdf"
    if data[4:8] == b"ftyp" or data[:4] == b"RIFF" and data[8:12] in (b"WAVE", b"AVI "):
        return "media"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image"
    head = data[:4000].removeprefix(b"\xef\xbb\xbf")
    if WEB.match(head) or re.match(rb"(?:from|mime-version|snapshot-content-location):", head, re.I) and b"multipart/related" in head:
        return "web"
    return "text"


def decode(data):
    """The text of a text file, or None when it is not one that can be read."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = data.decode("utf-16", "replace")
        return text if text.count("\ufffd") <= 0.01 * len(text) else None
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("utf-8-sig", "replace")
        if text.count("\ufffd") > 0.01 * sum(c > "\x7f" for c in text):    # not UTF-8 with a few damaged letters
            # an old Arabic file (Windows, ISO, Mac), or no text at all: the encoding that gives real words
            text = max((data.decode(e, "replace") for e in ("cp1256", "iso8859-6", "mac_arabic")), key=lambda t: (common(t[:200_000]), -t.count("\ufffd")))
            if common(text[:200_000]) < 0.02 and len(words_in(text[:20_000])) >= 100:
                return None
    return None if len(CONTROL.findall(text)) > 0.001 * len(text) else text

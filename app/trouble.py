"""When the program cannot open: what happened and what to do, in Arabic. On Windows the program has
no terminal, so it says it in a message window; elsewhere the error is printed as usual."""
import sqlite3
import sys
import time
import traceback

TITLE = "القائف: تعذّر فتح البرنامج"
ISSUES = "github.com/Sentoss/Arabic-Stylometrics-Analyzer/issues"


def explain(err, folder, log):
    """The message for the user."""
    if type(err).__name__ == "Older":                       # library.Older; not imported, for the import may be what failed
        what = "هذه المكتبة من إصدار أقدم، ولا يستطيع هذا الإصدار أن يفتحها."
        do = ("انقل الملفين library.db وoriginals.db إلى مجلد آخر، ثم افتح البرنامج: يبدأ بمكتبة فارغة. وأضف إليها library.db الذي نقلته "
              "بزر «أضف مكتبة»، فتعود كتبك وتحليلها. ولا تنتقل المجموعات ولا العيّنات التي راجعتها.")
    elif isinstance(err, sqlite3.OperationalError) and "locked" in str(err):
        what = "مكتبتك مفتوحة في نسخة أخرى من البرنامج."
        do = "أغلق النسخة الأخرى، أو أعد تشغيل الجهاز، ثم افتح البرنامج."
    elif isinstance(err, sqlite3.DatabaseError) and not isinstance(err, sqlite3.OperationalError):
        what = "ملف المكتبة library.db تالف، فلا يستطيع البرنامج أن يقرأه."
        do = ("إن كانت عندك نسخة احتياطية من المكتبة فضعها مكانه. وإن لم تكن فغيّر اسم الملف إلى library-old.db ثم افتح البرنامج: "
              "يبدأ بمكتبة فارغة، وتضيف كتبك من ملفاتها.")
    elif isinstance(err, OSError) and getattr(err, "errno", None) == 28 or "disk is full" in str(err):
        what, do = "القرص ممتلئ.", "أفرغ مساحة على القرص، ثم افتح البرنامج."
    elif isinstance(err, PermissionError) or isinstance(err, sqlite3.OperationalError):
        what = "لا يستطيع البرنامج أن يكتب في مجلده."
        do = "تأكد من أن القرص ليس ممتلئًا، ومن أن برنامج الحماية لا يمنع القائف، ثم افتحه."
    elif isinstance(err, (ImportError, FileNotFoundError)):
        what, do = "بعض ملفات البرنامج ناقصة.", "ثبّت البرنامج من جديد. مكتبتك لا تتأثر بذلك."
    else:
        what = "حدث خطأ لم نتوقعه."
        do = "أعد تشغيل الجهاز ثم افتح البرنامج. فإن تكرر الخطأ فأخبرنا به."
    return (f"{what}\n\n{do}\n\nمجلد المكتبة:\n\u202a{folder}\u202c\n\n"
            + (f"تفاصيل الخطأ في الملف log.txt في المجلد نفسه. إن لم ينفع ما سبق فأرسله إلينا في:\n\u202a{ISSUES}\u202c" if log else
               f"{type(err).__name__}: {err}"))


def report(err):
    """Write the error down and show the window."""
    from app.settings import data_dir
    folder, log = data_dir(), False
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "log.txt", "a", encoding="utf-8", errors="replace") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "the program could not open\n"
                    + "".join(traceback.format_exception(type(err), err, err.__traceback__)))
        log = True
    except OSError:
        pass
    window(TITLE, explain(err, folder, log))


def window(title, text):
    import ctypes
    ERROR, RIGHT, RTL, FRONT = 0x10, 0x80000, 0x100000, 0x10000
    ctypes.windll.user32.MessageBoxW(None, text, title, ERROR | RIGHT | RTL | FRONT)


def no_terminal():
    return sys.platform == "win32" and sys.__stderr__ is None

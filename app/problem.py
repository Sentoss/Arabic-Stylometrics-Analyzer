"""«تقرير عن مشكلة»: what helps us understand a slow or broken program, as a text the user reads, edits
and sends himself. Nothing of his in it: no titles, authors, names of files or folders, no text; and of an
error only its kind and its place in our code, since its message may quote any of these."""
import platform
import re
import sys
import time
from datetime import datetime

from app import __version__, settings

TAIL = 400_000                       # characters of the log that are looked at


def processor():
    try:
        if sys.platform == "win32":
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                return winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            return next(x.split(":", 1)[1].strip() for x in f if x.startswith("model name"))
    except (OSError, StopIteration, ImportError):
        return platform.processor() or "غير معروف"


def from_log(text):
    """(lines about the analyses, this version's errors, older ones) of the log, without the errors'
    messages and the folders' names. Until 0.3.2 an error was logged without its time and version."""
    runs = [m[0] for m in re.finditer(r"^(?:analysed [\d,]+ words|the second process ended|awzan corrected in \d+).*$", text, re.M)]
    errors, old = [], []
    for m in re.finditer(r"^(?:\[(\d{4}-\d\d-\d\d \d\d:\d\d), ([\w.]+)\]\n)?Traceback \(most recent call last\):\n((?:[ \t].*\n|\n)*)([\w.]+)", text, re.M):
        where = [re.split(r"[/\\]", f)[-1] + ":" + n for f, n in re.findall(r'^\s*File "([^"\n]*)", line (\d+)', m[3], re.M)]
        line = (f"{m[1]}، {m[2]}: " if m[1] else "") + f"{m[4]} ({' > '.join(where[-4:])})"
        (errors if m[2] == __version__ else old).append(line)
    return runs[-8:], errors[-10:], old[-10:]


def report(prog, page):
    import psutil
    mb, now = (lambda n: f"{n / 2**20:,.0f}"), datetime.now()
    m, me = psutil.virtual_memory(), psutil.Process()
    used = me.memory_info().rss
    for p in me.children(recursive=True):
        try:
            used += p.memory_info().rss
        except psutil.Error:
            pass
    power = getattr(psutil, "sensors_battery", lambda: None)()
    t = time.perf_counter()
    books = prog.lib.books()
    took = time.perf_counter() - t
    w = prog.worker.state
    failed = re.split(r"\W", w["error"])[0]
    try:
        with open(settings.data_dir() / "log.txt", encoding="utf-8", errors="replace") as f:
            runs, errors, old = from_log(f.read()[-TAIL:])
    except OSError:
        runs, errors, old = [], [], []
    size = sum(p.stat().st_size for p in settings.data_dir().glob("library.db*"))
    out = [f"القائف {__version__}، تقرير عن مشكلة، {now:%Y-%m-%d %H:%M}", "",
           "== الجهاز ==",
           f"النظام: {platform.platform()}",
           f"المعالج: {processor()}، الأنوية: {psutil.cpu_count(logical=False)}، الخيوط: {psutil.cpu_count()}، مشغول الآن بنسبة {psutil.cpu_percent(0.3):.0f}%",
           f"الذاكرة: {mb(m.total)} ميغابايت، المتاح منها {mb(m.available)}، والمستعمل من ذاكرة القرص {mb(psutil.swap_memory().used)}",
           f"المساحة الفارغة في القرص: {mb(psutil.disk_usage(str(settings.data_dir())).free)} ميغابايت",
           *([f"الكهرباء: {'موصولة' if power.power_plugged else 'على البطارية'}"] if power else []), "",
           "== البرنامج ==",
           f"ما يستعمله من الذاكرة: {mb(used)} ميغابايت، والحد {settings.memory_limit():,}",
           f"المكتبة: الكتب {len(books)}، الكلمات {sum(b['words'] for b in books):,}، المقاطع {sum(b['passages'] for b in books):,}، "
           f"ينتظر التحليل منها {sum(b['passages'] - b['done'] + b['again'] for b in books):,}، وحجم ملفها {mb(size)} ميغابايت",
           f"قراءة قائمة الكتب: {1000 * took:.0f} مللي ثانية",
           f"كتب تنتظر الإضافة: {len(prog.staged)}",
           "التحليل: " + (f"يعمل، {w['at_once'] or 1} في كل مرة، {w['words_per_second']} كلمة في الثانية" if w["running"] else "متوقف")
           + (f"، آخر خطأ: {failed}" if failed else ""), "",
           "== آخر عمليات التحليل ==", *(runs or ["لا شيء"]), "",
           "== أخطاء البرنامج المسجلة ==", *(errors or ["لا شيء"]), "",
           *(["== أخطاء أقدم، من إصدار سابق أو بلا تاريخ ==", *old, ""] if old else [])]
    # what the page noticed: only its known fields, as short text
    clean = lambda x: re.sub(r"[\x00-\x1f]", " ", str(x))[:200]
    out += ["== المتصفح ==", *[clean(x) for x in page.get("browser", [])[:12]], "",
            "== ما تأخر في الصفحة منذ فُتحت ==", *([clean(x) for x in page.get("slow", [])[:60]] or ["لا شيء"]), "",
            "== أخطاء الصفحة ==", *([clean(x) for x in page.get("errors", [])[:20]] or ["لا شيء"])]
    return "\n".join(out) + "\n"

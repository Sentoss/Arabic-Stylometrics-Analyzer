"""Try a built program as a user would: import a text, analyse it, write a report, open the
screens' server and close it. usage: python packaging/try_build.py FOLDER"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

folder, exe = Path(sys.argv[1]).resolve(), ".exe" if os.name == "nt" else ""
root = Path(__file__).resolve().parent.parent
home = Path(tempfile.mkdtemp())
env = {**os.environ, "STYLOMETRY_HOME": str(home / "بيانات"), "HOME": str(home), "USERPROFILE": str(home)}


def say(kind, text):
    """Also a note on the build's page, so that what failed can be read there."""
    print(f"::{kind}::" + text.replace("%", "%25").replace("\r", "").replace("\n", "%0A") if os.environ.get("CI") else text, flush=True)


def cli(*args, **more):
    t = time.time()
    r = subprocess.run([str(folder / ("alqaif-cli" + exe)), *map(str, args)], env={**env, **more}, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", cwd=home, timeout=900)
    cli.err = r.stderr
    if r.returncode:
        say("error", f"{args}: exit {r.returncode}\n{(r.stdout + r.stderr)[-3000:]}")
        sys.exit(1)
    print(args[0], round(time.time() - t, 1), "s", r.stdout[-300:])
    return r.stdout


text = home / "نص تجريبي.txt"
text.write_text((root / "packaging" / "try.txt").read_text(encoding="utf-8"), encoding="utf-8")
cli("import", text, "--genre", "نوع آخر", "--author", "الجاحظ")
t0 = time.time()
cli("analyse", ALQAIF_PROCESSES="1")
took = time.time() - t0
# two analysers side by side, the second in a process of its own: the same answers
three = home / "نصوص"
three.mkdir()
for i in range(3):
    (three / f"{i}.txt").write_text(text.read_text(encoding="utf-8") + f"\nوهذا النص رقم {'واحد اثنان ثلاثة'.split()[i]}.\n", encoding="utf-8")
cli("import", three, "--genre", "نوع آخر", "--author", "تجربة")
cli("analyse", ALQAIF_PROCESSES="2")
if "two processes" not in cli.err or "second process ended" in cli.err:
    say("error", "the second process did not work: " + cli.err[-3000:])
    sys.exit(1)
if "numpy threads: 1" not in cli.err:                   # with more, the analysis takes nearly twice as long
    say("error", "numpy is not kept to one thread: " + cli.err[-3000:])
    sys.exit(1)
for i in (2, 3, 4):
    cli("remove", i)
text2 = home / "نص ثان.txt"                           # with a verse of the Qur'an, a line of verse and a line of dialogue
text2.write_text(text.read_text(encoding="utf-8") + "\n«لا أدري ... ربما غدا»\nوقال الله تعالى: «إن الله مع الصابرين».\n"
                 "أضحى التنائي بديلا من تدانينا ... وناب عن طيب لقيانا تجافينا\n", encoding="utf-8")
cli("import", text2, "--genre", "نوع آخر", "--author", "ابن زيدون", "--death", "463AH")
cli("analyse")
cli("groups", "--save", "الاثنان", "الجاحظ ∪ وفيات القرن الخامس الهجري")
cli("describe", "الاثنان − الجاحظ", "-o", home / "مجموعة.csv")
rows = {r.split(",")[0]: r.split(",") for r in (home / "مجموعة.csv").read_text(encoding="utf-8-sig").splitlines()}
if int(rows["القرآن"][2]) < 1 or rows["الشعر"][2] != "1":
    say("error", f"groups or quotations are not right: {rows['القرآن']} {rows['الشعر']}")
    sys.exit(1)
cli("describe", 1, "-o", home / "وصف.html")
found = cli("search", "root", "كتب", "-o", home / "بحث.csv")
hits = len((home / "بحث.csv").read_text(encoding="utf-8-sig").splitlines()) - 1
if hits < 1 or (home / "وصف.html").stat().st_size < 5000:
    say("error", f"reports look empty: {hits} hits")
    sys.exit(1)
# the books of this library go into another one with their analysis; a file made to run code cannot
import pickle  # noqa: E402
import shutil  # noqa: E402
import sqlite3  # noqa: E402
import zlib  # noqa: E402
sent, other = home / "مكتبة أخرى.db", str(home / "ثانية")
shutil.copy(home / "بيانات" / "library.db", sent)
cli("import", sent, STYLOMETRY_HOME=other)
if "2 books added" not in cli.err or "0 of 0" not in (cli("analyse", STYLOMETRY_HOME=other), cli.err)[1]:
    say("error", "the books of another library did not come with their analysis: " + cli.err[-2000:])
    sys.exit(1)


class Harm:
    def __reduce__(self):
        return open, (str(home / "harm"), "w")


d = sqlite3.connect(sent)
d.execute("update passages set tokens=?", (zlib.compress(pickle.dumps(Harm())),))
d.commit()
d.close()
cli("import", sent, STYLOMETRY_HOME=str(home / "ثالثة"))
if (home / "harm").exists() or "2 books added" not in cli.err:
    say("error", "a harmful library file: " + cli.err[-2000:])
    sys.exit(1)
# the window-less program: it must analyse with two processes as well, its screens must answer, and it must close when told
for f in three.glob("*.txt"):
    f.write_text(f.read_text(encoding="utf-8") + "\nانتهى.\n", encoding="utf-8")
cli("import", three, "--genre", "نوع آخر", "--author", "تجربة")
p = subprocess.Popen([str(folder / ("AlQaif" + exe)), "serve", "--no-browser"], env={**env, "ALQAIF_PROCESSES": "2"})
mark = home / "بيانات" / "running.json"
for _ in range(120):
    if mark.exists() or p.poll() is not None:
        break
    time.sleep(0.5)
time.sleep(1)
try:
    r = json.loads(mark.read_text())
    url = f"http://127.0.0.1:{r['port']}"
    web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()), urllib.request.ProxyHandler({}))
    page = web.open(f"{url}/?key={r['key']}").read().decode()
    about = json.load(web.open(url + "/api/about"))
    assert "app.js" in page and about["functions"], "the page is not right"
    post = lambda name, q: json.load(web.open(f"{url}/api/{name}", data=json.dumps(q).encode()))
    for _ in range(300):
        st = json.load(web.open(url + "/api/state"))
        if not st["waiting"] and not st["worker"]["running"]:
            break
        time.sleep(1)
    note = (home / "بيانات" / "log.txt").read_text(encoding="utf-8")
    assert not st["waiting"] and "two processes" in note and "second process ended" not in note, f"two processes: {st['worker']} {note[-2000:]}"
    s = post("draw", {"book": 1})              # review a sample and save it
    k = next(i for i, w in enumerate(s["pieces"][0]["words"]) if w.get("judge"))
    for i in range(len(s["pieces"])):
        got = post("mark", {"id": s["id"], "piece": i, "marks": {str(k): {"irab": "x", "irab_right": "حال"}} if i == 0 else {}, "done": True})["score"]
    saved = web.open(f"{url}/export?review={s['id']}&as=full").read().decode()
    assert got["irab"]["right"] == got["irab"]["n"] - 1 and "alqaif-review" in saved, f"the review is not right: {got}"
    web.open(url + "/api/quit", data=b"{}").read()
    p.wait(30)
except Exception as e:
    p.kill()
    log = home / "بيانات" / "log.txt"
    say("error", f"the screens did not work: {type(e).__name__}: {e}\n" + (log.read_text(encoding="utf-8")[-3000:] if log.exists() else "no log"))
    sys.exit(1)
if os.name == "nt":                                  # Windows must accept the request for full speed
    sys.path.insert(0, str(root))
    from app.power import full_speed
    if not (full_speed(True) and full_speed(False)):
        say("error", "Windows refused the request not to slow the program")
        sys.exit(1)
    say("notice", "Windows accepts the request for full speed")
# a library that cannot be read: the user must be told, by a window on Windows and by the terminal elsewhere
broken = home / "تالف"
broken.mkdir()
(broken / "library.db").write_bytes(b"this is not a library " * 200)
e3 = {**env, "STYLOMETRY_HOME": str(broken)}
r = subprocess.run([str(folder / ("alqaif-cli" + exe)), "books"], env=e3, capture_output=True, text=True, encoding="utf-8", errors="replace")
if r.returncode == 0 or "not a database" not in r.stderr:
    say("error", f"a damaged library is not reported in the terminal: {r.returncode} {r.stderr[-500:]}")
    sys.exit(1)
if os.name == "nt":
    import ctypes
    from ctypes import wintypes
    sys.path.insert(0, str(root))
    from app.trouble import TITLE
    u = ctypes.WinDLL("user32")
    u.FindWindowW.restype = u.FindWindowExW.restype = wintypes.HWND
    u.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    u.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR]
    u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    u.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    p = subprocess.Popen([str(folder / "AlQaif.exe")], env=e3)
    w, text = None, ""
    for _ in range(120):
        w = u.FindWindowW(None, TITLE)
        if w or p.poll() is not None:
            break
        time.sleep(0.5)
    if w:
        time.sleep(0.5)
        child = None
        while child := u.FindWindowExW(w, child, "Static", None):
            buf = ctypes.create_unicode_buffer(2000)
            u.GetWindowTextW(child, buf, 2000)
            text += buf.value
        u.PostMessageW(w, 0x0010, 0, 0)                 # close it
    try:
        code = p.wait(30)
    except subprocess.TimeoutExpired:
        p.kill()
        code = "did not close"
    if "library.db" not in text or code != 1:
        say("error", f"the error window: found {bool(w)}, exit {code}, text: {text!r}")
        sys.exit(1)
    say("notice", "the error window says: " + text)
if sys.platform.startswith("linux"):                   # the browser's opener must not get our libraries
    fake = home / "bin"
    fake.mkdir()
    (fake / "xdg-open").write_text(f'#!/bin/sh\necho "[$LD_LIBRARY_PATH] $1" > "{home}/opened"\n')
    (fake / "xdg-open").chmod(0o755)
    e2 = {k: v for k, v in env.items() if k not in ("BROWSER", "LD_LIBRARY_PATH")}
    p = subprocess.Popen([str(folder / "AlQaif"), "serve"], env={**e2, "DISPLAY": ":9", "PATH": f"{fake}:{env['PATH']}"})
    for _ in range(40):
        if (home / "opened").exists():
            break
        time.sleep(0.5)
    time.sleep(0.5)
    p.kill()
    got = (home / "opened").read_text() if (home / "opened").exists() else "nothing was opened"
    if not got.startswith("[] http://127.0.0.1"):
        say("error", "the browser is not opened cleanly: " + got)
        sys.exit(1)
    kept = [f.name for f in folder.rglob("libreadline*")]
    if kept:
        say("error", f"readline is packed again: {kept}")
        sys.exit(1)
say("notice", f"works on {sys.platform}: analysed in {took:.0f} s, {hits} hits for the root كتب, version {about['version']}")

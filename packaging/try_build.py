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


def cli(*args):
    t = time.time()
    r = subprocess.run([str(folder / ("alqaif-cli" + exe)), *map(str, args)], env=env, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", cwd=home, timeout=900)
    if r.returncode:
        say("error", f"{args}: exit {r.returncode}\n{(r.stdout + r.stderr)[-3000:]}")
        sys.exit(1)
    print(args[0], round(time.time() - t, 1), "s", r.stdout[-300:])
    return r.stdout


text = home / "نص تجريبي.txt"
text.write_text((root / "packaging" / "try.txt").read_text(encoding="utf-8"), encoding="utf-8")
cli("import", text, "--genre", "نوع آخر", "--author", "الجاحظ")
t0 = time.time()
cli("analyse")
took = time.time() - t0
cli("describe", 1, "-o", home / "وصف.html")
found = cli("search", "root", "كتب", "-o", home / "بحث.csv")
hits = len((home / "بحث.csv").read_text(encoding="utf-8-sig").splitlines()) - 1
if hits < 1 or (home / "وصف.html").stat().st_size < 5000:
    say("error", f"reports look empty: {hits} hits")
    sys.exit(1)
# the window-less program: its screens must answer, and it must close when told
p = subprocess.Popen([str(folder / ("AlQaif" + exe)), "serve", "--no-browser"], env=env)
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
    web.open(url + "/api/quit", data=b"{}").read()
    p.wait(30)
except Exception as e:
    p.kill()
    log = home / "بيانات" / "log.txt"
    say("error", f"the screens did not work: {type(e).__name__}: {e}\n" + (log.read_text(encoding="utf-8")[-3000:] if log.exists() else "no log"))
    sys.exit(1)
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

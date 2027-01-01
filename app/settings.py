"""The program's settings, kept in a small JSON file in the user's own data folder.

  memory_mb   the most memory the program may use, in megabytes; 0 = automatic
              (half of the computer's memory, never less than the program needs)

  speed       words a second in the last long analysis on this computer: the first estimate of the next

  usual       the equation of the books that «المعتاد من الفرق» is learnt from (app/usual.py); null = the program's own figure

usage: python -m app.settings                      show the settings
       python -m app.settings memory 3000          set the limit (or: memory auto)
"""
import json
import os
import sys
from pathlib import Path

DEFAULTS = {"memory_mb": 0, "speed": 0, "usual": None}
# below this the program cannot work: libraries, dictionary and both models take about 0.9 GB,
# and a passage with an empty word cache some 0.2 GB more (measured 24 Dec 2026, without PyTorch)
MIN_MEMORY_MB = 1300


def data_dir():
    if os.environ.get("STYLOMETRY_HOME"):
        return Path(os.environ["STYLOMETRY_HOME"])
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "AlQaif"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "alqaif"


def path():
    return data_dir() / "settings.json"


def load():
    try:
        saved = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    return {**DEFAULTS, **{k: v for k, v in saved.items() if k in DEFAULTS}}


def save(**changes):
    s = load()
    for k, v in changes.items():
        if k not in DEFAULTS:
            raise KeyError(k)
        if k == "memory_mb":
            v = check_memory(v)
        s[k] = v
    path().parent.mkdir(parents=True, exist_ok=True)
    tmp = path().with_suffix(".part")
    tmp.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path())
    return s


def check_memory(mb):
    mb = int(mb)
    if mb and mb < MIN_MEMORY_MB:
        raise ValueError(f"the program needs at least {MIN_MEMORY_MB} MB")
    return mb


def memory_limit(mb=None):
    """The limit in force, in MB (mb: an override for this run)."""
    mb = load()["memory_mb"] if mb is None else check_memory(mb)
    if mb:
        return mb
    import psutil
    return max(MIN_MEMORY_MB, int(psutil.virtual_memory().total / 2**20 / 2))


def main(argv):
    if argv[:1] == ["memory"] and len(argv) == 2:
        try:
            save(memory_mb=0 if argv[1] == "auto" else argv[1])
        except ValueError as e:
            return f"not saved: {e}"
    elif argv:
        return __doc__
    s = load()
    print(f"memory: {s['memory_mb'] or 'automatic'} (limit in force: {memory_limit()} MB)\nfile: {path()}")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

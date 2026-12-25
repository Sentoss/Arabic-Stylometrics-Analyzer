"""Entry point of the built program (both the window-less one and the command line one)."""
import multiprocessing
import os
import sys

multiprocessing.freeze_support()
os.environ.setdefault("HF_HUB_OFFLINE", "1")
if getattr(sys, "frozen", False) and sys.platform.startswith("linux"):
    # the packed program finds its own libraries through this variable; the programs it starts (the
    # shell and the browser) must find the system's, or they break: «symbol lookup error: /bin/sh»
    before = os.environ.pop("LD_LIBRARY_PATH_ORIG", None)
    os.environ.pop("LD_LIBRARY_PATH", None)
    if before:
        os.environ["LD_LIBRARY_PATH"] = before
try:
    from app.cli import main
    code = main()
except Exception as e:
    from app import trouble
    if not trouble.no_terminal():
        raise
    trouble.report(e)                                  # Windows, opened from its icon: say it in a window
    code = 1
sys.exit(code)

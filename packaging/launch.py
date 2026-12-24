"""Entry point of the built program (both the window-less one and the command line one)."""
import multiprocessing
import os
import sys

multiprocessing.freeze_support()
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from app.cli import main  # noqa: E402

sys.exit(main())

"""Keeps the program under the memory limit of the settings.

Between passages the guard looks at how much memory the program holds. Near the limit it
empties the caches (they only save time) and hands the freed memory back to the system, so
a low limit makes long runs slower and never changes a result.
"""
import ctypes
import gc
import sys

from app.settings import memory_limit


class MemoryGuard:
    def __init__(self, limit_mb=None, caches=(), margin=0.92):
        """caches: functions that empty a cache. margin: act at this share of the limit,
        since a single passage can need some memory of its own."""
        import psutil
        self.process = psutil.Process()
        self.limit, self.caches, self.margin = memory_limit(limit_mb), list(caches), margin
        self.freed, self.peak, self.over = 0, 0, False

    def used(self):
        """This process and those it started."""
        import psutil
        n = self.process.memory_info().rss
        for p in self.process.children(recursive=True):
            try:
                n += p.memory_info().rss
            except psutil.Error:                      # it has just ended
                pass
        return n / 2**20

    def check(self):
        """Call between passages. Returns the memory in use, in MB."""
        u = self.used()
        self.peak = max(self.peak, u)
        if u > self.limit * self.margin:
            for empty in self.caches:
                empty()
            gc.collect()
            give_back()
            self.freed += 1
            u = self.used()
            self.over = u > self.limit      # still above: the limit is too low for this text
        return u


def give_back():
    """Return freed memory to the system (Python keeps it otherwise)."""
    try:
        if sys.platform.startswith("linux"):
            ctypes.CDLL("libc.so.6").malloc_trim(0)
        elif sys.platform == "win32":
            ctypes.cdll.msvcrt._heapmin()
    except (OSError, AttributeError):
        pass

"""The program itself : settings, library, analysis, reports, screens, command line."""
import os

__version__ = "0.5.0"

# numpy opens a thread for every thread of the processor. Its share of the work here is thousands of tiny
# sums, which it does no faster that way, while the waiting threads keep the cores from the models: an
# i5-1135G7 analysed 448 words a second with one thread and about 256 without this line (31 Dec 2026).
# It must stand before numpy is first imported; the second process inherits it.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

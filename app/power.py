"""Windows slows programs that seem to be in the background, to save power. This program has no
window of its own, so it can be taken for one of them; while it analyses, it asks for full speed."""
import ctypes
import sys

POWER_THROTTLING, EXECUTION_SPEED = 4, 1


class State(ctypes.Structure):
    _fields_ = [("version", ctypes.c_ulong), ("control", ctypes.c_ulong), ("state", ctypes.c_ulong)]


def full_speed(on):
    """on: never slow this program; off: leave it to Windows. True if Windows accepted (or it is not Windows)."""
    if sys.platform != "win32":
        return True
    try:
        k = ctypes.WinDLL("kernel32")
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetProcessInformation.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong]
        s = State(1, EXECUTION_SPEED if on else 0, 0)       # control: we decide; state 0: not slowed
        return bool(k.SetProcessInformation(k.GetCurrentProcess(), POWER_THROTTLING, ctypes.byref(s), ctypes.sizeof(s)))
    except (OSError, AttributeError):                       # an older Windows, which has no such setting
        return False

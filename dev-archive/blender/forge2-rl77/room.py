"""python room.py <GB> [minutes]: waits until that much memory is really free three looks in a row, so a heavy step never starts on a full PC.
Ends with 0 when there is room, 1 when there was none in time. Other people's programs are never touched."""
import ctypes
import sys
import time


class Memory(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("ram", "ram_free", "page", "page_free", "own", "own_free", "more")]


def free():
    """(memory free, memory and page file free), in GB."""
    m = Memory(length=ctypes.sizeof(Memory))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ram_free / 2 ** 30, m.page_free / 2 ** 30


def wait(need, minutes=120):
    end, good, told = time.time() + minutes * 60, 0, False
    while time.time() < end:
        ram, both = free()
        good = good + 1 if ram >= need and both >= need + 4 else 0
        if good == 3:
            if told:
                print("ROOM %.1f GB free, going on %s" % (ram, time.strftime("%H:%M")), flush=True)
            return True
        if not good and not told:
            print("ROOM only %.1f GB free, %g wanted: waiting since %s" % (ram, need, time.strftime("%H:%M")), flush=True)
            told = True
        time.sleep(5)
    print("ROOM none in %g minutes" % minutes)
    return False


if __name__ == "__main__":
    sys.exit(not wait(float(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 120))

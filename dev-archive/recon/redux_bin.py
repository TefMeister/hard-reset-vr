"""Hard Reset Redux archives (*.bin), read only. Your own copy of the game is needed; nothing of it is in this repo.

    python redux_bin.py list <file.bin> [<word>]               names (with the word in them)
    python redux_bin.py unpack <file.bin> <folder> <start>     every file whose name begins with <start>, e.g. data/scripts/

Layout: u32 how many files; for each: u32 name length, name, u32 size, u32 packed size (0 = not packed), u64 place, u64 file time;
then 4 bytes and the data (zlib). A file's place counts from after those 4 bytes."""
import os
import struct
import sys
import zlib


def listing(path):
    out = []
    with open(path, "rb") as f:
        for _ in range(struct.unpack("<I", f.read(4))[0]):
            name = f.read(struct.unpack("<I", f.read(4))[0]).decode("latin1")
            size, packed, place, _t = struct.unpack("<IIQQ", f.read(24))
            out.append((name, size, packed, place))
        return out, f.tell() + 4


def read(path, entry, base):
    with open(path, "rb") as f:
        f.seek(base + entry[3])
        b = f.read(entry[2] or entry[1])
    return zlib.decompress(b) if entry[2] else b


if __name__ == "__main__":
    what, path = sys.argv[1:3]
    files, base = listing(path)
    if what == "list":
        word = sys.argv[3].lower() if len(sys.argv) > 3 else ""
        print("\n".join(n for n, *_ in files if word in n.lower()))
    else:
        folder, start = os.path.abspath(sys.argv[3]), sys.argv[4]
        for e in files:
            to = os.path.abspath(os.path.join(folder, e[0]))
            if e[0].startswith(start) and to.startswith(folder + os.sep):       # never outside the folder
                os.makedirs(os.path.dirname(to), exist_ok=True)
                with open(to, "wb") as f:
                    f.write(read(path, e, base))

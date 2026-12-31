"""redux_put.py - a changed COPY of a Hard Reset Redux archive with some of its files replaced, any length. The original is only read.
Your own copy of the game is needed; nothing of it is in this repo, and a changed archive is never to be shared: it holds the game's files.

    python redux_put.py <original.bin> <changed.bin> <name in the archive>=<file on disk> [more ...]

A replaced file is packed and written where the old one lay when it fits, else at the end; the list's three numbers for it (size, packed
size, place) are rewritten. Afterwards the copy is read back whole: every file but the named ones must be byte for byte what it was, and
the named ones what was asked for. Layout of the archive: redux_bin.py."""
import hashlib
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from redux_bin import listing, read  # noqa: E402


def put(src, dst, new):
    """new = {name in the archive: bytes}. Returns the names that differ in the copy (checked to be exactly the asked ones)."""
    files, base = listing(src)
    names = [x[0] for x in files]
    missing = [n for n in new if n not in names]
    if missing:
        raise SystemExit("not in the archive: %s" % ", ".join(missing))
    data = bytearray(open(src, "rb").read())
    pos, at = 4, {}
    for name, _size, _packed, _place in files:   # where each entry's numbers stand in the list
        at[name] = pos + 4 + len(name)
        pos = at[name] + 24
    for e in files:
        if e[0] not in new:
            continue
        z = zlib.compress(new[e[0]], 9)
        room = e[2] or e[1]                      # what the old one takes up on disk
        place = e[3]
        if len(z) > room:
            place = len(data) - base
            data += z
        else:
            data[base + place:base + place + len(z)] = z
        struct.pack_into("<IIQ", data, at[e[0]], len(new[e[0]]), len(z), place)
    with open(dst, "wb") as f:
        f.write(data)
    after, base2 = listing(dst)
    assert base2 == base and [x[0] for x in after] == names, "the list changed"
    differ = [y[0] for x, y in zip(files, after) if read(src, x, base) != read(dst, y, base)]
    assert sorted(differ) == sorted(n for n in new if new[n] != read(src, files[names.index(n)], base)), "other files changed: %s" % differ
    assert all(read(dst, y, base) == new[y[0]] for y in after if y[0] in new), "a replaced file does not read back as asked"
    return differ


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


if __name__ == "__main__":
    src, dst = sys.argv[1:3]
    if os.path.abspath(src) == os.path.abspath(dst):
        raise SystemExit("the changed copy must be another file than the original")
    new = {}
    for pair in sys.argv[3:]:
        name, path = pair.split("=", 1)
        new[name] = open(path, "rb").read()
    differ = put(src, dst, new)
    print("%d file(s) differ in the copy: %s" % (len(differ), ", ".join(differ)))
    print("original %s  changed %s" % (sha(src)[:16], sha(dst)[:16]))

"""HR-038, first test: does Redux take a changed rule, and from which of its three copies? The main menu's lamp gets one other number in each copy:
text = red, scriptsbin = blue, scriptsbin64 = green. Writes a changed COPY of pc_arch_scripts.bin and proves that nothing else in it differs.
    py -3.12 -I redux_lamp_test.py <original.bin> <changed.bin>"""
import hashlib, os, struct, sys, zlib
sys.path.insert(0, os.path.expanduser("~/github-backups/hard-reset-vr/dev-archive/recon"))
from redux_bin import listing, read
src, dst = sys.argv[1:3]
FILE = "gameplay/base_templates/misc/main_menu_lights.nut"
f = lambda v: struct.pack("<f", v)
CHANGE = {"data/scripts/": (b"0.407843, 0.901961, 0.839216", b"6.000000, 0.901961, 0.839216"), "data/scriptsbin/": (f(0.839216), f(6.0)), "data/scriptsbin64/": (f(0.901961), f(6.0))}
files, base = listing(src)
data = bytearray(open(src, "rb").read())
pos, at = 4, {}
for name, size, packed, place in files:                             # where each entry's numbers stand in the list
    at[name] = pos + 4 + len(name); pos = at[name] + 24
new = {}
for start, (a, b) in CHANGE.items():
    e = next(x for x in files if x[0] == start + FILE)
    t = read(src, e, base); n = t.count(a)
    t2 = t.replace(a, b); assert n in (1, 2) and len(t) == len(t2), (start, n)
    z = zlib.compress(t2, 9); place = e[3]
    if len(z) > e[2]:                                               # does not fit where it was: put it at the end
        place = len(data) - base; data += z
    else:
        data[base + place:base + place + len(z)] = z
    struct.pack_into("<IIQ", data, at[e[0]], len(t2), len(z), place)
    new[e[0]] = t2; print(start, "changed", n, "times; packed", e[2], "->", len(z))
open(dst, "wb").write(data)
g, base2 = listing(dst); assert base2 == base and [x[0] for x in g] == [x[0] for x in files]
diff = [y[0] for x, y in zip(files, g) if read(src, x, base) != read(dst, y, base)]
print("files that differ:", diff, "of", len(g)); assert sorted(diff) == sorted(new) and all(read(dst, y, base) == new[y[0]] for y in g if y[0] in new)
print("original", hashlib.sha256(open(src, "rb").read()).hexdigest()[:16], "changed", hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16])

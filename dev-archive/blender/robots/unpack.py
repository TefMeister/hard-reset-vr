"""Takes one folder out of the game's own archives, onto this PC only (never into a repo).
python unpack.py <game data folder> <archive.bin> <file holding the archive key> <inside folder> <out>
The key comes from the person's own hardreset.exe (recon/2026-09-14-archive-and-shader-pass/unlock_archives.py); it is never printed."""
import sys, zipfile
data, arc, key, inside, out = sys.argv[1:6]
z = zipfile.ZipFile(data + "/" + arc)
z.setpassword(open(key, "rb").read().strip())
n = 0
for f in z.namelist():
    if f.startswith(inside) and not f.endswith("/") and "/animations/" not in f:
        z.extract(f, out)
        n += 1
print(n, "files")

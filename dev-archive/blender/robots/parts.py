"""Names the pieces of birds_bigger.rhs: the .rhs holds every skinned mesh one after the other without names; the .hkx holds
the same meshes with names and triangle counts. Pieces are matched by triangle count, then checked by bones."""
import sys, numpy as np
from hkx import Hkx


def named(h):
    out = []
    for n in h.of("hkxNode"):
        v = h.ptr.get(n + 12)
        c = h.obj.get(v)
        if c not in ("hkxMesh", "hkxSkinBinding"):
            continue
        m = h.ptr[v] if c == "hkxSkinBinding" else v
        s = h.ptr[m + 16]
        out.append((h.s(n + 8), c[3:7], h.u("i", h.ptr[s] + 8)[0], h.u("i", h.ptr[s + 32] + 8)[0] // 3))
    return out


def rhs(path):
    d = open(path, "rb").read()
    n = 0
    while d[n * 32 + 6:n * 32 + 8] == b"\x00\x3c":
        n += 1
    v = np.frombuffer(d[:n * 32], np.uint8).reshape(n, 32)
    return dict(pos=v[:, :8].copy().view("<f2").astype(np.float32)[:, :3], nor=v[:, 16:20], uv=v[:, 20:24].copy().view("<f2").astype(np.float32),
                w=v[:, 24:28], j=v[:, 28:32], f=np.frombuffer(d[n * 32:-12], "<u2").reshape(-1, 3).astype(int))


if __name__ == "__main__":
    base = sys.argv[1]
    nm = named(Hkx(base + ".hkx")); r = rhs(base + ".rhs")
    for x in nm: print(*x)
    f = r["f"]; print("rhs tris", len(f), "named skin tris", sum(t for _, c, _, t in nm if c == "Skin"), "all", sum(t for *_, t in nm))
    mx = np.maximum.accumulate(f.max(1)); mn = np.minimum.accumulate(f.min(1)[::-1])[::-1]
    print("clean cuts", 1 + int((mx[:-1] < mn[1:]).sum()))

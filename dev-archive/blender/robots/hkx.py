"""Reads a Havok 6.6 32-bit packfile (.hkx) as objects: class name, offset, pointers. Enough for skeletons and mesh names."""
import struct


class Hkx:
    def __init__(self, path):
        self.f = f = open(path, "rb").read()
        assert f[:4] == bytes.fromhex("57e0e057"), "not a Havok packfile"
        n = struct.unpack_from("<i", f, 20)[0]
        self.sec = []
        for i in range(n):
            o = 64 + 48 * i
            self.sec.append((f[o:o + 19].split(b"\0")[0].decode(),) + struct.unpack_from("<7i", f, o + 20))
        i = [s[0] for s in self.sec].index("__data__")
        _, a, lo, gl, vi, ex, im, en = self.sec[i]
        self.a = a
        self.d = f[a:a + lo]
        self.ptr = {}
        for o in range(a + lo, a + gl, 8):
            s, t = struct.unpack_from("<ii", f, o)
            if s >= 0:
                self.ptr[s] = t
        for o in range(a + gl, a + vi, 12):
            s, k, t = struct.unpack_from("<iii", f, o)
            if s >= 0 and k == i:
                self.ptr[s] = t
        self.obj = {}
        ca = self.sec[0][1]
        for o in range(a + vi, a + ex, 12):
            s, k, t = struct.unpack_from("<iii", f, o)
            if s >= 0:
                self.obj[s] = self.cstr_abs(ca + t)

    def cstr_abs(self, p):
        return self.f[p:self.f.index(b"\0", p)].decode("latin1")

    def s(self, field):
        p = self.ptr.get(field)
        return None if p is None else self.d[p:self.d.index(b"\0", p)].decode("latin1")

    def u(self, fmt, o):
        return struct.unpack_from("<" + fmt, self.d, o)

    def of(self, cls):
        return sorted(o for o, c in self.obj.items() if c == cls)


if __name__ == "__main__":
    import sys, collections
    h = Hkx(sys.argv[1])
    print(collections.Counter(h.obj.values()).most_common(40))
    for sk in h.of("hkaSkeleton")[:3]:
        print("skeleton", sk, h.s(sk), h.d[sk:sk + 64].hex(" ", 4))
    for c in ("hkxMesh", "hkxMeshSection", "hkxVertexBuffer", "hkxSkinBinding", "hkxNode"):
        for o in h.of(c)[:3]:
            print(c, o, h.s(o), h.d[o:o + 80].hex(" ", 4), {k - o: h.obj.get(v, v) for k, v in h.ptr.items() if o <= k < o + 80})

#!/usr/bin/env python3
"""nut_dis.py - lists a compiled Squirrel 2.2 script (.nut, "RIQS" stream) of Hard Reset as readable steps.

Our own tool; the game's scripts are NOT in this repo (they are the game's files). Usage:
    python nut_dis.py <file.nut> [function-name ...]     no names = every function
    python nut_dis.py --check <folder>                   every .nut under it read to its last byte (the form is understood or not)
Both forms are read: the 2011 game's (32 bit numbers) and Hard Reset Redux's (64 bit numbers), told apart by the file's start.
Hard Reset's build differs from stock Squirrel 2.2.2 in one way found so far: an object's type tag is 16 bits
(1 int, 2 float, 4 string, 0 null), followed by 4 bytes of value or a 4-byte length and the characters.
"""
import struct
import sys

OPS = ("LINE LOAD LOADINT LOADFLOAT DLOAD TAILCALL CALL PREPCALL PREPCALLK GETK MOVE NEWSLOT DELETE SET GET EQ NE "
       "ARITH BITW RETURN LOADNULLS LOADROOTTABLE LOADBOOL DMOVE JMP JNZ JZ LOADFREEVAR VARGC GETVARGV NEWTABLE "
       "NEWARRAY APPENDARRAY GETPARENT COMPARITH COMPARITHL INC INCL PINC PINCL CMP EXISTS INSTANCEOF AND OR NEG NOT "
       "BWNOT CLOSURE YIELD RESUME FOREACH POSTFOREACH DELEGATE CLONE TYPEOF PUSHTRAP POPTRAP THROW CLASS "
       "NEWSLOTA").split()


class R:
    """wide = the 64 bit game's form (Hard Reset Redux, scriptsbin and scriptsbin64): every whole number, length and mark is 8 bytes
    instead of 4; a float stays 4 bytes and a step stays 8 (found 2026-12-31 by reading all 7,020 files to their last byte)."""

    def __init__(self, data, wide=False):
        self.d, self.p, self.wide = data, 0, wide

    def u32(self):
        if self.wide:
            v = struct.unpack_from("<Q", self.d, self.p)[0]
            self.p += 8
            return v
        v = struct.unpack_from("<I", self.d, self.p)[0]
        self.p += 4
        return v

    def i32(self):
        if self.wide:
            v = struct.unpack_from("<q", self.d, self.p)[0]
            self.p += 8
            return v
        v = struct.unpack_from("<i", self.d, self.p)[0]
        self.p += 4
        return v

    def tag(self, want=b"TRAP"):
        got = self.d[self.p:self.p + 4]
        if got != want or (self.wide and self.d[self.p + 4:self.p + 8] != b"\0\0\0\0"):
            raise ValueError("at 0x%x: wanted %r, found %r" % (self.p, want, got))
        self.p += 8 if self.wide else 4

    def obj(self):
        t = struct.unpack_from("<H", self.d, self.p)[0]
        self.p += 2
        if t == 4:
            n = self.u32()
            s = self.d[self.p:self.p + n].decode("latin-1")
            self.p += n
            return s
        if t == 1:
            return self.i32()
        if t == 2:
            v = struct.unpack_from("<f", self.d, self.p)[0]
            self.p += 4
            return v
        if t == 0:
            return None
        raise ValueError("at 0x%x: object type %d" % (self.p - 2, t))


def proto(r):
    f = {}
    r.tag()
    f["source"] = r.obj()
    f["name"] = r.obj()
    r.tag()
    nlit, npar, nout, nloc, nline, ndef, nins, nfun = [r.u32() for _ in range(8)]
    r.tag()
    f["lit"] = [r.obj() for _ in range(nlit)]
    r.tag()
    f["par"] = [r.obj() for _ in range(npar)]
    r.tag()
    f["out"] = [(r.u32(), r.obj(), r.obj()) for _ in range(nout)]
    r.tag()
    f["loc"] = [(r.obj(), r.u32(), r.u32(), r.u32()) for _ in range(nloc)]
    r.tag()
    f["line"] = [(r.u32(), r.u32()) for _ in range(nline)]
    r.tag()
    f["def"] = [r.u32() for _ in range(ndef)]
    r.tag()
    f["ins"] = [struct.unpack_from("<iBBBB", r.d, r.p + 8 * i) for i in range(nins)]
    r.p += 8 * nins
    r.tag()
    f["fun"] = [proto(r) for _ in range(nfun)]
    f["stack"] = r.u32()
    f["gen"] = r.d[r.p]            # one byte each in this build (stock 2.2.2 writes varparams as 4)
    f["varargs"] = r.d[r.p + 1]
    r.p += 2
    return f


def show(f, path=""):
    name = (path + "/" if path else "") + str(f["name"])
    print("\n=== %s(%s)  outers %s" % (name, ", ".join(str(p) for p in f["par"]), [o[2] for o in f["out"]]))
    print("    locals: " + ", ".join("%s@%d[%d..%d]" % l for l in f["loc"]))
    lit = f["lit"]
    for i, (a1, op, a0, a2, a3) in enumerate(f["ins"]):
        o = OPS[op] if op < len(OPS) else "OP%d" % op
        note = ""
        if o in ("LOAD", "PREPCALLK", "GETK") and 0 <= a1 < len(lit):
            note = "  ; %r" % (lit[a1],)
        elif o == "DLOAD":
            note = "  ; %r , %r" % (lit[a1] if 0 <= a1 < len(lit) else "?", lit[a3] if a3 < len(lit) else "?")
        elif o == "CLOSURE" and 0 <= a1 < len(f["fun"]):
            note = "  ; function %s" % f["fun"][a1]["name"]
        elif o == "LOADFREEVAR" and 0 <= a1 < len(f["out"]):
            note = "  ; outer %s" % f["out"][a1][2]
        if o == "LINE":
            print("  %4d  -- line %d" % (i, a1))
        else:
            print("  %4d  %-13s r%-3d a1=%-6d a2=%-3d a3=%-3d%s" % (i, o, a0, a1, a2, a3, note))


def walk(f, wanted, path=""):
    if not wanted or str(f["name"]) in wanted:
        show(f, path)
    for g in f["fun"]:
        walk(g, wanted, (path + "/" if path else "") + str(f["name"]))


def read_file(data):
    """the whole file read to its last byte: (top function, wide?). Raises ValueError when it is not a compiled stream we know."""
    if data[:2] != b"\xfa\xfa":
        raise ValueError("not a compiled Squirrel stream (no fa fa at the start: text?)")
    wide = data[6:10] == b"\0\0\0\0" and data[10:11] in (b"\x01", b"\x02")   # RIQS as 8 bytes, then the character size as 8 bytes
    r = R(data, wide)
    r.p = 2
    r.tag(b"RIQS")
    r.u32()
    top = proto(r)
    r.tag(b"LIAT")
    if r.p != len(data):
        raise ValueError("%d byte(s) left over after the end mark" % (len(data) - r.p))
    return top, wide


def check_all(folder):
    """every .nut under a folder read to its last byte: the proof that the form is understood"""
    import os
    ok = bad = 0
    for root, _, names in os.walk(folder):
        for n in names:
            if not n.endswith(".nut"):
                continue
            try:
                read_file(open(os.path.join(root, n), "rb").read())
                ok += 1
            except (ValueError, struct.error, IndexError) as e:
                bad += 1
                if bad <= 5:
                    print("NOT READ: %s: %s" % (os.path.join(root, n), e))
    print("%d file(s) read to the last byte, %d not" % (ok, bad))
    return bad == 0


def main():
    if sys.argv[1] == "--check":
        sys.exit(0 if check_all(sys.argv[2]) else 1)
    top, _wide = read_file(open(sys.argv[1], "rb").read())
    walk(top, set(sys.argv[2:]))


if __name__ == "__main__":
    main()

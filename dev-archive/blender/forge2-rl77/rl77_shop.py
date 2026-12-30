"""Helpers for the RL-77C rebuilt in Forge2's shop: everything in centimetres, x to the nose, y to the gun's left, z up.

Forge2 is presidentkoopa's workshop, used on this PC only: FORGE2 says where it is, FORGE2_LIBS where the Python libraries it
needs inside Blender are. Nothing of it is copied in here."""
import math
import os
import sys

sys.path[:0] = [os.environ.get("FORGE2_LIBS", "D:/forge2-local/py313"), os.environ.get("FORGE2", "D:/Forge2")]
import numpy as np                                                                  # noqa: E402
from mathutils import Matrix                                                        # noqa: E402
from forge2 import smooth                                                           # noqa: E402

COATS = {                   # linear colour, shine, sharpness, what shows where worn, how easily, mottle
    "rl_brown": ((.140, .083, .068), .34, .46, (.110, .108, .104), .60, .30),
    "rl_dark": ((.050, .052, .050), .40, .50, (.110, .112, .110), .60, .22),
    "rl_lens": ((.30, .018, .004), .30, .86, (.30, .02, .005), .02, .05),
}
smooth.MATS.update(COATS)
G, D = "rl_brown", "rl_dark"
FONT = "C:/Windows/Fonts/bahnschrift.ttf"


def octa(hw, z0, z1, b=2.0, t=2.0, cy=0.0):
    """Eight corners (y, z). b, t: how much the bottom and top corners are taken off, one number or (across, up)."""
    (by, bz), (ty, tz) = ((v, v) if np.isscalar(v) else v for v in (b, t))
    p = [(-hw, z0 + bz), (-hw + by, z0), (hw - by, z0), (hw, z0 + bz), (hw, z1 - tz), (hw - ty, z1), (-hw + ty, z1), (-hw, z1 - tz)]
    return [(y + cy, z) for y, z in p]


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


class Rig(smooth.Shop):
    def __init__(self):
        super().__init__()
        self.font = self.bpy.data.fonts.load(FONT)

    def place(self, first, by):
        """Move everything made since item `first`."""
        for it in self.items[first:]:
            it[2].data.transform(Matrix.Translation(by))
            it[2].data.update()

    # ---- outlines given a thickness along any of the three ways
    def side(self, part, mat, pts, y0, y1, edge=.12, corner=0.0, soft=0.0, **k):
        y0, y1 = min(y0, y1), max(y0, y1)
        return self.plate(part, mat, pts, (y1 - y0) / 2, soft, y=(y0 + y1) / 2, edge=edge, corner=corner, **k)

    def _turn(self, ob, rows):
        ob.data.transform(Matrix(rows).to_4x4())
        ob.data.update()
        return ob

    def across(self, part, mat, pts, x0, x1, **k):
        """An outline (y, z) seen from behind, from x0 to x1."""
        return self._turn(self.side(part, mat, pts, -x1, -x0, **k), ((0, -1, 0), (1, 0, 0), (0, 0, 1)))

    def flat(self, part, mat, pts, z0, z1, **k):
        """An outline (x, y) seen from above, from z0 to z1."""
        return self._turn(self.side(part, mat, pts, -z1, -z0, **k), ((1, 0, 0), (0, 0, 1), (0, -1, 0)))

    def loft(self, part, mat, rows, edge=.15):
        """[(x, outline (y, z))], every outline with as many corners."""
        n = len(rows[0][1])
        vs = [(x, y, z) for x, o in rows for y, z in o]
        fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rows) - 1) for i in range(n)]
        fs += [tuple(range(n))[::-1], tuple(range((len(rows) - 1) * n, len(rows) * n))]
        return self.add(part, mat, self._mesh(vs, fs), edge)

    def cube(self, part, mat, x, y, z, edge=.12, turn=None):
        return self.box(part, mat, min(x), max(x), min(y), max(y), min(z), max(z), edge, turn)

    def slab(self, part, mat, a, b, x0, x1, h0, h1, shrink=.4, edge=.1, mid_z=10.0):
        """A plate lying on a slanted face that runs from a to b (y, z), both ways away from the gun's middle."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array((-d[1], d[0]))
        mid = (a + b) / 2
        if n @ (mid - np.array((0, mid_z))) < 0:
            n = -n
        a, b = a + d * shrink, b - d * shrink
        return self.across(part, mat, [tuple(a + n * h0), tuple(b + n * h0), tuple(b + n * h1), tuple(a + n * h1)], x0, x1, edge=edge)

    def bar(self, part, mat, p, q, w, x0, x1, edge=.1):
        """A strip from p to q (y, z), w wide."""
        p, q = np.array(p, float), np.array(q, float)
        d = (q - p) / np.linalg.norm(q - p)
        n = np.array((-d[1], d[0])) * w / 2
        return self.across(part, mat, [tuple(p + n), tuple(q + n), tuple(q - n), tuple(p - n)], x0, x1, edge=edge)

    # ---- round things
    def cyl(self, part, mat, a, b, r, n=20, edge=.08):
        return self.rod(part, mat, a, b, r, n, edge)

    def turned(self, part, mat, prof, at=(0, 0, 0), axis=(1, 0, 0), n=32, edge=.08):
        return self.lathe(part, mat, prof, at, axis, n, edge)

    def tube(self, part, mat, outer, inner, at, n=40, edge=.1):
        """A turned piece with a turned hole, both [(along x, radius)]."""
        return self.cut(self.turned(part, mat, outer, at, n=n, edge=edge), self.tool(self.turned, inner, at, n=n))

    def bolt(self, part, at, axis, r, deep=.32, seed=True):
        """A hexagon head on a washer, dished in the middle."""
        if seed:
            self.screws.append((part, np.array(at, float), np.array(axis, float)))
        self.lathe(part, "dark", [(-.1, r * 1.2), (deep * .3, r * 1.2), (deep * .36, r * 1.1)], at, axis, 14, .02)
        return self.lathe(part, "steel", [(0, r * .86), (deep * .9, r * .86), (deep, r * .74), (deep, r * .42), (deep * .55, r * .36), (deep * .55, 0)], at, axis, 6, .02)

    def rivet(self, part, at, axis, r=.28, mat="steel"):
        return self.lathe(part, mat, [(-.05, r), (r * .3, r * .92), (r * .6, r * .55), (r * .68, 0)], at, axis, 8, 0)

    def hose(self, part, mat, path, r, n=10, steps=6, ribs=None, per=5, smooth_path=True):
        """A tube along path. ribs = (how many, how deep)."""
        P = np.array(path, float)
        if smooth_path:
            Q, line = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]), []
            for i in range(1, len(Q) - 2):
                a, b, c, d = Q[i - 1:i + 3]
                for t in np.linspace(0, 1, steps, endpoint=False):
                    line.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            P = np.array(line + [P[-1]])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if ribs:
            s = np.linspace(0, run[-1], ribs[0] * per + 1)
            P, run = np.stack([np.interp(s, run, P[:, k]) for k in range(3)], 1), s
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (0, 1, 0))
        th, rings = np.arange(n) * 2 * math.pi / n, []
        for k in range(len(P)):
            u = u - T[k] * (u @ T[k])
            u /= np.linalg.norm(u)
            w = np.cross(T[k], u)
            q = r + ribs[1] * (abs(math.sin(math.pi * ribs[0] * run[k] / run[-1])) ** .5 - .5) if ribs else r
            rings.append(P[k] + q * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * w))
        fs = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(len(P) - 1) for j in range(n)]
        fs += [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]
        return self.add(part, mat, self._mesh(np.concatenate(rings), fs), 0)

    def weld(self, part, outline, x, r=.3, pitch=.52, mat="rl_brown"):
        """A bead of weld round a closed outline (y, z) at x: small lumps that lean on each other."""
        P = np.array(list(outline) + [outline[0]], float)
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        rnd, vs, fs = np.random.default_rng(5), [], []
        m, rows = 6, ((-1, 0), (-.55, .82), (.25, 1), (1, 0))
        for s in np.arange(0, run[-1], pitch):
            y, z = (np.interp(s, run, P[:, k]) for k in (0, 1))
            y2, z2 = (np.interp((s + .1) % run[-1], run, P[:, k]) for k in (0, 1))
            d = np.array((0, y2 - y, z2 - z))
            d /= max(np.linalg.norm(d), 1e-6)
            o, k0 = np.cross(d, (1, 0, 0)), len(vs)
            c, q = np.array((x + rnd.normal(0, .03), y, z)), r * rnd.uniform(.85, 1.12)
            for a, w in rows:
                for j in range(m if w else 1):
                    t = 2 * math.pi * j / m
                    vs.append(c + d * a * pitch * .72 + q * w * (np.array((1.45, 0, 0)) * math.cos(t) + o * math.sin(t)))
            for j in range(m):
                i, j2 = k0 + 1 + j, k0 + 1 + (j + 1) % m
                fs += [(k0, j2, i), (i, j2, j2 + m, i + m), (i + m, j2 + m, k0 + 1 + 2 * m)]
        return self.add(part, mat, self._mesh(vs, fs), 0)

    # ---- stencils: thin white solids standing a hair off the paint
    def words(self, part, s, at, side, wide, high, deep=.05, mat="white"):
        """Letters on the gun's side (side -1 right, 1 left), reading the right way from there; the middle at (x, y, z). Their box is
        stretched to wide x high, whatever the font thinks a letter's size is."""
        import bmesh
        letters = self.bpy.data.curves.new("words " + s, "FONT")
        letters.body, letters.font = s, self.font
        letters.extrude, letters.resolution_u, letters.offset = .5, 2, .018
        holder = self.bpy.data.objects.new(letters.name, letters)
        bm = bmesh.new()
        bm.from_mesh(holder.to_mesh())
        box = [(min(q), max(q)) for q in zip(*(v.co for v in bm.verts))]
        spot = lambda co: [(c - (lo + hi) / 2) / (hi - lo) for c, (lo, hi) in zip(co, box)]
        points = []
        for v in bm.verts:
            u, h, out = spot(v.co)
            points.append((at[0] - side * u * wide, at[1] + side * out * 2 * deep, at[2] + h * high))
        faces = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
        holder.to_mesh_clear()
        self.bpy.data.objects.remove(holder)
        self.bpy.data.curves.remove(letters)
        return self.add(part, mat, self._mesh(points, faces), 0)

    def mark(self, part, pts, y, side, deep=.05, mat="white"):
        return self.side(part, mat, pts, y - deep, y + deep, edge=0)

    def warning(self, part, x, z, y, side, w, h, line=.22):
        """The hazard triangle with a burst inside."""
        tri = [(x - w / 2, z), (x + w / 2, z), (x, z + h)]
        c = (x, z + h * .36)
        k = 1 - line * 3.2 / h
        ob = self.mark(part, tri, y, side)
        self.cut(ob, self.tool(self.side, [(c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k) for p in tri], y - 1, y + 1))
        r = h * .23
        star = []
        for i in range(20):
            a, q = math.pi * i / 10, r if i % 2 == 0 else r * .42
            star.append((c[0] + q * math.sin(a), c[1] + q * math.cos(a)))
        self.mark(part, star, y, side)

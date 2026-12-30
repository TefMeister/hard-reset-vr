"""What comes off the RL-77C or moves on it: magazine and its dock, volley drum and its cradle, pull handle and its track, laser
designator and its shoe. Each is built round the point its own node turns or slides about, so the old animations fit."""
import math

import numpy as np

import rl77_muzzles
from rl77_shop import D, G, octa, rect

APART = 100.0                                                   # pieces of one group stand this far from each other while they are painted


# ------------------------------------------------------------------------------------------------ magazine and dock
LIGHTS = {-1: (1.1, 2.0, (-2.8, .1, 2.9, 5.7)), 1: (-.4, 1.75, (-2.9, 0, 2.8, 5.3))}        # where Tefa's amber lights sit, each side


def magazine(s):
    P = "mag"
    Y0, Y1 = -8.3, 7.2
    face = {-1: Y0, 1: Y1}
    oct_ = lambda x, y0, y1, c: [(-x, y0 + c), (-x + c, y0), (x - c, y0), (x, y0 + c), (x, y1 - c), (x - c, y1), (-x + c, y1), (-x, y1 - c)]
    body = s.flat(P, G, oct_(7.0, Y0, Y1, 1.5), -8.4, 9.0, edge=.26)
    for q, (x, w, zs) in LIGHTS.items():
        f = face[q]
        for z in zs:
            s.cut(body, s.tool(s.cube, (x - w, x + w), (f - q * .82, f + q * 2), (z - .85, z + .85)))
            fr = s.side(P, D, rect(x - w - .4, x + w + .4, z - 1.2, z + 1.2), f - q * .1, f + q * .22, edge=.07, corner=.5)
            s.cut(fr, s.tool(s.side, rect(x - w, x + w, z - .85, z + .85), f - 3, f + 3, corner=.3))
        for k, z in enumerate(zs):
            s.words(P, "0%d" % (k + 1), (x + q * -3.35, f + q * .02, z), q, 1.55, 1.2)
        o = -1 if q < 0 else 1
        slot = (-4.4, -2.1) if q < 0 else (2.1, 4.4)
        s.side(P, D, rect(*slot, -4.0, 6.8), f - q * .1, f + q * .28, edge=.1, corner=.4)
        s.side(P, G, rect(slot[0] + .5, slot[1] - .5, -3.4, 6.2), f, f + q * .42, edge=.08, corner=.3)
        s.side(P, G, rect(-4.6, 4.9, -7.7, -4.6), f - q * .1, f + q * .3, edge=.12, corner=.35)
        for k in range(5):
            x0 = -3.55 + 1.4 * k
            a = [(x0, -7.25), (x0 + .85, -7.25), (x0 + 2.2, -5.05), (x0 + 1.35, -5.05)]
            s.mark(P, a if q < 0 else [(.3 - u, v) for u, v in a], f + q * .31, q)
        for u in (-4.2, 4.5):
            s.rivet(P, (u, f + q * .3, -4.95), (0, q, 0), .2)
        for u in (-5.6, 5.6):                                   # the corner strips
            s.cube(P, D, (u - .35, u + .35), (f - q * .1, f + q * .2), (-7.3, 7.2), .08)
    s.flat(P, G, oct_(7.7, -9.1, 8.0, 1.7), 7.3, 9.9, edge=.3)
    s.flat(P, D, oct_(6.5, -7.6, 6.5, 1.4), 9.7, 10.5, edge=.2)
    foot = [(-9.1, -7.4), (8.0, -7.4), (8.0, -8.8), (5.2, -10.9), (-6.3, -10.9), (-9.1, -8.8)]
    s.across(P, G, foot, -7.7, 7.7, edge=.32)
    wrap = [(-9.35, -7.2), (8.25, -7.2), (8.25, -8.9), (5.3, -11.15), (-6.4, -11.15), (-9.35, -8.9)]
    for q in (-1, 1):
        s.across(P, D, wrap, q * 4.4 - .8, q * 4.4 + .8, edge=.16)
        s.cube(P, D, (q * 4.4 - .8, q * 4.4 + .8), (-9.35, 8.25), (7.0, 10.15), .16)
        for y, n in ((-9.35, -1), (8.25, 1)):
            s.bolt(P, (q * 4.4, y, 8.5), (0, n, 0), .42, .2)
            s.bolt(P, (q * 4.4, y, -8.1), (0, n, 0), .36, .18)
            s.cube(P, D, (q * 6.2, q * 7.9), (y - n * 2.4, y - n * .02), (-9.0, -7.25), .16)
            s.cube(P, D, (q * 6.2, q * 7.9), (y - n * 2.4, y - n * .02), (7.2, 9.2), .16)
        # the spine at either end: what the dock's guides ran on
        s.cube(P, D, (q * 6.8, q * 9.0), (-3.2, 2.2), (4.4, 7.0), .26)
        s.bolt(P, (q * 9.0, -.5, 5.7), (q, 0, 0), 1.0, .38)
        s.cube(P, G, (q * 6.8, q * 8.1), (-2.4, 1.4), (-3.4, 4.6), .16)
        s.cube(P, D, (q * 7.9, q * 8.4), (-1.3, .3), (-2.4, 3.6), .12)
        s.cube(P, D, (q * 6.8, q * 8.7), (-2.9, 1.9), (-4.6, -3.2), .2)
        s.cube(P, D, (q * 6.8, q * 9.1), (-3.2, 2.2), (-7.3, -4.8), .28)
        s.bolt(P, (q * 9.1, -.5, -6.05), (q, 0, 0), .9, .36)
    # the mouth: two lips and the top round lying between them
    for y in (-2.7, 1.6):
        s.cube(P, "steel", (-5.6, 5.6), (y - .35, y + .35), (10.3, 11.3), .14)
    s.cube(P, "ink", (-5.4, 5.4), (-2.6, 1.5), (10.4, 10.56), 0)
    s.turned(P, "rl_brown", [(-4.8, 0), (-4.8, 1.0), (-4.4, 1.15), (2.4, 1.15), (2.4, 0)], (0, -.55, 10.35), n=24)
    s.turned(P, "steel", [(2.3, 0), (2.3, 1.18), (2.8, 1.18), (3.9, .85), (4.8, .35), (5.0, 0)], (0, -.55, 10.35), n=24)


def dock(s):
    P = "dock"
    oct_ = lambda x, y, c: [(-x, -y + c), (-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c)]
    ring = s.flat(P, G, oct_(9.7, 10.8, 1.5), 9.3, 12.4, edge=.28)
    s.cut(ring, s.tool(s.flat, [(-8.05, -9.65), (8.05, -9.65), (8.05, 8.55), (-8.05, 8.55)], 5, 14))
    s.cube(P, D, (-8.8, 8.8), (-9.7, 9.7), (12.1, 14.0), .2)
    for q in (-1, 1):
        s.side(P, D, [(-7.4, 9.9), (7.4, 9.9), (8.0, 10.5), (8.0, 11.3), (7.4, 11.9), (-7.4, 11.9), (-8.0, 11.3), (-8.0, 10.5)], q * 10.7, q * 11.1, edge=.14)
        for x in (-5.8, 0, 5.8):
            s.bolt(P, (x, q * 11.1, 10.9), (0, q, 0), .7, .34)
        s.bolt(P, (q * 9.7, -6.6, 10.9), (q, 0, 0), .5, .26)
        s.bolt(P, (q * 9.7, 6.6, 10.9), (q, 0, 0), .5, .26)
    s.cube(P, D, (9.5, 10.3), (-3.0, 3.0), (9.7, 11.9), .2)                                                         # the catch at the front
    s.cyl(P, "steel", (10.5, -2.6, 11.2), (10.5, 2.6, 11.2), .42, 14)
    s.cube(P, "steel", (10.3, 10.75), (-1.6, 1.6), (9.0, 11.2), .12)


# ------------------------------------------------------------------------------------------------ drum and cradle
def drum(s):
    P = "drum"
    Yax = (0, 1, 0)
    around = lambda r, a: (r * math.cos(a), r * math.sin(a))
    s.turned(P, G, [(-6.95, 7.2), (-6.4, 8.1), (6.4, 8.1), (6.95, 7.2)], axis=Yax, n=48)
    for q in (-1, 1):
        s.turned(P, G, [(q * 3.6, 8.5), (q * 3.8, 9.05), (q * 6.1, 9.05), (q * 6.4, 8.6)], axis=Yax, n=48, edge=.1)
        s.turned(P, D, [(q * 6.2, 8.55), (q * 7.35, 7.95), (q * 7.5, 7.7), (q * 7.5, 7.15), (q * 6.7, 6.95)], axis=Yax, n=48, edge=.06)
        s.turned(P, D, [(q * 6.8, 3.1), (q * 7.3, 3.1), (q * 7.5, 2.8), (q * 7.5, 2.45), (q * 8.2, 2.35), (q * 8.4, 2.1), (q * 8.4, 0)], axis=Yax, n=32)
        s.turned(P, "steel", [(q * 8.3, 1.5), (q * 8.5, 1.4), (q * 8.5, .8), (q * 8.35, .7), (q * 8.35, 0)], axis=Yax, n=24, edge=.04)
        for k in range(6):
            a = math.pi / 3 * k + .3
            x, z = around(2.72, a)
            s.cube(P, "steel", (x - .32, x + .32), (q * 7.2, q * 8.0), (z - .32, z + .32), .08, ((0, 1, 0), -math.degrees(a)))
        for k in range(12):                                     # armour segments round each rim, a rivet between them
            a = 2 * math.pi * k / 12
            x, z = around(9.05, a)
            s.cube(P, G if k % 3 else D, (x - .22, x + .22), (q * 4.05, q * 5.95), (z - 1.75, z + 1.75), .1, ((0, 1, 0), -math.degrees(a)))
            a += math.pi / 12
            x, z = around(9.03, a)
            s.rivet(P, (x, q * 5.0, z), (math.cos(a), 0, math.sin(a)), .26)
        for k in range(4):                                      # which way it turns: four double arrows
            a0, a1 = (math.radians(v + 90 * k) for v in (14, 76))
            h = math.radians(9)
            t = np.linspace(a0 + h, a1 - h, 9)
            pts = [around(5.75, a) for a in t] + [around(6.15, a1 - h), around(5.5, a1), around(4.85, a1 - h)] + [around(5.25, a) for a in t[::-1]]
            pts += [around(4.85, a0 + h), around(5.5, a0), around(6.15, a0 + h)]
            s.mark(P, pts, q * 6.97, q)
            x, z = around(5.5, math.pi / 2 * k)
            if k % 2:
                s.mark(P, [(x - .45, z), (x, z - .6), (x + .45, z), (x, z + .6)], q * 6.97, q)
            else:
                s.bolt(P, (x, q * 6.95, z), (0, q, 0), .45, .22, seed=False)
                x, z = around(4.1, math.pi / 2 * k)
                s.bolt(P, (x, q * 6.95, z), (0, q, 0), .32, .18, seed=False)
    for k in range(10):                                         # the cell doors round its middle
        a = 2 * math.pi * k / 10
        x, z = around(8.7, a)
        turn = ((0, 1, 0), -math.degrees(a))
        s.cube(P, D, (x - .95, x + .95), (-2.6, 2.6), (z - 1.05, z + 1.05), .22, turn)
        x, z = around(9.62, a)
        s.cube(P, G, (x - .1, x + .1), (-1.9, 1.9), (z - .55, z + .55), .06, turn)
        a += math.pi / 10
        x, z = around(8.15, a)
        s.cube(P, G, (x - .3, x + .3), (-2.9, 2.9), (z - .6, z + .6), .12, turn=((0, 1, 0), -math.degrees(a)))


def cradle(s):
    """Stands still: the drum's hanger was part of the turning drum before, and went round through its own mount."""
    P = "cradle"
    s.cube(P, G, (-5.0, 5.0), (-3.4, 10.0), (10.15, 12.0), .26)
    s.cube(P, D, (-5.6, 5.6), (-2.4, 6.0), (11.0, 12.2), .2)
    s.side(P, G, [(-2.7, 11.6), (2.7, 11.6), (2.3, 1.2), (1.8, -1.4), (.7, -2.4), (-.7, -2.4), (-1.8, -1.4), (-2.3, 1.2)], 8.75, 10.0, edge=.24, corner=[0, 0, .8, .8, .6, .6, .8, .8])
    s.side(P, D, [(-1.3, 9.6), (1.3, 9.6), (1.1, 3.2), (-1.1, 3.2)], 9.9, 10.3, edge=.12, corner=.4)
    s.turned(P, "steel", [(8.5, 1.5), (10.2, 1.5), (10.45, 1.3), (10.45, 0)], axis=(0, 1, 0), n=28)
    s.bolt(P, (0, 10.45, 0), (0, 1, 0), .8, .34)
    for x in (-4.2, 4.2):
        s.bolt(P, (x, -3.4, 11.1), (0, -1, 0), .55, .28)
        s.bolt(P, (x, 10.0, 11.1), (0, 1, 0), .55, .28)
    s.cyl(P, "steel", (-6.0, -1.8, 11.4), (-6.0, 5.4, 11.4), .55, 16)
    for y in (-1.2, 4.0):
        s.cube(P, D, (-6.7, -5.2), (y, y + .8), (10.6, 12.1), .2)


# ------------------------------------------------------------------------------------------------ pull handle and track
def handle(s):
    P = "handle"
    Yg, Zg = .92, -7.2
    for q in (-1, 1):
        s.turned(P, D, [(-1.08, 1.3), (-.9, 1.5), (.9, 1.5), (1.08, 1.3)], (q * 7.4, 0, 0), n=28)
        s.hose(P, G, [(q * 7.4, .1, -.6), (q * 7.4, .42, -3.2), (q * 7.35, .74, -5.4), (q * 6.75, .9, -6.85), (q * 5.4, Yg, Zg)], .95, 16, 6)
        s.turned(P, "steel", [(q * 4.9, 1.85), (q * 5.05, 2.05), (q * 5.8, 2.05), (q * 6.0, 1.8)], (0, Yg, Zg), n=28)
        s.bolt(P, (q * 7.4, 1.5, 0), (0, 1, 0), .38, .16, seed=False)
    s.turned(P, "rubber", [(-5, 1.68), (5, 1.68)], (0, Yg, Zg), n=28, edge=0)
    for way in (-1, 1):                                         # the cross-cut grip, as real strands
        for k in range(12):
            t = np.linspace(0, 1, 15)
            a = 2 * math.pi * k / 12 + way * t * math.radians(230)
            s.hose(P, "rubber", np.c_[-4.95 + 9.9 * t, Yg + 1.72 * np.cos(a), Zg + 1.72 * np.sin(a)], .13, 4, smooth_path=False)


def axle(s, P):
    """The carriage one end of the handle swings in. It slides with the handle and does not swing."""
    ear = [(-1.75, -1.5), (.3, -1.35), (1.15, -.75), (1.4, 0), (1.15, .75), (.3, 1.35), (-1.75, 1.5)]
    for q in (-1, 1):
        s.across(P, G, ear, q * 1.2, q * 1.8, edge=.14)
        s.turned(P, "steel", [(q * 1.7, .8), (q * 2.0, .8), (q * 2.12, .6), (q * 2.12, 0)], n=6, edge=.05)
    s.cyl(P, "steel", (-1.75, 0, 0), (1.75, 0, 0), .55, 16)
    s.cube(P, D, (-1.8, 1.8), (-1.98, -1.6), (-1.62, 1.62), .1)


def track(s):
    P = "track"
    X0, X1 = -13.9, 14.4
    s.cube(P, "dark", (X0, X1), (-.52, -.27), (-2.9, 2.9), .06)
    for q in (-1, 1):
        s.cube(P, G, (X0, X1), (-.5, .75), (q * 2.0, q * 2.9), .16)
        s.cube(P, "steel", (X0 + .5, X1 - .5), (.55, .9), (q * 1.72, q * 2.35), .08)
        x = X0 if q < 0 else X1
        s.cube(P, D, (x, x - q * .75), (-.5, 1.0), (-2.9, 2.9), .18)
        for x in (-12.2, -4.2, 4.6, 12.7):
            s.bolt(P, (x, .75, q * 2.62), (0, 1, 0), .3, .16)


# ------------------------------------------------------------------------------------------------ laser designator and shoe
def designator(s):
    P = "desig"
    s.across(P, G, octa(5.2, -4.6, 6.9, 2.4, 2.4), -21.0, -18.2, edge=.32)
    s.across(P, D, octa(5.45, -2.0, 4.3, .8, .8), -20.3, -18.9, edge=.18)
    s.turned(P, D, [(-21.4, 0), (-21.4, 1.9), (-21.1, 2.1), (-21.1, 3.0), (-21.4, 3.2), (-21.4, 3.8), (-20.9, 4.0), (-20.9, 0)], (0, 0, 1.2), n=32)
    s.turned(P, "dark", [(-18.4, 3.2), (-5.5, 3.2)], (0, 0, 1.2), n=32)
    for k in range(9):
        x = -17.4 + 1.3 * k
        s.turned(P, "steel", [(x, 3.55), (x + .35, 3.55)], (0, 0, 1.2), n=28, edge=.05)
    for x in (-15.8, -9.6):
        s.across(P, G, octa(4.7, -3.4, 5.9, 2.0, 2.0), x - .85, x + .85, edge=.2)
        for q in (-1, 1):
            s.bolt(P, (x, q * 4.7, 3.0), (0, q, 0), .4, .2)
            s.cube(P, D, (x - .5, x + .5), (q * 1.4, q * 2.5), (5.7, 6.4), .12)
    s.cube(P, G, (-18.4, -5.6), (-.7, .7), (5.4, 6.3), .16)
    for q in (-1, 1):
        for z in (-2.6, 5.0):
            s.cyl(P, "steel", (-18.4, q * 3.7, z), (-5.6, q * 3.7, z), .5, 12)
        s.hose(P, "steel", [(-18.4, q * 4.75, 1.2), (-5.8, q * 4.75, 1.2)], .62, 12, ribs=(30, .16), smooth_path=False)
    s.across(P, G, octa(5.3, -4.4, 6.7, 2.3, 2.3), -6.0, -2.5, edge=.28)
    s.across(P, D, octa(5.95, -4.8, 7.3, 2.5, 2.5), -2.6, -.1, edge=.28)
    s.across(P, G, octa(5.5, -4.5, 6.8, 2.3, 2.4), -.3, 15.8, edge=.26)
    s.across(P, D, octa(5.75, -4.0, 6.3, 2.2, 2.2), 15.5, 16.3, edge=.18)
    s.across(P, D, octa(5.0, -3.8, 6.2, 2.0, 2.0), 16.2, 17.3, edge=.2)
    s.across(P, G, octa(4.6, -3.3, 5.8, 1.9, 1.9), 17.1, 19.3, edge=.28)
    eye = (0, 0, 1.5)
    s.turned(P, D, [(19.0, 0), (19.0, 3.1), (20.3, 3.1), (21.2, 2.7), (21.2, 2.05), (20.0, 1.8), (20.0, 0)], eye, n=36, edge=.06)
    rim = s.turned(P, "steel", [(20.95, 0), (20.95, 2.78), (21.15, 2.78), (21.3, 2.62), (21.3, 0)], eye, n=36, edge=.04)
    s.cut(rim, s.tool(s.turned, [(18, 2.08), (24, 2.08)], eye, n=36))           # a turned ring is closed with a lid at both ends: the hole is cut
    s.turned(P, "rl_lens", [(19.9, 1.82), (20.35, 1.6), (20.65, .9), (20.72, 0)], eye, n=28, edge=0)
    for y, z in ((-2.6, 4.9), (0, 5.1), (2.6, 4.9), (-2.6, -2.2), (2.6, -2.2), (-3.75, 1.5), (3.75, 1.5)):
        s.bolt(P, (19.28, y, z), (1, 0, 0), .42, .24, seed=False)
    s.cube(P, D, (.4, 14.8), (-1.2, 1.2), (6.6, 7.15), .16)
    s.cube(P, G, (.2, 4.4), (-1.6, 1.6), (6.9, 7.36), .14)
    s.bolt(P, (1.6, 0, 7.36), (0, 0, 1), .4, .14)
    for q in (-1, 1):
        for x in (5.3, 10.4):
            s.cube(P, D, (x, x + 2.7), (q * 1.6, q * 3.3), (6.6, 7.2), .16)
            s.slab(P, D, (q * 5.5, 4.4), (q * 3.1, 6.8), x, x + 2.7, 0, .45, .5, .14, mid_z=1.2)
        s.ring(P, "steel", (2.1, q * 2.4, 6.8), (0, 0, 1), .95, .2, 14, 8, (0, 360))
        for z in (5.0 - 1.2, .8, -1.6):
            s.bolt(P, (-1.35, q * 5.95, z), (0, q, 0), .4, .22)
        plate = [(1.7, -1.5), (15.1, -1.5), (15.1, 3.9), (1.7, 3.9)]
        s.side(P, G, plate, q * 5.4, q * 5.72, edge=.12, corner=.9)
        for x in (.9, 15.0):
            for z in (-1.0, 3.4):
                s.cube(P, D, (x - .7, x + .7), (q * 5.4, q * 5.9), (z - .6, z + .6), .14)
                s.bolt(P, (x, q * 5.9, z), (0, q, 0), .34, .18)
        at = (lambda x: x) if q < 0 else (lambda x: 16.4 - x)
        y = q * 5.74
        s.warning(P, at(4.2), -.55, y, q, 3.6, 3.15, .24)
        s.words(P, "LASER", (at(8.25), y, 2.45), q, 3.7, 1.05)
        s.words(P, "DESIGNATOR", (at(9.95), y, 1.05), q, 7.1, 1.05)
        a, b = sorted((at(6.4), at(11.4)))
        s.mark(P, rect(a, b, -.55, -.1), y, q)
        for x in (11.8, 12.6):
            s.mark(P, [(at(x), -.55), (at(x + .45), -.55), (at(x + .8), -.1), (at(x + .35), -.1)], y, q)
        for x0, x1 in ((-13.0, -7.0), (9.2, 15.9)):             # the feet, square on the gun now: they stood on its right half only
            s.side(P, D, [(x0, -5.4), (x0 + .7, -6.1), (x1 - .7, -6.1), (x1, -5.4), (x1, -3.6), (x1 - .8, -2.8), (x0 + .8, -2.8), (x0, -3.6)], q * 1.2, q * 4.7, edge=.24)
            c = (x0 + x1) / 2
            s.side(P, G, rect(c - 1.9, c + 1.9, -5.5, -3.4), q * 4.6, q * 4.95, edge=.12, corner=.5)
            s.bolt(P, (c, q * 4.95, -4.45), (0, q, 0), .62, .3)
            for d in (-1.25, 1.25):
                s.rivet(P, (c + d, q * 4.95, -4.45), (0, q, 0), .24)
    s.cube(P, D, (-5.6, -3.4), (-5.9, -5.0), (1.2, 3.5), .2)                                                        # the cable down its right side
    s.bolt(P, (-4.5, -5.9, 2.9), (0, -1, 0), .34, .18)
    s.hose(P, "rubber", [(-4.5, -5.6, 1.9), (-4.9, -6.35, 1.0), (-5.1, -6.5, -1.2), (-4.5, -6.4, -3.3), (-2.6, -6.2, -4.3), (1.5, -6.0, -4.55), (6, -5.6, -4.6), (9.8, -5.0, -4.6)],
           .55, 10, 6, ribs=(44, .14), per=4)
    for x, y in ((-.4, -6.13), (6.2, -5.58)):
        s.cyl(P, "steel", (x, y, -4.55), (x + 1.3, y + .1, -4.58), .8, 14)


def shoe(s):
    P = "shoe"
    s.cube(P, D, (-13.2, 13.2), (-3.7, 3.7), (.9, 1.75), .18)
    for q in (-1, 1):
        s.side(P, G, [(-13.2, .7), (13.2, .7), (13.2, 1.6), (12.6, 2.1), (-12.6, 2.1), (-13.2, 1.6)], q * 3.5, q * 4.4, edge=.16)
        for x in (-11.8, 0, 11.8):
            s.bolt(P, (x, q * 4.4, 1.35), (0, q, 0), .4, .2)
    for k in range(9):
        s.cube(P, "steel", (-12.4 + 3 * k, -11.6 + 3 * k), (-3.3, 3.3), (1.7, 2.05), .1)


# part: (its node in the file, where that node is in the frame the part is modelled in, how it is built)
GROUPS = {
    "mag": [("mag", "Magazine_4R_Box", (0, 0, 0), magazine), ("dock", "Magazine_Bottom_Dock_Roof", (0, 0, 12.8), dock)],
    "drum": [("drum", "Upgrade_03_Volley_Drum", (0, 0, 0), drum), ("cradle", "Drum_Cradle_Inboard_Post", (0, 9.2, 5.6), cradle)],
    "handle": [("handle", "Upgrade_02_Rack_Hinge", (0, 0, 0), handle), ("axle_a", "Handle_Cosmetic_Axle", (0, 0, 0), lambda s: axle(s, "axle_a")),
               ("axle_b", "Handle_Cosmetic_Axle.001", (0, 0, 0), lambda s: axle(s, "axle_b")), ("track", "Handle_Track_Plate", (0, 0, 0), track)],
    "desig": [("desig", "Upgrade_01_Guidance_Designator", (0, 0, 0), designator), ("shoe", "Designator_Mounting_Shoe", (0, 0, 0), shoe)],
    "muzzle": rl77_muzzles.GROUP,
}


def build(s, group):
    for k, (_, _, _, make) in enumerate(GROUPS[group]):
        first = len(s.items)
        n = len(s.screws)
        make(s)
        s.place(first, (0, APART * k, 0))
        s.screws[n:] = [(p, at + (0, APART * k, 0), ax) for p, at, ax in s.screws[n:]]

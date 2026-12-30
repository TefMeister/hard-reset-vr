"""The two mouths of the RL-77C (Tefa 2026-12-30): one plain hole on the starting gun, one big hole when the round drum is on and four
rockets go in one shot. Each is a piece of its own with its bore, on a node of its own, so the game shows one or the other."""
import math

from rl77_shop import D, G, octa

Z = 10.0                                                        # the middle of the bore; the rockets of Tefa's movements leave at 9.7
AX = (0, 0, Z)
HOME = (46, 0, Z)                                               # where both nodes stand


def out(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), Z + r * math.sin(a)


def rails(s, part, rows, lift, wide=.8):
    """Four rails along the bore that hold a rocket straight: rows [(x, radius of the bore there)]."""
    for k in range(4):
        a = math.radians(45 + 90 * k)
        c, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        quad = lambda r: [(c[0] * q + n[0] * w, Z + c[1] * q + n[1] * w) for q, w in ((r - lift, -wide / 2), (r + .25, -wide / 2), (r + .25, wide / 2), (r - lift, wide / 2))]
        s.loft(part, "steel", [(x, quad(r)) for x, r in rows], .06)


def flange(s, part, plate, hole, bolts):
    s.cut(s.across(part, G, plate, 45.9, 47.7, edge=.26), s.tool(s.turned, [(44, hole), (50, hole)], AX, n=40))
    for y, z in bolts:
        for q in (-1, 1):
            for up in (-1, 1):
                s.bolt(part, (47.7, q * y, Z + up * z), (1, 0, 0), .5, .28, seed=False)


def single(s):
    P, bore = "single", [(15.3, 3.5), (52.0, 3.5), (54.4, 4.5)]
    s.tube(P, "dark", [(15, 4.5), (40, 4.5), (40.2, 6.0), (46.4, 6.0)], bore, AX)
    s.turned(P, "ink", [(15.2, 3.45), (15.5, 3.45)], AX, n=40, edge=0)
    flange(s, P, octa(8.9, 3.4, 16.6, (3.9, 3.6), (3.9, 3.6)), 4.2, ((7.6, 1.6), (5.5, 4.5)))
    s.tube(P, D, [(46.4, 5.5), (50.6, 5.5)], bore, AX)
    s.tube(P, G, [(50.1, 6.0), (50.4, 6.3), (52.6, 6.3), (53.0, 6.0)], bore, AX)
    s.tube(P, "steel", [(52.8, 5.5), (53.5, 5.5), (53.8, 5.2)], bore, AX, edge=.06)
    for k in range(4):                                          # ribs from the plate to the ring
        s.bar(P, G, out(5.2, 45 + 90 * k), out(6.25, 45 + 90 * k), 1.5, 47.5, 50.3, .14)
    for k in range(8):                                          # vents in the ring
        s.bar(P, "ink", out(6.0, 22.5 + 45 * k), out(6.33, 22.5 + 45 * k), 1.3, 51.1, 51.9, 0)
    rails(s, P, [(16, 3.5), (51.4, 3.5)], .45)


def volley(s):
    P, bore = "volley", [(15.3, 4.1), (40.0, 4.1), (53.0, 7.3), (56.5, 8.3)]
    s.tube(P, "dark", [(15, 4.5), (40, 4.5), (40.2, 6.1), (46.6, 6.1)], bore, AX, n=48)
    s.turned(P, "ink", [(15.2, 4.05), (15.5, 4.05)], AX, n=48, edge=0)
    flange(s, P, octa(9.7, 2.6, 17.4, (3.9, 3.6), (3.9, 3.6)), 6.4, ((8.7, 1.8), (6.3, 5.3)))
    s.tube(P, G, [(46.2, 7.05), (48.0, 7.05), (48.4, 7.4), (52.6, 8.6)], bore, AX, n=48, edge=.12)
    s.tube(P, D, [(52.2, 8.9), (52.5, 9.2), (54.6, 9.2), (55.1, 8.8)], bore, AX, n=48, edge=.12)
    s.tube(P, "steel", [(54.9, 8.6), (55.4, 8.6), (55.7, 8.35)], bore, AX, n=48, edge=.05)
    for k in range(8):
        s.bar(P, D, out(6.9, 45 * k), out(8.75, 45 * k), 1.25, 47.6, 52.5, .16)
        y, z = out(9.2, 22.5 + 45 * k)
        a = math.radians(22.5 + 45 * k)
        s.bolt(P, (53.55, y, z), (0, math.cos(a), math.sin(a)), .55, .28, seed=False)
    rails(s, P, [(16, 4.1), (40, 4.1), (53.4, 7.41)], .5, 1.0)


GROUP = [("single", "Muzzle_Single", HOME, single), ("volley", "Muzzle_Volley", HOME, volley)]

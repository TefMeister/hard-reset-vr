"""python rl77_paint.py <folder> <group> [size]: what this piece has been through, by Forge2's painter (forge2/patina.py), then its
pictures in the form a model file wants: <group>_colour.png, _normal.png, _rm.png (roughness, metal) and _glow.png where it shines."""
import json
import os
import sys

sys.path[:0] = [os.environ.get("FORGE2", "D:/Forge2"), os.environ.get("FORGE2_LOCAL", "D:/forge2-local")]
import numpy as np                                      # noqa: E402
from PIL import Image                                   # noqa: E402
from scipy import ndimage as nd                         # noqa: E402
from forge2 import patina, smooth                       # noqa: E402

COATS = {"rl_brown": ((.108, .061, .049), .34, .46, (.110, .108, .104), .60, .30), "rl_dark": ((.031, .033, .032), .40, .50, (.110, .112, .110), .60, .22),
         "rl_lens": ((.30, .018, .004), .30, .86, (.30, .02, .005), .02, .05)}
UNDER = .36                                             # what shows under chips and scratches: only slightly lighter, never bright lines (Tefa)
ORANGE, RED, SOOT, METAL = (1.12, .94, .84), (.66, .50, .47), .90, .45         # the brown plates' patches (times their coat), see copper()
EYE = (0, 1.5, 1.82)                                     # the designator's lens: its middle (y, z) and how wide
COMMON = dict(chips=.06, dents=50, fine=380, cuts=50, gouges=10, rusty=-.17, wear=1.25, bright=1.5, relief=1.5)
LIVES = {
    "chassis": dict(touch=[((-30, 0, -9), (6, 5, 9), .9), ((33, 0, -8), (6, 5, 9), .8), ((-22, 0, -3), (4, 3, 4), .8)], oil=[((-17, 0, 3), (6, 6, 3), .4)],
                    soot=[((47, 0, 10), (4, 11, 9), .5)], rust=[((44, 0, 3), (10, 12, 4), .5), ((-3, 0, 5), (14, 12, 2.5), .45), ((-46, 0, -8), (4, 4, 3), .5)],
                    worst=((44, 0, 10), (10, 14, 12))),
    "muzzle": dict(touch=[], oil=[], soot=[((54, 0, 10), (5, 9, 9), 1.0), ((55, 100, 10), (6, 11, 11), 1.0)], rust=[((47, 0, 5), (3, 10, 3), .4), ((47, 100, 5), (3, 10, 3), .4)],
                   worst=((53, 0, 10), (4, 9, 9))),
    "mag": dict(touch=[((0, -.5, -10), (9, 10, 3), .7)], oil=[((0, -.5, 10.5), (7, 5, 1.6), .7)], soot=[], rust=[((0, -.5, -9.6), (9, 11, 2), .5)],
                worst=((0, 0, -9), (10, 12, 4))),
    "drum": dict(touch=[], oil=[((0, 0, 0), (3, 10, 3), .5)], soot=[], rust=[((0, 0, -9), (8, 9, 3), .45)], worst=((0, 0, -9), (10, 10, 5))),
    "handle": dict(touch=[((0, .9, -7.2), (7, 4, 4), .8)], oil=[((0, 0, 0), (10, 2, 2), .5), ((0, 300, 0), (15, 2, 3), .45)], soot=[], rust=[], worst=((0, 0, -4), (9, 3, 5))),
    "desig": dict(touch=[], oil=[], soot=[], rust=[((-12, 0, -4), (9, 6, 3), .35)], worst=((0, 0, 7), (20, 5, 3))),
}


try:
    import forge2_fast                                  # noqa: F401  this PC only: the same numbers, four times sooner (its own words say why it is not in here)
except ImportError:
    pass


def copper(raw, keys, base):
    """The brown of the game's own bullet gun: not one brown but orange and dark red ones in patches, with soot smudged over, on metal
    that keeps its colour where it shines (a plain paint goes pale under a lamp)."""
    on = raw["on"]
    brown = (raw["mat"] == keys.index("rl_brown"))[on]
    n = patina.Noise(raw["at"][on].reshape(-1, 3), 77)
    sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    patch, smudge, fine = n(.22, 3), n(.13, 4, .6), n(2.6, 2)
    k = sm(.36, .64, patch)[:, None]
    tint = np.array(ORANGE) * k + np.array(RED) * (1 - k)
    soot = (SOOT * sm(.45, .60, smudge + .16 * (fine - .5)))[:, None]
    tint = tint * (1 - soot) + np.array((.27, .32, .36)) * soot
    tint = tint * (1 - .28 * sm(.60, .74, fine))[:, None]
    to = nd.distance_transform_edt(~on, return_distances=False, return_indices=True)

    def spread(a, plain):                               # over the brown only, and past every edge of the cut up picture
        im = np.zeros(on.shape + a.shape[1:], np.float32) + plain
        im[on] = np.where(brown[:, None], a, plain)
        return im[to[0], to[1]]
    c = (np.asarray(Image.open(base + "_colour.png").convert("RGB")) / 255.0).astype(np.float32)
    lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * spread(tint, 1.0)
    c = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-9) ** (1 / 2.4) - .055)
    Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)).save(base + "_colour.png")
    rm = np.asarray(Image.open(base + "_rm.png").convert("RGB")).astype(np.float32) / 255
    b = spread(np.ones((brown.size, 1)), 0.0)[..., 0]
    dirty = spread(soot, 0.0)[..., 0]
    rm[..., 1] = rm[..., 1] * (1 - b) + b * np.clip(rm[..., 1] + .06 + .22 * dirty, 0, 1)
    rm[..., 2] = np.maximum(rm[..., 2] * (1 - b), b * METAL * (1 - .7 * dirty))
    Image.fromarray((np.clip(rm, 0, 1) * 255 + .5).astype(np.uint8)).save(base + "_rm.png")


def main():
    folder, group = sys.argv[1:3]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else None
    base = os.path.join(folder, group)
    info = json.load(open(base + ".json"))
    smooth.MATS.update(COATS)
    patina.PAINTED = patina.PAINTED + ("rl_brown", "rl_dark")
    plain = patina.metal

    def metal(L, touch, wear=1.0):                      # clean steel where it is steel; a duller one under the paint
        steel, *rest = plain(L, touch, wear)
        return (steel * UNDER, *rest)
    patina.metal = metal
    life = dict(COMMON, heat=[], blood=[], **LIVES[group])
    flank = [q for _, q, n in info["screws"] if abs(n[1]) > .5]
    life["seeds"] = [tuple(q) for i, q in enumerate(flank) if (i * 7) % 10 < 4][:16]
    raw = dict(np.load(base + "_raw.npz"))
    # Where two materials meet the measuring mixes their numbers, and the number in between is a third one (a lamp, a glow): such a dot
    # takes the material of the nearest dot that has one this group is made of.
    keys = [str(k) for k in raw["keys"]]
    m, alike = np.where(raw["on"], raw["mat"], -1), np.zeros(raw["mat"].shape, np.int8)
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        same = m == np.roll(m, (dy, dx), (0, 1))
        alike += same
        alike += np.roll(same, (-dy, -dx), (0, 1))
    good = raw["on"] & np.isin(m, [keys.index(k) for k in info["mats"]]) & (alike > 2)
    to = nd.distance_transform_edt(~good, return_distances=False, return_indices=True)
    print("PAINT", group, "%d dots on a seam put right" % (raw["on"] & ~good).sum())
    raw["mat"] = np.where(raw["on"], raw["mat"][to[0], to[1]], raw["mat"])
    L = patina.paint(raw, life, base + ".png", size=size, say=lambda *_: None)
    fx = np.asarray(Image.open(base + "_fx.png").convert("RGB")).astype(np.float32) / 255
    n = np.asarray(Image.open(base + "_n.png").convert("RGB")).astype(np.float32) / 255
    xy = n[..., :2] * 2 - 1
    z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1), 0, 1))
    Image.fromarray((np.dstack([n[..., :2], z * .5 + .5]) * 255 + .5).astype(np.uint8)).save(base + "_normal.png")
    rough = np.clip(1.02 - .78 * fx[..., 1], .22, .98)
    metal_ = np.clip((fx[..., 0] - .34) / .3, 0, 1) * .85
    Image.fromarray((np.dstack([np.ones_like(rough), rough, metal_]) * 255 + .5).astype(np.uint8)).save(base + "_rm.png")
    os.replace(base + ".png", base + "_colour.png")
    copper(raw, keys, base)
    if "rl_lens" in info["mats"]:                       # red glass: the painter only knows its own materials, so this one is put on afterwards
        on = raw["on"]
        to = nd.distance_transform_edt(~on, return_distances=False, return_indices=True)
        lens = (raw["mat"] == keys.index("rl_lens"))[to[0], to[1]]
        out = np.hypot(raw["at"][..., 1] - EYE[0], raw["at"][..., 2] - EYE[1])[to[0], to[1]]
        deep = np.clip(1.15 - .75 * out / EYE[2], .25, 1)[..., None]              # darker to the rim, as a curved glass is
        for name, value in (("colour", np.array((214, 44, 16)) * deep), ("rm", np.array((255, 30, 0)) * np.ones_like(deep)), ("normal", np.array((128, 128, 255)) * np.ones_like(deep))):
            im = np.asarray(Image.open(base + "_%s.png" % name).convert("RGB")).copy()
            im[lens] = value[lens]
            Image.fromarray(im).save(base + "_%s.png" % name)
    if {"glow", "lamp"} & set(info["mats"]):
        c = np.asarray(Image.open(base + "_colour.png").convert("RGB")) * (fx[..., 2:] > .5)
        Image.fromarray(c.astype(np.uint8)).save(base + "_glow.png")
    print("PAINT", group, L.size, "%.0f dots a cm" % (1 / L.px))


main()

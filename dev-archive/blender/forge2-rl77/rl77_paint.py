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

COATS = {"rl_green": ((.0118, .0168, .0152), .36, .50, (.085, .092, .088), .60, .20), "rl_dark": ((.0066, .0082, .0080), .38, .50, (.075, .080, .078), .65, .22),
         "rl_lens": ((.30, .018, .004), .30, .86, (.30, .02, .005), .02, .05)}
UNDER = .36                                             # what shows under chips and scratches: only slightly lighter, never bright lines (Tefa)
COMMON = dict(chips=.06, dents=50, fine=380, cuts=50, gouges=10, rusty=-.17, wear=1.25, bright=2.1, relief=1.5)
LIVES = {
    "chassis": dict(touch=[((-30, 0, -9), (6, 5, 9), .9), ((33, 0, -8), (6, 5, 9), .8), ((-22, 0, -3), (4, 3, 4), .8)], oil=[((-17, 0, 3), (6, 6, 3), .4)],
                    soot=[((50, 0, 10.5), (6, 11, 9), .75)], rust=[((44, 0, 3), (10, 12, 4), .5), ((-3, 0, 5), (14, 12, 2.5), .45), ((-46, 0, -8), (4, 4, 3), .5)],
                    worst=((44, 0, 10), (10, 14, 12))),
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


def main():
    folder, group = sys.argv[1:3]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else None
    base = os.path.join(folder, group)
    info = json.load(open(base + ".json"))
    smooth.MATS.update(COATS)
    patina.PAINTED = patina.PAINTED + ("rl_green", "rl_dark")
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
    good = raw["on"] & np.isin(raw["mat"], [keys.index(m) for m in info["mats"]])
    to = nd.distance_transform_edt(~good, return_distances=False, return_indices=True)
    print("PAINT", group, "%d dots on a seam had a material that is not there" % (raw["on"] & ~good).sum())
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
    if {"glow", "lamp"} & set(info["mats"]):
        c = np.asarray(Image.open(base + "_colour.png").convert("RGB")) * (fx[..., 2:] > .5)
        Image.fromarray(c.astype(np.uint8)).save(base + "_glow.png")
    print("PAINT", group, L.size, "%.0f dots a cm" % (1 / L.px))


main()

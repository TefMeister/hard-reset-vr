"""blender -b --factory-startup --python rl77_make.py -- <out folder> <group> <picture size> <light samples>
Builds one group of the launcher (chassis, mag, drum, handle, desig), unwraps it and measures its surface for the painter.
Writes <group>.npz (the pieces), <group>_raw.npz (what the painter reads) and <group>.json (bolts, for rust)."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                                                          # noqa: E402
import numpy as np                                                                  # noqa: E402
import rl77_addons                                                                  # noqa: E402
import rl77_chassis                                                                 # noqa: E402
from rl77_shop import Rig                                                           # noqa: E402


def gpu():
    """The factory start knows no graphics card: switch it on, or the measuring runs on the processor."""
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    return any(d.use for d in p.devices)


def main():
    out, group, size, samples = sys.argv[sys.argv.index("--") + 1:][:4]
    os.makedirs(out, exist_ok=True)
    t = time.time()
    s = Rig()
    rl77_chassis.build(s) if group == "chassis" else rl77_addons.build(s, group)
    print("RL built", group, len(s.items), "solids %.0f s" % (time.time() - t), flush=True)
    if gpu():
        s.sc.render.engine = "CYCLES"
        s.sc.cycles.device = "GPU"
    base = os.path.join(out, group)
    parts = s.finish(None, size=int(size), samples=int(samples), maps="worn", keep=base + "_raw.npz")
    save = {}
    for p, (v, n, uv, f) in parts.items():
        save.update({p + "_v": v, p + "_n": n, p + "_uv": uv, p + "_t": f})
        print("RL part %-8s %6d points %6d triangles" % (p, len(v), len(f)))
    np.savez(base + ".npz", **save)
    json.dump({"mats": sorted({it[1] for it in s.items}), "screws": [[p, list(map(float, q)), list(map(float, n))] for p, q, n in s.screws]}, open(base + ".json", "w"))
    print("RL done %s %.0f s" % (group, time.time() - t))


main()

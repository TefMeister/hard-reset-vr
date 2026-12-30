"""python rl77_into_glb.py <Tefa's launcher.glb> <folder with the groups> <out.glb> [no-drum]
Puts the rebuilt pieces into a copy of the launcher file. Every node, every place, every animation is copied number for number; only
the shapes and pictures change. The amber lights, the rockets in flight and the laser pulse stay Meshy's own."""
import json
import os
import struct
import sys

import numpy as np

SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
NODES = {                       # part: (node, that node's place in the frame the part was modelled in, shift the part was painted at)
    "chassis": {"chassis": ("Chassis_BoltedStock", (0, 0, 0), 0), "trigger": ("Trigger", (-22.2, 0, -.6), 0)},
    "mag": {"mag": ("Magazine_4R_Box", (0, 0, 0), 0), "dock": ("Magazine_Bottom_Dock_Roof", (0, 0, 12.8), 100)},
    "drum": {"drum": ("Upgrade_03_Volley_Drum", (0, 0, 0), 0), "cradle": ("Drum_Cradle_Inboard_Post", (0, 9.2, 5.6), 100)},
    "handle": {"handle": ("Upgrade_02_Rack_Hinge", (0, 0, 0), 0), "axle_a": ("Handle_Cosmetic_Axle", (0, 0, 0), 100),
               "axle_b": ("Handle_Cosmetic_Axle.001", (0, 0, 0), 200), "track": ("Handle_Track_Plate", (0, 0, 0), 300)},
    "muzzle": {"single": ("Muzzle_Single", (46, 0, 10), 0), "volley": ("Muzzle_Volley", (46, 0, 10), 100)},
    "desig": {"desig": ("Upgrade_01_Guidance_Designator", (0, 0, 0), 0), "shoe": ("Designator_Mounting_Shoe", (0, 0, 0), 100)},
}
NEW = ("Trigger", "Muzzle_Single", "Muzzle_Volley")             # nodes Tefa's file does not have; they hang on Recoil_Root
OFF = [1e-4] * 3                                                # not shown: made tiny, the way the file hides its own rockets
KEEP = ("Amber_", "Window_", "Payload_", "Pulse_")              # these meshes stay as they are


def spin(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def main():
    src, folder, out = sys.argv[1:4]
    drum = "no-drum" not in sys.argv[4:]
    with open(src, "rb") as f:
        f.read(12)
        d = json.loads(f.read(struct.unpack("<II", f.read(8))[0]))
        old = f.read(struct.unpack("<II", f.read(8))[0])
    new = {k: v for k, v in d.items() if k in ("asset", "scene", "scenes", "nodes", "extensionsUsed", "extensionsRequired", "samplers")}
    new["asset"] = dict(d["asset"], generator="RL-77C rebuilt in parts")
    new.setdefault("samplers", []).append({"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497})
    plain_sampler = len(new["samplers"]) - 1
    blob, views, accs, images, textures, mats, meshes = bytearray(), [], [], [], [], [], []

    def view(raw, target=None):
        while len(blob) % 4:
            blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(raw), **({"target": target} if target else {})))
        blob.extend(raw)
        return len(views) - 1

    done = {}

    def carry(i):                                               # an accessor out of the old file, untouched
        if i not in done:
            a = dict(d["accessors"][i])
            v = d["bufferViews"][a["bufferView"]]
            item = np.dtype(KIND[a["componentType"]]).itemsize * SIZE[a["type"]]
            step, o = v.get("byteStride", item), v.get("byteOffset", 0) + a.pop("byteOffset", 0)
            raw = b"".join(old[o + k * step:o + k * step + item] for k in range(a["count"])) if step != item else old[o:o + item * a["count"]]
            a["bufferView"] = view(raw, v.get("target"))
            accs.append(a)
            done[i] = len(accs) - 1
        return done[i]

    def array(a, kind, target, box=False):
        a = np.ascontiguousarray(a)
        c = {"f": 5126, "u": 5125}[a.dtype.kind]
        accs.append(dict(bufferView=view(a.tobytes(), target), componentType=c, count=len(a), type=kind,
                         **({"min": a.min(0).tolist(), "max": a.max(0).tolist()} if box else {})))
        return len(accs) - 1

    def picture(name):
        images.append({"name": name, "mimeType": "image/png", "bufferView": view(open(os.path.join(folder, name + ".png"), "rb").read())})
        textures.append({"source": len(images) - 1, "sampler": plain_sampler})
        return {"index": len(textures) - 1}

    byname = {n["name"]: n for n in new["nodes"]}
    # ---- what stays
    keptm = {}
    for n in new["nodes"]:
        if "mesh" not in n:
            continue
        i = n.pop("mesh")
        if not n["name"].startswith(KEEP):
            continue
        m = json.loads(json.dumps(d["meshes"][i]))
        for p in m["primitives"]:
            p["attributes"] = {k: carry(a) for k, a in p["attributes"].items()}
            p["indices"] = carry(p["indices"])
            k = p["material"]
            if k not in keptm:
                keptm[k] = len(mats)
                mt = d["materials"][k]
                assert "Texture" not in json.dumps(mt), mt["name"]                # none of these carries a picture
                mats.append(mt)
            p["material"] = keptm[k]
        meshes.append(m)
        n["mesh"] = len(meshes) - 1
    # ---- pieces that get a node of their own
    for group in NODES.values():
        for name, place, _ in group.values():
            if name in NEW:
                new["nodes"].append({"name": name, "translation": [place[0] / 100, place[2] / 100, -place[1] / 100]})
                byname["Recoil_Root"]["children"].append(len(new["nodes"]) - 1)
                byname[name] = new["nodes"][-1]
    # ---- what is new
    total = 0
    for group, parts in NODES.items():
        z = np.load(os.path.join(folder, group + ".npz"))
        rm = picture(group + "_rm")
        mt = {"name": "RL77 " + group, "pbrMetallicRoughness": {"baseColorTexture": picture(group + "_colour"), "metallicRoughnessTexture": rm},
              "normalTexture": picture(group + "_normal")}
        if os.path.exists(os.path.join(folder, group + "_glow.png")):
            mt.update(emissiveTexture=picture(group + "_glow"), emissiveFactor=[1, 1, 1])
        mats.append(mt)
        for part, (node, at, shift) in parts.items():
            n = byname[node]
            assert "mesh" not in n and "scale" not in n and "matrix" not in n, node
            R = spin(n.get("rotation", (0, 0, 0, 1)))                                # a node that is turned itself: the shape is turned back first
            v = z[part + "_v"] - np.array(at, float) - (0, shift, 0)
            turn = lambda a: (np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1) @ R).astype("<f4")
            nr = turn(z[part + "_n"])
            nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
            t = z[part + "_t"].astype("<u4")
            total += len(t)
            meshes.append({"name": "RL77_" + part, "primitives": [{"attributes": {
                "POSITION": array(turn(v) / np.float32(100), "VEC3", 34962, True), "NORMAL": array(nr, "VEC3", 34962),
                "TEXCOORD_0": array(z[part + "_uv"].astype("<f4"), "VEC2", 34962)}, "indices": array(t.ravel(), "SCALAR", 34963), "material": len(mats) - 1}]})
            n["mesh"] = len(meshes) - 1
            print("  %-8s -> %-32s %6d triangles" % (part, node, len(t)))
    # ---- the drum and the big mouth belong together; without the drum the gun has its single hole
    byname["Muzzle_Single" if drum else "Muzzle_Volley"]["scale"] = OFF
    if not drum:
        byname["Mount_Upgrade_Drum"]["scale"] = OFF
    # ---- the movements
    new["animations"] = [dict(a, samplers=[dict(s, input=carry(s["input"]), output=carry(s["output"])) for s in a["samplers"]]) for a in d.get("animations", [])]
    new.update(meshes=meshes, materials=mats, images=images, textures=textures, accessors=accs, bufferViews=views)
    while len(blob) % 4:
        blob.append(0)
    new["buffers"] = [{"byteLength": len(blob)}]
    js = json.dumps(new, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(out, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)))
        f.write(struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print("GLB", os.path.basename(out), total, "new triangles, %.1f MB," % ((28 + len(js) + len(blob)) / 1e6), len(new["animations"]), "animations")


main()

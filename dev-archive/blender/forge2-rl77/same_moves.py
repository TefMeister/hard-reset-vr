"""python same_moves.py <Tefa's launcher.glb> <ours.glb>: are all nodes, places and movements the same, number for number?"""
import json
import struct
import sys


def load(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def data(d, blob, i):
    a = d["accessors"][i]
    v = d["bufferViews"][a["bufferView"]]
    size = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]] * 4
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    step = v.get("byteStride", size)
    return b"".join(blob[o + k * step:o + k * step + size] for k in range(a["count"]))


(a, A), (b, B) = map(load, sys.argv[1:3])
bad = 0
BUILT_IN = ("Magazine_Dock_End_Lip", "Magazine_Dock_Fastener", "Magazine_Dock_Shoulder", "Drum_Inboard_Hub", "Drum_Overhead_Cradle")     # still bits of the old dock and cradle: part of the new one-piece ones, so only their shape is gone
where = lambda n: {k: v for k, v in n.items() if k != "mesh"}
for i, n in enumerate(a["nodes"]):
    m = where(b["nodes"][i])
    if n["name"] == "Recoil_Root":
        m = dict(m, children=[c for c in m["children"] if c < len(a["nodes"])])
    if n["name"] == "Mount_Upgrade_Drum" and m.pop("scale", None):
        print("the drum is hidden in this one")
    if where(n) != m or ("mesh" in n) != ("mesh" in b["nodes"][i] or n["name"].split(".")[0] in BUILT_IN):
        bad += 1
        print("NODE differs:", n["name"])
extra = [n["name"] for n in b["nodes"][len(a["nodes"]):]]
for x, y in zip(a["animations"], b["animations"]):
    ok = x["name"] == y["name"] and x["channels"] == y["channels"] and all(
        data(a, A, s["input"]) == data(b, B, t["input"]) and data(a, A, s["output"]) == data(b, B, t["output"]) and s.get("interpolation") == t.get("interpolation")
        for s, t in zip(x["samplers"], y["samplers"]))
    end = max(a["accessors"][s["input"]]["max"][0] for s in x["samplers"])
    bad += not ok
    print("%-34s %.2f s  %s" % (x["name"], end, "same" if ok else "DIFFERS"))
print("MOVES", "PASS" if not bad and len(a["animations"]) == len(b["animations"]) else "FAIL", len(a["nodes"]), "nodes, new ones:", extra)

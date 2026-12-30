"""blender -b --factory-startup --python studio_shot.py -- <model.glb> <out folder> <name> <view,view> [clip frame] [px] [hide a,b]
The same studio for any launcher file: views hero, back, left, top, muzzle, rear, mag. A clip and frame show it moving."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index("--") + 1:]
src, out, name, views = a[:4]
clip, frame = (a[4], int(a[5])) if len(a) > 5 and a[4] != "-" else (None, 0)
px = int(a[6]) if len(a) > 6 else 1500
hide = a[7].split(",") if len(a) > 7 else []
out = os.path.abspath(out)
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
rest = {o.name: o.matrix_basis.copy() for o in bpy.data.objects}
for o in bpy.data.objects:
    if not o.animation_data:
        continue
    ad = o.animation_data
    ad.action = None
    for t in ad.nla_tracks:
        t.mute = not (clip and t.name == clip)
        t.is_solo = False
sc.frame_set(frame)
for o in bpy.data.objects:
    if clip is None and o.name.startswith("Ammo_"):
        o.scale = (1, 1, 1)
    if clip is None and o.name.startswith(("Payload_FX", "Guidance_Pulse")):
        o.scale = (0, 0, 0)
    if any(o.name.startswith(h) for h in hide if h):
        for c in [o, *o.children_recursive]:
            c.hide_render = True
if os.environ.get("STUDIO_FIT"):                                # another model, any size: brought to this launcher's length and middle
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]
    lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max))
    k = 1 / max(hi - lo)
    root = bpy.data.objects.new("fit", None)
    sc.collection.objects.link(root)
    for o in [o for o in bpy.data.objects if o.parent is None and o is not root]:
        o.parent = root
    turn = Matrix.Rotation(math.radians(float(os.environ["STUDIO_FIT"])), 4, "Z")
    root.matrix_world = Matrix.Translation((0, 0, .03)) @ turn @ Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2)
VIEW = {"hero": ((.62, -1, .42), (0, 0, .03), 1.12), "back": ((-.75, 1, .45), (0, 0, .03), 1.12), "left": ((.5, 1, .22), (0, 0, .03), 1.12),
        "top": ((-.25, -.45, 1), (0, 0, .03), 1.12), "muzzle": ((1, -.42, .12), (.40, 0, .10), .42), "front": ((1, -.16, .07), (.50, 0, .10), .36), "side": ((.02, -1, .04), (.0, 0, .04), 1.12), "rear": ((-.6, -1, .3), (-.30, 0, .03), .52),
        "mag": ((.45, -1, .1), (-.03, 0, -.06), .46), "handle": ((.35, 1, .3), (.17, .1, .06), .46), "desig": ((.55, -1, .4), (.13, 0, .2), .56)}
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (.52, .56, .60, 1)
bg.inputs[1].default_value = .55
for at, size, e, c in (((.9, -1.5, 1.5), 1.0, 42, (1, .96, .9)), ((-1.4, -.9, .7), 1.2, 16, (.8, .9, 1)), ((-.6, 1.6, 1.3), 1.0, 40, (1, .95, .88)), ((1.5, 1.0, .5), .8, 16, (.8, .9, 1)), ((0, 0, 2.2), 1.5, 22, (1, 1, 1))):
    l = bpy.data.lights.new("l", "AREA")
    l.size, l.energy, l.color = size, e, c
    o = bpy.data.objects.new("l", l)
    o.matrix_world = Matrix.Translation(at) @ (Vector(at) - Vector((0, 0, .03))).to_track_quat("Z", "Y").to_matrix().to_4x4()
    sc.collection.objects.link(o)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 85
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for d in p.devices:
    d.use = d.type == "OPTIX"
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.exposure = .55
sc.render.resolution_x, sc.render.resolution_y = px, int(px * .62)
for v in views.split(","):
    d, at, wide = VIEW[v]
    d, at = Vector(d).normalized(), Vector(at)
    cam.matrix_world = Matrix.Translation(at + d * wide * 85 / 36 * 1.04) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    sc.render.filepath = os.path.join(out, "%s_%s.png" % (name, v))
    bpy.ops.render.render(write_still=True)
print("STUDIO", name, views)

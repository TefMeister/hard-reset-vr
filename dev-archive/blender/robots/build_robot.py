"""Hard Reset's small robots (birds_bigger) out of the game's own files as GLBs: true size, named parts, textures, bones.
The output is THE GAME'S MODEL: it stays on this PC, never in a repo or a download.
blender -b --factory-startup -P build_robot.py -- <out folder> <robot name> [picture only: look]"""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hkx import Hkx
from parts import rhs

ROOT = os.environ.get("HR_ENEMIES", "D:/Hard Reset GLB/enemies")   # raw/ and textures/ live here, on the PC only
BASE = os.path.join(ROOT, "raw/data/characters/birds_bigger/birds_bigger")
args = sys.argv[sys.argv.index("--") + 1:]
out, robot = args[0], args[1]
# name: first vertex, vertices, first triangle, triangles, texture set (measured 2026-12-30; left/right named by bone)
P = {"saw_blade": (0, 402, 0, 432, "body"), "saw_support_left": (402, 48, 432, 60, "body"),
     "saw_support_right": (450, 48, 492, 60, "body"),
     "legs2_right": (598, 1893, 728, 2209, "legs"), "legs1_right": (3217, 1817, 3382, 2040, "legs"),
     "legs3_right": (5034, 1970, 5422, 2460, "legs"), "legs2_left": (7004, 1893, 7882, 2209, "legs"),
     "legs1_left": (9623, 1817, 10536, 2040, "legs"), "legs3_left": (11440, 1970, 12576, 2460, "legs"),
     "body_shell": (14151, 481, 15932, 689, "body"), "body_eye": (14632, 102, 16621, 92, "body"),
     "bomb_body": (15473, 2291, 18026, 2830, "body")}
SAW = ["body_shell", "body_eye", "saw_blade", "saw_support_left", "saw_support_right"]
ROBOTS = {"saw_robot_legs1": SAW + ["legs1_left", "legs1_right"], "saw_robot_legs2": SAW + ["legs2_left", "legs2_right"],
          "saw_robot_legs3": SAW + ["legs3_left", "legs3_right"], "bomb_robot": ["bomb_body", "legs1_left", "legs1_right"]}

bpy.ops.wm.read_factory_settings(use_empty=True)
r = rhs(BASE + ".rhs")
h = Hkx(BASE + ".hkx")


def image(name, colour):
    i = bpy.data.images.load(os.path.join(ROOT, "textures", name))
    i.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return i


def material(p):
    m = bpy.data.materials.new("robot_" + p)
    m.use_nodes = True
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(k, colour):
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = image("birds_%s_%s.png" % (p, k), colour)
        return n
    t.links.new(tex("colour", True).outputs[0], b.inputs["Base Color"])
    sep = t.nodes.new("ShaderNodeSeparateColor")
    t.links.new(tex("roughmetal", False).outputs[0], sep.inputs[0])
    t.links.new(sep.outputs[1], b.inputs["Roughness"])
    t.links.new(sep.outputs[2], b.inputs["Metallic"])
    nm = t.nodes.new("ShaderNodeNormalMap")
    t.links.new(tex("normal", False).outputs[0], nm.inputs["Color"])
    t.links.new(nm.outputs[0], b.inputs["Normal"])
    t.links.new(tex("glow", True).outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    return m


# --- bones: the game's rest pose ---
sk = h.of("hkaSkeleton")[0]
par = h.u("40h", h.ptr[sk + 4])
names, world = [], []
for i in range(40):
    names.append(h.s(h.ptr[h.ptr[sk + 12] + 4 * i]))
    x, y, z, _, qx, qy, qz, qw = h.u("8f", h.ptr[sk + 20] + 48 * i)
    from mathutils import Quaternion
    m = Matrix.Translation((x, y, z)) @ Quaternion((qw, qx, qy, qz)).to_matrix().to_4x4()
    world.append(m if par[i] < 0 else world[par[i]] @ m)
arm = bpy.data.objects.new(robot, bpy.data.armatures.new(robot))
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
eb = []
for i in range(40):
    b = arm.data.edit_bones.new(names[i])
    b.head, b.tail = (0, 0, 0), (0, 0.05, 0)
    b.matrix = world[i]
    if par[i] >= 0:
        b.parent = eb[par[i]]
    eb.append(b)
bpy.ops.object.mode_set(mode="OBJECT")

mats, tris = {}, 0
for n in ROBOTS[robot]:
    v0, nv, t0, nt, p = P[n]
    f = r["f"][t0:t0 + nt] - v0
    assert f.min() == 0 and f.max() == nv - 1, n
    me = bpy.data.meshes.new(n)
    me.from_pydata(r["pos"][v0:v0 + nv].tolist(), [], f.tolist())
    assert len(me.polygons) == nt, n
    uv = r["uv"][v0:v0 + nv]
    vi = np.array([l.vertex_index for l in me.loops])
    layer = me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.stack([uv[vi, 0], 1 - uv[vi, 1]], 1).ravel())
    nor = r["nor"][v0:v0 + nv, :3] / 127.5 - 1
    me.normals_split_custom_set_from_vertices((nor / np.linalg.norm(nor, axis=1)[:, None]).tolist())
    if p not in mats:
        mats[p] = material(p)
    me.materials.append(mats[p])
    o = bpy.data.objects.new(n, me)
    bpy.context.scene.collection.objects.link(o)
    w, j = r["w"][v0:v0 + nv] / 255.0, r["j"][v0:v0 + nv]
    for b in sorted(set(j[w > 0].tolist())):
        g = o.vertex_groups.new(name=names[b])
        for k in range(4):
            for a in np.nonzero((j[:, k] == b) & (w[:, k] > 0))[0]:
                g.add([int(a)], float(w[a, k]), "ADD")
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    tris += nt
print("BUILT", robot, "parts", len(ROBOTS[robot]), "triangles", tris)

if "look" not in args:
    os.makedirs(out, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, robot + ".glb"), export_format="GLB", export_animations=False,
                              export_skins=True, export_yup=True)

# --- one picture from the front corner, one from the side ---
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else sc.render.engine
sc.render.resolution_x = sc.render.resolution_y = 640
wd = bpy.data.worlds.new("w")
sc.world = wd
wd.use_nodes = True
bg = next((n for n in wd.node_tree.nodes if n.type == "BACKGROUND"), None)
if bg:
    bg.inputs[0].default_value = (0.35, 0.37, 0.42, 1)
for e, s in ((3.5, (50, 0, -35)), (1.5, (60, 0, 140))):
    l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    l.data.energy, l.rotation_euler = e, [math.radians(a) for a in s]
    sc.collection.objects.link(l)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 60
mid = Vector((0, -0.12, 0.65))
for nm, d in (("front", (0.75, -1.0, 0.25)), ("side", (1, 0, 0.05))):
    cam.location = mid + Vector(d).normalized() * 2.9
    cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(out, "look_%s_%s.png" % (robot, nm))
    bpy.ops.render.render(write_still=True)

"""The energy gun's glowing orb in all five modes (the bubble with the lightning + the shape inside it), alone and with
the coil cage that holds it, as GLBs for fitting a new frame around (Tefa 2026-12-29).

Every mode is taken out of the rip's camera frame into the GUN'S OWN space (x right, y muzzle, z up, metres) through the
lower body part (74292 x 1028, one bone, the same in all five), so the five orbs keep their true size and place against
one gun body and one frame can be modelled for all of them. One shared shift puts mode 1's bubble centre on the origin.
The output is THE GAME'S MODEL: it stays on this PC, never in a repo.
blender -b --factory-startup -P export_energy_orbs.py -- <rips> <out> [look]     (look = part-by-part pictures only)"""
import bpy, os, re, sys
import numpy as np
from mathutils import Matrix, Vector

rips, out = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out, exist_ok=True)
NAMES = {1: "plasma", 2: "shock", 3: "mortar", 4: "railgun", 5: "smartgun"}
BODY = (74292, 1028)
BUBBLE = 102648
CORES = {77376, 90156, 90336, 101244, 79248}
PRONGS = {9192: "front_prong_1", 10668: "front_prong_1_foot", 10812: "front_prong_2", 12288: "front_prong_2_foot",
          12432: "front_prong_3", 13908: "front_prong_3_foot", 14052: "front_prong_4", 15528: "front_prong_4_foot",
          29685: "back_prong_1", 31161: "back_prong_1_foot", 31305: "back_prong_2", 32781: "back_prong_2_foot",
          32925: "back_prong_3", 34401: "back_prong_3_foot", 34545: "back_prong_4", 36021: "back_prong_4_foot"}
RINGS = {15672: "front_ring", 36165: "back_ring"}
FRAME = {6624: "muzzle_inner_ring", 22368: "muzzle", 25251: "front_collar", 27579: "arm_1", 28275: "arm_2",
         29115: "arm_3", 48135: "back_cone", 74292: "lower_body"}


def read(m):
    """start -> dict(verts, uvs, faces, colour/emissive files) of one mode, in the gun's own space"""
    d = os.path.join(rips, "nrg%d" % m)
    info, first = {}, {}
    for l in open(os.path.join(d, "README.txt"), encoding="latin1"):
        k = re.match(r"draw (\d+): skinned, .*?(\d+) vertices, start (\d+), (\d+) prims", l)
        g = re.search(r"OBJ group (\S+):", l)
        if k and g:
            info[g.group(1)] = (int(k.group(1)), int(k.group(2)), int(k.group(3)), int(k.group(4)))
    maps, cur = {}, None
    for l in open(os.path.join(d, "gun.mtl")):
        if l.startswith("newmtl"):
            cur = maps.setdefault(l.split()[1], {})
        elif l.startswith("map_Kd"):
            cur["colour"] = os.path.join(d, l.split()[1])
        elif l.startswith("# normal"):
            cur["normal"] = os.path.join(d, l.split()[-1])
        elif l.startswith("# emissive"):
            cur["glow"] = os.path.join(d, l.split()[-1])
    V, T, parts, cur = [], [], {}, None
    for l in open(os.path.join(d, "gun.obj"), encoding="latin1"):
        if l.startswith("g "):
            n = l.split(None, 1)[1].strip()
            cur = parts.setdefault(n, []) if n in info else None
            first[n] = len(V)
        elif l.startswith("v "):
            V.append([float(t) for t in l.split()[1:4]])
        elif l.startswith("vt "):
            T.append([float(t) for t in l.split()[1:3]])
        elif l.startswith("f ") and cur is not None:
            cur.append([[int(x) if x else 0 for x in c.split("/")] for c in l.split()[1:4]])
    V, T = np.array(V), np.array(T)
    # model space -> camera frame, least squares over the lower body's own vertices
    n = next(n for n, i in info.items() if i[2:] == BODY)
    k, numv = info[n][:2]
    idx = np.frombuffer(open(os.path.join(d, "draw_%02d_indices.bin" % k), "rb").read(), "<u2").astype(int)
    vb = np.frombuffer(open(os.path.join(d, "draw_%02d_stream0.bin" % k), "rb").read(), np.uint8).reshape(-1, 32)
    used = sorted(set(i for i in idx if i < numv and i < len(vb)))
    raw = np.frombuffer(vb[used, 0:6].tobytes(), "<f2").reshape(-1, 3).astype(float)
    cam = V[first[n]:first[n] + len(used)]
    L = np.linalg.lstsq(np.c_[raw, np.ones(len(raw))], cam, rcond=None)[0]
    res = np.abs(np.c_[raw, np.ones(len(raw))] @ L - cam).max()
    print("nrg%d: lined up on %d vertices, worst gap %.6f m, scale %s, turned over %s"
          % (m, len(raw), res, np.round(np.linalg.norm(L[:3], axis=1), 4), np.linalg.det(L[:3]) < 0))
    assert res < 1e-3, "the lower body does not fit"
    G = (V - L[3]) @ np.linalg.inv(L[:3])
    P = {}
    for n, f in parts.items():
        if not maps["draw_%02d" % info[n][0]].get("colour") or info[n][2] == 0:
            continue                                   # the batched first-pass copies and the HUD dial
        ids = sorted({c[0] - 1 for t in f for c in t}); at = {v: i for i, v in enumerate(ids)}
        P[info[n][2]] = dict(v=G[ids], f=[[at[c[0] - 1] for c in t] for t in f],
                             uv=[[T[c[1] - 1] for c in t] for t in f], **maps["draw_%02d" % info[n][0]])
    return P


def bubble_picture():
    """the lightning picture with see-through between the bolts"""
    p = os.path.join(out, "bubble_lightning.png")
    src = bpy.data.images.load(P[1][BUBBLE]["glow"])
    a = np.array(src.pixels[:]).reshape(-1, 4)
    a[:, 3] = np.clip(a[:, :3].max(1) * 1.1, 0.10, 1.0)
    im = bpy.data.images.new("bubble", *src.size, alpha=True)
    im.pixels = a.ravel(); im.filepath_raw = p; im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im); bpy.data.images.remove(src)
    return p


def material(kind, part):
    mt = bpy.data.materials.new(kind)
    mt.use_nodes = True
    nt = mt.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def tex(path, data=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
        if data:
            t.image.colorspace_settings.name = "Non-Color"
        return t
    if kind == "bubble":
        t = tex(BUB)
        nt.links.new(t.outputs[0], b.inputs["Base Color"]); nt.links.new(t.outputs[1], b.inputs["Alpha"])
        nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
        b.inputs["Roughness"].default_value = 0.15
        mt.surface_render_method = "BLENDED"
        mt.use_backface_culling = True
    elif kind == "inside":
        t = tex(part["glow"])
        b.inputs["Base Color"].default_value = (0.01, 0.10, 0.35, 1)
        nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 3.0
    else:
        t = tex(part["colour"]); nt.links.new(t.outputs[0], b.inputs["Base Color"])
        b.inputs["Metallic"].default_value = 0.6; b.inputs["Roughness"].default_value = 0.5
    return mt


def build(name, part, mat, shift):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in part["v"] - shift], [], part["f"])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.array(part["uv"]).ravel())
    me.materials.append(mat); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    import bmesh                                       # weld the seams' double corners and point the faces outward
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return o


def export(path, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
    print("WROTE", os.path.basename(path), os.path.getsize(path) // 1024, "KB", len(objs), "parts")


bpy.ops.wm.read_factory_settings(use_empty=True)
P = {m: read(m) for m in NAMES}
BUB = bubble_picture()
b1 = P[1][BUBBLE]["v"]
shift = (b1.min(0) + b1.max(0)) / 2
S = {}
for m, nice in NAMES.items():
    tag = "%d_%s" % (m, nice)
    core = next(s for s in P[m] if s in CORES)
    S[m] = {"bubble": build(tag + "_bubble", P[m][BUBBLE], material("bubble", P[m][BUBBLE]), shift),
            "inside": build(tag + "_inside", P[m][core], material("inside", P[m][core]), shift)}
    metal = material("metal", P[m][74292])
    S[m]["cage"] = [build("%s_%s" % (tag, n), P[m][s], metal, shift) for s, n in {**RINGS, **PRONGS}.items()]
    S[m]["frame"] = [build("%s_%s" % (tag, n), P[m][s], metal, shift) for s, n in FRAME.items()]
    left = set(P[m]) - {BUBBLE, core} - set(RINGS) - set(PRONGS) - set(FRAME)
    v = P[m][BUBBLE]["v"] - shift; c = P[m][core]["v"] - shift
    print("%s: bubble %s cm, inside %s cm, bubble centre %s cm, parts not named %s" % (tag, np.round((v.max(0) - v.min(0)) * 100, 1),
          np.round((c.max(0) - c.min(0)) * 100, 1), np.round((v.max(0) + v.min(0)) * 50, 1), sorted(left)))
    export(os.path.join(out, "energy_orb_%s.glb" % tag), [S[m]["bubble"], S[m]["inside"]])
    export(os.path.join(out, "energy_orb_%s_with_coil_cage.glb" % tag), [S[m]["bubble"], S[m]["inside"]] + S[m]["cage"])

# ---- pictures: a row per kind (whole gun, orb + cage, orb alone), a column per mode ----
sc = bpy.context.scene
for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = e; break
    except TypeError:
        pass
sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.16, 0.16, 0.18, 1); bg.inputs[1].default_value = 1.0
for loc, e in (((1, -0.6, 1.2), 12), ((-1, 0.4, 0.8), 6), ((0.5, 1, -0.5), 4)):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = 1.0
    o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = Vector(loc)
    o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = "ORTHO"; cd.clip_start = 0.01
sc.render.resolution_x = sc.render.resolution_y = 420
tmp = os.path.join(out, "_tiles"); os.makedirs(tmp, exist_ok=True)
for row, (scale, dv, kinds) in enumerate([(0.75, (1, 0, 0), "bubble inside cage frame"), (0.42, (1, -0.45, 0.35), "bubble inside cage"),
                                          (0.32, (1, -0.45, 0.35), "bubble inside"), (0.32, (1, 0, 0), "inside")]):
    for m in NAMES:
        for mm in NAMES:
            for k, o in S[mm].items():
                for x in (o if isinstance(o, list) else [o]):
                    x.hide_render = mm != m or k not in kinds.split()
        d = Vector(dv).normalized(); t = Vector((0, 0, 0))
        cam.location = t + d * 2; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cd.ortho_scale = scale
        sc.render.filepath = os.path.join(tmp, "%d_%d.png" % (row, m)); bpy.ops.render.render(write_still=True)
A = np.concatenate([np.concatenate([np.array(bpy.data.images.load(os.path.join(tmp, "%d_%d.png" % (r, m))).pixels[:]).reshape(420, 420, 4)
                                    for m in NAMES], 1) for r in (3, 2, 1, 0)], 0)
im = bpy.data.images.new("sheet", A.shape[1], A.shape[0]); im.pixels = A.ravel()
im.filepath_raw = os.path.join(out, "all five energy orbs.png"); im.file_format = "PNG"; im.save()
print("WROTE the sheet")

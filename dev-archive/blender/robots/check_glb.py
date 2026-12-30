"""Reopens a robot .glb in an empty Blender: parts, triangles, size, textures, bones, and does a leg follow its bone."""
import bpy, sys
import numpy as np
from mathutils import Matrix
p = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=p)
ms = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature()]
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
def pts():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); r = {}
    for o in ms:
        e = o.evaluated_get(dg); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", a)
        r[o.name] = a.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation); e.to_mesh_clear()
    return r
a = pts(); al = np.concatenate(list(a.values()))
print("CHECK", p.split("/")[-1], "parts", {o.name: sum(len(f.vertices) - 2 for f in o.data.polygons) for o in ms})
print("CHECK size m", (al.max(0) - al.min(0)).round(3), "lowest", al[:, 2].min().round(3), "bones", len(arm.data.bones))
print("CHECK pictures", [(i.name, tuple(i.size)) for i in bpy.data.images if i.size[0]])
b = arm.pose.bones["l_thigh"]; b.matrix = Matrix.Translation((0, 0, 0.1)) @ b.matrix
c = pts(); print("CHECK moved by l_thigh +10 cm:", {k: float(np.linalg.norm(c[k] - a[k], axis=1).mean().round(3)) for k in a})

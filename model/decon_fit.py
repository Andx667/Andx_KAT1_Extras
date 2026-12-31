"""Does the equipment fit under the canvas and into the truck? Lists the parts outside of the canvas (and by how much) and those that cut into the truck. Run: blender -b model/decon.blend -P model/decon_fit.py"""
import bpy, os, re
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SOURCE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kat1_dev', 'model', 'kat1_7t.blend'))
with bpy.data.libraries.load(SOURCE) as (a, b): b.objects = [n for n in a.objects if re.match(r'Canvas', n)]
for o in b.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); D = bpy.context.evaluated_depsgraph_get(); load = [o for o in bpy.data.objects if o.get('part') == 'load']


def tree(objects):
    v, f, n = [], [], []
    for o in objects:
        e = o.evaluated_get(D); m = e.to_mesh(); k = len(v); v += [o.matrix_world @ q.co for q in m.vertices]; f += [tuple(k + i for i in p.vertices) for p in m.polygons]; n += [o.name] * len(m.polygons); e.to_mesh_clear()
    return BVHTree.FromPolygons(v, f), n


cloth, _ = tree(b.objects); out = defaultdict(float); near = {}
for o in load:
    for q in o.data.vertices:
        p = o.matrix_world @ q.co
        h = cloth.ray_cast(p, Vector((0, 0, 1)), 3)
        if h[0] is None: out[o.name] = max(out[o.name], p.z)
        elif h[3] < near.get(o.name, 9): near[o.name] = h[3]
print('FIT outside of the canvas (highest point):', {k: round(v, 2) for k, v in out.items()}); print('FIT closest below it:', [(k, round(v, 3)) for k, v in sorted(near.items(), key=lambda i: i[1])[:14]])
A, na = tree(load); T, nt = tree([o for o in bpy.data.objects if o.get('part') == 'truck' and o.type in ('MESH', 'CURVE') and not bpy.data.objects.get(o.name + '_Fine') and not o.name.startswith('Bench')]); C = defaultdict(int)
for i, j in A.overlap(T): C[(na[i], nt[j])] += 1
print('FIT cuts into the truck:', sorted(C.items(), key=lambda i: -i[1])[:25])

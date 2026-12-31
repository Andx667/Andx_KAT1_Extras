"""Lists which moving parts of the tipper touch something on their way, without what touches at rest. Run: blender -b model/tipper.blend -P model/tipper_contacts.py"""
import bpy, itertools, math
from collections import Counter
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
P = {o.name: o.location.copy() for o in bpy.data.objects if o.type == 'EMPTY'}; O = [o for o in bpy.data.objects if o.type == 'MESH' and not bpy.data.objects.get(o.name + '_Fine')]; GEO = {}
for o in O:
    q = o.get('part', 'truck'); v, f, n = GEO.setdefault(q, ([], [], [])); k = len(v); v += [o.matrix_world @ x.co for x in o.data.vertices]; f += [tuple(i + k for i in p.vertices) for p in o.data.polygons]; n += [o.name] * len(o.data.polygons)
turn = lambda c, a, ax: Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Translation(-c)


def places(rear=0, side=0, gate=0, board=0):
    """side: positive to the right. gate, board: angle against the bed"""
    M = turn(P['P_tip_rear'], rear, 'X') if rear else turn(P['P_tip_right' if side > 0 else 'P_tip_left'], side, 'Y'); R = {'truck': Matrix(), 'prop': Matrix(), 'bed': M, 'gate': M @ turn(P['P_gate_top'], -gate, 'X'), 'board_l': M @ turn(P['P_hinge_l'], -board if side <= 0 else 0, 'Y'), 'board_r': M @ turn(P['P_hinge_r'], board if side >= 0 else 0, 'Y')}
    foot = P['P_cylinder']; a = Vector((0, foot.y, 1.535)) - foot; b = M @ (a + foot) - foot; q = Matrix.Translation(foot) @ a.rotation_difference(b).to_matrix().to_4x4()
    for i in range(4): R[f'cyl_{i}'] = q @ Matrix.Translation(Vector((0, 0, (b.length - a.length) * i / 3)) - foot)
    return R, b.length - a.length


def touch(**k):
    R, grow = places(**k); T = {n: BVHTree.FromPolygons([R[n] @ x for x in v], f) for n, (v, f, _) in GEO.items()}; C = Counter()
    for a, b in itertools.combinations(T, 2):
        for i, j in T[a].overlap(T[b]): C[(GEO[a][2][i], GEO[b][2][j])] += 1
    return C, grow


rest, _ = touch(); print('REST', rest.most_common(25))
for k in [dict(rear=a, gate=a) for a in (3, 10, 25, 40, 50)] + [dict(side=s * a, board=max(180 - a, 90)) for s in (1, -1) for a in (3, 10, 20, 30, 35, 40)] + [dict(board=a) for a in (45, 90, 135, 180)] + [dict(gate=a) for a in (20, 50)]:
    C, grow = touch(**k); print('TOUCH', k, 'cylinder +%.2f' % grow, [(n, c) for n, c in C.most_common() if n not in rest][:12])

"""Lists which parts of the loading crane touch each other or the truck: folded, on the way up and while turning. What touches in the folded and in the zero position by construction (pins, sliding boxes) is left out.
Run: blender -b model/crane.blend -P model/crane_contacts.py -- [fold|lift|turn], nothing named: all"""
import bpy, itertools, os, sys
from collections import Counter
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; import crane_pose as J
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['fold', 'lift', 'turn']; D = bpy.context.evaluated_depsgraph_get(); GEO = {}
for o in bpy.data.objects:
    if o.type not in ('MESH', 'CURVE') or o.name.startswith(('Bench', 'Fuel')) or o.type == 'MESH' and bpy.data.objects.get(o.name + '_Fine'): continue
    q = o['part']; v, f, n = GEO.setdefault(q, ([], [], [])); e = o.evaluated_get(D); me = e.to_mesh(); k = len(v); v += [o.matrix_world @ x.co for x in me.vertices]; f += [tuple(i + k for i in p.vertices) for p in me.polygons]; n += [o.name] * len(me.polygons); e.to_mesh_clear()
TRUCK = BVHTree.FromPolygons(GEO['truck'][0], GEO['truck'][1]); JOINED = {frozenset(q) for q in (('barrel', 'rod'), ('rod', 'boom'), ('boom', 'ext_1'), ('ext_1', 'ext_2'), ('boom', 'ext_2'), ('fall', 'hook'), ('rope', 'boom'), ('rope', 'ext_1'), ('rope', 'ext_2'), ('fall', 'ext_2'), ('base', 'leg_l'), ('base', 'leg_r'), ('slew', 'base'), ('slew', 'barrel'))}; PINS = {'Pivot_Pin'}      # pins that sit in the parts they hold


def touch(R):
    T = {n: TRUCK if n == 'truck' else BVHTree.FromPolygons([R[n] @ x for x in v], f) for n, (v, f, _) in GEO.items()}; C = Counter()
    for a, b in itertools.combinations(T, 2):
        if frozenset((a, b)) in JOINED: continue
        for i, j in T[a].overlap(T[b]):
            if GEO[a][2][i] not in PINS and GEO[b][2][j] not in PINS: C[(f'{a}:{GEO[a][2][i]}', f'{b}:{GEO[b][2][j]}')] += 1
    return C


F = dict(J.FOLDED); STEPS = {'fold': [('folded', J.folded()), *[(f'seat {a}', J.pose(**{**F, 'seat': a, 'boom': b}, fall=.6)) for a, b in ((117, 0), (80, 20), (40, 20), (0, 20))]],
     'lift': [(f'boom {a}', J.pose(boom=a, slew=s, fall=.7)) for a, s in ((-23, 180), (-10, 60), (0, 0), (20, 0), (45, 0), (70, 0))] + [('out', J.pose(slew=70, boom=38, ext_1=1.26, ext_2=1.28, leg_l=.6, leg_r=.6))],
     'turn': [(f'turn {s}', J.pose(boom=20, slew=s, fall=.3)) for s in (-180, -135, -90, -45, 45, 90, 135)]}
still, _ = (lambda C: ({q: n for q, n in C.items() if q[0].startswith('truck') and q[1].startswith('base')}, C))(touch(J.folded())); print('STANDS IN THE TRUCK', sorted(still.items(), key=lambda q: -q[1])[:12])
for g in want:
    for n, R in STEPS[g]: C = Counter({q: k for q, k in touch(R).items() if q not in still}); print('TOUCH', n, len(C), [(a, b, k) for (a, b), k in C.most_common(10)])
print('CONTACTS DONE')

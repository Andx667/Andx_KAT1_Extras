"""Export of the loading crane for the game: a load for the bed of the KAT1 10 t with its outriggers, folded for the road. Every part hangs on a bone of its joint, turned with the part, so that a crane that works later turns and slides along plain axes; crane_pose.py has axes and limits, the manifest gets them under "crane".
Run after crane.py: blender -b --factory-startup model/crane.blend -P model/export_crane.py   -> export/crn_export.blend, bake that one next (-- crn)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_export import *
import crane_pose as J
K = 'CRN_'; SAME = {'Paint_Green': 'Plain', 'Boom_Steel': 'Dark_Steel', 'Seat': 'Pad', 'Button_Green': 'Kit_Green', 'Plate_Black': 'Gun_Black'}      # colours of the model that the game's list has under another name
plain = lambda n: re.sub(r'\.\d+$', '', n); PART = {n: O[n]['part'] for n in MESH}; REST = J.folded(); AT = J.points(); AT['base'] = V0 = Vector((0, 0, 0))
for n, me in MESH.items():
    me.transform(REST[PART[n]])
    for i, m in enumerate(list(me.materials)): me.materials[i] = material(SAME.get(plain(m.name), plain(m.name)) + '@CRN')

# ---- bones: name, parent, joint. The rest pose is the folded crane
TREE = [('base', None), ('leg_l', 'base'), ('leg_r', 'base'), ('slew', 'base'), ('barrel', 'slew'), ('rod', 'barrel'), ('seat', 'slew'), ('boom', 'slew'), ('ext_1', 'boom'), ('ext_2', 'ext_1'), ('rope', 'boom'), ('fall', 'ext_2'), ('hook', 'fall')]
def rest(n):
    m = REST[n].copy(); p = m @ AT[n]; q = m.to_3x3(); q = Matrix([v.normalized() for v in q.transposed()]).transposed(); return T(p) @ q.to_4x4()      # without the stretch of the ropes
BONE = {n: 'v_body' if n == 'base' else 'v_' + n for n, _ in TREE}
SKELETON = [('v_root', None, Matrix())] + [(BONE[n], BONE[p] if p else 'v_root', Matrix() if n == 'base' else rest(n)) for n, p in TREE]

# ---- colliders, in the zero position of the crane; those of the outriggers and the rack in the frame of the truck
W = lambda *r: tuple(tuple(v + J.PLACE[i] for v in q) for i, q in enumerate(r)); b0 = J.LOCAL['boom']; U = lambda x, u, w: W(x, (b0.y + u[0], b0.y + u[1]), (b0.z + w[0], b0.z + w[1]))
SOLID = {'Ring': ('base', W((-.36, .36), (-.36, .36), (.01, .13))), 'Under': ('base', ((-1.0, 1.0), (-2.80, -1.995), (1.255, 1.405))), 'Rack': ('base', ((.775, 1.14), (-2.795, -2.255), (1.14, 1.37))),
         **{f'Leg_{n}': ('base', (tuple(sorted((s * .98, s * 1.16))), (-2.19, -2.01), (.83, 1.45))) for s, n in ((-1, 'L'), (1, 'R'))},
         'Column': ('slew', W((-.218, .218), (-.415, .035), (.13, 1.25))), 'Shroud': ('slew', W((-.33, .33), (-.40, -.09), (.14, .90))), 'Bracket': ('slew', W((-.175, .175), (.03, .355), (.715, .80))), 'Steps': ('slew', W((-.45, -.22), (-.30, .05), (.58, 1.08))),
         'Boom': ('boom', U((-.135, .135), (.0, 2.33), (-.085, .355))), 'Winch': ('boom', U((-.137, .16), (.45, 1.02), (.355, .70))), 'Motor': ('boom', U((.16, .39), (.47, 1.08), (.24, .60))), 'Cover': ('boom', U((-.095, .095), (1.02, 1.69), (.355, .48))),
         'Tip': ('ext_2', U((-.09, .09), (2.33, 2.87), (-.04, .30))), 'Weight': ('hook', ((AT['hook'].x - .075, AT['hook'].x + .075), (AT['hook'].y - .075, AT['hook'].y + .075), (AT['hook'].z - .215, AT['hook'].z)))}
s0 = J.LOCAL['seat']; SOLID.update({'Platform': ('seat', W((s0.x - .33, s0.x + .12), (s0.y - .26, s0.y + .08), (s0.z + .53, s0.z + .59))), 'Seat': ('seat', W((s0.x - .33, s0.x + .10), (s0.y - .86, s0.y - .46), (s0.z + .80, s0.z + 1.14))), 'Seat_Arm': ('seat', W((s0.x - .07, s0.x + .02), (s0.y - .40, s0.y + .04), (s0.z - .02, s0.z + .60)))})


def solid(C, arm=None):
    for n, (part, (x, y, z)) in SOLID.items():
        for kind, use in (('UCX_', 'Vehicle'), ('UCX_FG_', 'FireGeo')):
            q = bmesh.new(); bmesh.ops.create_cube(q, size=1, matrix=REST[part] @ T([(a[0] + a[1]) / 2 for a in (x, y, z)]) @ Matrix.Diagonal((*(abs(a[1] - a[0]) for a in (x, y, z)), 1))); me = bpy.data.meshes.new(kind + n); q.to_mesh(me); q.free(); collider(kind + n, me, C, use, METAL, arm, BONE[part])


C = coll(K + 'Load'); names = list(MESH); A = armature(K + 'Load', C, SKELETON)
for k in range(LEVELS): lod(K + 'Load', names, k, C, A, of=lambda n: BONE[PART[n]])
solid(C, A)

# ---- do the bones move the parts the way crane_pose.py does? Raised, turned and pulled out: compared at the corners of the finest level
F = J.FOLDED; want = dict(slew=70, boom=38, ext_1=1.1, ext_2=.9, seat=20, leg_l=.5, leg_r=.3); P2 = J.pose(**want); o = O[K + 'Load_LOD0']; before = [v.co.copy() for v in o.data.vertices]; group = [o.vertex_groups[v.groups[0].group].name for v in o.data.vertices]
def turned_(n, ax, deg): p = A.pose.bones[n]; p.rotation_mode = 'XYZ'; p.rotation_euler[ax] = math.radians(deg)
turned_('v_slew', 2, want['slew'] - F['slew']); turned_('v_boom', 0, want['boom'] - F['boom']); turned_('v_seat', 0, -(want['seat'] - F['seat'])); A.pose.bones['v_ext_1'].location.y = want['ext_1']; A.pose.bones['v_ext_2'].location.y = want['ext_2']
for s in 'lr': A.pose.bones['v_leg_' + s].location.z = -want['leg_' + s]
bpy.context.view_layer.update(); D2 = bpy.context.evaluated_depsgraph_get(); got = o.evaluated_get(D2).to_mesh(); worst = {}
back = {q: BONE_ for q, BONE_ in ((b, p) for p, b in BONE.items())}
for v, a, g in zip(got.vertices, before, group):
    n = back[g]
    if n in want or n == 'base': worst[n] = max(worst.get(n, 0), ((o.matrix_world @ v.co) - P2[n] @ REST[n].inverted() @ a).length)
o.evaluated_get(D2).to_mesh_clear()
for p in A.pose.bones: p.rotation_euler = (0, 0, 0); p.location = (0, 0, 0)
bpy.context.view_layer.update(); print('JOINTS off by at most (m)', {n: round(v, 5) for n, v in worst.items()})
if max(worst.values()) > .002: raise SystemExit('the bones do not move the crane like crane_pose.py')
save(C)

# ---- burnt: hoses, plates, rubber and the seat's cushion are gone
GONE = re.compile(r'Hose|Cable|Bolts|Nuts|Seam|Plate_Print|Reach_|Seat_(Shell|Cushion|Loop|Knob|Lever|Ferrule)|Rope_(Boom|Fall)|Rubber|Button|Limit_Box|Pipe|Rivets|Tears|Ferrule'); burnt = [n for n in names if not GONE.search(n)]; C = coll(K + 'Load_Wreck')
for i in range(1, LEVELS): lod(K + 'Load_Wreck', burnt, i - 1, C, only='Wreck_Burnt', as_=i)
solid(C); save(C)
manifest.merge({**MAN, 'lift': {}, 'crane': {'joints': {n: {'bone': 'v_' + n, 'moves': q[1], 'from': round(q[2] - q[4], 3), 'to': round(q[3] - q[4], 3)} for n, q in J.JOINTS.items()}}}, ('lift',))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', 'crn_export.blend'), compress=False); print('EXPORT DONE')

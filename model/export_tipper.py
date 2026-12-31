"""Export of the tipper for the game: body with skeleton, detail levels and colliders, burnt model.
The cab comes from the finished model of the KAT1 (KAT1_7t_Body.fbx, only read) with its detail levels, places on the textures and materials, so its textures stay in the KAT1 mod. All parts that lie on the sheets Truck7 and Bed7 there are replaced by those of tipper.blend, which lie on sheets of their own.
-- lamps after the call: only the glowing copies of the rear lamps.
Run after tipper.py: blender -b --factory-startup model/tipper.blend -P model/export_tipper.py   -> export/tip_export.blend, bake that one next (-- tip)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['WITH_TRUCK'] = '1'
from game_export import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
K = 'TIP_'; SOURCE = os.path.join(HERE, '..', '..', 'kat1_dev', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'KAT1', 'KAT1_7t_Body.fbx')
plain = lambda n: re.sub(r'\.\d+$', '', n); REAR, SIDE, LIFT = 50, 40, 1.5      # degrees to the rear and to the sides, way of the cylinder at signal 1. tools/build_addon.py reads them from the manifest

# ---- glowing copies of the rear lamps: those of the 7 t, moved with their lamps (1.03 m) and the lit cross (0.95 m)
for n in ('Rear_L', 'Rear_R', 'Indicator_RL', 'Indicator_RR', 'Convoy'):
    before = set(O); bpy.ops.import_scene.fbx(filepath=os.path.join(os.path.dirname(SOURCE), 'Lights', f'KAT1_7t_Light_{n}.fbx')); C = coll(K + 'Light_' + n)
    for o in [o for o in O if o not in before]:
        for c in o.users_collection: c.objects.unlink(o)
        if o.type != 'MESH': O.remove(o); continue
        o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.name = f'{K}Light_{n}_LOD0' if '_LOD' in o.name else plain(o.name); C.objects.link(o)
        for s in o.material_slots: s.material = material(plain(s.material.name))
        for v in o.data.vertices: v.co.y += 1.03
        for v in {v for q in o.data.polygons if o.data.materials[q.material_index].name == 'Glow_Cross' for v in q.vertices}: o.data.vertices[v].co.y += .95 - 1.03
    save(C, 'Lights')
if 'lamps' in sys.argv: manifest.merge(MAN); print('LAMPS DONE'); sys.exit()

# ---- the KAT1: its body, skeleton, colliders and points
before = set(O); bpy.ops.import_scene.fbx(filepath=SOURCE); NEW = [o for o in O if o not in before]; C = coll(K + 'Body'); LOD = {}
for o in NEW:
    o.name = plain(o.name)
    for c in o.users_collection: c.objects.unlink(o)
    C.objects.link(o)
    for s in o.material_slots: s.material = material(plain(s.material.name))
A = next(o for o in NEW if o.type == 'ARMATURE'); A.name = K + 'Body_Armature'; A.data.name = K + 'Body_Skeleton'; bpy.context.view_layer.update()
STAYS = re.compile(r'((Paint|Parts)_(Front|Cab)|Load_Class_20)$'); move = {}
for o in [o for o in NEW if o.type == 'MESH' and '_LOD' in o.name]:
    k = int(o.name[-1]); me = o.data; me.transform(o.matrix_world); names = [m.name for m in me.materials]; b = bmesh.new(); b.from_mesh(me); g = b.verts.layers.deform.verify(); body, gate = (o.vertex_groups[n].index for n in ('v_body', 'v_tailgate'))
    bmesh.ops.delete(b, geom=[f for f in b.faces if not (STAYS.match(names[f.material_index]) or PICTURE.match(names[f.material_index]))], context='FACES')
    if [names[f.material_index] for f in b.faces if f.calc_center_median().y < -3 and names[f.material_index] in ('Glass', 'Dials')]: raise SystemExit('glass at the rear')
    # plate and sign of the rear: from the flatbed to the mudflaps [081]
    rear = [f for f in b.faces if f.calc_center_median().y < -3]
    for sign, at in ((False, P['plate'] + Vector((0, -.001, 0))), (True, Vector((.995, -3.842, 1.00)))):
        vs = {v for f in rear if names[f.material_index].startswith('Sign_') == sign for v in f.verts}
        if not vs: continue      # the farthest level has none
        mid = [(min(v.co[i] for v in vs) + max(v.co[i] for v in vs)) / 2 for i in range(3)]
        for v in vs: v.co += at - Vector(mid); v[g].clear(); v[g][body] = 1
    b.to_mesh(me); b.free(); bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear(); a = me.attributes.new('swatch', 'INT', 'FACE').data; a.foreach_set('value', [PAINT] * len(me.polygons)); LOD[k] = o      # the bake leaves the places of painted parts alone
print('CAB', {k: len(o.data.polygons) for k, o in sorted(LOD.items())})

# ---- which parts of the model are there already
at = [v.co for k in (0, 1) for v in LOD[k].data.vertices]; tree = KDTree(len(at)); [tree.insert(p, i) for i, p in enumerate(at)]; tree.balance(); WHOLE = {n: MESH[n].copy() for n in ('Door_L', 'Door_Handle_L')}
OTHER = re.compile(r'(MG3|Mount|Hatch|Hook|Cable|Canvas|Bench|Fuel|Mark)_|(Tyre|Tread|Rim|Hub)(_\w+)?_[LR]\d$|Needle_|Steering_'); share = {}
for n, me in MESH.items():
    if O[n].get('part') == 'truck' and not OTHER.match(n) and me.vertices: share[n] = sum(tree.find(v.co)[2] < .001 for v in me.vertices) / len(me.vertices)
print('PARTLY IN THE CAB', {n: round(v, 2) for n, v in share.items() if .05 < v < .95}); names = [n for n, v in share.items() if v < .5] + [n for n in MESH if O[n].get('part') != 'truck']; print('OWN', len(names), 'ahead of the bed:', sorted({re.sub(r'(_[LR]?-?[\d.]*)+$', '', n) for n in names if bb(n)[1][0] > 1.0}))

# of the driver's door the inside is there, the outside is not: only the missing faces
skin = [BVHTree.FromPolygons([v.co for v in LOD[k].data.vertices], [tuple(p.vertices) for p in LOD[k].data.polygons]) for k in (0, 1)]
for n in [n for n in names if share.get(n, 0) > .05]:
    b = bmesh.new(); b.from_mesh(MESH[n]); twice = []
    for f in b.faces:
        for t in skin:
            q = t.find_nearest(f.calc_center_median(), .0008)
            if q[0] is not None and q[1].dot(f.normal) > .95: twice.append(f); break
    print('HALF', n, len(twice), 'of', len(b.faces), 'faces are there'); bmesh.ops.delete(b, geom=twice, context='FACES'); b.to_mesh(MESH[n]); b.free()

# ---- materials: painted parts in camouflage or plain, sheets
GREEN = re.compile(r'(Rim|Hub|Axle|Diff|Storage|Mudguard_(?!Bar)|Intake|Silencer|Exhaust|Spare|Ladder|Rung|Winch|Roof_|Front_Handle|Can_|Kerb|Convoy|Tow_|TBed_|TRear_|TBoard_Ends|TGate_Ends|TFront_Panel|Carrier|Extinguisher|Box_(Rail|Handle|Feet|Legs)|In_|Indicator_Cage)')
SAME = {'Kit': 'Kit_Olive', 'Poly': 'Pad', 'Panel': 'Cooler_Grey', 'Wood': 'Bed_Floor'}      # colours of the KAT1 that the list here has under another name
for n in MESH:
    s = '@TIP' if O[n].get('part') == 'truck' else '@TIPBed'
    for i, m in enumerate(list(MESH[n].materials)): q = plain(m.name); MESH[n].materials[i] = m if PICTURE.match(q) else material(('Plain' if GREEN.match(n) else 'Paint') + s if q == 'Paint_Green' else SAME.get(q, q) + s)

# ---- bones: the bed turns about one of three axes, its parts hang on it. board: the hinge, hang: keeps the open board upright while the bed tips
BED = [('v_tip_rear', 'v_body', P['tip_rear']), ('v_tip_left', 'v_tip_rear', P['tip_left']), ('v_bed', 'v_tip_left', P['tip_right']), ('v_gate', 'v_bed', P['gate_top'])]
for s in 'lr': BED += [('v_side_' + s, 'v_bed', P['hinge_' + s]), ('v_side_hang_' + s, 'v_side_' + s, P['hinge_' + s])]
BED += [('v_cyl_rear', 'v_body', P['cylinder']), ('v_cyl_left', 'v_cyl_rear', P['cylinder']), ('v_cyl', 'v_cyl_left', P['cylinder'])] + [(f'v_cyl_{i}', 'v_cyl', P['cylinder']) for i in (1, 2, 3)]
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = A; A.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n, p, c in BED: e = A.data.edit_bones.new(n); e.head = (0, 0, 0); e.tail = (0, .1, 0); e.matrix = T(c); e.length = .1; e.parent = A.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); BONE = {'truck': 'v_body', 'prop': 'v_body', 'bed': 'v_bed', 'gate': 'v_gate', 'board_l': 'v_side_hang_l', 'board_r': 'v_side_hang_r', 'cyl_0': 'v_cyl', **{f'cyl_{i}': f'v_cyl_{i}' for i in (1, 2, 3)}}

for k in range(LEVELS):
    lod(K + 'Body', [n for n in names if ('coarse' if not k else 'fine') not in O[n]], k, C, A, of=lambda n: 'v_door_l01' if re.match(r'Door_(?:\w+_)?L$', n) else 'v_door_r01' if re.match(r'Door_(?:\w+_)?R$', n) else BONE[O[n].get('part')]); o = O[f'{K}Body_LOD{k}']; o = join([o, LOD[k]])
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); used = {p.material_index for p in o.data.polygons}
    for i in reversed(range(len(o.data.materials))):
        if i not in used: o.data.materials.pop(index=i)
    print('BODY', k, len(o.data.polygons), len(o.vertex_groups), len(o.data.materials))

# ---- colliders: those of the KAT1 without bed, boxes and frame. Points at the rear move with the frame
for o in [o for o in C.objects if re.match(r'UCX_(FG_)?(Bed_|Storage_|Frame)', o.name)]: O.remove(o)
P['winch_rear'].y += .95; O['winch_rear'].matrix_world = T(P['winch_rear'])
SOLID = {'Frame': ((-.46, .46), bb('Frame_1')[1], (.98, 1.38), 'v_body'), 'Box': ((-1.19, 1.19), (-.065, .775), (1.535, 2.035), 'v_body'), 'Bed_Floor': ((-1.235, 1.235), (-4.30, -.11), (1.50, 1.72), 'v_bed'), 'Bed_Front': ((-1.24, 1.24), (-.165, -.10), (1.66, 2.38), 'v_bed'),
         'Bed_Gate': ((-1.178, 1.178), (-4.36, -4.28), (1.60, 2.12), 'v_gate'), 'Bed_Side_L': ((-1.25, -1.19), (-4.225, -.165), (1.665, 2.16), 'v_side_hang_l'), 'Bed_Side_R': ((1.19, 1.25), (-4.225, -.165), (1.665, 2.16), 'v_side_hang_r')}
for n, (x, y, z, b) in SOLID.items(): cube('UCX_' + n, x, y, z, C, 'Vehicle', arm=A, b=b); cube('UCX_FG_' + n, x, y, z, C, 'FireGeo', arm=A, b=b)
save(C)

# ---- burnt: stands on its rims, a little askew, driver's door open, as the other KAT1
GONE = re.compile(r'Tyre|Tread|Glass|Mirror|Windscreen|Wiper|Seal$|Seal_|^Mark_|^Plate_|^Marker|^Indicator|^Headlight_[LR]|^Lamp_|^Rear_(Light|Turn|Reflector)|^Reflector|^Convoy|^Needle|^In_(?!Console|Bench|Wall|Hatch|Column|Roof)|Flap_|^Can_|Chock|^Canvas|^MG3_|^Mount_|^Fuel_|^Hook_|^Cable_|^Winch_(Rope|Eye|Ferrule)|^Fire_|Label|Bolts|Nuts|Pins|^Exhaust_Mouth|^Bumper_Rubber|Marker|Latches')
burnt = [n for n in MESH if not GONE.search(n) and 'fine' not in O[n]]; r = bb('Rim_R1')[2]; d = (r[1] - r[0]) / 2 - .63; DN = T((0, 0, d)) @ Matrix.Rotation(math.radians(1.2), 4, 'Y'); turn = T(P['door_l']) @ Matrix.Rotation(math.radians(-48), 4, 'Z') @ T(-P['door_l'])
MESH.update(WHOLE)
for me in WHOLE.values():
    for i, m in enumerate(list(me.materials)): me.materials[i] = material('Paint@TIP' if plain(m.name) == 'Paint_Green' else SAME.get(plain(m.name), plain(m.name)) + '@TIP')
for n in burnt:
    if re.match(r'Door_(?:\w+_)?L$', n): MESH[n].transform(turn)
C = coll(K + 'Wreck')
for i in range(1, LEVELS): lod(K + 'Wreck', burnt, i - 1, C, inv=DN, only='Wreck_Burnt', as_=i)
collider('UCX_Cab_Upper', hull(raw(['Cab'], DN), (-9, 9), (1.55 + d, 9)), C, 'Vehicle'); cube('UCX_Cab_Lower', *bb('Cab')[:2], (.65, 1.6 + d), C, 'Vehicle'); collider('UTM_FG_Cab', tri(raw(['Cab'], DN)), C, 'FireGeo')
for n, (x, y, z, _) in SOLID.items(): cube('UCX_' + n, x, y, (z[0] + d, z[1] + d), C, 'Vehicle'); cube('UCX_FG_' + n, x, y, (z[0] + d, z[1] + d), C, 'FireGeo')
for i, y in enumerate((2.25, -1.55, -2.95), 1): cube(f'UCX_Axle_{i}', (-1.16, 1.16), (y - .25, y + .25), (0, r[1] - r[0]), C, 'Vehicle')
save(C)

# ---- the way of the cylinder while the bed tips: angle against upright and stroke, in 10 steps, for the script
WAY = {}
for name, c, ax, most in (('rear', P['tip_rear'], 'X', REAR), ('side', P['tip_right'], 'Y', SIDE)):
    foot = P['cylinder']; top = Vector((0, foot.y, 1.535)); WAY[name] = []
    for i in range(11): q = T(c) @ Matrix.Rotation(math.radians(most * i / 10), 4, ax) @ T(-c) @ top - foot; WAY[name].append([round(math.degrees(math.atan2(-q.y if ax == 'X' else q.x, q.z)), 3), round(q.length - (top - foot).length, 4)])
print('WAY', WAY); manifest.merge({**MAN, 'lift': {}, 'tipper': {'rear': REAR, 'side': SIDE, 'lift': LIFT, 'way': WAY, 'plate': [round(v, 3) for v in P['plate']], 'switch': [round(v, 3) for v in P['switch']], 'winch_rear': [round(v, 3) for v in P['winch_rear']]}}, ('lift',))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', 'tip_export.blend'), compress=False); print('EXPORT DONE')

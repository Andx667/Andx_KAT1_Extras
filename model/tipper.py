"""Model of the KAT1 7 t tipper: chassis and cab of the 7 t from the KAT1 mod (../../kat1_dev/model/kat1_7t.blend, only read), here with a shorter frame, a tipping bed, a stowage box across behind the cab and lamps on the mudflaps.
Sizes: cameras of the photos 017, 012, 005 and 006 solved from wheels and cab of the truck (3 to 5 pixels off). Numbers in brackets are photos of refs/ulrich_kipper; what is guessed is in PLAN.md, Estimates.
Property 'part': truck (stands still), bed, board_l, board_r, gate (boards turn on the bed), cyl_0 to cyl_3 (cylinder, from the fixed barrel to the thinnest stage), prop.
Run: blender -b --factory-startup -P model/tipper.py   -> tipper.blend"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from closeup import *
SOURCE = os.path.normpath(os.path.join(HERE, '..', '..', 'kat1_dev', 'model', 'kat1_7t.blend'))
FRAME, SHIFT, LAMPS = -3.66, .95, 1.03      # end of the frame; how far its rear parts and the lamps move forward against the 7 t flatbed
BF, BR, BX = -.10, -4.28, 1.25; FLOOR = 1.72      # bed: front, rear, half width, top of the floor
BZ = (1.665, 2.16); GZ = (1.60, 2.12)      # side boards, rear board
PIVOT_REAR, PIVOT_SIDE = (0, -3.70, 1.33), (.86, 0, 1.33)      # axes of tipping: to the rear (along x), to a side (along y)

# ==== chassis and cab from the KAT1
with bpy.data.libraries.load(SOURCE) as (a, b): b.objects = [n for n in a.objects]
GONE = re.compile(r'(Bed|Board|Post|Rail|Gate|Bench|Canvas|Subframe|Fuel|Mark_Fuel|Storage|Marker_(Box|Rim_Box|Rear|Rim_Rear)|Mudguard|Mudflap|Can|Fire|Chock|Hook|Cable|Reflector|Plate_(Rear|Holder)|Mark_(Plate_)?Rear|Rear_Stop|Cross_-4|Light_Bracket)(_|$)|Step_[LR]_(Bar|Edge)|P_(board|tailgate|bench|seat|canvas|fuel_)|Cross_-4\.45|Mark_Rear')
have = {m.name: m for m in bpy.data.materials if '.' not in m.name}
for o in b.objects:
    if o is None or GONE.match(o.name) or o.type not in ('MESH', 'EMPTY', 'CURVE'): continue
    col.objects.link(o); o['part'] = 'truck'
    if o.type == 'EMPTY': continue
    for s in o.material_slots:      # one material of each name
        if s.material: n = re.sub(r'\.\d+$', '', s.material.name); s.material = have.setdefault(n, s.material)
bpy.context.view_layer.update(); D = bpy.context.evaluated_depsgraph_get()
for o in [o for o in col.objects if o.type == 'CURVE']:      # curves as meshes, so that they can be moved and cut as well
    n = o.name; q = bpy.data.objects.new(n + '_mesh', bpy.data.meshes.new_from_object(o.evaluated_get(D))); q.matrix_world = o.matrix_world; col.objects.link(q)
    for k in o.keys(): q[k] = o[k]
    bpy.data.objects.remove(o); q.name = n
bpy.context.view_layer.update()
for o in [o for o in col.objects if o.type == 'MESH' and o.data.vertices]:
    W = o.matrix_world; y = [(W @ v.co).y for v in o.data.vertices]
    if min(y) > FRAME: continue
    if o.data.users > 1: o.data = o.data.copy()
    I = W.inverted()
    if max(y) < -4.0:
        d = LAMPS if re.match('Rear_(Lamp|Light|Turn)|Convoy_(Lamp|Lens)', o.name) else SHIFT
        for v in o.data.vertices: v.co = I @ (W @ v.co + V((0, d, 0)))
    elif o.name.startswith('Frame'):
        m = bmesh.new(); m.from_mesh(o.data); r = bmesh.ops.bisect_plane(m, geom=m.verts[:] + m.edges[:] + m.faces[:], plane_co=I @ V((0, FRAME, 1)), plane_no=(I.to_3x3() @ V((0, -1, 0))).normalized(), clear_outer=True); m.to_mesh(o.data); m.free()
    elif o.name == 'Winch_Rope':
        for v in o.data.vertices:
            p = W @ v.co
            if p.y < -4.0: v.co = I @ (p + V((0, SHIFT, 0)))
def point(n, p): e = bpy.data.objects.new(n, None); e.location = p; e.empty_display_size = .1; col.objects.link(e)
since = names()

# ==== frame of the bed on the truck: beam across at the rear with the ball joints, support at the front [067, 069, 132, 138]
box('Tip_Beam', (-.72, .72), (-3.745, -3.655), (1.285, 1.375), DARK, .012); lathe('Tip_Tube', [(.052, -.98), (.052, .98)], (0, -3.70, 1.33), DARK, 20)
for s, n in ((-1, 'L'), (1, 'R')):
    prism(f'Tip_Console_{n}', [(-3.76, 1.24), (-3.76, 1.355), (-3.55, 1.355), (-3.25, 1.24)], 'x', s * .405, s * .435, DARK, .003)
    lathe(f'Tip_Ball_{n}', [(.03, -.10), (.062, -.085), (.075, -.03), (.075, .03), (.062, .085), (.03, .10)], (s * .86, -3.70, 1.33), DARK, 20); tube(f'Tip_Strut_{n}', [(s * .78, -3.70, 1.29), (s * .46, -3.42, 1.10)], .030, DARK)
    box(f'Tip_Rest_{n}', (s * .52, s * .78), (-.56, -.40), (1.245, 1.335), DARK, .01); lathe(f'Tip_Rest_Ball_{n}', [(.02, 0), (.062, .012), (.066, .05), (.045, .085), (.015, .098)], (s * .70, -.48, 1.32), DARK, 20, 'z')
channel('Tip_Rest_Beam', (-.86, -.48, 1.245), (.86, -.48, 1.245), .14, .06, (0, 0, -1), DARK, .008)
bolts('Tip_Bolts', [((s * .435, y, 1.28), (s, 0, 0)) for s in (-1, 1) for y in (-3.73, -3.62, -3.50)], .012, .010, DARK, .1)
# cylinder in the middle, prop rod beside it [085, 086, 102, 139]
CY = -1.95; box('Cyl_Cradle', (-.42, .42), (CY - .11, CY + .11), (1.00, 1.07), DARK, .01)
part('truck', since); k = names(); lathe('Cyl_0', [(.02, 0), (.105, .01), (.115, .03), (.115, .53), (.104, .55), (.09, .55)], (0, CY, .95), DARK, 32, 'z'); part('cyl_0', k)
CHROME = have.setdefault('Chrome', bpy.data.materials.get('Chrome') or mat('Chrome', (.5, .5, .5), .3))
k = names(); lathe('Cyl_1', [(.02, 0), (.088, .0), (.088, .53), (.095, .535), (.095, .56), (.075, .565)], (0, CY, .955), CHROME, 32, 'z'); part('cyl_1', k)
k = names(); lathe('Cyl_2', [(.02, 0), (.072, 0), (.072, .53), (.078, .535), (.078, .556), (.06, .56)], (0, CY, .958), CHROME, 32, 'z'); part('cyl_2', k)
k = names(); lathe('Cyl_3', [(.02, 0), (.055, 0), (.055, .525), (.05, .55)], (0, CY, .96), CHROME, 32, 'z'); lathe('Cyl_Ball', [(.02, -.10), (.03, -.10), (.03, -.045), (.055, -.03), (.06, 0), (.055, .03), (.03, .045), (.03, .10), (.02, .10)], (0, CY, 1.535), DARK, 20, 'x'); part('cyl_3', k)
k = names(); tube('Prop_Rod', [(.26, CY + .10, 1.29), (.26, CY + 1.10, 1.33)], .024, DARK); lathe('Prop_Foot', [(.034, -.04), (.034, .04)], (.26, CY + .10, 1.29), DARK, 14); part('prop', k)

# ==== bed: long beams, cross members, edge beam, floor [086, 087, 100, 067]
k = names()
for s, n in ((-1, 'L'), (1, 'R')):
    channel(f'TBed_Beam_{n}', (s * .47, BR + .10, 1.505), (s * .47, BF - .06, 1.505), .20, .07, (s, 0, 0), t=.008)
    prism(f'TBed_Edge_{n}', [(s * 1.235, 1.605), (s * 1.235, 1.655), (s * 1.215, 1.655), (s * 1.215, FLOOR - .006), (s * 1.145, FLOOR - .006), (s * 1.145, 1.60), (s * 1.165, 1.590)], 'y', BR + .03, BF - .01, GREEN, .003)
    prism(f'TBed_Hanger_{n}', [(-3.735, 1.41), (-3.50, 1.41), (-3.66, 1.29), (-3.735, 1.29)], 'x', s * .62, s * .65, DARK, .003); box(f'TBed_Hanger_Plate_{n}', (s * .47, s * .66), (-3.735, -3.44), (1.395, 1.412), DARK, .003)
    box(f'TBed_Shoe_{n}', (s * .60, s * .80), (-.60, -.36), (1.40, 1.56), DARK, .01)
for i, y in enumerate((-4.14, -3.62, -3.08, -2.54, -2.18, -1.72, -1.20, -.68, -.22)):
    blocks(f'TBed_Cross_{i}', [((-1.15, 1.15), (y - .004, y + .004), (1.612, FLOOR - .008)), ((-1.15, 1.15), (y - .030, y + .030), (1.604, 1.612))], GREEN)
box('TBed_Floor', (-1.20, 1.20), (BR + .035, BF - .03), (FLOOR - .008, FLOOR), GREEN, .002)
box('TBed_Cyl_Beam', (-.47, .47), (CY - .20, CY + .20), (1.600, 1.612), DARK, .004); boxes('TBed_Cyl_Ears', [((s * .100, s * .118), (CY - .09, CY + .09), (1.49, 1.602)) for s in (-1, 1)], DARK)
# rod below the bed on the right, white and red in the middle [017, 104]
PR = lambda y: (.98, y, 1.52); tube('TBed_Rod', [PR(-3.30), PR(-.75)], .042, GREEN)
WH, RD = (have.setdefault(n, bpy.data.materials.get(n) or mat(n, c)) for n, c in (('Plate_White', (.7, .7, .7)), ('Signal_Red', (.55, .05, .014))))
for i in range(9): lathe(f'TBed_Rod_Band_{i}', [(.0435, 0), (.0435, .070)], PR(-2.20 + .07 * i), WH if i % 2 else RD, 20, 'y', False)
boxes('TBed_Rod_Holders', [((.93, 1.03), (y - .012, y + .012), (1.47, 1.606)) for y in (-3.05, -.98)], DARK)
bolts('TBed_Edge_Bolts', [((s * 1.235, -.35 - .42 * i, 1.63), (s, 0, 0)) for s in (-1, 1) for i in range(9)], .008, .006, GREEN, .06)

# ==== boards: pressed steel [146, 137, 104]. PRESS: (how far in from the outer face, share of the height)
PRESS = [(.022, 0), (.004, .02), (.004, .17), (.026, .20), (.026, .245), (.004, .275), (.004, .455), (.026, .485), (.026, .53), (.004, .56), (.004, .80), (.034, .85), (.034, .885), (.0, .90), (.0, 1.0), (.055, 1.0), (.055, .965), (.052, .94), (.046, .90), (.046, 0)]
def board(name, at, lo, hi, z): return prism(name, [at(d, z[0] + h * (z[1] - z[0])) for d, h in PRESS], 'y' if name != 'TGate_Panel' else 'x', lo, hi, GREEN)
HINGES = (-.52, -1.32, -2.20, -3.21, -4.08)
def hook(name, y, s): return many(name, [block((s * (BX - .002), s * (BX + .018)), (y - .022, y + .022), (1.625, 1.735)), block((s * 1.21, s * (BX + .018)), (y - .022, y + .022), (1.615, 1.632)), turned([(.013, -.05), (.013, .05)], (s * (BX + .006), y, 1.640), Y, 12)], GREEN, .3)
part('bed', k)
for s, n in ((-1, 'L'), (1, 'R')):
    k = names(); board(f'TBoard_{n}', lambda d, z: (s * (BX - d), z), BR + .055, BF - .065, BZ); boxes(f'TBoard_Ends_{n}', [((s * 1.198, s * 1.249), (y, y + .008), BZ) for y in (BR + .055, BF - .073)], GREEN)
    for i, y in enumerate(HINGES): hook(f'TBoard_Hook_{n}{i}', y, s)
    bolts(f'TBoard_Pins_{n}', [((s * 1.225, y, 2.035), Y * d) for y, d in ((BR + .055, -1), (BF - .065, 1))], .018, .040, DARK, .2); part(f'board_{n.lower()}', k)
k = names()
# front board, fixed; plate above it that keeps the load off the cab [088, 089, 135]
prism('TFront_Panel', [(BF - .05 + d, BZ[0] + h * .53) for d, h in PRESS], 'x', -1.17, 1.17, GREEN)
GY, GT = BF - .040, (BF + .400, 2.530)      # upright to 2.38, then forward over the box [017, 012, 089, 135]
prism('TFront_Guard', [(GY, 2.165), (GY + .006, 2.165), (GY + .006, 2.372), (GT[0], GT[1] - .006), (GT[0], GT[1]), (GY, 2.380)], 'x', -1.02, 1.02, GREEN)
for i, x in enumerate((-1.016, -.34, .34, 1.016)): prism(f'TFront_Guard_Rib_{i}', [(GY + .005, 2.165), (GY + .055, 2.165), (GY + .050, 2.345), (GT[0], GT[1] - .035), (GT[0], GT[1] - .004), (GY + .005, 2.374)], 'x', x - .004, x + .004, GREEN)
boxes('TFront_Guard_Lip', [((-1.02, 1.02), (GT[0] - .006, GT[0]), (GT[1] - .045, GT[1] - .003))], GREEN)
many('TFront_Guard_Mounts', [q for s in (-1, 1) for q in (block((s * .74, s * 1.00), (GY - .012, GY), (2.255, 2.375)), block((s * .74, s * 1.00), (GY - .060, GY), (2.250, 2.262)))], GREEN, .3)
for s, n in ((-1, 'L'), (1, 'R')):
    prism(f'TPost_Front_{n}', rect((s * 1.175, s * 1.250), (BF - .060, BF + .010), .012), 'z_', 1.60, 2.17, GREEN, .003)
    prism(f'TPost_Rear_{n}', rect((s * 1.185, s * 1.252), (BR - .050, BR + .050), .010), 'z_', 1.585, 2.20, GREEN, .003)      # [073, 080]
    prism(f'TPost_Ear_{n}', [(BR + .30, 2.165), (BR + .045, 2.165), (BR - .005, 2.20), (BR - .005, 2.285), (BR + .045, 2.31), (BR + .09, 2.29)], 'x', s * 1.180, s * 1.192, GREEN, .002)
    lathe(f'TPost_Pivot_{n}', [(.024, -.045), (.024, .045)], (s * 1.205, BR + .020, 2.255), DARK, 16); boxes(f'TPost_Lever_{n}', [((s * 1.252, s * 1.266), (BR + .010, BR + .038), (2.02, 2.27))], GREEN, .3)
# lower edge of the rear with the locks of the rear board [146, 073]
box('TRear_Beam', (-1.15, 1.15), (BR + .005, BR + .035), (1.545, FLOOR - .008), GREEN, .004); tube('TRear_Shaft', [(-1.10, BR - .012, 1.555), (1.10, BR - .012, 1.555)], .014, DARK)
boxes('TRear_Tongues', [((x - .030, x + .030), (BR - .02, BR + .06), (1.50, 1.545)) for x in (-.62, .62)], GREEN, .3); part('bed', k)
k = names(); board('TGate_Panel', lambda d, z: (BR - .052 + d, z), -1.178, 1.178, GZ); boxes('TGate_Ends', [((x, x + .008), (BR - .052, BR - .001), GZ) for x in (-1.178, 1.170)], GREEN)
for x in (-.62, .62): many(f'TGate_Hook_{x}', [block((x - .022, x + .022), (BR - .082, BR - .050), (1.575, 1.855)), block((x - .022, x + .022), (BR - .082, BR - .010), (1.560, 1.580))], GREEN, .3)
boxes('TGate_Hangers', [((s * 1.150, s * 1.178), (BR - .045, BR + .035), (2.10, 2.28)) for s in (-1, 1)], GREEN, .3); part('gate', k)

# ==== stowage box across behind the cab [083, 120, 135, 141]: ribbed doors at both ends, deck with frame, rail on the left
k = names(); QY, QZ = (-.045, .775), (1.535, 2.035)
box('Box_Body', (-1.175, 1.175), QY, QZ, GREEN, .008); boxes('Box_Rear_Frame', [((x - .025, x + .025), (QY[0] - .020, QY[0] + .002), (1.30, QZ[1])) for x in (-.52, .52)] + [((-1.175, 1.175), (QY[0] - .022, QY[0] + .002), (QZ[1] - .06, QZ[1] + .006))], GREEN)
for i, x in enumerate(-1.10 + .0835 * j for j in range(27)):
    if abs(x) > .56: prism(f'Box_Rear_Rib_{i}', rect((x - .020, x + .020), (1.60, 1.94), .015), 'y', QY[0] - .010, QY[0] + .002, GREEN)
for s, n in ((-1, 'L'), (1, 'R')):
    X0 = s * 1.175; box(f'Box_Door_{n}', (X0, s * 1.190), (QY[0] + .012, QY[1] - .012), (QZ[0] + .012, QZ[1] - .012), GREEN, .004)
    for i in range(9): y = QY[0] + .075 + i * .0838; prism(f'Box_Rib_{n}{i}', rect((y - .020, y + .020), (1.60, 1.955), .018), 'x', s * 1.189, s * 1.200, GREEN, .003)
    many(f'Box_Latches_{n}', [q for y in (.06, .345, .625) for q in (block((s * 1.196, s * 1.222), (y - .016, y + .016), (1.845, 1.985)), block((s * 1.190, s * 1.204), (y - .035, y + .035), (1.530, 1.585)))], GREEN, .25)
    boxes(f'Box_Feet_{n}', [((s * .56, s * 1.13), (y - .022, y + .022), (1.495, 1.536)) for y in (.02, .70)], DARK); boxes(f'Box_Legs_{n}', [((s * .44, s * .50), (y - .03, y + .03), (1.10, 1.536)) for y in (.02, .70)], DARK)
    studs(f'Box_Marker_{n}', [((s * 1.19, -.052, 1.555 if s > 0 else 1.46), (s, 0, 0))], .034, .012, ORANGE, 16); boxes(f'Box_Marker_Holder_{n}', [((s * 1.12, s * 1.19), (-.080, -.040), (1.50 if s > 0 else 1.42, 1.60))], DARK)
tube('Box_Rail', bend([(-1.12, .74, 2.035), (-1.12, .70, 2.125), (-1.12, .04, 2.125), (-1.12, -.02, 2.035)], .05), .016, GREEN); tube('Box_Handle', bend([(1.02, .42, 2.035), (1.02, .42, 2.095), (1.02, .70, 2.095), (1.02, .70, 2.035)], .04), .013, GREEN)
boxes('Box_Deck', [((-.35, .40), (.10, .60), (2.034, 2.062))], GREEN)
# below it: on the right carrier for cans, chock and fire extinguisher, on the left carrier and one can [135, 017, 012]
for s, n, ys in ((1, 'R', (-.02, .36)), (-1, 'L', (.14, .50))):
    many(f'Carrier_{n}', [block((s * (x - .015), s * (x + .015)), (y - .015, y + .015), (z0, 1.50)) for x in (.80, 1.15) for y in ys for z0 in (1.02,)] + [block((s * .80, s * 1.15), (y - .015, y + .015), (z - .015, z + .015)) for y in ys for z in (1.03,)] + [block((s * (x - .015), s * (x + .015)), ys, (z - .015, z + .015)) for x in (.80, 1.15) for z in (1.03, 1.25)], DARK)
box('Extinguisher_Box', (.98, 1.185), (-.36, -.09), (1.02, 1.30), GREEN, .012); box('Extinguisher_Bracket', (.44, 1.10), (-.30, -.14), (1.30, 1.32), DARK, .004)
mark('Extinguisher_Label', (1.186, -.22, 1.175), (0, 1, 0), (0, 0, 1), .11, .13, RD)
prism('Wheel_Chock', [(.44, 1.23), (.44, 1.27), (.60, 1.36), (.80, 1.36), (.80, 1.23)], 'x', .92, 1.14, DARK, .006); box('Wheel_Chock_Shelf', (.88, 1.16), (.42, .82), (1.215, 1.232), DARK, .003)
# ==== mudflaps carry lamps, plate and sign [081, 073, 012]
for s, n in ((-1, 'L'), (1, 'R')):
    box(f'Flap_Plate_{n}', (s * .80, s * 1.19), (-3.835, -3.823), (.80, 1.285), DARK, .003); boxes(f'Flap_Strip_{n}', [((s * .80, s * 1.19), (-3.840, -3.823), (.785, .805))], DARK)
    many(f'Flap_Rubber_{n}', [block((s * .80, s * 1.19), (-3.834, -3.824), (.55, .80), .002)] + [block((s * (.812 + .028 * i), s * (.822 + .028 * i)), (-3.840, -3.833), (.56, .785), .002) for i in range(14)], BLACK)
    lathe(f'Flap_Bar_{n}', [(.026, 0), (.026, .42)] if s > 0 else [(.026, -.42), (.026, 0)], (s * .60, -3.79, 1.295), DARK, 16); lathe(f'Flap_Reflector_{n}', [(.030, -.020), (.048, -.018), (.048, 0)], (s * 1.00, -3.835, 1.175), RED, 24, 'y')
    boxes(f'Lamp_Shelf_{n}', [((s * .82, s * 1.19), (-3.84, -3.77), (1.283, 1.295))], DARK); studs(f'Flap_Marker_{n}', [((s * 1.19, -3.83, .82), (s, 0, 0))], .034, .012, ORANGE, 16)
box('Plate_Rear', (-1.145, -.865), (-3.846, -3.836), (.885, 1.085), DARK, 0); point('P_plate', (-1.005, -3.847, .985)); part('truck', k)

# ==== switch box of the bed on the dashboard, right of the driver. No photo shows one: a guess
k = names(); SX, SY, SZ = (-.105, .035), (3.448, 3.535), (1.922, 2.026); PANEL = have.setdefault('Panel', bpy.data.materials.get('Panel') or mat('Panel', (.05, .05, .05)))
box('In_Tip_Box', SX, SY, SZ, BLACK, .005); box('In_Tip_Face', (SX[0] + .006, SX[1] - .006), (SY[0] - .003, SY[0] + .001), (SZ[0] + .006, SZ[1] - .006), PANEL, .001)
for i, x in enumerate((-.080, -.035, .010)):      # to the left, to the rear, to the right
    small(lathe(f'In_Tip_Collar_{i}', [(.010, -.010), (.010, 0)], (x, SY[0] - .002, 1.953), CHROME, 16, 'y'), .1); small(tube(f'In_Tip_Lever_{i}', [(x, SY[0] - .006, 1.953), (x, SY[0] - .032, 1.947)], .0042, CHROME), .1)
    boxes(f'In_Tip_Label_{i}', [((x - .016, x + .016), (SY[0] - .004, SY[0] - .002), (1.973, 1.981))], WH, .05)
small(lathe('In_Tip_Lamp', [(.004, -.012), (.009, -.008), (.009, 0)], (-.035, SY[0] - .002, 2.003), RD, 16, 'y'), .1); part('truck', k)
point('P_switch', (-.035, SY[0] - .02, 1.975))

for n, p in (('P_tip_rear', PIVOT_REAR), ('P_tip_left', (-PIVOT_SIDE[0], -2.1, PIVOT_SIDE[2])), ('P_tip_right', (PIVOT_SIDE[0], -2.1, PIVOT_SIDE[2])), ('P_hinge_l', (-BX - .006, -2.2, 1.640)), ('P_hinge_r', (BX + .006, -2.2, 1.640)), ('P_gate_top', (0, BR + .020, 2.255)), ('P_cylinder', (0, CY, 1.03))): point(n, p)
for o in col.objects:
    if 'part' not in o: o['part'] = 'truck'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'tipper.blend')); print('MODEL DONE', len(col.objects))

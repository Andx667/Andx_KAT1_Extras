"""Model of the decontamination equipment HEP on the bed of the KAT1 7 t: two tanks of 1500 l, racks on both sides, control panel, pumps TS 4/5, water heater, hoses. The truck stays that of the KAT1 mod and is only loaded for the pictures.
Sizes: 062 and 063 look straight at the right side, scale from the middle post of the bed; both agree to 2 or 3 cm. Numbers in brackets are photos of refs/hep70; what is guessed is in PLAN.md, Estimates.
Loose things that lie in one set of photos only are left out (rolled hose, bags, green box).
Property 'part': load, truck. Run: blender -b --factory-startup -P model/decon.py   -> decon.blend"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from closeup import *
SOURCE = os.path.normpath(os.path.join(HERE, '..', '..', 'kat1_dev', 'model', 'kat1_7t.blend'))
F = 1.582                                                 # planks of the bed
BRASS = mat('Brass', (.45, .33, .10), .35); ALU = mat('Alu', (.45, .45, .44), .4); HOSE = mat('Hose_Grey', (.13, .13, .14), .8); LINEN = mat('Hose_White', (.55, .53, .46), .9); SRED = mat('Signal_Red', (.55, .05, .014), .4); KNOB = mat('Knob', (.02, .012, .016), .3); STACK = mat('Stack_Steel', (.20, .18, .17), .55); LABEL = mat('Label_White', (.7, .7, .68), .6)
RACKS = ((-4.09, -2.665), (-2.640, -1.255)); RX, RZ = (.760, 1.150), (1.525, 2.555)      # tank racks: from/to along the bed, depth, height
TX, TC, TH = .735, 2.225, .600                          # tanks: half width, middle, half height
sgn = lambda s, a: tuple(sorted((s * a[0], s * a[1])))


# ==== tanks: rounded section, ends pressed out [039, 011, 062]
def oval(d, n=48, p=2.6):
    a, b = TX - d, TH - d; q = [2 * math.pi * (i + .5) / n for i in range(n)]
    return [(a * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), TC + b * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t))) for t in q]


for k, (y0, y1) in enumerate(RACKS):
    a, b = y0 + .03, y1 - .03; e = [(0, .16), (.025, .09), (.06, .035), (.10, 0)]
    L = [[V((x, a + h, z)) for x, z in oval(d)] for h, d in e] + [[V((x, b - h, z)) for x, z in oval(d)] for h, d in reversed(e)]
    v, f = loft(L, (True, True)); smooth(mesh(f'Tank_{k}', v, f, GREEN), 40)
    seams(f'Tank_Seam_{k}', [([V((x, y, z)) for x, z in oval(-.001)], True) for y in (a + .12, b - .12)], .004, .06)
    for y in (a + .22, b - .22): prism(f'Tank_Saddle_{k}{y:.1f}', [(-.62, F), (.62, F), (.70, 1.98), (.60, 1.80), (.40, 1.665), (-.40, 1.665), (-.60, 1.80), (-.70, 1.98)], 'y', y - .025, y + .025, GREEN, .003)
    # manhole, walkway on posts, breather [039, 053, 063]
    c = (y0 + y1) / 2; lathe(f'Manhole_{k}', [(.24, 0), (.24, .05), (.27, .05), (.27, .075), (.05, .10), (.02, .105)], (0, c + .30, TC + TH - .01), GREEN, 32, 'z'); bolts(f'Manhole_Bolts_{k}', [((.255 * math.cos(t), c + .30 + .255 * math.sin(t), TC + TH + .065), Z) for t in (math.pi * i / 6 for i in range(12))], .009, .010, DARK, .06)
    WZ = 2.925; W = (y0 + .28, y1 - .12); many(f'Walk_Frame_{k}', [block(sgn(s, (.30, .62)), (y, y + .02), (WZ - .035, WZ)) for s in (-1, 1) for y in (W[0], W[1] - .02)] + [block(sgn(s, (x, x + .02)), W, (WZ - .035, WZ)) for s in (-1, 1) for x in (.30, .60)], GREEN)
    many(f'Walk_Posts_{k}', [block(sgn(s, (x, x + .035)), (y - .018, y + .018), (2.62, WZ - .03)) for s in (-1, 1) for x in (.32, .565) for y in (W[0] + .12, c, W[1] - .12)], GREEN, .5)
    many(f'Walk_Grid_{k}', [block(sgn(s, (.32, .60)), (W[0] + .035 + .05 * i, W[0] + .041 + .05 * i), (WZ - .022, WZ - .003), .001) for s in (-1, 1) for i in range(int((W[1] - W[0] - .05) / .05))] + [block(sgn(s, (x, x + .004)), W, (WZ - .022, WZ - .003), .001) for s in (-1, 1) for x in (.37, .42, .47, .52, .565)], GREEN, .4)


# ==== racks beside the tanks [011, 035, 053, 062, 063]
def rack(n, s, y, z, shelves, walls=(), t=.012, back=True):
    """open box: s side, y from/to, shelves (height, from, to), walls (y, from z, to z)"""
    x = sgn(s, RX); yo = (y[0] + t, y[1] - t); i = sgn(s, (RX[0] + .004, RX[1] - .02))
    many(f'Rack_{n}', [block(x, (y[0], y[0] + t), z, .002), block(x, (y[1] - t, y[1]), z, .002), block(x, y, (z[1] - t, z[1]), .002), block(x, yo, (z[0] + .05, z[0] + .05 + t), .002)] + ([block(sgn(s, (RX[0], RX[0] + .006)), yo, (z[0] + .05, z[1] - t), .001)] if back else []), GREEN)
    many(f'Rack_Shelves_{n}', [block(i, (a, b), (h - .010, h), .002) for h, a, b in shelves] + [block(sgn(s, (RX[1] - .030, RX[1] - .020)), (a, b), (h - .035, h + .006), .002) for h, a, b in shelves] + [block(i, (w - .005, w + .005), (a, b), .002) for w, a, b in walls], GREEN)
    X1 = s * (RX[1] + .004); many(f'Rack_Edges_{n}', [block(sgn(s, (RX[1] - .024, RX[1] + .006)), (a, a + .028), z, .003) for a in (y[0], y[1] - .028)] + [block(sgn(s, (RX[1] - .024, RX[1] + .006)), y, (h - .028, h), .003) for h in (z[1], z[0] + .075)] + [block(sgn(s, (RX[1] - .06, RX[1] + .012)), (y[0] - .004, y[1] + .004), (z[1], z[1] + .022), .003)], GREEN)
    blocks(f'Rack_Feet_{n}', [(sgn(s, (a, a + .05)), (b - .03, b + .03), (F - .002, z[0] + .055)) for a in (RX[0], RX[1] - .07) for b in (y[0] + .06, y[1] - .06)], GREEN, .3)


(a0, a1), (b0, b1) = RACKS; Z0, Z1 = F, RZ[1]; IN = .014
def coupling(name, c, d, r, m=BRASS, cap=True):
    """Storz coupling: ring with two claws, d: way it faces"""
    d = V(d).normalized(); c = V(c); u = d.orthogonal().normalized(); o = [turned([(r * .70, 0), (r * .72, .010), (r, .014), (r, .040), (r * .90, .046), (r * .90, .058), (r * .62, .060)] + ([(r * .60, .050), (r * .25, .050), (r * .20, .062), (.001, .064)] if cap else [(r * .60, .012), (.001, .012)]), c, d, 20)]
    for q in (0, math.pi / 2, math.pi, 1.5 * math.pi): p = c + (Matrix.Rotation(q, 3, d) @ u) * r + d * .027; o.append(turned([(r * .16, -.013), (r * .16, .013)], p, d, 8))
    return many(name, o, m, .3)


# left: three suction hoses across both racks, compartments at the rear [011, 034, 027]
HL = ((2.255, -3.55), (2.000, -3.55), (1.700, -3.55)); SPLIT = -3.56
rack('L0', -1, RACKS[0], (Z0, Z1), [(2.175, SPLIT, a1 - IN), (1.920, SPLIT, a1 - IN), (1.655, a0 + IN, a1 - IN), (1.955, a0 + IN, SPLIT)], [(SPLIT, 1.645, Z1 - .012), (-3.83, 1.955, Z1 - .012)]); rack('L1', -1, RACKS[1], (Z0, Z1), [(h, b0 + IN, b1 - IN) for h in (2.175, 1.920, 1.655)])


def suction(n, z, y, x):
    """ribbed suction hose along the bed with a coupling at each end"""
    q = [(.040, 0)]; k = int((y[1] - y[0] - .20) / .020)
    for i in range(k): h = .10 + i * .020; q += [(.054, h), (.060, h + .004), (.060, h + .010), (.054, h + .014)]
    v = [(.040, .02), (.057, .03), (.057, .10)] + q[1:] + [(.057, y[1] - y[0] - .10), (.057, y[1] - y[0] - .03), (.040, y[1] - y[0] - .02)]
    lathe(f'Suction_{n}', v, (x, y[0], z), HOSE, 16, 'y')
    for e, p, d in ((0, y[0] + .05, (0, -1, 0)), (1, y[1] - .05, (0, 1, 0))): coupling(f'Suction_Coupling_{n}{e}', (x, p, z), d, .078, ALU, False)


for i, z in enumerate((2.255, 2.000, 1.735)): suction(i, z, (-3.50, -1.33), -1.005)
many('Rack_Holders_L', [block((-1.09, -.92), (y - .02, y + .02), (z, z + .045), .003) for y in (-3.30, -1.52) for z in (2.176, 1.921, 1.656)], GREEN, .3)

# right, rear: wall with three couplings and a drawer; front: manifold with four valves, nozzle in a clip [062, 063, 053]
low = [(1.865, a0 + IN, a1 - IN), (1.735, a0 + IN, a1 - IN), (1.645, a0 + IN, a1 - IN)]; rack('R0', 1, RACKS[0], (Z0, Z1), low, [], back=False); rack('R1', 1, RACKS[1], (Z0, Z1), [(1.865, b0 + IN, b1 - IN), (1.645, b0 + IN, b1 - IN)], [(-1.80, 1.655, 1.855)], back=False)
for i, (y0, y1) in enumerate(RACKS): box(f'Rack_Wall_R{i}', (.860, .872), (y0 + IN, y1 - IN), (1.865, Z1 - .012), GREEN, .001)
coupling('Wall_Coupling_0', (.872, -3.77, 2.270), X, .068, ALU); coupling('Wall_Coupling_1', (.872, -3.22, 2.280), X, .090, BRASS); coupling('Wall_Coupling_2', (.872, -2.95, 2.280), X, .080, ALU)
box('Drawer', (.872, .960), (-3.42, -2.88), (1.905, 2.055), GREEN, .006); boxes('Drawer_Latches', [((.960, .972), (y - .012, y + .012), (2.0, 2.06)) for y in (-3.28, -3.02)], ALU, .15)
for i, (y, z) in enumerate(((-3.75, 1.69), (-3.05, 1.69), (-3.70, 1.785), (-3.10, 1.785), (-1.62, 1.70))): lathe(f'Flat_Hose_{i}', [(.02, -.20), (.045, -.19), (.045, .19), (.02, .20)], (1.02, y, z), LINEN, 16, 'y')
MY, MZ = -1.74, 2.120
lathe('Manifold_Body', [(.03, -.15), (.055, -.14), (.055, -.02), (.085, .02), (.085, .10), (.05, .13), (.02, .135)], (.955, MY, MZ), DARK, 24, 'z'); coupling('Manifold_Inlet', (.955, MY, MZ - .145), -Z, .075, BRASS)
for i, (dy, dz) in enumerate(((-.17, .02), (0, .20), (.17, .02))):
    p = V((.955, MY, MZ + .05)); d = V((0, dy, dz - .02)).normalized() if i != 1 else Z; many(f'Manifold_Arm_{i}', [turned([(.038, .04), (.038, .16)], p, d, 16)], DARK, .3); coupling(f'Manifold_Coupling_{i}', p + d * .155, d, .052, BRASS)
wheel_ = lambda c: [pipe([(c[0], c[1] + .043 * math.cos(t), c[2] + .043 * math.sin(t)) for t in (2 * math.pi * i / 16 for i in range(16))], .007, 6, True), turned([(.012, -.06), (.012, .008)], c, X, 8)] + [pipe([c, (c[0], c[1] + .043 * math.cos(t), c[2] + .043 * math.sin(t))], .004, 5) for t in (.3, 1.87, 3.44, 5.01)]
for i, (dy, dz) in enumerate(((-.125, .10), (.0, .11), (.125, .10))): many(f'Manifold_Wheel_{i}', wheel_((1.085, MY + dy, MZ + dz - (.03 if i == 1 else 0))), ALU, .3)
lathe('Nozzle', [(.012, 0), (.020, .01), (.020, .10), (.028, .11), (.028, .24), (.018, .26), (.014, .40), (.018, .41)], (.905, -1.98, 2.43), ALU, 16, 'y'); lathe('Nozzle_Grip', [(.029, .12), (.029, .23)], (.905, -1.98, 2.43), SRED, 16, 'y'); boxes('Nozzle_Clips', [((.872, .93), (y - .008, y + .008), (2.395, 2.415)) for y in (-1.92, -1.62)], GREEN, .2)
many('Valve_Small', [turned([(.022, -.05), (.022, .05)], (.93, -2.42, 2.13), Z, 12), turned([(.034, 0), (.034, .02), (.02, .024)], (.94, -2.42, 2.19), X, 12), turned([(.034, 0), (.034, .02), (.02, .024)], (.94, -2.40, 2.07), X, 12)], BRASS, .3)
many('Rack_Hooks', [pipe([(.872, y, 2.50), (.90, y, 2.485), (.905, y, 2.46), (.89, y, 2.45)], .004, 5) for y in (-2.50 + .07 * i for i in range(7))], ALU, .15)

# ==== jerrycans at the rear on the right, two layers in frames [062, 053]
for k in range(8):
    y, z = -4.82 + (k % 4) * .178, F + .035 + (k // 4) * .37
    prism(f'Can_{k}', fillet([(.66, z), (1.10, z), (1.10, z + .27), (1.03, z + .315), (.66, z + .315)], [.04, .04, .04, .03, .04], 3), 'y', y, y + .150, GREEN, .012)
    prism(f'Can_Press_{k}', fillet([(.72, z + .05), (1.05, z + .05), (1.05, z + .24), (.72, z + .24)], .03, 2), 'y', y - .004, y + .154, GREEN, .004)
    many(f'Can_Handle_{k}', [pipe([(.72, y + d, z + .31), (.73, y + d, z + .345), (.92, y + d, z + .345), (.93, y + d, z + .31)], .007, 6) for d in (.045, .075, .105)], GREEN, .25); many(f'Can_Lid_{k}', [turned([(.028, 0), (.030, .012), (.024, .026)], (1.045, y + .075, z + .305), (.6, 0, 1), 14), block((1.02, 1.085), (y + .066, y + .084), (z + .325, z + .337))], GREEN, .25)
many('Can_Frame', [block((1.108, 1.120), (-4.862, -4.10), (z, z + .035)) for z in (F + .15, F + .245, F + .52, F + .615)] + [block((.63, 1.12), (y, y + .012), (F, F + .66)) for y in (-4.862, -4.112)] + [block((.63, 1.12), (-4.862, -4.10), (z, z + .012)) for z in (F, F + .37)], GREEN)

# ==== right, front: rack with coiled pressure hose, rack with C hoses in slots, on a frame [053, 054, 063]
HY, CY_, HZ = (-1.21, -.595), (-.585, .04), 2.285; RQ = RX; RX = (.55, 1.15)
rack('H', 1, HY, (1.72 - .062, HZ), []); rack('C', 1, CY_, (1.72 - .062, HZ), [])
many('Rack_Slots', [block((.58, 1.12), (y - .002, y + .002), (1.725, HZ - .012), .0008) for y in [HY[0] + .15 * i for i in range(1, 4)] + [CY_[0] + .125 * i for i in range(1, 5)]], GREEN)
for i, y in enumerate((-1.13, -.98, -.83, -.67)):
    pts = [(.86 + (.235 - .02 * j) * math.cos(t), y + .018 * (j - 1), 2.0 + (.235 - .02 * j) * math.sin(t)) for j in range(3) for t in (2 * math.pi * q / 20 for q in range(20))]; many(f'Coil_{i}', [pipe(pts, .019, 8)], BLACK, .6)
coupling('Coil_End', (1.09, -.70, 1.775), X, .032, BRASS); C_ = ((-.525, .20), (-.400, .16), (-.275, .30), (-.150, .28), (-.025, .18))
for i, (y, h) in enumerate(C_): many(f'C_Hose_{i}', [block((.66, 1.06), (y - .040, y + .035), (1.735, 1.76 + h), .015)], LINEN, .5); coupling(f'C_Coupling_{i}', (1.055, y, 1.785), X, .040, ALU)
many('Rack_Strap', [pipe([(1.158, HY[0], 1.985), (1.160, -.60, 2.0), (1.158, CY_[1], 2.0)], .008, 6)], CANVAS, .4)
many('Rack_Base', [block((x, x + .06), (y, y + .05), (F, 1.66)) for x in (.56, 1.08) for y in (-1.20, -.63, -.02)] + [block((.56, 1.14), (HY[0], CY_[1]), (1.645, 1.660))] + [block((x, x + .05), (HY[0], CY_[1]), (F, F + .03)) for x in (.565, 1.085)], GREEN); RX = RQ

# ==== control panel across the bed, both tanks, facing the cab [026, 055, 063]
PY, PX, PZ = -.955, .575, (2.200, 3.050); box('Panel', (-PX, PX), (PY - .020, PY), PZ, GREEN, .003); boxes('Panel_Rim', [((x, x + .012), (PY - .060, PY - .02), PZ) for x in (-PX, PX - .012)] + [((-PX, PX), (PY - .060, PY - .02), (z, z + .012)) for z in (PZ[0], PZ[1] - .012)], GREEN)
many('Panel_Posts', [block(sgn(s, (.40, .45)), (PY - .075, PY - .025), (F, 2.45)) for s in (-1, 1)] + [block((-.60, .60), (PY - .07, PY - .03), (F, F + .05))], GREEN)
# places in millimetres from the upper left corner, as the crew sees it: 026 and 055 laid flat, both agree to about 5
at = lambda u, v, d=0.: (PX - u / 1000, PY + d, PZ[1] - v / 1000)
def bar(u0, u1, v0, v1, d=.0008): return block(sgn(1, (at(u1, 0)[0], at(u0, 0)[0])), (PY, PY + d), (at(0, v1)[2], at(0, v0)[2]))
def stroke(u0, u1, v0, v1): return [at(u0, v0, .001), at(u0, v1, .001), at(u1, v1, .001), at(u1, v0, .001)]
def line(*q, w=1.6): return [stroke(min(a, c) - w / 2, max(a, c) + w / 2, min(b, d) - w / 2, max(b, d) + w / 2) for (a, b), (c, d) in zip(q, q[1:])]
def ring(u, v, r, w=1.6, n=14):
    e = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; k = lambda q, h: at(u + h * q[0], v + h * q[1], .001)
    return [[k(p, r - w / 2), k(p, r + w / 2), k(q, r + w / 2), k(q, r - w / 2)] for p, q in zip(e, e[1:])]
def printed(name, faces):
    """flat strokes that look to the crew. As thin blocks they flickered in the game"""
    v, f = [], []
    for q in faces:
        a, b, c = (V(k) for k in q[:3]); q = q if (b - a).cross(c - b).y > 0 else q[::-1]; f.append(tuple(range(len(v), len(v) + 4))); v += [tuple(k) for k in q]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(LABEL); o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = .06      # not with mesh(): it turns single faces as it likes
def text(name, t, u, v, h, m=LABEL):
    """lettering of real faces, h: height of the capitals"""
    f = bpy.data.curves.new(name, 'FONT'); f.body = t; f.size = h / .70; f.offset = h * .05; f.align_x = 'CENTER'; f.align_y = 'CENTER'; f.resolution_u = 1; q = bpy.data.objects.new(name + '_T', f); col.objects.link(q); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); me.materials.clear(); me.materials.append(m); c = V(at(u, v, .0010))
    for w in me.vertices: w.co = c - X * w.co.x + Z * w.co.y
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = .06; me.update()
    if sum((k.normal * k.area for k in me.polygons), V((0, 0, 0))).dot(Y) < 0: me.flip_normals()


# lever: place, slot from/to, colour of the knob, words above it
LEV = [(285, 60, 345, 0, 'Befüllung', 'Tank 1'), (460, 60, 345, 0, 'Heizung', 'Tank 1'), (690, 66, 330, 0, 'Heizung', 'Tank 2'), (867, 66, 342, 0, 'Befüllung', 'Tank 2'),
       (100, 502, 782, 0, 'Abgang zur', 'C-Kupplung'), (326, 505, 780, 0, 'Abgang zur', 'Fahrzeugpumpe'), (581, 505, 779, 0, 'Abgang zur', 'Fahrzeugpumpe'), (825, 505, 777, 2, 'Abgang zur', 'Mischanlage'), (1055, 502, 779, 0, 'Abgang', 'zur Pumpe')]
many('Panel_Slots', [bar(u - 6, u + 6, a, b, .0015) for u, a, b, *_ in LEV], BLACK, .3); many('Panel_Levers', [pipe([at(u, a + 45, -.01), at(u, a - 10, .10), at(u, a - 45, .165)], .0065, 6) for u, a, *_ in LEV], DARK, .3)
for c, m in ((0, KNOB), (2, SRED)): many(f'Panel_Knobs_{c}', [turned([(.004, -.021), (.016, -.014), (.021, 0), (.016, .014), (.004, .021)], at(u, a - 56, .182), (0, .85, .5), 12) for u, a, b, k, *_ in LEV if k == c], m, .25)
for i, (u, a, b, k, t0, t1) in enumerate(LEV):
    for j, (t, v) in enumerate(((t0, a - 50), (t1, a - 33), ('Zu', a - 16), ('Auf', b + 28))): text(f'Panel_Print_{i}{j}', t, u, v, .0095)
for i, (u, v) in enumerate(((113, 126), (1024, 112))):
    x, _, z = at(u, v); many(f'Panel_Gauge_{i}', [turned([(.036, 0), (.036, .014), (.031, .017)], (x, PY, z), Y, 24)], DARK, .2); mark(f'Panel_Dial_{i}', (x, PY + .0175, z), (-1, 0, 0), Z, .060, .060, LABEL, outline=[(math.cos(t), math.sin(t)) for t in (2 * math.pi * i / 20 for i in range(20))], size=.2)
    many(f'Panel_Needle_{i}', [block((x - .0010, x + .0010), (PY + .0205, PY + .0212), (z - .004, z + .021))] + [block((x + .024 * math.sin(t) - .0012, x + .024 * math.sin(t) + .0012), (PY + .0202, PY + .0208), (z + .024 * math.cos(t) - .0012, z + .024 * math.cos(t) + .0012)) for t in (math.pi * k / 6 for k in range(-5, 6))], BLACK, .06)
    text(f'Panel_Print_T{i}0', 'Temperatur', u, 20, .0095); text(f'Panel_Print_T{i}1', f'Tank {i + 1}', u, 37, .0095)
many('Panel_Handles', [pipe([at(u, 240), at(u, 262, .055), at(u, 600, .055), at(u, 622)], .009, 8) for u in (168, 979)], DARK, .3)
bolts('Panel_Bolts', [(at(u, v), Y) for u, v in ((346, 348), (797, 347), (722, 576), (760, 576), (722, 638), (760, 638), (152, 830), (196, 830), (962, 826), (1006, 826), (12, 24), (1138, 24))], .007, .006, DARK, .1)
blocks('Panel_Switch', [(sgn(1, (at(700, 0)[0], at(644, 0)[0])), (PY, PY + .022), (at(0, 610)[2], at(0, 596)[2]))], SRED, .1, .002); text('Panel_Print_S0', 'Ein', 672, 578, .0085); text('Panel_Print_S1', 'Notaus', 672, 640, .0085)
# small print: nobody can read it on the photos, so words are strokes of their length
text('Panel_Print_W0', 'Achtung!', 372, 172, .0110); text('Panel_Print_W1', 'Achtung!', 778, 166, .0090)
WORDS = [(194, 314, (13, 10, 14, 38)), (203, 314, (42, 5, 46)), (212, 314, (8, 16, 26, 14, 30)), (221, 314, (11, 18, 40)), (238, 314, (19, 28, 54)), (247, 314, (10, 38)), (256, 314, (11, 36, 22, 38)), (184, 738, (40, 46)), (193, 742, (30, 50)), (241, 720, (36, 20, 48)), (250, 726, (50, 34))]
printed('Panel_Print_Small', [stroke(u + sum(w[:i]) + 3 * i, u + sum(w[:i + 1]) + 3 * i, v - 1.8, v + 1.8) for v, u, w in WORDS for i in range(len(w))])
# diagram of the pipes, simplified after 055
PIPES = [((502, 68), (502, 355)), ((502, 78), (648, 78)), ((510, 78), (510, 130), (595, 130)), ((595, 78), (595, 200)), ((562, 100), (595, 100)), ((595, 108), (622, 108), (622, 262)), ((595, 137), (510, 137), (510, 182)), ((538, 165), (538, 270)), ((502, 184), (562, 184), (562, 285)), ((528, 184), (528, 240)), ((575, 150), (575, 285)), ((585, 184), (585, 285)), ((595, 232), (612, 232), (612, 285)),
         ((502, 250), (550, 250)), ((562, 285), (585, 285)), ((622, 262), (642, 262), (642, 320), (632, 320)), ((528, 270), (528, 293)), ((506, 293), (550, 293), (550, 343), (506, 343), (506, 293)), ((506, 316), (550, 316)), ((550, 322), (600, 322), (600, 285)), ((612, 302), (632, 302), (632, 332), (612, 332), (612, 302)), ((612, 317), (632, 317)), ((622, 285), (622, 302)), ((502, 350), (560, 350)), ((560, 353), (648, 353)),
         ((722, 208), (738, 208), (738, 234), (722, 234), (722, 208)), ((722, 221), (738, 221)), ((752, 208), (800, 208)), ((752, 208), (752, 234), (772, 234), (772, 208)), ((752, 221), (790, 221)), ((752, 264), (788, 264), (788, 326), (752, 326), (752, 264)), ((752, 284), (775, 284), (775, 306), (752, 306))]
printed('Panel_Print_Pipes', [e for q in PIPES for e in line(*q)] + ring(550, 100, 9) + ring(552, 158, 9) + ring(528, 262, 5) + ring(622, 275, 5))
printed('Panel_Print_Valves', [stroke(u - 3, u + 3, v - 3.5, v + 3.5) for u, v in ((538, 200), (562, 205), (575, 200), (585, 205), (612, 250), (538, 232), (575, 240), (595, 160), (622, 180), (528, 215))])
# control box with a sloping face, junction box below it
q = [(.0, 2.345), (.105, 2.355), (.125, 2.425), (.020, 2.540), (0, 2.540)]; BX = (at(568, 0)[0], at(338, 0)[0]); prism('Panel_Box', [(PY + d, z) for d, z in q], 'x', *BX, ALU, .004); FN = V((0, .115, .105)).normalized(); FU = V((0, -.105, .115)).normalized(); FC = V(((BX[0] + BX[1]) / 2, PY + .0725, 2.4825))
on = lambda a, b, d=0.: tuple(FC - X * a + FU * b + FN * d); mark('Panel_Box_Face', on(0, 0), -X, FU, .216, .142, BLACK, size=.2, lift=.0008)
KN = [(a, b) for b in (.040, 0, -.040) for a in (-.080, -.048, -.016, .016, .048, .080)]; many('Panel_Box_Knobs', [turned([(.0075, 0), (.0075, .010), (.0055, .012)], on(a, b, .001), FN, 10) for i, (a, b) in enumerate(KN) if i % 5 != 3], DARK, .06); many('Panel_Box_Lamps', [turned([(.0055, 0), (.0055, .004), (.002, .007)], on(a, b, .001), FN, 10) for i, (a, b) in enumerate(KN) if i % 5 == 3], SRED, .06)
for i, (a, b) in enumerate(KN): mark(f'Panel_Print_K{i}', on(a, b + .0165, .001), -X, FU, .018, .0035, LABEL, size=.06, lift=.0006)
box('Panel_Junction', (at(520, 0)[0], at(345, 0)[0]), (PY, PY + .055), (2.195, 2.280), ALU, .004); many('Panel_Cables', [pipe(bend([(.170, PY + .06, 2.35), (.170, PY + .06, 2.315), (.120, PY + .03, 2.31), (.120, PY + .03, 2.27)], .02, 4), .012, 8)] + [pipe([(x, PY + .03, 2.20), (x + .01, PY + .04, 2.10), (x + .06 * i, PY - .02, 1.95 - .05 * i), (x + .10 * i, PY - .12, 1.86)], .009, 6) for i, x in enumerate((.09, .12, .15, .18))], BLACK, .4)
many('Panel_Pipes', [turned([(.045, 0), (.045, .62)], (x, PY - .13, F + .03), Z, 16) for x in (-.33, -.12, .12, .33)] + [turned([(.045, -.55), (.045, .55)], (0, PY - .13, 2.19), X, 16)], GREEN)
# hoses from panel to both tanks [063, 053]
for s, y1 in ((-1, RACKS[0][1] - .30), (1, RACKS[1][1] - .30)): many(f'Tank_Hose_{s}', [pipe(bend([(s * .18, PY - .10, 2.60), (s * .18, PY - .10, 3.00), (s * .18, PY - .30, 3.04), (s * .16, y1 + .15, 3.04), (s * .16, y1, 3.0), (s * .16, y1, 2.80)], .12, 5), .032, 12)], BLACK); coupling(f'Tank_Hose_Coupling_{s}', (s * .16, y1, 2.80), Z, .060, BRASS); coupling(f'Tank_Hose_Coupling_P{s}', (s * .18, PY - .10, 2.66), Z, .060, BRASS)

# ==== left, front: stack of the heater on its shelf, manifold along the edge, valves [026, 036, 037]
LY = (-1.24, -.20); box('Manifold_Shelf', (-1.14, -.62), LY, (1.880, 1.892), GREEN, .002); many('Manifold_Frame', [block((-1.14, -1.128), LY, (1.845, 1.892))] + [block((x, x + .03), (y, y + .03), (F, 1.88)) for x in (-1.14, -.65) for y in (LY[0], LY[1] - .03)] + [block((-1.14, -.62), (y, y + .006), (1.66, 1.88)) for y in (LY[1] - .006,)], GREEN)
lathe('Stack_Spare', [(.090, 0), (.090, .98), (.087, .98), (.087, .004)], (-.93, -1.03, 1.892), STACK, 28, 'z'); many('Stack_Handles', [pipe([(-.93, -1.03 + s * .088, 2.42), (-.93, -1.03 + s * .125, 2.40), (-.93, -1.03 + s * .125, 2.30), (-.93, -1.03 + s * .088, 2.28)], .006, 6) for s in (-1, 1)], DARK, .25)
lathe('Manifold_Left', [(.05, 0), (.078, .01), (.078, .97), (.05, .98)], (-1.00, -1.20, 1.745), GREEN, 24, 'y'); coupling('Manifold_Left_End', (-1.00, -.20, 1.745), Y, .098, BRASS)
many('Manifold_Levers', [pipe([(-1.13, -.12, 1.76), (-1.14, -.02, 1.90), (-1.14, .06, 1.99)], .009, 6), pipe([(-1.13, -.32, 1.76), (-1.14, -.22, 1.92), (-1.14, -.14, 2.01)], .009, 6)], GREEN, .4); many('Manifold_Lever_Knobs', [turned([(.004, -.021), (.016, -.014), (.021, 0), (.016, .014), (.004, .021)], p, Z, 12) for p in ((-1.14, .07, 2.00), (-1.14, -.13, 2.02))], KNOB, .25)
many('Pump_Pipes', [pipe(bend([(-1.00, -.13, 1.745), (-1.00, .10, 1.745), (-1.00, .24, 1.80), (-.95, .36, 1.98), (-.90, .47, 2.03)], .10, 5), .052, 14), pipe(bend([(-.80, -.05, 1.70), (-.80, .02, 2.00), (-.80, .16, 2.02), (-.80, .30, 2.02)], .10, 5), .052, 14)], GREEN)
coupling('Pump_Coupling_0', (-.975, .30, 1.90), (.15, .55, .75), .092, ALU, False); coupling('Pump_Coupling_1', (-.90, .46, 2.03), (0, 1, .1), .080, BRASS, False); coupling('Pump_Coupling_2', (-.80, .24, 2.02), Y, .085, BRASS, False); coupling('Pump_Coupling_3', (-1.05, .16, 1.75), -X, .080, BRASS)
many('Pump_Drain_Post', [block((-1.05, -.95), (.12, .20), (F, 1.70))], GREEN, .3)


# ==== two pumps TS 4/5 with engine in carrying frames, left and right at the front [026, 036, 063, 054]
def pump(n, cx, cy, turn=1):
    p = lambda x, y, z: (cx + turn * x, cy + y, F + z); bx = lambda x, y, z: (tuple(sorted((cx + turn * x[0], cx + turn * x[1]))), (cy + y[0], cy + y[1]), (F + z[0], F + z[1]))
    many(f'Pump_Frame_{n}', [pipe(bend([p(x, -.30, .04), p(x, -.30, .62), p(x, .30, .62), p(x, .30, .04)], .07, 4), .014, 10) for x in (-.26, .26)] + [pipe([p(-.26, y, z), p(.26, y, z)], .012, 8) for y in (-.30, .30) for z in (.10, .50)] + [pipe([p(x, -.30, .10), p(x, .30, .10)], .012, 8) for x in (-.26, .26)], GREEN, 1)
    blocks(f'Pump_Engine_{n}', [bx((-.16, .16), (-.06, .22), (.12, .36))], ALU, None, .02); blocks(f'Pump_Engine_Top_{n}', [bx((-.13, .13), (-.04, .19), (.36, .42))], DARK, None, .015); blocks(f'Pump_Tank_{n}', [bx((-.19, .19), (-.10, .24), (.43, .57))], BLACK, None, .03)
    many(f'Pump_Fins_{n}', [block(*bx((-.175, .175), (-.05 + .02 * i, -.044 + .02 * i), (.16, .34)), .001) for i in range(13)], DARK, .3); lathe(f'Pump_Muffler_{n}', [(.03, -.10), (.055, -.09), (.055, .09), (.03, .10)], p(-.20, .10, .30), STACK, 18, 'y')
    lathe(f'Pump_Casing_{n}', [(.05, -.09), (.12, -.07), (.145, -.02), (.145, .03), (.10, .06)], p(0, -.17, .26), GREEN, 28, 'y'); many(f'Pump_Outlet_{n}', [turned([(.040, 0), (.040, .13)], p(-.05, -.16, .36), Z, 14), turned([(.048, 0), (.048, .06)], p(0, -.24, .26), -Y, 14)], GREEN, .4); coupling(f'Pump_Suction_{n}', p(0, -.30, .26), -Y, .075, BRASS); coupling(f'Pump_Pressure_{n}', p(-.05, -.16, .49), Z, .055, BRASS)
    many(f'Pump_Handwheel_{n}', [pipe([p(.055 * math.cos(t) - .05, .055 * math.sin(t) - .16, .61) for t in (2 * math.pi * i / 14 for i in range(14))], .008, 6, True), pipe([p(-.105, -.16, .61), p(.005, -.16, .61)], .005, 5)], DARK, .3); blocks(f'Pump_Skid_{n}', [bx((x, x + .05), (-.32, .32), (0, .04)) for x in (-.27, .22)], GREEN, .4)


pump('L', -.86, .38, 1); pump('R', .86, .36, -1)
# ==== water heater between the pumps, its stack at the front on the right, box for its parts across at the front board [036, 037, 056, 063]
box('Heater', (-.42, .42), (-.58, .02), (F + .05, 2.12), GREEN, .012); boxes('Heater_Feet', [((x, x + .08), (-.56, 0), (F, F + .05)) for x in (-.40, .32)], DARK); box('Heater_Lid', (-.44, .44), (-.60, .04), (2.12, 2.145), GREEN, .006); prism('Heater_Bulge', [(.02, 2.08), (.055, 2.04), (.055, 1.78), (.02, 1.74)], 'x', -.30, .16, GREEN, .003); mark('Heater_Label', (-.07, .0555, 1.92), (-1, 0, 0), Z, .12, .17, LABEL, size=.3)
many('Heater_Louvres', [block((-.32, .32), (-.588, -.578), (1.74 + .045 * i, 1.755 + .045 * i), .002) for i in range(7)], GREEN, .3)
lathe('Heater_Stack', [(.110, 0), (.110, .42), (.118, .425), (.118, .45), (.105, .46), (.105, .98), (.100, .98), (.100, .47)], (.62, .60, 2.02), STACK, 28, 'z'); many('Heater_Stack_Clamp', [block((.50, .74), (.70, .735), (2.10, 2.14)), block((.50, .74), (.70, .735), (2.36, 2.40))], GREEN, .4)
box('Front_Box', (-1.00, .48), (.52, .725), (2.38, 2.66), GREEN, .008); box('Front_Box_Lid', (-1.01, .49), (.505, .727), (2.66, 2.685), GREEN, .006); boxes('Front_Box_Latches', [((x - .015, x + .015), (.505, .520), (2.59, 2.68)) for x in (-.75, -.25, .25)], DARK, .2); many('Front_Box_Posts', [block((x, x + .05), (.68, .725), (F, 2.38)) for x in (-1.0, -.28, .43)], GREEN)

# ==== rear left: dry mixer funnel before the rear end of the tank, crank jack at the edge [011, 038, 034]
lathe('Mixer_Funnel', [(.045, 0), (.045, .10), (.215, .40), (.225, .62), (.232, .63), (.222, .63), (.212, .41), (.040, .105)], (-.42, -4.52, F + .30), GREEN, 32, 'z'); many('Mixer_Legs', [pipe([(-.42 + .20 * math.cos(t), -4.52 + .20 * math.sin(t), F + .70), (-.42 + .23 * math.cos(t), -4.52 + .23 * math.sin(t), F)], .013, 8) for t in (.5, 2.6, 4.7)], GREEN, .6); lathe('Mixer_Base', [(.05, -.20), (.05, .20)], (-.42, -4.52, F + .28), GREEN, 16); coupling('Mixer_Coupling', (-.62, -4.52, F + .28), -X, .070, ALU)
many('Jack', [block((-1.13, -1.07), (-4.36, -4.30), (F, 2.36)), block((-1.14, -1.06), (-4.40, -4.375), (1.98, 2.34)), block((-1.14, -1.06), (-4.285, -4.26), (1.98, 2.34)), block((-1.14, -1.06), (-4.40, -4.26), (2.34, 2.36))], GREEN); many('Jack_Crank', [pipe([(-1.10, -4.33, 2.36), (-1.10, -4.33, 2.40), (-1.10, -4.24, 2.42), (-1.10, -4.24, 2.47)], .008, 7)], DARK, .3); lathe('Jack_Screw', [(.012, 0), (.012, .33)], (-1.045, -4.33, 2.0), ALU, 10, 'z')

for o in col.objects: o['part'] = 'load'
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects if o.type == 'MESH')
with bpy.data.libraries.load(SOURCE) as (a, b): b.objects = [n for n in a.objects if not re.match(r'(Fuel|Mark_Fuel|Hook|Cable|Canvas)', n)]
for o in b.objects:
    if o and o.type in ('MESH', 'CURVE', 'EMPTY'): col.objects.link(o); o['part'] = 'truck'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'decon.blend')); print('MODEL DONE', len(col.objects), 'triangles of the equipment', tris)

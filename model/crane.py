"""Model of the loading crane Atlas AK 3006 BW 19 on the bed of the KAT1 10 t (type 464), with its two outriggers and the rack for their foot plates. The truck stays that of the KAT1 mod and is only loaded for the pictures.
Sizes: cameras of the straight side photos _DSC5319, 5327 (folded) and 0828 (raised) solved from the boards, posts and wheels of the truck; the reach plate on the boom gives the ways of the extensions. Numbers in brackets are photos of refs/ulrich_464; what is guessed is in PLAN.md, Estimates.
The crane is built in its own frame and in its zero position: middle of the slewing ring on the planks, boom level and to the front, extensions in, seat up. crane_pose.py knows the joints and folds it.
Property 'part': base, slew, barrel, rod, boom, ext_1, ext_2, rope, fall, hook, seat, leg_l, leg_r, truck. Run: blender -b --factory-startup -P model/crane.py   -> crane.blend"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from closeup import *
import crane_pose as J
SOURCE = os.path.normpath(os.path.join(HERE, '..', '..', 'kat1_dev', 'model', 'kat1_10t.blend'))
STEEL = mat('Boom_Steel', (.10, .10, .105), .45); CHROME = mat('Chrome', (.5, .5, .5), .3); BRASS = mat('Brass', (.45, .33, .10), .35); SRED = mat('Signal_Red', (.55, .05, .014), .4); GO = mat('Button_Green', (.02, .22, .06), .4); SEAT = mat('Seat', (.03, .03, .032), .7); YELLOW = mat('Button_Yellow', (.6, .45, .03), .5)
both = (-1, 1); sgn = lambda s, a: tuple(sorted((s * a[0], s * a[1]))); PV, CP_, FT, HG = J.LOCAL['boom'], J.PIN, J.LOCAL['barrel'], J.LOCAL['seat']
B = lambda u, w, x=0: V((x, PV[1] + u, PV[2] + w))      # place on the boom: along it from its hinge, across it upwards
yz = lambda q: [(PV[1] + u, PV[2] + w) for u, w in q]
arc = lambda c, r, a, b, n: [(c[0] + r * math.cos(math.radians(a + (b - a) * i / n)), c[1] + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def letters(name, t, at, right, up, h, m=LABEL, lift=.0012, middle=True):
    """flat text, h: height of the capitals"""
    c = bpy.data.curves.new(name, 'FONT'); c.body = t; c.size = h * 1.4; c.resolution_u = 2; c.align_x = 'CENTER' if middle else 'LEFT'; o = bpy.data.objects.new(name, c); col.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); r, u = V(right).normalized(), V(up).normalized(); n = r.cross(u); me.transform(Matrix((r, u, n)).transposed().to_4x4()); me.transform(Matrix.Translation(V(at) + n * lift)); me.materials.clear(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return small(o, .2)


from mathutils import Matrix


# ==== fixed: ring on the bed, chequered plate, guard angles [287, 288, 289, 165]
k = names()
lathe('Ring_Low', [(.05, .012), (.405, .012), (.405, .088), (.398, .094), (.05, .094)], (0, 0, 0), GREEN, 48, 'z')
prism('Floor_Plate', [(-.50, -.50), (.44, -.50), (.60, -.34), (.60, .34), (.44, .50), (-.50, .50)], 'z_', .001, .008, GREEN, .001)
rng = [(x, y) for x in [-.46 + .055 * i for i in range(20)] for y in [-.47 + .055 * i for i in range(18)] if math.hypot(x, y) > .43 and x + abs(y) < .90]
many('Floor_Plate_Tears', [([V((x + a * c - b * s, y + a * s + b * c, h)) for a, b, h in ((-.017, 0, .008), (0, .0045, .008), (.017, 0, .008), (0, -.0045, .008), (0, 0, .0105))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]) for i, (x, y) in enumerate(rng) for c, s in [((.7, .7), (.7, -.7))[(round((x + .46) / .055) + round((y + .47) / .055)) % 2]]], GREEN, .06, look=Z)
for s in both:
    prism(f'Guard_{s}', [(-.42, .008), (.62, .008), (.62, .045), (.55, .112), (-.42, .112)], 'y', *sgn(s, (.500, .507)), GREEN, .0015); boxes(f'Guard_Foot_{s}', [((-.42, .62), sgn(s, (.45, .502)), (.008, .014))], GREEN)
bolts('Guard_Bolts', [((x, s * .472, .014), Z) for s in both for x in (-.36, -.05, .30, .57)], .010, .008); part('base', k)

# ==== turning column [165, 271, 274, 280, 287, _DSC0828, _DSC5319]
k = names()
lathe('Ring_Top', [(.05, .096), (.408, .096), (.415, .100), (.415, .126), (.410, .131), (.05, .131)], (0, 0, 0), GREEN, 48, 'z')
at = [(.372 * math.cos(a), .372 * math.sin(a)) for a in (2 * math.pi * (i + .5) / 24 for i in range(24)) if .372 * math.sin(a) > -.24]
many('Ring_Nuts', [p for x, y in at for p in (turned([(.019, 0), (.019, .020), (.016, .023)], (x, y, .131), Z, 6), turned([(.016, .020), (.016, .032), (.011, .041), (.004, .044)], (x, y, .131), Z, 10))], GREEN, .12)
F = [(.035, .131), (-.150, .90), (-.235, 1.17)] + arc((PV[1], PV[2]), .085, 0, 180, 10)[1:-1] + [(-.415, 1.17), (-.415, .985), (-.255, .82), (-.105, .131)]
for s in both:
    n = 'LR'[s > 0]; prism(f'Beam_{n}', F, 'x', *sgn(s, (.140, .152)), GREEN, .002); prism(f'Beam_Out_{n}', F, 'x', *sgn(s, (.205, .217)), GREEN, .002)
    # box between the two cheeks, set back a little
    prism(f'Beam_Box_{n}', [(.028, .131), (-.156, .90), (-.243, 1.165), (-.407, 1.165), (-.407, .99), (-.249, .825), (-.098, .131)], 'x', *sgn(s, (.150, .207)), GREEN)
    seams(f'Beam_Seams_{n}', [([(s * .218, y, .133) for y in (-.10, .03)], False), ([(s * .139, y, .133) for y in (-.10, .03)], False)])
    many(f'Beam_Boss_{n}', [cyl((s * .217, PV[1], PV[2]), (s, 0, 0), .066, .018, 28), cyl((s * .217, PV[1] + .03, PV[2] - .186), (s, 0, 0), .044, .010, 24)], GREEN)
    many(f'Beam_Hole_{n}', [turned([(.030, .0106), (.030, .0112)], (s * .217, PV[1] + .03, PV[2] - .186), (s, 0, 0), 20)], DARK, .1)
    lathe(f'Beam_Pin_{n}', [(.044, 0), (.044, .022), (.040, .026), (.016, .026), (.016, .020), (.004, .020)], (s * .217, PV[1], PV[2]), SRED if s > 0 else GREEN, 24, 'x') if s > 0 else lathe(f'Beam_Pin_{n}', [(.044, 0), (.044, -.022), (.040, -.026), (.004, -.026)], (s * .217, PV[1], PV[2]), GREEN, 24, 'x')
lathe('Pivot_Pin', [(.034, -.145), (.034, .145)], (0, PV[1], PV[2]), DARK, 20, 'x')
boxes('Beam_Ties', [((-.14, .14), (-.30, -.285), (.55, .70)), ((-.14, .14), (-.20, -.185), (.16, .30))], GREEN)
for s in both: many(f'Barrel_Bearing_{s}', [block(sgn(s, (.108, .132)), (FT[1] - .05, FT[1] + .05), (.131, .262)), cyl((s * .132, FT[1], FT[2]), (s, 0, 0), .036, .012, 20)], GREEN)

# shroud: a tube cut off at a slant, its edges turned in; slot and instruction plate at the back
sh = []; n = 26; R0, R1 = .400, .394; y0, y1, z0, z1 = -.060, -.285, .140, .905
for z in [z0 + (z1 - z0) * i / 10 for i in range(11)]:
    y = y0 + (y1 - y0) * (z - z0) / (z1 - z0); a = math.asin(y / R0); sh.append([(math.pi - a) + (math.pi + 2 * a) * i / n for i in range(n + 1)])
g = lambda r: [V((r * math.cos(t), r * math.sin(t), z0 + (z1 - z0) * j / 10)) for j, q in enumerate(sh) for t in q]; w = n + 1
q = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(10) for i in range(n) if not (j == 3 and n // 2 - 3 <= i < n // 2 + 3)]
m = len(g(R0)); rim = [i for i in range(w)] + [j * w + n for j in range(1, 11)] + [10 * w + i for i in reversed(range(n))] + [j * w for j in reversed(range(1, 10))]
slot_ = [3 * w + i for i in range(n // 2 - 3, n // 2 + 4)] + [4 * w + i for i in reversed(range(n // 2 - 3, n // 2 + 4))]
smooth(mesh('Shroud', g(R0) + g(R1), q + [tuple(m + i for i in f) for f in q] + [(a, b, m + b, m + a) for l in (rim, slot_) for a, b in zip(l, l[1:] + l[:1])], GREEN), 40)
for s in both:      # edges, holders to the beams, screws
    e = [V((s * math.sqrt(R0 ** 2 - y ** 2), y, z)) for y, z in ((y0 + (y1 - y0) * i / 8, z0 + (z1 - z0) * i / 8) for i in range(9))]; many(f'Shroud_Edge_{s}', [([p + V(d) for p in e for d in ((0, 0, 0), (-s * .030, .004, 0), (-s * .030, -.001, 0), (0, -.005, 0))], [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(8) for j in range(4)] + [(0, 1, 2, 3), (32, 33, 34, 35)])], GREEN)
    boxes(f'Shroud_Holder_{s}', [(sgn(s, (.21, .372)), (-.125, -.085), (.200, .208)), (sgn(s, (.21, .325)), (-.265, -.225), (.700, .708))], GREEN)
    bolts(f'Shroud_Bolts_{s}', [(V((s * math.cos(t), math.sin(t), 0)) * R0 + V((0, 0, z)), (s * math.cos(t), math.sin(t), 0)) for t, z in ((-.27, .175), (-.27, .205), (-.42, .175), (-.42, .205), (-.90, .84))], .009, .007, CHROME, .1)
pl = lambda t, z, r: V((r * math.cos(-math.pi / 2 + t), r * math.sin(-math.pi / 2 + t), z)); T_ = [-.24 + .06 * i for i in range(9)]
many('Shroud_Plate', [([pl(t, z, .4035) for z in (.50, .80) for t in T_], [(i, i + 1, 10 + i, 9 + i) for i in range(8)])], LABEL, .2, look=(0, -1, 0))
many('Shroud_Plate_Print', [([pl(t, z, .4045) for z in (h, h + .006) for t in (a, (a + b) / 2, b)], [(0, 1, 4, 3), (1, 2, 5, 4)]) for i in range(15) for h in (.765 - i * .017,) for a, b in ((-.20, -.20 + .40 * (.6 + .4 * abs(math.sin(i * 2.1)))),)], DARK, .06, look=(0, -1, 0))

# bracket round the cylinder with the eye for the hook [274, 280, _DSC0828]
C_ = [(-.175, -.10), (-.175, .16)] + [(.175 * -math.cos(t), .19 + .165 * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))] + [(.175, .16), (.175, -.10)]; I_ = [(-.153, -.10), (-.153, .16)] + [(.153 * -math.cos(t), .19 + .143 * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))] + [(.153, .16), (.153, -.10)]
prism('Bracket', C_ + I_[::-1], 'z_', .715, .800, GREEN, .002)
for s in both: boxes(f'Bracket_Plate_{s}', [(sgn(s, (.140, .19)), (-.120, -.060), (.675, .840))], GREEN); bolts(f'Bracket_Bolts_{s}', [((s * .19, y, z), (s, 0, 0)) for y in (-.105, -.075) for z in (.692, .712, .808, .826)], .010, .009)
bolts('Bracket_Nuts', [((x, .355, .760), Y) for x in (-.045, .045)], .013, .010, CHROME, .1)
o = prism('Bracket_Eye', [(-.05, .74), (.05, .74), (.05, .675)] + [(.05 * math.cos(t), .665 - .05 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))] + [(-.05, .675)], 'y', .305, .333, GREEN, .002); cut(o, lathe('t', [(.027, -.1), (.027, .1)], (0, .32, .662), GREEN, 20, 'y'), 'DIFFERENCE')

# two serrated steps on the left beam [274, 164]
for i, (y, z, r) in enumerate(((-.06, .600, 20), (-.20, 1.035, 20))):
    K = Matrix.Translation(V((-.330, y, z))) @ Matrix.Rotation(math.radians(r), 4, 'Z'); W2, D2 = .125, .085; k0 = names()
    for a, b, ax in (((-W2, D2), (W2, D2), 0), ((-W2, -D2), (W2, -D2), 0), ((-W2, -D2), (-W2, D2), 1), ((W2, -D2), (W2, D2), 1)):
        L = math.dist(a, b); c = max(2, round(L / .022)); pr = [(0, 0), (L, 0)] + [(L * (1 - j / (2 * c)), .040 + (.010 if j % 2 else 0)) for j in range(2 * c + 1)]
        o = prism(f'Step_{i}_{a}{b}', pr, 'y', -.0025, .0025, GREEN); o.data.transform(K @ Matrix.Translation(V((*a, 0))) @ (Matrix.Rotation(math.pi / 2, 4, 'Z') if ax else Matrix()))
    many(f'Step_Grid_{i}', [block((-W2 + .024 * j - .0015, -W2 + .024 * j + .0015), (-D2, D2), (.018, .034), .0005) for j in range(1, 11)] + [block((-W2, W2), (a - .0015, a + .0015), (.018, .034), .0005) for a in (-.042, 0, .042)], GREEN, .13).data.transform(K)
    prism(f'Step_Arm_{i}', [(-.217, z - .11), (-.217, z + .012), (-.40, z + .012), (-.40, z - .01)], 'y', y - .012, y + .012, GREEN, .002)

# valve block, hoses and pipes in front of and beside the cylinder [271, 274, _DSC0828]
blocks('Valve_Column', [((-.030, .030), (.158, .205), (.500, .590)), ((-.018, .018), (.150, .200), (.590, .625)), ((.045, .060), (.13, .20), (.52, .57))], DARK, None, .004)
bolts('Valve_Column_Nuts', [((-.015, .205, .565), Y), ((.015, .205, .525), Y), ((0, .18, .625), Z)], .012, .012, CHROME, .1)
boxes('Manifold', [((.190, .202), (.06, .19), (.255, .365))], GREEN)
for i, (y, z) in enumerate(((.095, .290), (.155, .290), (.095, .335), (.155, .335))):
    many(f'Manifold_End_{i}', [turned([(.013, 0), (.013, .022), (.010, .024), (.010, .045)], (.19, y, z), (-1, 0, 0), 6)], CHROME, .1); t = (-.012, .012)[i % 2]
    cable(f'Column_Hose_{i}', [(.150, y, z), (.09, y + .10, z - .03 - .015 * i), (.02 + t, .20 + .02 * i, .235 + .02 * i), (-.05 + t, .19, .33), (t, .185 + .012 * (i > 1), .495)], .0105, BLACK, 10, .12)
    cable(f'Manifold_Pipe_{i}', [(.202, y, z), (.235, y, z - .02), (.24, y - .02, .20), (.22, .02 - .03 * i, .150)], .007, GREEN, 8, .12)
for i, x in enumerate((-.022, .022)): cable(f'Barrel_Pipe_{i}', [(x, .175, .62), (x * 1.5, .170, .67), (x * 2.6, .150, .71), (x * 2.8, .135, .82)], .006, GREEN, 8, .12)
# hoses behind the cylinder, up to boom and seat
for i, x in enumerate((-.09, -.045, 0, .045, .09)): cable(f'Rise_Hose_{i}', [(x, -.16, .135), (x, -.20, .45), (x * .95, -.335, .90), (x * 1.0, -.455, 1.10), (x, -.470, 1.21), (x, -.39, 1.30)], .0115, BLACK, 10, .12)
for i in range(6): cable(f'Seat_Hose_{i}', [(-.245 - .016 * (i % 3), -.250 - .02 * (i // 3), .50), (-.26 - .016 * (i % 3), -.330 - .02 * (i // 3), .85), (-.275 - .016 * (i % 3), -.425 - .02 * (i // 3), 1.06), (-.335 - .013 * (i % 3), -.415 - .018 * (i // 3), 1.17)], .0095, BLACK, 10, .12)
# bearing of the seat's arm on the left beam
many('Seat_Bearing', [cyl((-.217, HG[1], HG[2]), (-1, 0, 0), .050, .080, 24), block((-.30, -.217), (HG[1] - .03, HG[1] + .03), (HG[2] - .11, HG[2] - .02))], GREEN)
# the crane's own light switch box and lamp cable stay away (one truck only)
part('slew', k)

# ==== lifting cylinder
k = names(); c = (0, FT[1], FT[2])
lathe('Barrel', [(.03, -.055), (.085, -.050), (.098, -.030), (.098, .600), (.106, .603), (.106, .655), (.100, .660), (.056, .660)], c, GREEN, 36, 'z'); lathe('Barrel_Seal', [(.052, .657), (.062, .657), (.060, .668), (.052, .668)], c, BLACK, 28, 'z')
lathe('Barrel_Trunnion', [(.030, -.130), (.030, .130)], c, DARK, 20, 'x'); seams('Barrel_Seam', [([(.099 * math.cos(t), FT[1] + .099 * math.sin(t), FT[2] + .02) for t in (2 * math.pi * i / 28 for i in range(28))], True)], .004); part('barrel', k)
k = names(); top = J.LENGTH      # modelled upright, then turned to the pin
lathe('Rod', [(.02, top - .640), (.050, top - .640), (.050, top - .045), (.044, top - .040)], c, CHROME, 32, 'z'); lathe('Rod_Piston', [(.05, top - .640), (.082, top - .640), (.082, top - .600), (.05, top - .600)], c, DARK, 28, 'z')
o = lathe('Rod_Eye', [(.028, -.045), (.052, -.045), (.055, -.040), (.055, .040), (.052, .045), (.028, .045)], (0, FT[1], FT[2] + top), DARK, 28, 'x'); boxes('Rod_Neck', [((-.035, .035), (FT[1] - .04, FT[1] + .04), (FT[2] + top - .055, FT[2] + top - .02))], DARK); part('rod', k)

# ==== boom: root of thick plates, first box, winch, cover, reach plates [_DSC5319, 0828, 0829, IMG_0215, IMG_0216]
k = names(); WC, WR = (.81, .49), .205; X1, H0, H1 = .125, -.080, .350
front = lambda w, u0=2.33, lean=-.24: u0 + lean * (w - H0)      # the ends of the boxes lean backwards towards the top
prism('Boom_Box', yz([(.40, H0), (front(H0), H0), (front(H1), H1), (.55, H1), (.20, .10), (.20, H0 + .03)]), 'x', -X1, X1, GREEN, .008)
R = [(-.080, 0)] + arc((0, 0), .080, 180, 125, 4)[1:] + arc(WC, WR + .012, 137, 0, 16) + [(1.022, .30), (.965, .145), (.480, -.115), (.425, -.165)] + arc((CP_[0], CP_[1]), .085, -50, -120, 5) + arc((0, 0), .080, -70, -160, 5)
for s in both:
    n = 'LR'[s > 0]; prism(f'Root_{n}', yz(R), 'x', *sgn(s, (.1235, .1365)), GREEN, .002)
    I = [(.20, .075), (.44, .335), (.66, .335), (.93, .215), (.52, -.03), (.45, .010), (.27, .020)]; many(f'Root_Panel_{n}', [raised(lambda a, b, h: B(a, b, s * (.1365 + h)), fillet(I, .03), [(0, -.001), (.004, .0035), (.012, .0035)])], GREEN)
    many(f'Root_Pin_{n}', [cyl(B(CP_[0], CP_[1], s * .1365), (s, 0, 0), .060, .010, 28)], GREEN); lathe(f'Pin_Cap_{n}', [(.040, 0), (.040, s * .012), (.036, s * .016), (.014, s * .016), (.014, s * .011), (.004, s * .011)], B(CP_[0], CP_[1], s * .1465), SRED if s > 0 else DARK, 24, 'x')
    many(f'Root_Lock_{n}', [slab(B(.19, .145, s * .1365), (s, 0, 0), (0, 1, .8), (-.018, .018), (-.05, .05), (0, .008))], GREEN, .1); bolts(f'Root_Lock_Bolts_{n}', [(B(.16, .12, s * .1445), (s, 0, 0)), (B(.215, .165, s * .1445), (s, 0, 0))], .012, .010, DARK, .1)
    # collar at the front end and strap behind it, bolts in pairs
    for q, (u0, u1) in enumerate(((2.13, 2.335), (1.60, 1.71))):
        le = -.24 if q == 0 else 0; E = [(u0, H0 - .012), (u1, H0 - .012), (u1 + le * (H1 - H0 + .024), H1 + .012), (u0 + le * (H1 - H0 + .024), H1 + .012)]; prism(f'Collar_{q}{n}', yz(E), 'x', *sgn(s, (X1 - .001, X1 + .011)), GREEN, .002)
        for w in (.00, .275): um = (u0 + u1) / 2 + le * (w - H0 + .012); many(f'Collar_Pad_{q}{n}{w}', [slab(B(um, w, s * (X1 + .011)), (s, 0, 0), Z, (-.048, .048), (-.026, .026), (0, .009))], GREEN, .12); bolts(f'Collar_Bolts_{q}{n}{w}', [(B(um + d, w, s * (X1 + .020)), (s, 0, 0)) for d in (-.024, .024)], .013, .006, DARK, .1)
    prism(f'Roller_Bracket_{n}', yz([(2.135, H1), (2.255, H1), (2.245, .47)] + arc((2.205, .485), .042, 0, 180, 8) + [(2.150, .44)]), 'x', *sgn(s, (.098, .106)), GREEN, .002)
for w, o in ((H0 - .012, -1), (H1, 1)): boxes(f'Collar_Bar_{o}', [((-X1, X1), (PV[1] + a + (0 if q or o < 0 else -.24 * .45), PV[1] + b + (0 if q or o < 0 else -.24 * .45)), (PV[2] + w, PV[2] + w + .012)) for q, (a, b) in enumerate(((2.14, 2.33), (1.60, 1.71)))], GREEN)
prism('Boom_Shoe', yz([(2.20, H0 - .012), (2.345, H0 - .012), (2.345, H0 - .032), (2.24, H0 - .045)]), 'x', -.085, .085, DARK, .003); bolts('Boom_Shoe_Bolts', [(B(2.31, H0 - .032, x), -Z) for x in (-.05, 0, .05)], .010, .010)
lathe('Rope_Roller', [(.012, -.095), (.078, -.095), (.078, -.082), (.050, -.074), (.050, .074), (.078, .082), (.078, .095), (.012, .095)], B(2.205, .485), DARK, 28, 'x'); bolts('Roller_Nuts', [(B(2.205, .485, s * .106), (s, 0, 0)) for s in both], .014, .010)
prism('Rope_Cover', yz([(.985, H1), (.985, H1 + .135), (1.690, H1 + .120), (1.690, H1)]), 'x', -.095, .095, GREEN, .004); boxes('Rope_Cover_Mouth', [((-.060, .060), (PV[1] + 1.688, PV[1] + 1.692), (PV[2] + .385, PV[2] + .455))], BLACK); bolts('Rope_Cover_Bolts', [(B(u, H1 + .018, s * .095), (s, 0, 0)) for s in both for u in (1.04, 1.34, 1.64)], .008, .006)
# winch: housing across the boom, motor with block and pipes on the right
smooth(mesh('Winch_Drum', *turned([(.05, 0), (WR, 0), (WR, .272), (.05, .272)], B(*WC, -.1240), X, 40), GREEN)); lathe('Winch_Flange', [(.10, 0), (WR + .018, 0), (WR + .018, .014), (WR + .010, .018), (.150, .018), (.150, .010), (.09, .010)], B(*WC, .1480), GREEN, 40, 'x')
bolts('Winch_Bolts', around(B(*WC, .166), X, WR - .012, 14), .011, .009); bolts('Winch_Cap_Bolts', around(B(*WC, -.1365), -X, .072, 6), .008, .006)
lathe('Winch_Cap', [(.012, 0), (.055, 0), (.055, -.010), (.040, -.014), (.040, -.004), (.004, -.004)], B(*WC, -.1365), GREEN, 28, 'x'); lathe('Winch_Cap_Middle', [(.022, -.003), (.022, -.012), (.004, -.012)], B(*WC, -.1365), BLACK, 16, 'x')
lathe('Winch_Gear', [(.05, .005), (.125, .005), (.125, .030), (.085, .045), (.085, .085), (.05, .085)], B(*WC, .150), GREEN, 32, 'x'); lathe('Winch_Motor', [(.02, 0), (.056, 0), (.060, .004), (.060, .100), (.052, .106), (.02, .106)], B(*WC, .235), GREEN, 24, 'x'); blocks('Winch_Motor_Head', [((.330, .362), (PV[1] + WC[0] - .062, PV[1] + WC[0] + .062), (PV[2] + WC[1] - .062, PV[2] + WC[1] + .062)), ((.238, .300), (PV[1] + .765, PV[1] + .865), (PV[2] + .555, PV[2] + .625))], GREEN, None, .008)
bolts('Winch_Motor_Bolts', [(B(WC[0] + a, WC[1] + b, .362), X) for a in (-.045, .045) for b in (-.045, .045)] + [(B(u, .625, .27), Z) for u in (.785, .845)], .009, .008)
for i, (p, r, m_) in enumerate((([B(.77, .595, .27), B(.70, .625, .27), B(.60, .60, .245), B(.40, .47, .20), B(.20, .26, .12), B(.05, .16, .07)], .017, BLACK), ([B(.75, .545, .34), B(.66, .575, .33), B(.52, .54, .26), B(.33, .37, .185), B(.15, .22, .10), B(.03, .15, .04)], .013, BLACK), ([B(.86, .60, .29), B(.93, .60, .33), B(.955, .50, .36), B(.90, .40, .37), B(.84, .41, .345)], .010, GREEN), ([B(.78, .60, .30), B(.70, .60, .36), B(.66, .50, .385), B(.70, .42, .375), B(.78, .43, .345)], .010, GREEN), ([B(.62, .50, .30), B(.48, .47, .215), B(.28, .30, .165), B(.10, .17, .02)], .011, BLACK))): cable(f'Winch_Hose_{i}', p, r, m_, 10, .15 if i < 2 else .1)
many('Winch_Fittings', [turned([(r * 1.5, 0), (r * 1.5, .03), (r * 1.25, .034)], B(*p), d, 6) for p, r, d in (((.765, .597, .27), .017, (0, -1, .2)), ((.745, .547, .34), .013, (0, -1, .2)), ((.865, .60, .29), .010, (0, 1, 0)), ((.785, .43, .345), .010, (0, -1, 0)))], CHROME, .1)
# guard bar round the motor, sloping cover, red box and valve below it
G_ = [(.1365, .47), (.300, .47), (.385, .56), (.385, 1.02), (.330, 1.085), (.126, 1.085)]; g2 = fillet(G_, [0, .03, .04, .06, .03, 0]); P_ = [V((x, PV[1] + u, 0)) for x, u in g2]; many('Winch_Guard', [swept([p + Z * (PV[2] + .300) for p in P_], [(-.004, -.036), (.004, -.036), (.004, .036), (-.004, .036)], Z, False)], GREEN)
prism('Winch_Guard_Cover', [(.392, PV[2] + .320), (.397, PV[2] + .320), (.397, PV[2] + .235), (.262, PV[2] + .020), (.150, PV[2] + .020), (.150, PV[2] + .025), (.259, PV[2] + .025), (.392, PV[2] + .237)], 'y', PV[1] + .74, PV[1] + .90, GREEN, .001); bolts('Winch_Guard_Bolts', [(B(u, .300, .397), X) for u in (.77, .87)], .011, .009, CHROME, .1)
blocks('Limit_Box', [((.165, .215), (PV[1] + .94, PV[1] + 1.03), (PV[2] + .115, PV[2] + .245))], SRED, None, .004); blocks('Boom_Valve', [((.136, .200), (PV[1] + 1.045, PV[1] + 1.135), (PV[2] + .040, PV[2] + .255)), ((.200, .245), (PV[1] + 1.055, PV[1] + 1.100), (PV[2] + .165, PV[2] + .210)), ((.200, .235), (PV[1] + 1.060, PV[1] + 1.095), (PV[2] + .060, PV[2] + .095))], GREEN, None, .005)
bolts('Boom_Valve_Bolts', [(B(1.0775, .1875, .245), X), (B(1.0775, .0775, .235), X), (B(1.12, .235, .200), X), (B(1.12, .06, .200), X)], .015, .012, DARK, .1); bolts('Limit_Box_Bolts', [(B(u, w, .215), X) for u in (.955, 1.015) for w in (.13, .23)], .005, .003, CHROME, .05)
cable('Limit_Cable', [B(.98, .245, .19), B(.93, .29, .20), B(.80, .285, .16), B(.62, .30, .15), B(.42, .33, .148), B(.24, .20, .146), B(.10, .13, .10)], .006, BLACK, 10, .1)
# push buttons on the left, reach plates on both sides
blocks('Button_Box', [((-.1895, -.137), (PV[1] + .775, PV[1] + .925), (PV[2] + .245, PV[2] + .315))], ALU, None, .005)
for u, m_ in ((.885, GO), (.820, SRED)): many(f'Button_{u}', [turned([(.019, 0), (.019, .006), (.016, .008)], B(u, .280, -.1895), -X, 16)], ALU, .06); many(f'Button_Cap_{u}', [turned([(.013, 0), (.013, .014), (.009, .017)], B(u, .280, -.1895), -X, 14)], m_, .06)
cable('Button_Cable', [B(.775, .280, -.165), B(.72, .300, -.150), B(.58, .300, -.145), B(.40, .245, -.145), B(.24, .19, -.142), B(.10, .13, -.09)], .007, BLACK, 10, .12)
BL = mat('Plate_Black', (.012, .012, .013), .5)
for s in both:
    o_ = V((s, 0, 0)); r_ = V((0, s, 0)); X_ = s * (X1 + .0005); a, b = (1.17, 1.585) if s > 0 else (1.045, 1.585); mid = (a + b) / 2; pt = lambda d, w: B(mid + s * d, w, X_ + s * .003)
    for q, (c0, wd) in enumerate(((-(b - a) / 4, (b - a) / 2 - .008), ((b - a) / 4, (b - a) / 2 - .008))):
        many(f'Reach_Plate_{s}{q}', [slab(B(mid + s * c0 * -s * -1, .135, X_), o_, Z, (-wd / 2, wd / 2), (-.105, .105), (0, .003), .004, .001)], BL, .2); studs(f'Reach_Rivets_{s}{q}', [(B(mid + s * c0 * -s * -1 + d, .135 + e, X_ + s * .003), o_) for d in (.010 - wd / 2, wd / 2 - .010) for e in (-.095, .095)], .004, .002, ALU, 8, .03)
    # text on one half, picture with the loads on the other. The picture points the way the boom does
    tx = B(mid - s * (b - a) / 4, .135, X_ + s * .003); du = mid + s * (b - a) / 4
    for i, t in enumerate(('Der Aufenthalt im Gefahrenbereich', 'des Kranes ist verboten.', 'Unbefugten ist der Aufstieg zum', 'Kranbedienungsstand verboten.')): letters(f'Reach_Text_{s}{i}', t, tx + Z * (.058 - .024 * i - (.012 if i > 1 else 0)), r_, Z, .0078)
    sc_ = .034 * (b - a) / .415; L0 = du - .088 * (b - a) / .415; h_ = .150; ln = lambda u0, u1, w0, w1: ([B(u, w, X_ + s * .0042) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))], [(0, 1, 2, 3)])
    many(f'Reach_Picture_{s}', [ln(L0, L0 + .014, .085, h_ + .020), ln(L0, L0 + 1.95 * sc_, h_, h_ + .020), ln(L0 + 1.95 * sc_, L0 + 3.2 * sc_, h_ + .003, h_ + .017), ln(L0 + 3.2 * sc_, L0 + 4.6 * sc_, h_ + .006, h_ + .014)] + [ln(L0 + e * sc_ - .0007, L0 + e * sc_ + .0007, .112, .222 - .012 * i) for i, e in enumerate((1.92, 3.18, 4.46))] + [ln(L0, L0 + e * sc_, .221 - .012 * i, .2222 - .012 * i) for i, e in enumerate((1.92, 3.18, 4.46))], LABEL, .1, look=o_)
    for i, (e, m_, t) in enumerate(((1.92, '1,92', '3,0 t'), (3.18, '3,18', '1,79'), (4.46, '4,46', '1,235'))): letters(f'Reach_Loads_{s}{i}', t, B(L0 + e * sc_, .099, X_ + s * .003), r_, Z, .0075)
    letters(f'Reach_Limit_{s}', 'max. Seilzugkraft 1,2 t', B(du, .050, X_ + s * .003), r_, Z, .0070)
part('boom', k)


# ==== extensions: bare greased steel, collar at the end of the first [_DSC0829, 0830]
k = names(); E1, E2 = 2.45, 2.55; hx = .104; a, b = -.050, .322
prism('Ext_1', yz([(1.06, a), (E1, a), (E1 - .24 * (b - a), b), (1.06, b)]), 'x', -hx, hx, STEEL, .008)
for s in both: prism(f'Ext_1_Collar_{s}', yz([(E1 - .035, a - .006), (E1 + .006, a - .006), (E1 + .006 - .24 * (b - a), b + .004), (E1 - .035 - .24 * (b - a), b + .004)]), 'x', *sgn(s, (hx - .001, hx + .006)), STEEL, .001)
prism('Ext_1_Shoe', yz([(E1 - .06, a), (E1 + .008, a), (E1 + .008, a - .024), (E1 - .035, a - .024)]), 'x', -.09, .09, DARK, .002); part('ext_1', k)
k = names(); hx = .086; a, b = -.022, .292; SC = (J.TIP[0], J.TIP[1]); prism('Ext_2', yz([(1.20, a), (E2, a), (E2 - .15 * (b - a), b), (1.20, b)]), 'x', -hx, hx, STEEL, .007)
H_ = [(E2 - .06, .285), (SC[0] - .06, .312)] + arc(SC, .172, 100, -100, 16) + [(E2 - .01, -.015), (E2 - .055, .06)]
for s in both:
    prism(f'Tip_Cheek_{s}', yz(H_), 'x', *sgn(s, (.040, .050)), GREEN, .002); prism(f'Tip_Plate_{s}', yz([(E2 - .10, .235), (SC[0] + .02, .215), (SC[0] + .055, .13), (SC[0] + .02, .045), (E2 - .06, .025)]), 'x', *sgn(s, (.050, .092)), GREEN, .006)
    many(f'Tip_Nut_{s}', [cyl(B(*SC, s * .092), (s, 0, 0), .040, .008, 20), *hexa(B(*SC, s * .100), (s, 0, 0), .024, .016)], GREEN, .2)
lathe('Sheave', [(.02, -.028), (.150, -.028), (.152, -.022), (.128, -.006), (.128, .006), (.152, .022), (.150, .028), (.02, .028)], B(*SC), DARK, 40, 'x'); prism('Tip_Block', yz([(E2 - .09, -.012), (E2 + .02, -.012), (E2 - .02, .285), (E2 - .13, .285)]), 'x', -.086, .086, GREEN, .003); part('ext_2', k)

# ==== rope along the boom; the fall and the hook hang in their own frame: down from the sheave, down from the ring of the weight
k = names(); many('Rope_Boom', [pipe([B(*J.ROPE[0]), B(*J.ROPE[1])], .0055, 6)], DARK); part('rope', k)
k = names(); many('Rope_Cover_Piece', [pipe([B(1.66, .425), B(*J.ROPE[0])], .0055, 6)], DARK, .2); part('boom', k)
k = names(); f0 = J.LOCAL['fall']; many('Rope_Fall', [pipe([f0, f0 - Z * J.FALL], .0055, 6)], DARK, .5); part('fall', k)
k = names(); h0 = J.LOCAL['hook']
lathe('Hook_Weight', [(.010, 0), (.030, 0), (.034, -.010), (.076, -.014), (.080, -.022), (.080, -.040), (.070, -.046), (.070, -.054), (.080, -.060), (.080, -.068), (.074, -.074), (.074, -.205), (.066, -.215), (.020, -.215)], h0, GREEN, 32, 'z'); lathe('Hook_Rubber', [(.060, -.044), (.079, -.045), (.079, -.055), (.060, -.056)], h0, BLACK, 32, 'z')
lathe('Hook_Swivel', [(.010, -.213), (.022, -.213), (.022, -.235), (.014, -.240), (.014, -.262), (.006, -.266)], h0, DARK, 16, 'z')
hk = [(0, -.255), (0, -.275), (-.030, -.300), (-.041, -.330), (-.030, -.360), (0, -.373), (.030, -.360), (.040, -.334), (.036, -.318)]; hr = [.012, .013, .014, .016, .018, .018, .015, .010, .004]; q_ = [V((h0.x, h0.y + y, h0.z + z)) for y, z in hk]; vv, ff = [], []
for i, p in enumerate(q_):
    t = (q_[min(i + 1, len(q_) - 1)] - q_[max(i - 1, 0)]).normalized(); n_ = X.cross(t); vv += [p + (X * math.cos(j * math.pi / 5) + n_ * math.sin(j * math.pi / 5)) * hr[i] for j in range(10)]
many('Hook', [(vv, [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(len(q_) - 1) for j in range(10)] + [tuple(range(10)), tuple(range(len(vv) - 10, len(vv)))])], DARK, .3); many('Hook_Latch', [pipe([h0 + V((0, .001, -.285)), h0 + V((0, .032, -.322))], .005, 6)], CHROME, .06); part('hook', k)

# ==== high seat on its arm, looks 8 degrees past the boom; built looking to the front, then turned [164, 271, 276, 305, IMG_0216, _DSC0836]
k = names(); fx, fz = -.09, .54; SY = -.62      # platform and seat against the hinge
box_ = lambda *r: block(*r, .003)
many('Seat_Eye', [cyl((-.045, 0, 0), X, .044, .070, 24)], GREEN); arm = [V((-.010, 0, .02)), V((-.015, -.10, .32)), V((-.03, -.33, .62)), V((-.04, -.52, .82))]
many('Seat_Arm', [swept(arm, [(-.022, -.032), (.022, -.032), (.022, .032), (-.022, .032)], X, False)], GREEN); seams('Seat_Arm_Seam', [([(.02 * math.cos(t) * 2.3 - .010, .0, .045 * math.sin(t) + .0) for t in (.6, 1.57, 2.5)], False)], .004)
prism('Seat_Carrier', [(-.36, .745), (-.36, .80), (-.80, .845), (-.80, .815)], 'x', -.110, .010, GREEN, .003)
w_, d_ = .215, .155; PX = -.105
for a_, b_, ax in (((-w_, d_), (w_, d_), 0), ((-w_, -d_), (w_, -d_), 0), ((-w_, -d_), (-w_, d_), 1), ((w_, -d_), (w_, d_), 1)):
    L = math.dist(a_, b_); c_ = round(L / .022); pr = [(0, 0), (L, 0)] + [(L * (1 - j / (2 * c_)), .042 + (.009 if j % 2 else 0)) for j in range(2 * c_ + 1)]; o = prism(f'Seat_Platform_{a_}{b_}', pr, 'y', -.0025, .0025, GREEN); o.data.transform(Matrix.Translation(V((PX + a_[0], fx + a_[1], fz))) @ (Matrix.Rotation(math.pi / 2, 4, 'Z') if ax else Matrix()))
dia = []
for i in range(-9, 10):      # expanded metal: bars in both slants, cut at the frame
    for sl in both:
        p0, p1 = V((i * .048 - sl * d_ * .55, -d_)), V((i * .048 + sl * d_ * .55, d_)); t = p1 - p0; lo, hi = 0, 1
        for wall in (-w_, w_):
            u = (wall - p0.x) / t.x
            if 0 < u < 1:
                if (p0.x < wall) == (wall > 0): hi = min(hi, u) if p0.x <= wall else hi
                if (p0.x < wall) == (wall < 0): lo = max(lo, u) if p0.x < wall else lo
                if wall > 0 and p0.x > wall: lo = max(lo, u)
                if wall < 0 and p0.x >= wall: hi = min(hi, u)
        a_, b_ = p0 + t * lo, p0 + t * hi
        if (b_ - a_).length > .02 and abs((a_ + b_).x / 2) < w_: dia.append(pipe([(PX + a_.x, fx + a_.y, fz + .030), (PX + b_.x, fx + b_.y, fz + .030)], .0035, 4))
many('Seat_Platform_Grid', dia, GREEN, .32); boxes('Seat_Platform_Bars', [((PX - w_, PX + w_), (fx - .004, fx + .004), (fz + .002, fz + .028)), ((PX - .10, PX - .09), (fx - d_, fx + d_), (fz + .002, fz + .028)), ((PX + .09, PX + .10), (fx - d_, fx + d_), (fz + .002, fz + .028))], GREEN)
boxes('Seat_Platform_Rail', [((-.110, .010), (fx - d_ - .22, fx + d_ - .05), (fz - .030, fz))], GREEN)
for s in both:      # posts at the front corners, rails back to the seat, hoop behind it
    x = PX + s * (w_ - .01); y = fx + d_ - .02; tube(f'Seat_Post_{s}', [(x, y, fz + .01), (x, y - .01, fz + .60)], .012, GREEN); tube(f'Seat_Rail_{s}', bend([(x, y - .01, fz + .59), (x, y - .30, fz + .50), (x, y - .42, fz + .47)], .03), .012, GREEN)
    many(f'Seat_Post_Joint_{s}', [cyl((x, y, fz + .012), Z, .018, .045, 12), cyl((x - .02, y - .010, fz + .595), X, .016, .040, 12)], GREEN, .1)
prism('Seat_Post_Plate', [(fx + d_ - .035, fz + .22), (fx + d_ - .035, fz + .52), (fx + d_ - .075, fz + .50), (fx + d_ - .20, fz + .26), (fx + d_ - .17, fz + .22)], 'x', PX - w_ + .004, PX - w_ + .010, GREEN, .001)
yh = fx + d_ - .43; tube('Seat_Hoop', bend([(PX - .185, yh, fz + .47), (PX - .185, SY - .20, fz + .60), (PX + .185, SY - .20, fz + .60), (PX + .185, yh, fz + .47)], .07), .011, GREEN)
tube('Seat_Hoop_Low', bend([(PX - .185, SY + .10, fz + .53), (PX - .185, SY + .03, fz + .22), (PX - .16, SY - .16, fz + .20), (PX + .16, SY - .16, fz + .20), (PX + .185, SY + .03, fz + .22), (PX + .185, SY + .10, fz + .53)], .05), .010, GREEN)
tube('Seat_Hoop_Back', bend([(PX - .10, SY - .16, fz + .20), (PX - .10, SY - .235, fz + .24), (PX - .10, SY - .20, fz + .60)], .03), .010, GREEN)
# shell of the seat: pan and back in one, open to the front
nu, nv = 16, 7; V_ = []
for j in range(nv):
    h = j / (nv - 1); wv = .165 + .035 * h
    for i in range(nu + 1): a_ = math.pi * i / nu; hi = h * (.05 + .25 * max(0, math.sin(a_)) ** 1.3); V_.append(V((PX - wv * math.cos(a_), SY + .02 - (.155 + .045 * h) * math.sin(a_) + (.10 if i in (0, nu) else 0), fz + .345 + hi)))
faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv - 1) for i in range(nu)]; o = many('Seat_Shell', [(V_ + [V((PX, SY, fz + .335))], faces + [((nv * (nu + 1)), i + 1, i) for i in range(nu)] + [(nv * (nu + 1), 0, nu)])], SEAT); q = o.modifiers.new('Solid', 'SOLIDIFY'); q.thickness = .018; q.offset = -1
box('Seat_Cushion', (PX - .150, PX + .150), (SY - .10, SY + .13), (fz + .340, fz + .375), SEAT, .014); boxes('Seat_Base', [((PX - .11, PX + .11), (SY - .10, SY + .10), (fz + .300, fz + .335))], DARK)
# valve block between the knees, four levers, hoses below it
yv = fx - .13; blocks('Seat_Valve', [((PX - .095, PX + .095), (yv - .035, yv + .035), (fz + .33, fz + .385)), *[((PX + x - .017, PX + x + .017), (yv - .028, yv + .028), (fz + .385, fz + .470)) for x in (-.066, -.022, .022, .066)], ((PX - .115, PX + .115), (yv - .045, yv + .045), (fz + .315, fz + .330))], DARK, None, .003)
boxes('Seat_Valve_Arm', [((PX - .03, PX + .03), (SY, yv), (fz + .300, fz + .316))], GREEN)
for i, x in enumerate((-.066, -.022, .022, .066)):
    p = [(PX + x, yv, fz + .47), (PX + x, yv - .006, fz + .50), (PX + x * 1.35, yv - .02, fz + .585)]; many(f'Seat_Lever_{i}', [pipe(p, .0045, 8)], CHROME, .1); many(f'Seat_Knob_{i}', [turned([(.004, -.014), (.012, -.010), (.0155, 0), (.012, .010), (.004, .014)], p[-1], Z, 14)], BLACK, .1); many(f'Seat_Ferrule_{i}', [turned([(.010, 0), (.010, .03), (.007, .034)], (PX + x, yv + d * .022, fz + .315), -Z, 8) for d in both], BRASS, .08)
    for d in both: cable(f'Seat_Loop_{i}{d}', [(PX + x, yv + d * .022, fz + .285), (PX + x * .9, yv + d * .02 - .03, fz + .16 - .01 * i), (PX + .03 + .012 * i, yv - .12 + .012 * d, fz + .10), (PX + .055 + .010 * i, -.30 + .01 * d, .52), (.030 + .009 * i, -.14 + .012 * d, .28), (.026 + .009 * i, -.045 + .012 * d, .06)], .0085, BLACK, 9, .12)
many('Seat_Clamps', [block((.015, .075), (y - .012, y + .030), (z - .004, z + .004), .001) for y, z in ((-.12, .25), (-.27, .47))], GREEN, .1)
part('seat', k); turn = Matrix.Translation(V(HG)) @ Matrix.Rotation(math.radians(8), 4, 'Z')
for o in [o for o in col.objects if o.name not in k]: o.data.transform(turn)
k = names()

# ==== everything so far stands beside the middle of the bed
for o in col.objects: o.data.transform(Matrix.Translation(J.PLACE))

# ==== under the bed, in the frame of the truck: cross beam with bearers, outriggers, rack with two foot plates [401, 410, 427, 429, 432, 445, 166, 191, 511, _DSC5322]
k = names(); LY, LX = J.LEG[1], J.LEG[0]
box('Under_Beam', (-.99, .99), (LY - .105, LY + .105), (1.252, 1.408), GREEN, .006); boxes('Under_Bearers', [((-1.01, -.83), (-2.795, LY - .105), (1.265, 1.405)), ((-.47, -.445), (-2.795, LY - .105), (1.265, 1.405)), ((-1.01, -.445), (-2.795, -2.745), (1.265, 1.405))], GREEN)
for s in both:
    n = 'LR'[s > 0]; x = s * LX; c = (x, LY, 0)
    box(f'Leg_Bracket_{n}', sgn(s, (.965, 1.015)), (LY - .135, LY + .135), (1.075, 1.445), GREEN, .004); bolts(f'Leg_Bracket_Bolts_{n}', [((s * 1.015, LY + a, z), (s, 0, 0)) for a in (-.115, .115) for z in (1.13, 1.39)], .018, .014, DARK, .12)
    lathe(f'Leg_Barrel_{n}', [(.03, 1.458), (.070, 1.458), (.086, 1.448), (.086, 1.368), (.076, 1.362), (.076, 1.225), (.084, 1.220), (.084, 1.140), (.074, 1.134), (.074, .835), (.079, .828), (.079, .760), (.068, .745), (.03, .745)], c, GREEN, 36, 'z')
    many(f'Leg_Pad_{n}', [slab((x + s * .066, LY, 1.295), (s, 0, 0), Z, (-.030, .030), (-.070, .070), (0, .018))], GREEN, .15)
    cable(f'Leg_Pipe_{n}', [(x, LY + .02, 1.475), (x + s * .04, LY + .075, 1.470), (x + s * .055, LY + .085, 1.40), (x + s * .055, LY + .088, 1.15), (x + s * .050, LY + .086, .88), (x + s * .01, LY + .090, .84), (x - s * .035, LY + .085, .87), (x - s * .045, LY + .082, .96)], .0085, GREEN, 8, .15)
    many(f'Leg_Fittings_{n}', [turned([(.016, 0), (.016, .05), (.013, .054)], (x + s * .055, LY + .0865, 1.22), Z, 6), turned([(.015, 0), (.015, .03)], (x - .015, LY + .02, 1.474), X, 6)], GREEN, .1); blocks(f'Leg_Valve_{n}', [(sgn(s, (LX - .075, LX - .020)), (LY + .076, LY + .125), (.955, 1.065))], DARK, None, .004)
part('base', k)
for s in both:
    k = names(); n = 'LR'[s > 0]; c = (s * LX, LY, 0); lathe(f'Leg_Rod_{n}', [(.02, 1.30), (.046, 1.30), (.046, .742), (.030, .738), (.030, .712), (.034, .708), (.020, .700)], c, CHROME, 28, 'z'); lathe(f'Leg_Foot_{n}', [(.02, .722), (.036, .722), (.040, .712), (.090, .706), (.092, .702), (.092, .692), (.088, .689), (.02, .689)], c, GREEN, 36, 'z'); part('leg_' + n.lower(), k)
k = names(); y0, y1 = -2.795, -2.255      # rack on the right
for y, d in ((y0, 1), (y1, -1)): prism(f'Rack_End_{d}', [(.775, 1.140), (1.145, 1.140), (1.145, 1.375), (.775, 1.375)], 'y', *sorted((y, y + d * .006)), GREEN, .001); boxes(f'Rack_Lip_{d}', [((.775, 1.145), sorted((y, y + d * .045)), (1.140, 1.146))], GREEN)
boxes('Rack_Bars', [((.775, .790), (y0, y1), (1.262, 1.300)), ((1.07, 1.105), (y0, y1), (1.126, 1.140)), ((.44, .78), (y0 + .06, y0 + .10), (1.262, 1.300)), ((.44, .78), (y1 - .10, y1 - .06), (1.262, 1.300))], GREEN)
lathe('Rack_Lock', [(.012, 1.07), (.012, 1.30), (.015, 1.302), (.015, 1.31)], (1.0875, -2.52, 0), DARK, 14, 'z'); tube('Rack_Lock_Handle', bend([(1.0875, -2.52, 1.085), (1.0875, -2.52, 1.06), (1.145, -2.46, 1.055)], .01), .008, DARK); lathe('Rack_Lock_Barrel', [(.02, -.035), (.024, -.035), (.024, .035), (.02, .035)], (1.0875, -2.60, 1.100), DARK, 18, 'y'); tube('Rack_Lock_Ring', [(1.0875, -2.675 + .030 * math.cos(t), 1.085 + .034 * math.sin(t)) for t in (2 * math.pi * i / 16 for i in range(16))], .005, DARK, True)
out = fillet([(-.235, -.110), (-.155, -.168), (.155, -.168), (.235, -.110), (.235, .110), (.155, .168), (-.155, .168), (-.235, .110)], .015, 3)
for i, (z, f) in enumerate(((1.212, 1), (1.232, -1))):      # two dished plates, back to back
    cc = V((.962, (y0 + y1) / 2, z)); hh = lambda p, h: V((cc.x + p[1], cc.y + p[0], z - f * h)); L = [[hh(p, .042 + t) for p in out] for t in (0,)] + [[hh((p[0] * .74, p[1] * .74), 0) for p in out]] + [[hh((p[0] * .74, p[1] * .74), .005) for p in out]] + [[hh((p[0] * .985, p[1] * .985), .047) for p in out]]
    v, fc = loft(L, (False, False)); m = len(out); fc += [(3 * m + j, 3 * m + (j + 1) % m, (j + 1) % m, j), ] if False else [(3 * m + j, 3 * m + (j + 1) % m, (j + 1) % m, j) for j in range(m)] + [tuple(range(m, 2 * m)), tuple(range(2 * m, 3 * m))]; many(f'Foot_Plate_{i}', [(v, fc)], GREEN)
    many(f'Foot_Plate_Lugs_{i}', [turned([(.020, 0), (.020, .030), (.014, .034)], hh((s * .055, 0), .005), (0, 0, -f), 14) for s in both] + [pipe([hh((-.10, .012), .028), hh((.10, .012), .028)], .006, 6)], GREEN, .12)
part('base', k)

for n, p in J.points().items(): point = bpy.data.objects.new('P_' + n, None); point.location = p; point.empty_display_size = .1; col.objects.link(point)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects if o.type == 'MESH')
with bpy.data.libraries.load(SOURCE) as (a, b): b.objects = [n for n in a.objects if not re.match(r'(Fuel|Mark_Fuel|Hook_|Cable|Canvas|P_)', n)]
for o in b.objects:
    if o and o.type in ('MESH', 'CURVE'): col.objects.link(o); o['part'] = 'truck'
missing = [o.name for o in col.objects if o.type != 'EMPTY' and 'part' not in o]
if missing: raise SystemExit(f'parts without a joint: {missing}')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'crane.blend')); print('MODEL DONE', len(col.objects), 'triangles of the crane', tris)

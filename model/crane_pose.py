"""The joints of the loading crane, the only place where they are written down: model, contact check, export and addon read them from here.
A working crane needs nothing but inputs for pose(): every part already hangs on its joint."""
import math
from mathutils import Matrix, Vector
V = Vector
PLACE = V((-.65, -2.35, 1.582))      # middle of the slewing ring on the planks of the bed: close to the left board
LEG = (1.075, -2.10)                  # outriggers: beside the middle, along the truck
# in the frame of the crane, boom level and to the front
LOCAL = {'slew': V((0, 0, 0)), 'boom': V((0, -.33, 1.17)), 'barrel': V((0, .05, .21)), 'seat': V((-.365, -.36, 1.17))}
PIN, TIP = (.35, -.09), (2.70, .130)      # on the boom, along and across: pin of the lifting cylinder, middle of the sheave
ROPE = ((2.205, .5405), (2.690, .2635))      # rope from the roller to the sheave
LENGTH = (V((LOCAL['boom'].y + PIN[0], LOCAL['boom'].z + PIN[1])) - V(LOCAL['barrel'].yz)).length      # cylinder with the boom level
FALL = 1.42                           # rope between sheave and weight, as long as it is when the hook is stowed
LOCAL['fall'] = LOCAL['boom'] + V((0, TIP[0] + .134, TIP[1])); LOCAL['hook'] = LOCAL['fall'] - V((0, 0, FALL))
EYE = V((0, .318, .640))              # hook rests in the eye of the bracket
# joint: parent, what it does, lowest and highest value (degrees or metres), value when folded
JOINTS = {'slew': ('base', 'turn', -200, 200, 180), 'boom': ('slew', 'lift', -21, 70, -21), 'ext_1': ('boom', 'slide', 0, 1.26, 0), 'ext_2': ('ext_1', 'slide', 0, 1.28, 0), 'seat': ('slew', 'fold', 0, 117, 117), 'leg_l': ('base', 'down', 0, .66, 0), 'leg_r': ('base', 'down', 0, .66, 0)}
FOLDED = {n: q[4] for n, q in JOINTS.items()}
turn = lambda c, deg, ax: Matrix.Translation(c) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-V(c))
at = lambda n: PLACE + LOCAL[n]


def points():
    """places of the joints in the frame of the truck, everything at zero"""
    p = {n: at(n) for n in LOCAL}; p['rod'] = at('boom') + V((0, *PIN)); p['tip'] = at('boom') + V((0, *TIP)); p['ext_1'] = p['ext_2'] = p['rope'] = at('boom')
    p['leg_l'], p['leg_r'] = V((-LEG[0], LEG[1], .70)), V((LEG[0], LEG[1], .70)); return p


def pose(slew=0, boom=0, ext_1=0, ext_2=0, seat=0, leg_l=0, leg_r=0, stowed=False, fall=1.):
    """-> matrix for every part, from the zero position. stowed: the hook hangs in the eye of the column, else straight below the tip. fall: length of the hanging rope"""
    S = turn(at('slew'), slew, 'Z'); L = S @ turn(at('boom'), boom, 'X'); E1 = L @ Matrix.Translation((0, ext_1, 0)); E2 = E1 @ Matrix.Translation((0, ext_2, 0)); R = {'truck': Matrix(), 'base': Matrix(), 'slew': S, 'boom': L, 'ext_1': E1, 'ext_2': E2}
    R['seat'] = S @ turn(at('seat'), -seat, 'X'); R['leg_l'], R['leg_r'] = Matrix.Translation((0, 0, -leg_l)), Matrix.Translation((0, 0, -leg_r))
    # cylinder: barrel turns to the pin, the rod follows it
    foot = at('barrel'); pin = turn(at('boom'), boom, 'X') @ (at('boom') + V((0, *PIN))); d = pin - foot; a = math.degrees(math.atan2(-d.y, d.z)); R['barrel'] = S @ turn(foot, a, 'X'); R['rod'] = R['barrel'] @ Matrix.Translation((0, 0, d.length - LENGTH))
    # rope on the boom: stretched between roller and sheave
    c = at('boom'); p, q = (V((0, *r)) for r in ROPE); q1 = q + V((0, ext_1 + ext_2, 0)); u, w = q - p, q1 - p; k = u.rotation_difference(w).to_matrix().to_4x4(); R['rope'] = L @ Matrix.Translation(c + p) @ k @ Matrix.Scale(w.length / u.length, 4, u.normalized()) @ Matrix.Translation(-(c + p))
    # hanging rope and hook
    mid = E2 @ (c + V((0, *TIP)))
    if stowed:
        eye = S @ (PLACE + EYE); v = eye - mid; h = V((v.x, v.y, 0)).normalized(); f = math.hypot(V((v.x, v.y, 0)).length, v.z); b = math.atan2(v.z, V((v.x, v.y, 0)).length); g = math.asin(.134 / f); down = h * math.cos(b + g) + Z * math.sin(b + g); start = mid + (h * math.sin(b + g) - Z * math.cos(b + g)) * .134
        total = (eye - start).length; length = total - .338; side = down.cross(Z).normalized(); M = Matrix((side, side.cross(-down) * -1, -down)).transposed()
        if M.determinant() < 0: M = Matrix((-side, side.cross(-down) * -1, -down)).transposed()
    else: start = mid + (S.to_3x3() @ V((0, .134, 0))); down = -Z; length = FALL * fall; M = S.to_3x3()
    M = M.to_4x4(); R['fall'] = Matrix.Translation(start) @ M @ Matrix.Scale(length / FALL, 4, Z) @ Matrix.Translation(-at('fall')); R['hook'] = Matrix.Translation(start + down * length) @ M @ Matrix.Translation(-at('hook')); return R


Z = V((0, 0, 1))
folded = lambda: pose(**FOLDED, stowed=True)

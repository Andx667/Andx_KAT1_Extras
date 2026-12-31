"""Renders the tipper from the solved places of the photos and from free places into renders/. Run: blender -b model/tipper.blend -P model/tipper_pictures.py -- [names] [tip=degrees] [side=degrees]"""
import bpy, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = dict(a.split('=') for a in ARGS if '=' in a); want = [a for a in ARGS if '=' not in a]
# photo: focal length in pixels of an 800 wide picture, place, heading, pitch, roll
PHOTOS = {'017': (1104.8, 11.69, 4.20, 1.56, -2.79, 0, .01), '012': (1403.8, -16.69, -.19, 2.23, 0, -.05, 0), '005': (658.8, -5.53, -5.01, 1.75, .63, -.06, 0), '006': (908.1, -3.16, -8.28, 1.44, 1.07, -.02, -.01)}
FREE = {'rear': ((-4.2, -9.0, 2.4), (0, -2.4, 1.3), 42), 'right': ((6.5, -6.5, 2.6), (.2, -1.2, 1.4), 40), 'top': ((3.5, -7.5, 5.5), (0, -2.0, 1.7), 45), 'box': ((3.2, -1.8, 2.2), (.8, .3, 1.5), 40), 'corner': ((-2.4, -5.9, 2.3), (-.9, -4.0, 1.6), 45), 'under': ((3.4, -4.6, 1.0), (0, -2.2, 1.6), 32), 'front': ((-4.5, 3.0, 3.6), (0, -.6, 1.9), 40)}
P = {o.name: o.location.copy() for o in bpy.data.objects if o.type == 'EMPTY'}
tip, side = float(opt.get('tip', 0)), float(opt.get('side', 0))
if tip or side:
    c, ax, a = (P['P_tip_rear'], 'X', tip) if tip else (P['P_tip_right'], 'Y', side); M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Translation(-c); foot = P['P_cylinder']; head = Vector((0, foot.y, 1.535)); h2 = M @ head; q = (head - foot).rotation_difference(h2 - foot); grow = (h2 - foot).length - (head - foot).length
    for o in bpy.data.objects:
        k = o.get('part', 'truck')
        if k in ('bed', 'board_l', 'board_r', 'gate'):
            m = M
            if tip and k == 'gate': g = P['P_gate_top']; m = M @ Matrix.Translation(g) @ Matrix.Rotation(math.radians(-tip), 4, 'X') @ Matrix.Translation(-g)
            if side and k == 'board_r': g = P['P_hinge_r']; m = M @ Matrix.Translation(g) @ Matrix.Rotation(math.radians(max(180 - side, 90)), 4, 'Y') @ Matrix.Translation(-g)
            o.matrix_world = m @ o.matrix_world
        elif k.startswith('cyl'): o.matrix_world = Matrix.Translation(foot) @ q.to_matrix().to_4x4() @ Matrix.Translation(Vector((0, 0, grow * int(k[-1]) / 3)) - foot) @ o.matrix_world
sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'MATERIAL'; s.show_cavity = True; s.show_shadows = True; sc.display.render_aa = '8'; s.show_backface_culling = False
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.6, .65, .7); s.background_type = 'WORLD'; sc.render.resolution_x, sc.render.resolution_y = 1200, 798; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 1.2
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.endswith('_Fine') is False and bpy.data.objects.get(o.name + '_Fine'): o.hide_render = True
for n in want or [*PHOTOS, *FREE]:
    if n in PHOTOS:
        f, x, y, z, a, b, r = PHOTOS[n]; d = Vector((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))); u = d.cross(Vector((0, 0, 1))).normalized(); v = u.cross(d); u, v = u * math.cos(r) + v * math.sin(r), v * math.cos(r) - u * math.sin(r)
        cam.matrix_world = Matrix(((u.x, v.x, -d.x, x), (u.y, v.y, -d.y, y), (u.z, v.z, -d.z, z), (0, 0, 0, 1))); cam.data.lens = f / 800 * 36
    else:
        a, t, l = FREE[n]; cam.location = a; cam.rotation_euler = (Vector(t) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = l * .8
    sc.render.filepath = os.path.join(OUT, f'tipper_{n}{"_tip" if tip else "_side" if side else ""}.png'); bpy.ops.render.render(write_still=True)
print('PICTURES DONE')

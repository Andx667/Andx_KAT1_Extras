"""Renders the loading crane on its truck from the places of the photos and free ones into renders/. Run: blender -b model/crane.blend -P model/crane_pictures.py -- [names]
Names with _up show it raised and turned out, all others folded."""
import bpy, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import crane_pose as J
OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene; want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
# photo: focal length in pixels at 1600 x 1071, place, heading, pitch, roll (0 looks to the right side of the truck), what the crane does
UP = dict(slew=0, boom=10.3, ext_1=1.26, ext_2=.60, fall=1.2)
PHOTOS = {'5319': (1220, (-3.36, -2.761, 1.484), -.010, .133, -.005, None), '5327': (1220, (-5.371, -3.593, .924), -.070, .123, -.014, None), '0828': (1898, (-5.457, -2.832, 1.468), .116, .262, .023, UP)}
OUTSIDE = dict(slew=70, boom=38, ext_1=1.26, ext_2=1.28, leg_l=.60, leg_r=.60)
FREE = {'left': ((-6.5, -6.5, 4.2), (-.2, -2.6, 1.9), 40, None), 'right': ((6.0, 1.2, 4.2), (0, -2.6, 1.8), 40, None), 'top': ((-2.6, -5.8, 5.6), (-.4, -3.0, 2.3), 45, None), 'front': ((.6, .7, 3.6), (-.5, -2.6, 2.4), 40, None), 'near': ((-2.7, -4.2, 3.3), (-.5, -2.7, 2.5), 42, None), 'rack': ((2.6, -2.9, .9), (.8, -2.4, 1.2), 35, None),
        'whole_up': ((-9.5, 4.5, 3.6), (-1.6, -2.0, 2.6), 36, OUTSIDE), 'column_up': ((-2.6, -.7, 2.6), (-.65, -2.3, 2.5), 40, dict(slew=30, boom=45)), 'column_front_up': ((-.9, .6, 2.7), (-.65, -2.3, 2.7), 40, dict(boom=60)), 'seat_up': ((-2.9, -3.4, 3.6), (-.9, -2.7, 3.3), 45, dict(boom=20)), 'motor_up': ((1.2, -1.0, 3.4), (-.5, -1.9, 3.0), 45, dict(boom=20))}
PARTS = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and o.get('part') != 'truck']
MESH = {o.name: o.data for o, _ in PARTS}
for o in bpy.data.objects:      # boards and rails of the left side out of the way, close-up versions instead of plain ones
    if o.name.startswith(('Bench', 'Rail_L', 'Stake')) or o.type == 'MESH' and bpy.data.objects.get(o.name + '_Fine'): o.hide_render = True
LEFT = [o for o in bpy.data.objects if o.name.startswith(('Board_L', 'Board_Ends_L', 'Board_Eyes_L', 'Board_Latches_L'))]
sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'MATERIAL'; s.show_cavity = True; s.show_shadows = True; sc.display.render_aa = '8'; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.6, .65, .7); s.background_type = 'WORLD'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 1.2
for n in want or [*PHOTOS, *FREE]:
    how = (PHOTOS.get(n) or FREE[n])[-1]; R = J.pose(**how) if how else J.folded()
    for o, m in PARTS:
        if o['part'] in ('rope', 'fall'): o.data = MESH[o.name].copy(); o.data.transform(R[o['part']] @ m)      # stretched: an object cannot take that
        else: o.matrix_world = R[o['part']] @ m
    for o in LEFT: o.hide_render = n not in ('5319', '5327', 'right', 'left', 'whole_up')
    if n in PHOTOS:
        f, p, a, b, r, _ = PHOTOS[n]; d = Vector((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))); u = d.cross(Vector((0, 0, 1))).normalized(); v = u.cross(d); u, v = u * math.cos(r) + v * math.sin(r), v * math.cos(r) - u * math.sin(r)
        cam.matrix_world = Matrix(((u.x, v.x, -d.x, p[0]), (u.y, v.y, -d.y, p[1]), (u.z, v.z, -d.z, p[2]), (0, 0, 0, 1))); cam.data.lens = f / 1600 * 36; sc.render.resolution_x, sc.render.resolution_y = 1600, 1071
    else: a, t, l, _ = FREE[n]; cam.location = a; cam.rotation_euler = (Vector(t) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = l * .8; sc.render.resolution_x, sc.render.resolution_y = 1200, 900
    sc.render.filepath = os.path.join(OUT, f'crane_{n}.png'); bpy.ops.render.render(write_still=True)
print('PICTURES DONE')

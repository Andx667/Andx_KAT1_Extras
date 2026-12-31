"""Renders the decontamination equipment on its truck from the places of the photos and free ones into renders/. Run: blender -b model/decon.blend -P model/decon_pictures.py -- [names]"""
import bpy, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene; want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
# photo: size, focal length in pixels, place, heading, pitch, roll. 062 and 063 look straight at the right side
PHOTOS = {'062': (1280, 960, 1200, 4.91, -3.33, 1.89, math.pi, 0, 0), '063': (1280, 960, 1200, 4.83, -.925, 1.978, math.pi, 0, 0)}
PHOTOS.update(eval(open(os.path.join(HERE, 'decon_cameras.txt')).read()))
FREE = {'left': ((-6.5, -5.5, 3.6), (-.2, -2.0, 1.9), 40), 'right': ((6.0, 2.2, 3.6), (.2, -2.0, 1.9), 38), 'panel': ((-3.2, 2.3, 2.9), (-.4, -.6, 2.1), 42), 'panel_right': ((3.0, 2.0, 3.0), (.4, -.6, 2.1), 42), 'panel_front': ((.05, .95, 2.75), (0, -.95, 2.62), 40), 'top': ((-3.5, -2.0, 7.5), (0, -2.0, 1.9), 36)}
for o in bpy.data.objects:      # boards, posts and rails out of the way, close-up versions instead of plain ones
    if o.name.startswith(('Board_L', 'Board_R0', 'Board_R1', 'Board_Ends', 'Board_Eyes', 'Board_Latches', 'Rail', 'Bench')) or o.type == 'MESH' and bpy.data.objects.get(o.name + '_Fine'): o.hide_render = True
sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'MATERIAL'; s.show_cavity = True; s.show_shadows = True; sc.display.render_aa = '8'; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.6, .65, .7); s.background_type = 'WORLD'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 1.2
for n in want or [*PHOTOS, *FREE]:
    if n in PHOTOS:
        W, H, f, x, y, z, a, b, r = PHOTOS[n]; d = Vector((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))); u = d.cross(Vector((0, 0, 1))).normalized(); v = u.cross(d); u, v = u * math.cos(r) + v * math.sin(r), v * math.cos(r) - u * math.sin(r)
        cam.matrix_world = Matrix(((u.x, v.x, -d.x, x), (u.y, v.y, -d.y, y), (u.z, v.z, -d.z, z), (0, 0, 0, 1))); cam.data.lens = f / W * 36; sc.render.resolution_x, sc.render.resolution_y = 1200, round(1200 * H / W)
    else: a, t, l = FREE[n]; cam.location = a; cam.rotation_euler = (Vector(t) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = l * .8; sc.render.resolution_x, sc.render.resolution_y = 1200, 900
    sc.render.filepath = os.path.join(OUT, f'decon_{n}.png'); bpy.ops.render.render(write_still=True)
print('PICTURES DONE')

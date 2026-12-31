"""Export of the decontamination equipment for the game: one load for the bed of the KAT1's 7 t, with detail levels, colliders and its burnt model. The truck around it stays out.
Run after decon.py: blender -b --factory-startup model/decon.blend -P model/export_decon.py   -> export/hep_export.blend, bake that one next (-- hep)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_export import *
K, FLOOR = 'HEP_', 1.582
SAME = {'Paint_Green': 'Plain', 'Hose_Grey': 'Floor_Grey', 'Hose_White': 'Label_White', 'Stack_Steel': 'Gun_Steel', 'Knob': 'Rubber', 'Canvas': 'Strap_Olive'}      # colours of the model that the game's list has under another name
for me in MESH.values():
    for i, m in enumerate(list(me.materials)): me.materials[i] = material(SAME.get(re.sub(r'\.\d+$', '', m.name), re.sub(r'\.\d+$', '', m.name)) + '@HEP')
# ---- colliders: what a soldier can stand on or walk against. Racks stay open to the outside only for the eye
SOLID = {}
for i, (a, b) in enumerate(((-4.09, -2.665), (-2.640, -1.255))):
    SOLID[f'Tank_{i}'] = ((-.735, .735), (a, b), (FLOOR, 2.825)); SOLID[f'Walk_{i}'] = ((-.62, .62), (a + .28, b - .12), (2.825, 2.925))
    for s, n in ((-1, 'L'), (1, 'R')): SOLID[f'Rack_{n}{i}'] = (tuple(sorted((s * .76, s * 1.156))), (a, b), (FLOOR, 2.577))
SOLID.update({'Hoses': ((.55, 1.156), (-1.21, .04), (FLOOR, 2.307)), 'Panel': ((-.60, .60), (-1.12, -.955), (FLOOR, 3.05)), 'Heater': ((-.44, .44), (-.60, .055), (FLOOR, 2.145)), 'Shelf': ((-1.14, -.62), (-1.24, -.14), (FLOOR, 1.892)), 'Stack': ((-1.02, -.84), (-1.12, -.94), (1.892, 2.872)),
              'Pump_L': ((-1.13, -.59), (.06, .70), (FLOOR, 2.202)), 'Pump_R': ((.59, 1.13), (.04, .68), (FLOOR, 2.202)), 'Front_Box': ((-1.01, .49), (.505, .727), (2.38, 2.685)), 'Heater_Stack': ((.51, .73), (.49, .71), (2.02, 3.0)),
              'Cans': ((.63, 1.12), (-4.862, -4.10), (FLOOR, 2.27)), 'Mixer': ((-.65, -.19), (-4.75, -4.29), (FLOOR, 2.512)), 'Jack': ((-1.14, -1.05), (-4.40, -4.24), (FLOOR, 2.40))})


def solid(C):
    for n, (x, y, z) in SOLID.items(): cube('UCX_' + n, x, y, z, C, 'Vehicle'); cube('UCX_FG_' + n, x, y, z, C, 'FireGeo')


C = coll(K + 'Load'); names = list(MESH)
for k in range(LEVELS): lod(K + 'Load', names, k, C)
solid(C); save(C)
# ---- burnt: cloth, rubber, labels and small fittings are gone
GONE = re.compile(r'Bolts|Coil|C_Hose|Flat_Hose|Strap|Label|Print|Needle|Dial|Cables|Tank_Hose|Hooks|Nozzle|Handle|Seam|Knobs|Suction_\d'); burnt = [n for n in names if not GONE.search(n)]; C = coll(K + 'Load_Wreck')
for i in range(1, LEVELS): lod(K + 'Load_Wreck', burnt, i - 1, C, only='Wreck_Burnt', as_=i)
solid(C); save(C)
manifest.merge({**MAN, 'lift': {}}, ('lift',)); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', 'hep_export.blend'), compress=False); print('EXPORT DONE')

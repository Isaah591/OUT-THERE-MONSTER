"""Purple Monster V1: the final pictures, from the delivered .blend files.

    python pm1_render.py hd|game OUT_DIR HEIGHT view,view [--gain G] [--samples N]
Views: those of pm1_view, turn0..turn315 (turnaround), cctv (a security camera's high corner view, almost no light).
"""
import argparse, math, os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm1_view as V
from mathutils import Matrix

ap = argparse.ArgumentParser()
ap.add_argument('model', choices=['hd', 'game']); ap.add_argument('out'); ap.add_argument('height', type=int); ap.add_argument('views')
ap.add_argument('--gain', type=float, default=.45); ap.add_argument('--samples', type=int, default=32)
a = ap.parse_args()
f = dict(hd='purple_monster_v1_highdetail.blend', game='purple_monster_v1_game.blend')[a.model]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(HERE, '..', 'model', f)))
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT', 'EMPTY'): bpy.data.objects.remove(o)
if a.model == 'game':
    for o in bpy.data.objects: o.matrix_world = Matrix.Scale(.28, 4) @ o.matrix_world
sc.render.engine = 'CYCLES'; sc.cycles.samples = a.samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = True
for k in range(0, 360, 45):
    t = math.radians(k); V.VIEWS[f'turn{k}'] = ((-7.2 * math.sin(t), -7.2 * math.cos(t), 1.35), (0, -.03, 1.20), 2.62, .62)
V.VIEWS['cctv'] = ((-1.5, -4.4, 2.55), (0, 0, 1.2), 2.75, 1.45)
V.world((.0011, .0011, .0013))
os.makedirs(a.out, exist_ok=True)
pre = '' if a.model == 'hd' else 'game_'
for v in a.views.split(','):
    p = os.path.join(a.out, f'{pre}{v}.png')
    if v == 'cctv':
        bpy.ops.mesh.primitive_plane_add(size=14); fl = bpy.context.object; bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 2.4, 3), rotation=(math.pi / 2, 0, 0)); wl = bpy.context.object
        m = bpy.data.materials.new('room'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.055, .055, .06, 1); b.inputs['Roughness'].default_value = .85
        for o in (fl, wl): o.data.materials.append(m)
    V.shoot(v, p, a.height, a.gain)

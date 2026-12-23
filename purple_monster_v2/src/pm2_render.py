"""Livid (Purple Monster V2): the final pictures, from the delivered .blend files.

    python pm2_render.py hd OUT_DIR HEIGHT view,view        (views of pm2_view, turn0..turn315)
    python pm2_render.py game OUT_DIR HEIGHT view,view
    python pm2_render.py night OUT_DIR HEIGHT shot,shot     (torch, moon, watch, strike: the game model in a dark wood)
    python pm2_render.py lineup OUT_DIR HEIGHT lit,shape    (beside Purple Monster V1 and the Green Stalker, read only)
"""
import math, os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm2_view as V
from mathutils import Matrix, Vector
ROOT = os.path.join(HERE, '..'); kind, out, h, views = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4].split(','); os.makedirs(out, exist_ok=True)
for k in range(0, 360, 45): V.VIEWS[f'turn{k}'] = (k, 4, (0, .06, .98), 2.45, 1.02)
opened = lambda n: bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(ROOT, 'model', n)))


def bare():
    for o in list(bpy.data.objects):
        if o.type != 'MESH': bpy.data.objects.remove(o)


if kind == 'lineup':
    V.scene(24); xs = 0; row = (('../../green_stalker_v17_final/model', -2.05), ('../../purple_monster_v1/model', 0), ('../model', 1.95))
    import glob
    for d, x in row:
        f = sorted(p for p in glob.glob(os.path.join(HERE, d, '*.blend')) if 'high' not in p and 'hd' not in os.path.basename(p).lower())[0]
        with bpy.data.libraries.load(f) as (a, b): b.objects = a.objects
        obs = [o for o in b.objects if o and o.type == 'MESH']; [bpy.context.scene.collection.objects.link(o) for o in obs]; bpy.context.view_layer.update(); co = np.concatenate([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in obs])
        s = .28 if np.ptp(co[:, 2]) > 5 else 1; print(os.path.basename(f), len(obs), 'height m', round(np.ptp(co[:, 2]) * s, 2)); c = (co.min(0) + co.max(0)) / 2
        for o in obs:
            if o.parent is None or o.parent not in obs: o.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(20), 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-c[0], -c[1], -co[:, 2].min())) @ o.matrix_world
    V.VIEWS['row'] = (0, 2, (0, 0, 1.12), 2.75, 2.35)
    for v in views:
        V.clear(); V.camera('row', h)
        if v == 'lit':
            V.world((.006, .006, .007)); V.area((-3.5, -5, 3.6), (0, 0, 1), 2.5, 700, (1, .97, .93)); V.area((4, -4, 1.5), (0, 0, 1), 3, 160, (.8, .86, 1)); V.area((1, 4.5, 3.6), (0, 0, 1), 3, 500, (.86, .9, 1))
        else:
            V.world((.30, .31, .33)); m = bpy.data.materials.new('black'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
            bpy.context.view_layer.material_override = m
        bpy.context.scene.render.filepath = os.path.abspath(os.path.join(out, f'lineup_{v}.png')); bpy.ops.render.render(write_still=True)
    sys.exit()

if kind == 'hd': opened('livid_highdetail.blend'); bare()
else:
    import pm2_pose as PZ
    obs, Ps, B, Ws = PZ.load(); bare()
    def stand(Qs):
        for o, Q in zip(obs, Qs):
            o.data.vertices.foreach_set('co', Q.astype(np.float32).ravel())
            if Qs is not Ps: o.data.normals_split_custom_set([(0, 0, 0)] * len(o.data.loops))
            o.data.update()
    stand(Ps)
V.setup(32 if kind != 'night' else 40)
if kind == 'night':
    V.forest(); SH = dict(torch=(None, (-.9, -5.0, 1.55), (.0, -.1, 1.02), 2.35, 1.6, 1.0, .55), moon=(None, (-2.0, -6.8, 1.25), (.10, .1, 1.08), 2.9, 1.6, .16, 1.1), watch=('listen', (1.3, -9.5, 1.5), (-.2, 0, 1.25), 4.2, 1.6, .10, .9), strike=('strike', (-1.0, -5.0, 1.25), (.10, -.3, 1.42), 3.1, 1.6, 1.5, .7), reach=('reach', (-1.9, -5.4, 1.0), (0, -.2, .95), 2.5, 1.6, .8, .8))
    for s in views:
        p, cam, t, hg, asp, torch, moon = SH[s]; stand(PZ.pose(Ps, B, Ws, p) if p else Ps); V.night(cam, t, hg, asp, os.path.join(out, f'night_{s}.png'), h, torch, moon)
else:
    V.world((.006, .006, .007))
    for v in views: V.shoot(v, os.path.join(out, f'{kind}_{v}.png'), h)

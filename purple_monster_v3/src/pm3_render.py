"""Purple Monster V3: the final pictures, from the delivered .blend files.

    python pm3_render.py hd OUT_DIR HEIGHT view,view        (views of pm3_view, turn0..turn315)
    python pm3_render.py game OUT_DIR HEIGHT view,view
    python pm3_render.py night OUT_DIR HEIGHT shot,shot     (torch, moon, stalk, grab: the game model in a dark wood)
    python pm3_render.py lineup OUT_DIR HEIGHT lit,shape    (Purple Monster V1, V2 and V3; the older ones are only read)
"""
import math, os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm3_view as V
from mathutils import Matrix, Vector
ROOT = os.path.join(HERE, '..'); kind, out, h, views = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4].split(','); os.makedirs(out, exist_ok=True)
for k in range(0, 360, 45): V.VIEWS[f'turn{k}'] = (k, 3, (0, -.03, 1.20), 2.62, .70)
opened = lambda n: bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(ROOT, 'model', n)))


def bare():
    for o in list(bpy.data.objects):
        if o.type != 'MESH': bpy.data.objects.remove(o)


if kind == 'lineup':
    V.scene(24); V.VIEWS['row'] = (0, 2, (0, 0, 1.20), 2.75, 2.25); far = V.basis('row')[-1]; row = (('../../purple_monster_v1/model', -2.0), ('../../purple_monster_v2/model', 0), ('../model', 2.0))
    import glob
    for d, x in row:
        f = sorted(p for p in glob.glob(os.path.join(HERE, d, '*.blend')) if 'high' not in p and 'hd' not in os.path.basename(p).lower())[0]
        with bpy.data.libraries.load(f) as (a, b): b.objects = a.objects
        obs = [o for o in b.objects if o and o.type == 'MESH']; [bpy.context.scene.collection.objects.link(o) for o in obs]; bpy.context.view_layer.update(); co = np.concatenate([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in obs])
        s = .28 if np.ptp(co[:, 2]) > 5 else 1; print(os.path.basename(f), len(obs), 'height m', round(np.ptp(co[:, 2]) * s, 2)); c = (co.min(0) + co.max(0)) / 2
        for o in obs:   # each turned 20 degrees to the camera, wherever it stands in the row
            if o.parent is None or o.parent not in obs: o.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(20) - math.atan2(x, far), 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-c[0], -c[1], -co[:, 2].min())) @ o.matrix_world
    for v in views:
        V.clear(); V.camera('row', h)
        if v == 'lit':
            V.world((.006, .006, .007)); V.area((-3.5, -5, 3.6), (0, 0, 1), 2.5, 700, (1, .97, .93)); V.area((4, -4, 1.5), (0, 0, 1), 3, 160, (.8, .86, 1)); V.area((1, 4.5, 3.6), (0, 0, 1), 3, 500, (.86, .9, 1))
        else:
            V.world((.30, .31, .33)); m = bpy.data.materials.new('black'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
            bpy.context.view_layer.material_override = m
        bpy.context.scene.render.filepath = os.path.abspath(os.path.join(out, f'lineup_{v}.png')); bpy.ops.render.render(write_still=True)
    sys.exit()

if kind == 'hd': opened('purple_monster_v3_highdetail.blend'); bare()
else:
    import pm3_pose as PZ
    obs, Ps, B, Ws = PZ.load(); bare()
    def stand(Qs):
        for o, Q in zip(obs, Qs):
            o.data.vertices.foreach_set('co', Q.astype(np.float32).ravel())
            if Qs is not Ps: o.data.normals_split_custom_set([(0, 0, 0)] * len(o.data.loops))
            o.data.update()
    stand(Ps)
V.setup(20 if kind != 'night' else 36)
if kind == 'night':
    V.forest(); SH = dict(torch=(None, (.55, -5.2, 1.25), (.0, -.1, 1.24), 2.72, 1.5, 1.0, .7), moon=(None, (-1.9, -7.2, 1.15), (.10, 0, 1.28), 3.1, 1.6, .03, 1.1), stalk=('stalk', (1.5, -8.6, 1.35), (-.25, 0, 1.45), 4.0, 1.6, .05, 1.0), grab=('grab', (-.55, -4.8, 1.10), (.05, -.2, 1.24), 2.75, 1.5, .8, .8), roar=('roar', (-1.0, -4.8, .75), (.0, 0, 1.38), 2.9, 1.6, .9, 1.0))
    for s in views:
        p, cam, t, hg, asp, torch, moon = SH[s]; stand(PZ.pose(Ps, B, Ws, p) if p else Ps); V.night(cam, t, hg, asp, os.path.join(out, f'night_{s}.png'), h, torch, moon)
else:
    V.world((.006, .006, .007))
    for v in views: V.shoot(v, os.path.join(out, f'{kind}_{v}.png'), h)

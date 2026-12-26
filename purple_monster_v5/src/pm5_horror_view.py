"""The approved creature and the four horror directions from one fixed set of cameras (wider than before, because one of them is over three metres tall).
    python pm5_horror_view.py KIND view,view HEIGHT SAMPLES [GAIN] [clay]        KIND x_arms, h_husk, h_passenger, h_stoop, h_drag  -> model/work/renders/hor_KIND_view.png
Views: front q34 side back q34b (studio), torch nback nside (forest at night, hand torch), meet (from close by), hero (each from where its idea frightens most)"""
import os, sys
import numpy as np, scipy.spatial  # noqa
import pm5_view as V
A = (0, .02, 1.40); H = 3.80
V.VIEWS.update(front=(0, 0, A, H, .74), q34=(36, 4, (0, .02, 1.40), H, .80), side=(90, 0, (0, .20, 1.40), H, .84), back=(180, 0, A, H, .74), q34b=(145, 5, A, H, .80))
NIGHT = dict(torch=((.55, -6.2, 1.45), (.0, -.05, 1.50), 3.36, .92, 1.8), nback=((2.2, 5.3, 1.6), (.0, .0, 1.50), 3.36, .92, 1.8), nside=((-5.9, -1.2, 1.5), (.0, .0, 1.50), 3.36, .92, 1.8), meet=((-.45, -2.7, 1.55), (.0, -.2, 1.72), 1.9, 1.0, 1.2))
#      one picture for each direction from where its idea frightens most: camera, target, height, width : height, torch, second lamp (place, target, strength)
HERO = dict(x_arms=((-.5, -4.3, 1.55), (0, -.1, 1.30), 2.9, 1.0, 2.0, None), h_husk=((.35, -4.6, 1.45), (0, .0, 1.42), 2.9, 1.0, .55, ((-.55, 5.2, 1.75), (0, 0, 1.55), 2.6)), h_passenger=((-1.5, -4.2, 1.45), (.02, .0, 1.62), 2.9, 1.0, 2.4, None), h_stoop=((-1.2, -4.9, 1.20), (0, -.25, 1.62), 3.35, 1.0, 3.0, None), h_drag=((.55, -4.1, .95), (0, -.15, .78), 2.2, 1.0, 1.4, None))


def lamp(p, t, w):
    """somebody with a torch on the other side"""
    import bpy; from mathutils import Vector; l = bpy.data.lights.new('torch2', 'SPOT'); l.energy = 900 * w; l.spot_size = .55; l.spot_blend = .8; l.shadow_soft_size = .03; l.color = (1, .95, .88); o = bpy.data.objects.new('torch2', l); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()


if __name__ == '__main__':
    plain = 'clay' in sys.argv; sys.argv = [a for a in sys.argv if a != 'clay']; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); kind, views, h, n = sys.argv[1], sorted(sys.argv[2].split(','), key=lambda v: v in NIGHT or v == 'hero'), int(sys.argv[3]), int(sys.argv[4]); g = float(sys.argv[5]) if len(sys.argv) > 5 else 1.8
    os.makedirs(R + '/renders', exist_ok=True); d = np.load(f'{R}/s_{kind}.npz'); V.scene(n); V.world((.006, .006, .007)); V.hide(V.mesh_from(d['v'], d['f'], 'PurpleV5'), d['c'], d['r'], d['micro'], d['eye'])
    import bpy; wood = None; kind_ = kind.replace('_rough', ''); world = V.world
    if plain: m = bpy.data.materials.new('clay'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.20, .17, .26, 1); q.inputs['Roughness'].default_value = .8; me = bpy.data.objects['PurpleV5'].data; me.materials.clear(); me.materials.append(m); V.world((.02, .02, .024))
    for v in views:
        out = f'{R}/renders/hor_{kind}_{"clay_" * plain}{v}.png'
        if v in NIGHT or v == 'hero':
            c, t, hh, a, w, more = HERO[kind_] if v == 'hero' else (*NIGHT[v], None)
            if wood is None: was = set(bpy.data.objects); V.forest(); wood = [o for o in set(bpy.data.objects) - was if o.type == 'MESH' and o.name[:6] != 'ground']
            for o in wood: b = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', b); b = b.reshape(-1, 3); b = b[b[:, 2] < 3, :2]; p, q_ = np.array(c[:2]), np.array(t[:2]); k = np.clip((b - p) @ (q_ - p) / ((q_ - p) @ (q_ - p)), -.2, 1); r = np.linalg.norm(b - p - k[:, None] * (q_ - p), axis=1).min(); o.hide_render = bool(r < .85)
            V.world = (lambda q: (world(q), lamp(*more))) if more else world; V.night(c, t, hh, a, out, h, w, .45, .007); V.world = world
        else: V.shoot(v, out, h, g)
        print(v, flush=True)

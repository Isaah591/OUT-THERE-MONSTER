"""Heavier body: one version from fixed cameras, the same as in pm5_body_view.py, so that all three bodies can be laid side by side.
    python pm5_mass_view.py KIND view,view HEIGHT SAMPLES [GAIN] [clay]        KIND dread (earlier heavy body), body (slim body) or mass (this one); clay = plain light material, only the shape  -> model/work/renders/body_KIND_view.png"""
import os, sys
import numpy as np, scipy.spatial  # noqa
import pm5_view as V
#      azimuth, lift, target, height of the picture in metres, width : height; the same for both versions
A = (0, -.30, 1.21)
V.VIEWS.update(front=(0, 0, A, 2.66, .72), q34=(36, 4, (.04, -.30, 1.20), 2.72, .86), q34l=(-36, 4, (-.04, -.30, 1.20), 2.72, .86), side=(90, 0, (0, -.36, 1.21), 2.66, .72), sidel=(-90, 0, (0, -.36, 1.21), 2.66, .72), back=(180, 0, A, 2.66, .72), q34b=(145, 5, (0, -.26, 1.21), 2.70, .80), q34bl=(-145, 5, (0, -.26, 1.21), 2.70, .80))
#      close views go with the body: the head, the shoulders, the hips and the hands are not at the same place in both
NEAR = dict(dread=dict(head=(.01, -.34, 2.10), hip=(-.01, .06, 1.12), top=(0, 0, 1.78), clawr=(-.625, -.555, 1.03), clawl=(.59, -.61, .93)), body=dict(head=(.01, -.425, 2.035), hip=(-.01, .09, 1.05), top=(0, .02, 1.72), clawr=(-.64, -.60, 1.0), clawl=(.60, -.85, 1.02)))
NEAR['mass'] = dict(NEAR['body'], hip=(-.01, .08, 1.08), top=(0, .02, 1.74))
#      camera, target, height, width : height, torch
NIGHT = dict(torch=((.55, -5.2, 1.25), (.0, -.1, 1.24), 2.72, 1.05, 1.8), meet=((-.35, -3.6, 1.30), (.0, -.3, 1.62), 1.75, 1.05, 1.4), nback=((1.9, 4.4, 1.45), (.0, -.1, 1.20), 2.72, 1.05, 1.8), nside=((-4.9, -.9, 1.35), (.0, -.35, 1.22), 2.72, 1.05, 1.8))
if __name__ == '__main__':
    plain = 'clay' in sys.argv; sys.argv = [a for a in sys.argv if a != 'clay']; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); kind, views, h, n = sys.argv[1], sorted(sys.argv[2].split(','), key=lambda v: v in NIGHT), int(sys.argv[3]), int(sys.argv[4]); g = float(sys.argv[5]) if len(sys.argv) > 5 else 1.8
    q = NEAR[kind]; V.VIEWS.update(face=(0, 0, q['head'], .80, .90), face34=(36, 4, q['head'], .80, .96), faceside=(90, 0, (0, q['head'][1] + .08, q['head'][2]), .86, 1.0), hipb=(180, 0, q['hip'], 1.0, 1.0), hips=(90, 0, q['hip'], 1.0, 1.0), topb=(180, 8, q['top'], 1.15, 1.05), topbq=(140, 14, q['top'], 1.25, 1.05), topf=(0, 0, q['top'], 1.25, 1.05), clawr=(0, 0, q['clawr'], .80, .85), clawrs=(90, 0, q['clawr'], .80, .85), clawl=(0, 0, q['clawl'], .80, .85))
    os.makedirs(R + '/renders', exist_ok=True); d = np.load(f'{R}/s_{kind}.npz'); V.scene(n); V.world((.006, .006, .007)); V.hide(V.mesh_from(d['v'], d['f'], 'PurpleV5'), d['c'], d['r'], d['micro'], d['eye'])
    import bpy; wood = None
    if plain: m = bpy.data.materials.new('clay'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.20, .17, .26, 1); q.inputs['Roughness'].default_value = .8; me = bpy.data.objects['PurpleV5'].data; me.materials.clear(); me.materials.append(m); V.world((.02, .02, .024))
    for v in views:
        out = f'{R}/renders/body_{kind}_{"clay_" * plain}{v}.png'
        if v in NIGHT:
            c, t, hh, a, w = NIGHT[v]
            if wood is None: was = set(bpy.data.objects); V.forest(); wood = [o for o in set(bpy.data.objects) - was if o.type == 'MESH' and o.name[:6] != 'ground']          # only now: its haze would lie over the studio pictures
            for o in wood:                                         # no trunk between camera and creature
                b = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', b); b = b.reshape(-1, 3); b = b[b[:, 2] < 3, :2]; p, q_ = np.array(c[:2]), np.array(t[:2]); k = np.clip((b - p) @ (q_ - p) / ((q_ - p) @ (q_ - p)), -.2, 1); r = np.linalg.norm(b - p - k[:, None] * (q_ - p), axis=1).min(); o.hide_render = bool(r < .75)
            V.night(c, t, hh, a, out, h, w, .45, .007)
        else: V.shoot(v, out, h, g)
        print(v, flush=True)

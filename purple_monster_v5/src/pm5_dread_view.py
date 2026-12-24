"""Scariness pass: one version from fixed cameras, so that before and after can be laid side by side.
    python pm5_dread_view.py KIND view,view HEIGHT SAMPLES        KIND final (before) or dread (after)  -> model/work/renders/pair_KIND_view.png"""
import os, sys
import numpy as np, scipy.spatial  # noqa
import pm5_view as V
#      azimuth, lift, target, height of the picture in metres, width : height
V.VIEWS.update(front=(0, 0, (-.03, -.2, 1.22), 2.70, .68), q34=(36, 4, (-.03, -.22, 1.21), 2.74, .74), side=(90, 0, (-.03, -.24, 1.22), 2.70, .68), back=(180, 0, (-.03, -.2, 1.22), 2.70, .68), q34l=(-36, 4, (-.03, -.22, 1.21), 2.74, .74), sidel=(-90, 0, (-.03, -.24, 1.22), 2.70, .68),
               face=(0, 0, (.01, -.34, 2.10), .80, .90), face34=(36, 4, (.0, -.30, 2.10), .80, .96), facel=(-36, 4, (.02, -.30, 2.10), .80, .96), faceside=(90, 0, (.0, -.26, 2.10), .86, 1.0), facelow=(10, -24, (.0, -.34, 2.10), .80, .90),
               chest=(20, 0, (-.05, -.2, 1.62), .95, 1.05), shoulders=(150, 14, (0, .05, 1.85), 1.35, 1.2))
HANDS = dict(final=((-.585, -.235, .82), (.545, -.465, .84)), dread=((-.625, -.555, 1.03), (.59, -.61, .93)))          # the arms are held differently, so the cameras go with the hands
#      camera, target, height, width : height, torch.  The camera of "meet" is at the height of a player's eyes, 3.2 m away
NIGHT = dict(torch=((.55, -5.2, 1.25), (.0, -.1, 1.24), 2.72, 1.05, 1.8), torchnear=((-1.55, -3.6, 1.45), (-.06, -.1, 1.62), 1.62, 1.05, 1.5), meet=((-.35, -3.4, 1.30), (.0, -.3, 1.72), 1.55, 1.05, 1.3), torchface=((-.42, -2.3, 1.60), (.01, -.30, 2.08), .92, 1.05, .9))
if __name__ == '__main__':
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); kind, views, h, n = sys.argv[1], sorted(sys.argv[2].split(','), key=lambda v: v in NIGHT), int(sys.argv[3]), int(sys.argv[4]); g = float(sys.argv[5]) if len(sys.argv) > 5 else 1.5
    a, b = HANDS[kind]; V.VIEWS.update(clawr=(0, 0, a, .80, .85), clawrs=(90, 0, a, .80, .85), clawl=(0, 0, b, .80, .85), clawls=(-90, 0, b, .80, .85))
    os.makedirs(R + '/renders', exist_ok=True); d = np.load(f'{R}/s_{kind}.npz'); V.scene(n); V.world((.006, .006, .007)); V.hide(V.mesh_from(d['v'], d['f'], 'PurpleV5'), d['c'], d['r'], d['micro'], d['eye'])
    if any(v in NIGHT for v in views): V.forest()
    for v in views:
        out = f'{R}/renders/pair_{kind}_{v}.png'
        if v in NIGHT: c, t, hh, a, w = NIGHT[v]; V.night(c, t, hh, a, out, h, w, .45, .007)
        else: V.shoot(v, out, h, g)
        print(v, flush=True)

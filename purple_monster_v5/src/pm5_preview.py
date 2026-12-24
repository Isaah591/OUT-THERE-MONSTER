"""Purple Monster V5: preview pictures of one skin.   python pm5_preview.py KIND view,view [HEIGHT] [SAMPLES] [GAIN]      -> model/work/renders/KIND_view.png      ("torch": at night, lit by a hand torch)"""
import os, sys
import numpy as np, scipy.spatial  # noqa
import pm5_view as V
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); kind, views = sys.argv[1], sorted(sys.argv[2].split(','), key=lambda v: v.startswith('torch'))          # the night scene stays, so it comes last
h, n, g = int(sys.argv[3]) if len(sys.argv) > 3 else 1100, int(sys.argv[4]) if len(sys.argv) > 4 else 20, float(sys.argv[5]) if len(sys.argv) > 5 else 1.3
os.makedirs(R + '/renders', exist_ok=True); d = np.load(f'{R}/s_{kind}.npz'); V.scene(n); V.world((.006, .006, .007)); V.hide(V.mesh_from(d['v'], d['f'], 'PurpleV5'), d['c'], d['r'], d['micro'], d['eye'])
for v in views:
    out = f'{R}/renders/{kind}_{v}.png'
    if v.startswith('torch') and 'haze' not in globals(): haze = V.forest()
    if v == 'torch' and kind == 'final': V.night((.55, -5.2, 1.25), (.0, -.1, 1.24), 2.72, 1.5, out, h, 1.8, .45, .007)
    elif v == 'torchnear': V.night((-1.55, -3.6, 1.45), (-.06, -.1, 1.62), 1.62, 1.5, out, h, 1.5, .45, .007)
    elif v == 'torch': V.night((.55, -5.2, 1.25), (.0, -.1, 1.24), 2.72, 1.5, out, h, 1.0, .7)
    else: V.shoot(v, out, h, g)
    print(v, flush=True)

"""python pm5_shot.py SKIN.npz OUT.png HEIGHT view,view [--gain G] [--samples N]: quick coloured pictures side by side"""
import argparse, os
import numpy as np, scipy.spatial  # noqa
import pm5_view as V
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('npz'); ap.add_argument('out'); ap.add_argument('height', type=int); ap.add_argument('views'); ap.add_argument('--gain', type=float, default=1.0); ap.add_argument('--samples', type=int, default=16); a = ap.parse_args()
d = np.load(a.npz); V.scene(a.samples); V.world((.006, .006, .007)); V.hide(V.mesh_from(d['v'], d['f'], 'PurpleV5'), d['c'], d['r'], d['micro'], d['eye']); ims = []
for v in a.views.split(','):
    p = f'{a.out}.{v}.png'; V.shoot(v, p, a.height, a.gain); ims.append(Image.open(p).convert('RGB').copy()); os.remove(p)
S = Image.new('RGB', (sum(i.width for i in ims) + 8 * (len(ims) - 1), a.height), (40, 40, 42)); x = 0
for i in ims: S.paste(i, (x, 0)); x += i.width + 8
S.save(a.out)

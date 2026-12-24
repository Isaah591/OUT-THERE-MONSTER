"""python pm5_clay.py SCULPT.npz OUT.png HEIGHT view,view [samples]: quick pictures of the bare sculpt; gaps in the hide are dark"""
import sys, os
import numpy as np, scipy.spatial  # noqa
import pm5_view as V
from PIL import Image
from pm5_shape import step
d = np.load(sys.argv[1]); out, h = sys.argv[2], int(sys.argv[3]); V.scene(int(sys.argv[5]) if len(sys.argv) > 5 else 12); V.world((.02, .02, .022)); k = step(d['m'], -.004, .004); k = np.maximum(k, step(-np.minimum(np.minimum(d['teeth'], d['chin']), d['digit']), -.004, 0)) * step(d['hole'], .0, .010)
out_ = step(d['d'], .006, .014); k = np.maximum(k, out_ * step(d['hole'], .0, .010)); c = np.array([.055, .045, .055]) * (1 - k[:, None]) + np.array([.30, .23, .33]) * k[:, None]; c = c * (step(d['hole'], -.02, .004) * .97 + .03)[:, None]
V.hide(V.mesh_from(d['v'], d['f'], 'x'), c, np.full(len(k), .75), np.zeros(len(k)), np.zeros(len(k))); ims = []
for v in sys.argv[4].split(','): p = f'{out}.{v}.png'; V.shoot(v, p, h); ims.append(Image.open(p).convert('RGB').copy()); os.remove(p)
S = Image.new('RGB', (sum(i.width for i in ims) + 8 * (len(ims) - 1), h), (40, 40, 42)); x = 0
for i in ims: S.paste(i, (x, 0)); x += i.width + 8
S.save(out)

"""What changed against the approved body?   python pm5_hands_check.py DESIGN      (skin B, final surfaces; also: hand outlines against the drawing, seen from the front)"""
import os, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); a, b = np.load(W + '/s_fibre.npz'), np.load(f'{W}/s_hands_{sys.argv[1]}.npz'); av, bv = a['v'], b['v']
e, i = cKDTree(av).query(bv, workers=4); same = e < 1e-5; col = np.abs(b['c'][same] - a['c'][i[same]]).max(1); e2, _ = cKDTree(bv).query(av, workers=4); gone = e2 >= 1e-5
print('points', len(bv), ' unchanged', f'{same.mean():.3%}', ' of these with another colour (over 1/255):', int((col > 1 / 255).sum()))
for name, v, w in (('new or moved', bv, ~same), ('taken away', av, gone)):
    low = v[:, 2] < 1.2
    for side, s in (('right hand', low & (v[:, 0] < -.36)), ('left hand', low & (v[:, 0] > .34)), ('anywhere else', ~low | ((v[:, 0] >= -.36) & (v[:, 0] <= .34)))):
        q = v[w & s]; print(' ', name, side, len(q), *((q.min(0).round(2), q.max(0).round(2)) if len(q) else ()))
T = np.load(W + '/trace.npz')['front'] > 0
def outline(v, x0, x1):
    m = np.zeros(T.shape, bool); q = v[(v[:, 0] > x0) & (v[:, 0] < x1) & (v[:, 2] < 1.0) & (v[:, 2] > .40) & (v[:, 1] < -.18)]                    # in front of the legs, above the feet
    m[((q[:, 0] + .80) / .002).astype(int).clip(0, T.shape[0] - 1), ((q[:, 2] + .02) / .002).astype(int).clip(0, T.shape[1] - 1)] = True; m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3)); z = np.flatnonzero(m.any(0)); return m, z.min() * .002 - .02
for n, x0, x1 in (('right hand', -.80, -.43), ('left hand', .42, .72)):
    (o, zo), (m, zm) = outline(av, x0, x1), outline(bv, x0, x1); xo, xm = [np.flatnonzero(k.any(1)) * .002 - .80 for k in (o, m)]; print(n, 'overlap with the old hand', round((o & m).sum() / (o | m).sum(), 2), ' area', round(m.sum() / o.sum(), 2), ' lowest point', round(zo, 3), '->', round(zm, 3), ' x', xo.min().round(3), xo.max().round(3), '->', xm.min().round(3), xm.max().round(3))

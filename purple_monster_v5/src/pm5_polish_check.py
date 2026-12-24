"""Checks of the polished sculpt:   python pm5_polish_check.py SCULPT.npz SKIN.npz       (model/work/s_hands_twin.npz is the approved Design 1)"""
import os, sys
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix, csgraph
from scipy.spatial import cKDTree
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); src, skin = sys.argv[1:3]
import pm5_shape as S
import pm5_polish as Q
d, a, b = np.load(src), np.load(W + '/s_hands_twin.npz'), np.load(skin); o = np.load(W + '/h_twin.npz'); v, u, f = b['v'].astype(float), a['v'].astype(float), b['f']; Q.prepare()
print('separate pieces:', csgraph.connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2), directed=False)[0], ' triangles', len(f)); e = np.sort(np.c_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]].reshape(-1, 2), 1); n = np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_counts=True)[1]; print('open edges', int((n == 1).sum()), ' edges shared by more than two faces', int((n > 2).sum()))


def off(m, x): D = S.look(x); k = (m['claw'] < .05) & (m['chin'] > .012) & (m['teeth'] > .012) & ~((x[:, 2] < 1.12) & (x[:, 2] > .4) & (np.abs(x[:, 0]) > .40)) & (x[:, 2] > .03) & ~((x[:, 2] > 2.34) & (np.abs(x[:, 0]) < .16)); return D[k] * 1000


for name, m, x in (('Design 1', o, u), ('polished', d, v)): q = off(m, x); print(f'{name}: surface stands off the body, mm: 99 % {np.quantile(q, .99):.0f}  99.9 % {np.quantile(q, .999):.0f}  most {q.max():.0f}   points over 25 mm: {(q > 25).sum()}')
for name, k in (('claws', lambda m, x: (m['claw'] > .9)), ('jaw and teeth', lambda m, x: (np.minimum(m['chin'], m['teeth']) < .002)), ('eye sockets', lambda m, x: (m['hole'] > .03) & (m['part'] == 5))): g = cKDTree(u[k(o, u)]).query(v[k(d, v)])[0] * 1000; print(f'{name}: distance to Design 1, mm: middle {np.median(g):.1f}  95 % {np.quantile(g, .95):.1f}')
def sil(x, az): t = np.radians(az); w = x[:, 0] * np.cos(t) - x[:, 1] * np.sin(t); m = np.zeros((620, 640), bool); m[((w + 1.24) / .004).astype(int), ((x[:, 2] + .04) / .004).astype(int)] = True; return ndimage.binary_closing(m, iterations=2)
for n, az in (('front', 0), ('three-quarter', 36), ('side', 90), ('back three-quarter', 145)): A, B = sil(u, az), sil(v, az); print(f'outline, {n}: overlap {(A & B).sum() / (A | B).sum():.1%}, area {B.sum() / A.sum():.1%}')
print('height', (u[:, 2].max() - u[:, 2].min()).round(3), '->', (v[:, 2].max() - v[:, 2].min()).round(3), ' width', np.ptp(u[:, 0]).round(3), '->', np.ptp(v[:, 0]).round(3)); lin = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055) * 255
for name, m, c in (('Design 1', o, a['c']), ('polished', d, b['c'])): k = (m['m'] > .01) & (m['claw'] < .05); q = lin(c[k].astype(float)); print(name, 'hide colour, sRGB: average', q.mean(0).round().astype(int), ' darkest tenth', np.quantile(q, .1, 0).round().astype(int), ' lightest tenth', np.quantile(q, .9, 0).round().astype(int))

"""Checks on a horror direction.   python pm5_horror_check.py KIND        (husk, passenger, stoop, drag; run them side by side)
one closed piece, the approved face only moved, height and width, how much of the outline is new, the approved sculpt itself untouched"""
import hashlib, sys
import numpy as np
from pm5_horror import *
from pm5_horror_sheets import shape
kind = sys.argv[1]; path = W + '/s_x_arms.npz'; assert hashlib.md5(open(path, 'rb').read()).hexdigest() == '7e09be3c340371f9d85807885c8af07c', 'the approved sculpt has changed'
d = np.load(f'{W}/s_h_{kind}.npz'); v, f, c = d['v'].astype(float), d['f'].astype(np.int64), d['c']; e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; t, i, k = np.unique(e.min(1) * len(v) + e.max(1), return_inverse=True, return_counts=True); bad = int((k != 2).sum()); turned = int((np.bincount(i, np.where(e[:, 0] < e[:, 1], 1, -1)) != 0).sum())
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
n = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v),) * 2), directed=False)[0]; print(f'{kind}: {len(v):,} points, {len(f):,} triangles, pieces {n}, edges not shared by exactly two faces {bad}, turned over {turned}, volume {np.einsum("ij,ij->", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])) / 6 * 1000:.0f} litres')
a, p = baseline(); on = (p == 5) & (a.v[:, 1] < -.36) & (np.linalg.norm(a.v - (0, -.45, 2.10), axis=1) < .27); x = face(Flesh(a.v[on], a.f[:0]), kind).v; q, j = cKDTree(v).query(x, workers=4); N = d['n'][j]; q = np.abs(((x - v[j]) * N).sum(1)); print(f'  face: {on.sum():,} points of the approved face, distance to the new surface: half within {np.median(q) * 1000:.2f} mm, 99 of 100 within {np.quantile(q, .99) * 1000:.2f} mm')
print(f'  height {v[:, 2].max():.2f} m, width {np.ptp(v[:, 0]):.2f} m, depth {np.ptp(v[:, 1]):.2f} m, lowest point {v[:, 2].min():.3f} m, face centre at {FACE[2] + HEAD[kind][0][2]:.2f} m')
for z, n in ((0, 'front'), (90, 'side')): g, h = shape('x_arms', z), shape('h_' + kind, z); print(f'  outline from the {n}: {(g & h).sum() / (g | h).sum() * 100:.0f} % shared with the approved creature, {(h & ~g).sum() / h.sum() * 100:.0f} % of it is where the approved creature is not')

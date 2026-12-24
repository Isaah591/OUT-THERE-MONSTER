"""Checks of the scariness pass:   python pm5_dread_check.py PART SCULPT.npz SKIN.npz POSED.npz       PART: mesh, stand, outline, shape (independent, so they can run side by side)"""
import os, sys
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix, csgraph
from scipy.spatial import cKDTree
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); part, src, skin, posed = sys.argv[1:5]; d, s, p = np.load(src), np.load(skin), np.load(posed); v, q, f = s['v'].astype(float), p['v'].astype(float), p['f']; old = np.load(W + '/s_final.npz'); od = np.load(W + '/q_f.npz'); u = old['v'].astype(float)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055) * 255
if part == 'mesh':
    print('separate pieces:', csgraph.connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2), directed=False)[0], ' triangles', len(f)); e = np.sort(np.c_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]].reshape(-1, 2), 1); n = np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_counts=True)[1]; print('open edges', int((n == 1).sum()), ' edges shared by more than two faces', int((n > 2).sum()))
    k = f[::3]; l = lambda x: np.linalg.norm(x[k[:, 0]] - x[k[:, 1]], axis=1); r = l(q) / np.maximum(l(v), 1e-6); print('the bend stretches the mesh by', np.quantile(r, [.001, .01, .5, .99, .999]).round(2), '(0.1, 1, 50, 99, 99.9 %)')
if part == 'stand':
    import pm5_shape as S, pm5_build as B, pm5_dread as D
    D.prepare(); L = np.minimum(S.look(v), B.near(D.G['jaw'], v));          # the jaw bone belongs to the anatomy too
    k = (d['claw'] < .05) & (d['part'] != 5) & ~((v[:, 2] < 1.12) & (v[:, 2] > .4) & (np.abs(v[:, 0]) > .40)) & (v[:, 2] > .03); h = (d['part'] == 5) & (d['teeth'] > .012)
    for n, m in (('body', k), ('head without teeth', h)): x = L[m] * 1000; print(f'{n}: surface stands off, mm: 99 % {np.quantile(x, .99):.0f}  99.9 % {np.quantile(x, .999):.0f}  most {x.max():.0f}  points over 25 mm {(x > 25).sum()}')
if part == 'outline':
    def sil(x, az): t = np.radians(az); w = x[:, 0] * np.cos(t) - x[:, 1] * np.sin(t); m = np.zeros((680, 660), bool); m[((w + 1.35) / .004).astype(int), ((x[:, 2] + .04) / .004).astype(int)] = True; return ndimage.binary_closing(m, iterations=2)
    for n, az in (('front', 0), ('three-quarter', 36), ('side', 90), ('back three-quarter', 145)): A, B, C = sil(u, az), sil(v, az), sil(q, az); print(f'outline, {n}: before the bend {(A & B).sum() / (A | B).sum():.1%} the same, after it {(A & C).sum() / (A | C).sum():.1%}; area {C.sum() / A.sum():.1%}')
    print('height', np.ptp(u[:, 2]).round(3), '->', np.ptp(q[:, 2]).round(3), ' width', np.ptp(u[:, 0]).round(3), '->', np.ptp(q[:, 0]).round(3), ' lowest point', q[:, 2].min().round(4))
    top = lambda x, m: x[(m['part'] == 5) & (x[:, 2] > 2.0)]; a, b = u[od['part'] == 5], q[d['part'] == 5]; print('head: forward by', (np.median(a[:, 1]) - np.median(b[:, 1])).round(3), 'm, lower by', (np.median(a[:, 2]) - np.median(b[:, 2])).round(3))
if part == 'shape':
    a, b = od['claw'] > .9, d['claw'] > .9; g = cKDTree(u[a]).query(v[b])[0] * 1000; print(f'claws, sculpt against the approved ones, mm: middle {np.median(g):.1f}  95 % {np.quantile(g, .95):.1f}')
    for n, k in (('right', b & (v[:, 0] < 0)), ('left', b & (v[:, 0] > 0))): x, y = v[k], q[k]; x0, y0 = x - x.mean(0), y - y.mean(0); U, S_, Vt = np.linalg.svd(x0.T @ y0); R = (U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt).T; r = np.linalg.norm(x0 @ R.T - y0, axis=1) * 1000; print(f'   {n} claw after the bend: only moved and turned, shape off by {np.median(r):.1f} mm in the middle, {np.quantile(r, .99):.1f} mm at 99 %')
    for n, m, c in (('before', od, old['c']), ('after', d, p['c'])):
        for t, k in (('hide', (m['m'] > .01) & (m['claw'] < .05) & (m['part'] != 5)), ('head', (m['m'] > .02) & (m['part'] == 5)), ('open flesh', (m['m'] < -.004) & (m['claw'] < .05) & (m['part'] != 5))): x = c[k].astype(float); print(f'{n}, {t}: average sRGB', srgb(x.mean(0)).round().astype(int), f' brightness {x.mean() * 1000:.1f}', ' darkest and lightest tenth', (np.quantile(x.mean(1), [.1, .9]) * 1000).round(1))

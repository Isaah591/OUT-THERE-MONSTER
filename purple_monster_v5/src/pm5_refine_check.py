"""Refined original against the original: head, mesh, size.
    python pm5_refine_check.py head | mesh | size | cross        cross takes the longest: triangles that cut through each other"""
import sys
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import pm5_refine_base as R
from pm5_body_sheets import outline
L = lambda k: dict(np.load(f'{R.W}/s_{k}.npz')); A, B = L('dread'), L('x_refine'); f = A['f']; a, b = A['v'].astype(float), B['v'].astype(float); part = np.load(R.W + '/q_dread.npz')['part'].astype(int); base = np.load(R.W + '/refine_base.npz')
face = lambda v: np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); volume = lambda v: np.einsum('ij,ij->i', v[f[:, 0]], face(v)).sum() / 6000 * 1e6


def section(v, z, use):
    """area in cm2 enclosed at height z by the triangles of the parts in use"""
    t = f[np.isin(base['part'][f], use).all(1)]; p = v[t]; h = p[..., 2] - z; k = (h.min(1) < 0) & (h.max(1) >= 0); p, h = p[k], h[k]; s = h >= 0; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); out = []
    lone = np.where((s.sum(1) == 1)[:, None], s, ~s).argmax(1); r = np.arange(len(p)); q = lambda d: (lambda j: p[r, lone] + (p[r, j] - p[r, lone]) * (h[r, lone] / (h[r, lone] - h[r, j]))[:, None])((lone + d) % 3); x, y = q(1), q(2); d = y - x; m = np.cross(np.array([0, 0, 1.]), n)[:, :2]; g = np.sign((d[:, :2] * m).sum(1)); return (g * (x[:, 0] * y[:, 1] - y[:, 0] * x[:, 1])).sum() / 2 * 1e4


if __name__ == '__main__':
    do = sys.argv[1]
    if do == 'head':
        for n, k in (('head', part == 5), ('pincers and claws', base['part'] * 0 + (part == 6) + (np.load(R.W + '/q_dread.npz')['claw'] > .02) > 0)): d = np.linalg.norm(b[k] - a[k], axis=1); print(f'{n}: {k.sum():,} points, {(A["v"][k] == B["v"][k]).all(1).sum():,} exactly in place, largest shift {d.max() * 1000:.3f} mm, colour the same {(A["c"][k] == B["c"][k]).all()}')
    if do == 'mesh':
        e = np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); u, c = np.unique(e[:, 0].astype(np.int64) * len(a) + e[:, 1], return_counts=True); g = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(a),) * 2), directed=False)[0]; q = base['n'] * 0 + (b - a); s = np.linalg.norm(b[e[:, 0]] - b[e[:, 1]], axis=1) / (np.linalg.norm(a[e[:, 0]] - a[e[:, 1]], axis=1) + 1e-9); na, nb = face(a), face(b); turn = (na * nb).sum(1) < 0
        print(f'triangles {len(f):,} (same as the original: {np.array_equal(f, B["f"])}), pieces {g}, open edges {(c == 1).sum()}, edges with more than two faces {(c > 2).sum()}; faces turned over {turn.sum()} ({turn.mean():.4%}); edge length against the original: 1 % {np.quantile(s, .01):.2f}, middle {np.median(s):.2f}, 99 % {np.quantile(s, .99):.2f}')
    if do == 'size':
        print(f'volume {volume(a):.1f} -> {volume(b):.1f} l ({volume(b) / volume(a) - 1:+.1%}); height {np.ptp(a[:, 2]):.3f} -> {np.ptp(b[:, 2]):.3f} m')
        for n, z, use in (('chest', (1.80, 1.75, 1.70), (0,)), ('waist', (1.60, 1.55, 1.52), (0,)), ('hips', (1.42, 1.36, 1.30), (0, 3, 4)), ('seat and top of the thighs', (1.24, 1.18, 1.12), (0, 3, 4)), ('right thigh', (1.0, .94, .88), (3,)), ('left thigh', (1.0, .94, .88), (4,)), ('right knee', (.72, .68, .64), (3,)), ('left knee', (.72, .68, .64), (4,)), ('right calf', (.55, .50, .45), (3,)), ('left calf', (.55, .50, .45), (4,)), ('right ankle', (.32, .28, .24), (3,)), ('left ankle', (.32, .28, .24), (4,)), ('right upper arm', (1.80, 1.72, 1.64), (1,)), ('left upper arm', (1.80, 1.72, 1.64), (2,))): p, q = (np.mean([section(v, h, use) for h in z]) for v in (a, b)); print(f'  {n}: {p:.0f} -> {q:.0f} cm2 ({q / p - 1:+.1%})')
        for n, az in (('front and back', 0), ('three-quarter', 36), ('side', 90)): o, r = outline(a, f, az), outline(b, f, az); print(f'  outline {n}: area {r.sum() / o.sum() - 1:+.1%}, outside the original {(r & ~o).sum() / o.sum():.1%}, inside it {(o & ~r).sum() / o.sum():.1%}')
        q = np.linalg.norm(b - a, axis=1) * 1000; k = base['free'] > 0; print(f'  points moved by: middle {np.median(q[k]):.1f}, 95 % under {np.quantile(q[k], .95):.1f}, most {q.max():.1f} mm')
    if do == 'cross':
        import bpy; from mathutils.bvhtree import BVHTree
        for n, v in (('original', a), ('refined', b)): t = BVHTree.FromPolygons((v * 100).tolist(), f.tolist(), all_triangles=True); print(n, 'triangle pairs that cut through each other', len(t.overlap(t)), flush=True)

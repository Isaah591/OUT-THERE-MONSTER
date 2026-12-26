"""Fuller upper arms against the approved refined body.
    python pm5_arms_check.py same | arms | mesh | cross        same: everything that must not have moved. cross takes the longest"""
import sys
import numpy as np
import pm5_refine_base as R
from pm5_arms import Arm
L = lambda k: dict(np.load(f'{R.W}/s_{k}.npz')); A, B = L('x_refine'), L('x_arms'); f = A['f']; a, b = A['v'].astype(float), B['v'].astype(float); q = np.load(R.W + '/q_dread.npz'); raw = q['part'].astype(int); part = np.load(R.W + '/refine_base.npz')['part']
face = lambda v: np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); volume = lambda v, k=slice(None): np.einsum('ij,ij->i', v[f[k, 0]], face(v)[k]).sum() / 6000 * 1e6
ELBOW = {1: 54, 2: 56}      # cm below the top of the shoulder: from here down nothing may move


if __name__ == '__main__':
    do = sys.argv[1]
    if do in ('same', 'arms'): arms = {i: Arm(a, f, part, i) for i in (1, 2)}
    if do == 'same':
        G = {'head': raw == 5, 'torso, waist and hips': part == 0, 'right leg and foot': part == 3, 'left leg and foot': part == 4, 'pincers and claws': (raw == 6) | (q['claw'] > .02)}
        for i, n in ((1, 'right'), (2, 'left')): t = np.full(len(a), -1.); k = part == i; t[k] = arms[i].place(a[k])[0]; G[n + ' elbow, forearm and hand'] = t >= ELBOW[i]; G[n + ' shoulder cap'] = (t >= 0) & (t < 9)
        for n, k in G.items(): print(f'{n}: {k.sum():,} points, {(A["v"][k] == B["v"][k]).all(1).sum():,} exactly in place, largest shift {np.linalg.norm(b[k] - a[k], axis=1).max() * 1000:.3f} mm')
        print('colours the same everywhere:', np.array_equal(A['c'], B['c']))
    if do == 'arms':
        for i, n in ((1, 'right'), (2, 'left')):
            s = arms[i]; x, y = s.areas(a), s.areas(b); k = (s.t > 18) & (s.t < 46); lo = s.t > ELBOW[i]; w = lambda z: 2 * np.sqrt(z / np.pi); k3 = (part[f] == i).all(1); d = np.linalg.norm(b - a, axis=1)[part == i] * 1000
            print(f'{n} upper arm: section {x[k].mean():.0f} -> {y[k].mean():.0f} cm2 ({y[k].mean() / x[k].mean() - 1:+.0%}), mean width {w(x[k]).mean():.1f} -> {w(y[k]).mean():.1f} cm ({w(y[k]).mean() / w(x[k]).mean() - 1:+.0%}), thinnest {w(x[k]).min():.1f} -> {w(y[k]).min():.1f} cm; widest below the elbow {w(x[lo]).max():.1f} -> {w(y[lo]).max():.1f} cm; upper arm against that {w(x[k]).mean() / w(x[lo]).max():.0%} -> {w(y[k]).mean() / w(y[lo]).max():.0%}; volume {volume(b, k3) - volume(a, k3):+.2f} l; moved: 95 % under {np.quantile(d[d > 0], .95):.0f}, most {d.max():.0f} mm')
        print(f'whole body {volume(a):.1f} -> {volume(b):.1f} l ({volume(b) / volume(a) - 1:+.1%})')
        from pm5_body_sheets import outline
        for n, az in (('front and back', 0), ('three-quarter', 36), ('side', 90)): o, r = outline(a, f, az), outline(b, f, az); print(f'  outline {n}: area {r.sum() / o.sum() - 1:+.1%}')
    if do == 'mesh':
        e = np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); c = np.unique(e[:, 0].astype(np.int64) * len(a) + e[:, 1], return_counts=True)[1]; turn = (face(a) * face(b)).sum(1) < 0; m = (np.abs(b - a).max(1) > 0)[e].any(1); s = np.linalg.norm(b[e[m, 0]] - b[e[m, 1]], axis=1) / (np.linalg.norm(a[e[m, 0]] - a[e[m, 1]], axis=1) + 1e-9)
        print(f'triangles {len(f):,}, same as before {np.array_equal(f, B["f"])}; open edges {(c == 1).sum()}, edges with more than two faces {(c > 2).sum()}; faces turned over {turn.sum()}; edges in the upper arms against before: 1 % {np.quantile(s, .01):.2f}, middle {np.median(s):.2f}, 99 % {np.quantile(s, .99):.2f}')
    if do == 'cross':
        import bpy; from mathutils.bvhtree import BVHTree
        k = np.isin(part[f], (1, 2)).any(1) | (np.linalg.norm(a[f[:, 0]][:, :2], axis=1) > .2) & (a[f[:, 0], 2] > 1.2); g = f[k]
        for n, v in (('before', a), ('after', b)): t = BVHTree.FromPolygons((v * 100).tolist(), g.tolist(), all_triangles=True); o = np.array(t.overlap(t)); z = part[g[:, 0]][o]; print(n, 'pairs of triangles that cut through each other, arms and the trunk beside them:', len(o), '; arm through trunk:', int((z[:, 0] != z[:, 1]).sum()), flush=True)

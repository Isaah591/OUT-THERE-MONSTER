"""Purple Monster V5 R5, rig: measures every test pose.    python k_test.py [part of a pose name ...]

stretch: how much longer or shorter the skin's edges get (whole skin: share of edges outside 0.5 to 1.8; the longest 0.1 %), turned: skin triangles that flip over against their neighbours (cm2), gap: the widest opening between two MeshParts (mm), pull: the most a point moves away from its neighbours
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k_mesh as M, k_pose as P, k_rig as R  # noqa: E402


def load():
    m = M.load(); r = np.load(f'{M.WORK}/rig.npz'); return m, r['w'].astype(float)


def creases(m):
    """pairs of skin triangles that share an edge, over the welds"""
    g = m['weld'][m['f'][~m['cap']]]; n = len(g); e = np.sort(np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]), 1); t = np.tile(np.arange(n), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, t = e[o], t[o]; k = np.flatnonzero((e[1:] == e[:-1]).all(1) & (t[1:] != t[:-1])); return e[k], t[k], t[k + 1]


def crease(m, pairs, q, rest=None):
    """angle between the two triangles on every shared edge (degrees) and the edge's length"""
    e, a, b = pairs; g = m['f'][~m['cap']]; n = np.cross(q[g[:, 1]] - q[g[:, 0]], q[g[:, 2]] - q[g[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); c = np.zeros((m['weld'].max() + 1, 3)); c[m['weld']] = q; return np.degrees(np.arccos(np.clip((n[a] * n[b]).sum(1), -1, 1))), np.linalg.norm(c[e[:, 0]] - c[e[:, 1]], axis=1)


def measure(m, w, pose, mv):
    v, f, cap, weld, part = m['v'], m['f'], m['cap'], m['weld'], m['part']; q = P.skin(v, w, P.frames(pose, mv)); g = f[~cap]; e = np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]); L = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); l = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1); ok = L > .003; r = l[ok] / L[ok]; c = np.zeros((weld.max() + 1, 3)); c[weld] = q; gap = np.linalg.norm(c[weld] - q, axis=1).max()
    n0 = np.cross(v[g[:, 1]] - v[g[:, 0]], v[g[:, 2]] - v[g[:, 0]]); n1 = np.cross(q[g[:, 1]] - q[g[:, 0]], q[g[:, 2]] - q[g[:, 0]]); T = np.stack([R_[:3, :3] for R_ in (P.frames(pose, mv)[b[0]] @ np.linalg.inv(P.REST[b[0]]) for b in R.BONES)]); wt = w[g].mean(1); nr = np.einsum('ij,jkl,il->ik', wt, T, n0); turned = ((nr * n1).sum(1) < 0); return dict(q=q, low=float(np.quantile(r, .001)), high=float(np.quantile(r, .999)), out=float(((r < .5) | (r > 1.8)).mean() * 100), turned=float(np.linalg.norm(n1[turned], axis=1).sum() / 2 * 1e4), gap=float(gap * 1000), floor=float(q[:, 2].min() * 100), stretch=(e[ok], r), flip=turned)


if __name__ == '__main__':
    m, w = load(); k = sys.argv[1:]
    print('pose                 shortest  longest   outside %   turned cm2   gap mm   lowest cm')
    for n, (p, mv) in P.poses().items():
        if k and not any(x in n for x in k): continue
        a = measure(m, w, p, mv); print(f"{n:20s} {a['low']:8.2f} {a['high']:8.2f} {a['out']:10.2f} {a['turned']:12.2f} {a['gap']:9.4f} {a['floor']:9.2f}")

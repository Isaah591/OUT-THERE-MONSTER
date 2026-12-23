"""Livid (Purple Monster V2), step 1: the sculpt before its skin.

    python pm2_build.py OUT.npz VOXEL ["(lo)" "(hi)"]
Saves vertices, faces, normals and, for every vertex, the distance to the teeth, the eye membranes and the nails.
"""
import sys, time
import numpy as np
import scipy.sparse as sp
import pm2_shape as S
from pm2_sdf import mesh
from pm2_noise import noise


def normals(v, f):
    t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); o = np.zeros_like(v)
    for i in range(3):
        for j in range(3): o[:, j] += np.bincount(f[:, i], n[:, j], len(v))
    return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-12)


def laplace(f, n):
    i = np.r_[f[:, 0], f[:, 1], f[:, 2]]; j = np.r_[f[:, 1], f[:, 2], f[:, 0]]
    A = sp.coo_matrix((np.ones(len(i) * 2, np.float32), (np.r_[i, j], np.r_[j, i])), (n, n)).tocsr(); A.data[:] = 1
    return sp.diags(1 / np.asarray(A.sum(1)).ravel()).astype(np.float32) @ A


def smooth(v, f, it, w=None):
    A = laplace(f, len(v)); w = 1 if w is None else w[:, None]
    for _ in range(it):
        v = v + .5 * w * (A @ v - v); v = v - .52 * w * (A @ v - v)
    return v


def near(fs, v, cap=.05):
    """smallest distance to a list of shapes (only worked out where it is below cap)"""
    d = np.full(len(v), cap, np.float32)
    for f in fs:
        i = np.flatnonzero(((v > f.lo - cap) & (v < f.hi + cap)).all(1))
        if len(i): d[i] = np.minimum(d[i], f(v[i].astype(np.float32)))
    return d


def drift(v):
    """how far each point has moved away from the symmetrical plan"""
    return np.stack([noise(v, .42, i, 3.3 * i) for i in range(3)], 1) * .007 * np.clip(v[:, 2:3] / .25, 0, 1)


def undrift(v):
    """back to the plan, to compare the finished body with the shapes in pm2_shape"""
    p = v
    for _ in range(4): p = v - drift(p)
    return p


if __name__ == '__main__':
    t0 = time.time(); out, h = sys.argv[1], float(sys.argv[2]); box = [np.array(eval(q), float) for q in sys.argv[3:5]] or [None, None]
    c = S.full(); D, lo = c.field(h, *box); print('field', D.shape, f'{time.time() - t0:.0f} s', flush=True)
    v, f = mesh(D, lo, h); del D; v = v.astype(np.float32)
    T = [q for _, q in S.teeth()]; E = list(S.drums().values()); N = S.NAILS + [q.flip() for q in S.NAILS]
    a = dict(teeth=near(T, v), eye=near(E, v), nail=near(N, v))
    hard = np.clip(a['teeth'] / .004, 0, 1) * .8 + .2
    v = smooth(v, f, 6, hard.astype(np.float32)).astype(np.float32)
    # nothing alive is symmetrical: a slow drift of a few millimetres
    v = (v + drift(v)).astype(np.float32)
    np.savez(out, v=v, f=f.astype(np.int32), n=normals(v, f).astype(np.float32), **{'d_' + k: q for k, q in a.items()})
    print('vertices', len(v), 'triangles', len(f), f'{time.time() - t0:.0f} s', v.min(0).round(3), v.max(0).round(3))

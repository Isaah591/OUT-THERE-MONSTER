"""Purple Monster V4, step 1: the sculpt before its fine relief.

    python pm4_build.py OUT.npz VOXEL ["(lo)" "(hi)"]
The body is the dark tissue; the hide lies on it as a second, thicker surface that is missing where it has torn and lifts at its edges.
Saved for every vertex: d (height above the anatomy), m (distance to the nearest tear, negative inside one), e (distance to the edge of a layer),
lv (number of layers it belongs to) and the distance to teeth, eyes, claws, threads and strips.
"""
import copy, sys, time
import numpy as np
import scipy.sparse as sp
from scipy import ndimage
from scipy.spatial import cKDTree
from multiprocessing import Pool
import pm4_shape as S
import pm4_hide as Q
from pm4_sdf import mesh, FAR, Clay
from pm4_noise import noise

REACH = .07


def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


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


def border(fs, v):
    """for points on loose flaps: distance to the flap's border"""
    d = np.full(len(v), -1, np.float32)
    for f in fs:
        i = np.flatnonzero(((v > f.lo) & (v < f.hi)).all(1))
        if len(i): h, b = f.parts(v[i]); k = (np.abs(h) < .009) & (b < .004); d[i[k]] = np.maximum(d[i[k]], -b[k])
    return d


def drift(v):
    """nothing alive is symmetrical: how far each point has moved away from the plan"""
    return np.stack([noise(v, .46, i, 2.1 * i) for i in range(3)], 1) * .010 * np.clip(v[:, 2:3] / .25, 0, 1)


def undrift(v):
    p = v
    for _ in range(4): p = v - drift(p)
    return p


# ------------------------------------------------------------------------------------------------ the hide at loose points
def tear(P):
    """distance to the nearest tear, negative inside it"""
    d, k = G['tree'].query(P, k=20, distance_upper_bound=REACH + G['balls'][1].max()); m = np.where(np.isfinite(d), d - np.r_[G['balls'][1], 0][k], REACH).min(1); m = np.minimum(m, REACH).astype(np.float32)
    return m + (.0062 * noise(P, .036, 1) + .0013 * noise(P, .014, 2)).astype(np.float32)


def drape(P, D):
    """the hide does not follow every muscle: dried, it spans the hollows between them (not on the head, hands and feet)"""
    q = S.HL(P); w = .72 * step(np.sqrt((q ** 2).sum(1)), .36, .47) * (1 - step(-P[:, 2], -1.04, -.92) * step(np.abs(P[:, 0]), .34, .42)) * step(P[:, 2], .20, .32) * step(near(S.GROWN, P, .03), .004, .024); D = D * (1 - w) + G['loose'].at(P) * w
    a = noise(P * (1, 1, .30), .055, 2) + .3 * noise(P, .05, 4); b = noise(P * (1, 1, .55) + 3.7, .10, 5); return (D + (.0085 * np.exp(-np.abs(a / .16) ** 1.4) * np.clip(.6 + b, 0, 1.2) - .0030 * b) * (.25 + .75 * w / .72)).astype(np.float32)          # and shrinks into long furrows


def depth(P):
    """how far the dark tissue lies below the outside: thick on the trunk, thin on the head, hands and feet"""
    q = S.HL(P); head = step(-np.sqrt((q ** 2).sum(1)), -.45, -.35); hand = step(-P[:, 2], -.98, -.86) * step(np.abs(P[:, 0]), .36, .42) * step(P[:, 2], .28, .38); foot = step(-P[:, 2], -.26, -.16)
    return (.026 - .016 * head - .017 * hand * (1 - head) - .015 * foot) * (1 + .22 * noise(P, .08, 3))


def shell(P, D, e, base, th, lift, w=.026):
    """a sheet of thickness th over height `base`, for points at distance e inside its edge: it lifts there and is hollow underneath"""
    th = np.maximum(th * (.48 + .52 * step(e, .0, .020)), .0046); a = D - base - lift * np.exp(-(np.clip(e, 0, None) / w) ** 2); return np.maximum(np.maximum(a, -(a + th + .10 * step(e, .55 * w, .95 * w))), -e)


def combine(P, D):
    """body and hide together, for points near the surface; D: distance to the anatomy"""
    m = tear(P); cu = np.clip(.55 + .85 * noise(P, .11, 4), .10, 1.25); e = depth(P); core = D + e
    F = np.minimum(core, FAR); D0 = D; D = drape(P, D) + .012 * np.exp(-(np.clip(near(G['claws'], P, .03), 0, None) / .007) ** 2); h = shell(P, D, m, 0, .0075, .013 * cu * np.clip(e / .021, .4, 1)); k = .003; F = np.minimum(F, h) - np.clip(k - np.abs(F - h), 0, None) ** 2 / (4 * k)
    ed = np.full(len(P), REACH, np.float32); lv = np.zeros(len(P), np.float32)
    on = (P - Q.grid().grad(P) * D0[:, None]).astype(np.float32)
    for L in G['layers']:
        i = np.flatnonzero(((P > L.lo) & (P < L.hi)).all(1) & (m > -.004) & (np.abs(D) < REACH))
        if not len(i): continue
        n = L(P[i], on[i]) + Q.ragged(P[i]); x = np.minimum(-n, m[i] + .004); up = L.above(P[i]) * (1 - step(x, .02, .11)); s = shell(P[i], D[i], x + .02 * up, (L.level * L.th + .001) * (1 - up) - .002 * up, L.th, L.lift * cu[i] * (1 - up), .030); F[i] = np.minimum(F[i], s) - np.clip(k - np.abs(F[i] - s), 0, None) ** 2 / (4 * k)
        n = n - .085 * up; ed[i] = np.where(np.abs(n) < np.abs(ed[i]), -n, ed[i]); lv[i] = np.maximum(lv[i], np.where(n < 0, L.level, 0))
    return F, m, ed, lv


def _slab(j):
    lo, n, h = j; D = G['body'].slab(lo, n, h); F = np.minimum(D + .02, FAR).astype(np.float32); i = np.flatnonzero(np.abs(D.ravel()) < .062)
    if len(i):
        q = np.stack(np.unravel_index(i, D.shape), 1).astype(np.float32) * h + np.asarray(lo, np.float32)
        for a in range(0, len(i), 400000): F.ravel()[i[a:a + 400000]] = combine(q[a:a + 400000], D.ravel()[i[a:a + 400000]])[0]
    X = G['extra'].slab(lo, n, h); k = .004; return (np.minimum(F, X) - np.clip(k - np.abs(F - X), 0, None) ** 2 / (4 * k)).astype(np.float32)


def _vert(P): D = G['body'].at(P); _, m, e, lv = combine(P, D); return np.stack([D, m, e, lv], 1).astype(np.float32)


G = {}
def prepare():
    G['body'] = Q.anatomy(); G['balls'] = Q.balls(); G['tree'] = cKDTree(G['balls'][0]); G['loose'] = copy.copy(Q.grid()); G['loose'].D = ndimage.gaussian_filter(Q.grid().D, 2.1); G['layers'] = Q.layers(); G['strips'] = Q.strips() + Q.tatters(G['layers']); G['cheeks'] = Q.cheeks(); G['threads'] = Q.strands(); G['teeth'] = [f for _, f in S.teeth()]; G['eyes'] = S.eyeballs(); G['claws'] = S.CLAWS + [f.flip() for f in S.CLAWS]
    x = Clay()
    for k, s in (('strips', .012), ('cheeks', .012), ('threads', .006), ('teeth', .003), ('eyes', .001), ('claws', .004)):
        for f in G[k]: x.add(f, s)
    G['extra'] = x


if __name__ == '__main__':
    t0 = time.time(); out, h = sys.argv[1], float(sys.argv[2]); box = [np.array(eval(q), float) for q in sys.argv[3:5]]; prepare(); print('prepared', len(G['balls'][0]), f'{time.time() - t0:.0f} s', flush=True)
    a, b = box or G['body'].bounds(.05); n = np.ceil((b - a) / h).astype(int); w = max(8, n[0] // 32)
    with Pool(4) as p: D = np.concatenate(p.map(_slab, [(a + (i * h, 0, 0), (min(w, n[0] - i), n[1], n[2]), h) for i in range(0, n[0], w)], chunksize=1), 0)
    print('field', D.shape, f'{time.time() - t0:.0f} s', flush=True); v, f = mesh(D, a, h); del D; v = v.astype(np.float32)
    r = dict(teeth=near(G['teeth'], v), eye=near(G['eyes'], v), claw=near(G['claws'], v), thread=near(G['threads'], v), strip=near(G['strips'] + G['cheeks'], v)); r['flap'] = border(G['strips'], v); hard = np.clip(np.minimum(r['teeth'], r['claw']) / .004, 0, 1) * .8 + .2
    v = smooth(v, f, 3, hard.astype(np.float32)).astype(np.float32); print('mesh', len(v), f'{time.time() - t0:.0f} s', flush=True)
    with Pool(4) as p: K = np.concatenate(p.map(_vert, np.array_split(v, max(4, len(v) // 60000)), chunksize=1))
    v = (v + drift(v)).astype(np.float32); v[:, 2] -= np.percentile(v[:, 2], .05) if not box else 0
    if not box: v[:, 2] = np.maximum(v[:, 2], 0)                                                                                             # nothing reaches through the floor
    np.savez(out, v=v, f=f.astype(np.int32), n=normals(v, f).astype(np.float32), d=K[:, 0], m=K[:, 1], e=K[:, 2], lv=K[:, 3], **{'d_' + k: q for k, q in r.items()}); print('vertices', len(v), 'triangles', len(f), f'{time.time() - t0:.0f} s', v.min(0).round(3), v.max(0).round(3))

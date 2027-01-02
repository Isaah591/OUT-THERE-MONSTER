"""ASTRA R08, Roblox model from the approved sixth round: step 1, one clean skin round the sculpt.

    python a_solid.py NAME [NAME ...]      (skin_body skin_stump skin_head_U skin_head_L skin_head_S)   -> work/solid_NAME.npz

The sculpt's skin is not one sheet: plates lie over muscle, torn edges over cavities, 41 m2 of surface for a body whose outside is a fraction of that.  A game mesh cannot afford what nobody can see, and a simplifier
that is given all of it spends its triangles there.  So a ball is rolled over the sculpt: where it cannot reach (gaps narrower than the ball) the new skin closes, everywhere else it is the sculpt's own surface.
What was in the gaps is not lost to the eye: it is baked into the textures, seen through the gap from outside."""
import os, sys, time
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; SC = os.path.join(ROOT, '..', 'astra_r08_feral_r6', 'work') + '/'
SET = dict(skin_body=(.0040, .0090), skin_stump=(.0020, .0032), skin_head_U=(.0020, .0036), skin_head_L=(.0018, .0030), skin_head_S=(.0020, .0036))          # size of a cell, radius of the ball (m)
SKY = .065          # the body only: a place counts as outside when at least this share of the sky is to be seen from it


def sculpt(name):
    """points and quads as the mouth rests in the approved file (the neck's points moved with the jaw)"""
    z = np.load(SC + name + '.npz'); V = z['V'].astype(float)
    if name == 'skin_body': n = np.load(SC + 'neck.npz'); V[n['i']] = n['V']
    return V, z['Q']


def tri(Q): T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); return T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]


def inside(V, T, o, h, n):
    """cells whose middle lies inside the closed surface: counted along z how often the surface is crossed"""
    P = (V - o) / h; P[:, 0] += 1.234e-4; P[:, 1] += 2.718e-4; a, b, c = (P[T[:, i]] for i in range(3)); lo = np.ceil(np.minimum(np.minimum(a, b), c)[:, :2]).astype(int); hi = np.floor(np.maximum(np.maximum(a, b), c)[:, :2]).astype(int); w = hi - lo; X = np.zeros(n[0] * n[1] * n[2], np.uint8)
    for i in range(int(w[:, 0].max()) + 1):
        for j in range(int(w[:, 1].max()) + 1):
            k = np.flatnonzero((w[:, 0] >= i) & (w[:, 1] >= j))
            if not len(k): continue
            x, y = lo[k, 0] + i, lo[k, 1] + j; A, B, C = a[k], b[k], c[k]; s = lambda p, q: (q[:, 0] - p[:, 0]) * (y - p[:, 1]) - (q[:, 1] - p[:, 1]) * (x - p[:, 0]); u, v, t = s(B, C), s(C, A), s(A, B); m = ((u > 0) & (v > 0) & (t > 0)) | ((u < 0) & (v < 0) & (t < 0)); d = (u + v + t)[m]; z = (u[m] * A[m, 2] + v[m] * B[m, 2] + t[m] * C[m, 2]) / d; np.add.at(X, (x[m] * n[1] + y[m]) * n[2] + np.ceil(z).astype(int), 1)
    X = X.reshape(n); return np.bitwise_and(np.cumsum(X, axis=2, dtype=np.uint8), 1).astype(bool)


def dense(V, Q):
    """the surface as a cloud of points twice as fine, with normals"""
    a, b, c, d = (V[Q[:, i]] for i in range(4)); N = np.cross(c - a, d - b); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20; P = np.concatenate([(a + b + c + d) / 4, a * .5 + b * .5, b * .5 + c * .5, (a * 3 + c) / 4, (c * 3 + a) / 4]); return P, np.tile(N, (5, 1)), float(np.median(np.linalg.norm(b - a, axis=1))) * .35


def far(P, N, s, q, top):
    d, i = cKDTree(P).query(q, workers=4, distance_upper_bound=top); ok = np.isfinite(d); out = np.full(len(q), top, np.float32); i = i[ok]; d = d[ok]; pl = np.abs(((q[ok] - P[i]) * N[i]).sum(1)); side = np.sqrt(np.clip(d * d - pl * pl, 0, None)); out[ok] = np.minimum(np.hypot(pl, np.clip(side - s, 0, None)), top); return out


def level(F, o, h):
    from skimage.measure import marching_cubes
    v, f, _, _ = marching_cubes(F, 0.); return v * h + o, f


def slabs(n, pad, k=6):
    """the grid cut along x into slabs, each with a margin: (with margin, without, where the inner part lies in the outer)"""
    at = np.linspace(0, n, k + 1).astype(int)
    for a, b in zip(at[:-1], at[1:]): lo, hi = max(0, a - pad), min(n, b + pad); yield slice(lo, hi), slice(a, b), slice(a - lo, b - lo)


def reach_of(M, d):
    """how far (in cells) every cell is from the nearest one of M; exact up to d, in single precision, slab by slab so that the memory lasts"""
    out = np.empty(M.shape, np.float32)
    for big, own, sub in slabs(M.shape[0], int(np.ceil(d)) + 2): m = ~M[big]; out[own] = (ndimage.distance_transform_edt(m) if not m.all() else np.full(m.shape, 1e6))[sub]
    return out


def open_air(M):
    lab, _ = ndimage.label(M); return lab == lab[0, 0, 0]


def sky(wall, n):
    """share of 26 directions in which every cell sees out, on a grid twice as coarse"""
    m = [(k + 1) // 2 for k in n]; w = np.pad(wall, [(0, 2 * b - a) for a, b in zip(n, m)]).reshape(m[0], 2, m[1], 2, m[2], 2).any((1, 3, 5)); air = ~w; out = np.zeros(m, np.float32)
    for d in np.ndindex(3, 3, 3):
        d = [x - 1 for x in d]
        if d == [0, 0, 0]: continue
        ax = next(i for i in range(3) if d[i]); A = np.moveaxis(air, ax, 0); q = [d[i] for i in range(3) if i != ax]; O = np.zeros(A.shape, bool); seq = range(A.shape[0]) if d[ax] > 0 else range(A.shape[0] - 1, -1, -1); last = np.ones(A.shape[1:], bool)
        for i in seq:
            s = np.ones_like(last); to, fr = [], []
            for k, size in zip(q, last.shape): to.append(slice(max(0, k), size + min(0, k))); fr.append(slice(max(0, -k), size + min(0, -k)))
            s[tuple(to)] = last[tuple(fr)]; last = O[i] = s & A[i]
        out += np.moveaxis(O, 0, ax)
    out = ndimage.gaussian_filter(out / 26, .7); co = [np.clip((np.arange(k) - .5) / 2, 0, j - 1) for k, j in zip(n, m)]; up = np.empty(n, np.float32)
    for a in range(0, n[0], 64): g = np.meshgrid(co[0][a:a + 64], co[1], co[2], indexing='ij'); up[a:a + 64] = ndimage.map_coordinates(out, g, order=1, output=np.float32)
    return up


def solid(name, log=print):
    t0 = time.time(); h, r = SET[name]; deep = name == 'skin_body'; V, Q = sculpt(name); T = tri(Q); pad = r * 2 + 4 * h; o = V.min(0) - pad; n = tuple(int(x) for x in np.ceil((V.max(0) + pad - o) / h).astype(int) + 1); S = inside(V, T, o, h, n); log(f'{name}: {n} cells, {S.sum() * h ** 3 * 1000:.1f} litres inside, {time.time() - t0:.0f} s', flush=True)
    P, N, s = dense(V, Q); top = r + 3 * h; e = reach_of(S, 2 * r / h); D = np.where(S, -h, np.minimum(e * h, 9.)).astype(np.float32); near = ~S & (e * h < top); del e
    for big, own, sub in slabs(n[0], 0): ij = np.argwhere(near[own]); ij[:, 0] += own.start; D[tuple(ij.T)] = far(P, N, s, o + ij * h, top + 2 * h)
    log(f'  distance to the sculpt, {time.time() - t0:.0f} s', flush=True); del near
    free = open_air(D > r); F = np.where(free | (D <= r), D - r, -h).astype(np.float32)                                      # hollows that no ball can get into from outside
    if deep: F = np.minimum(F, (sky(D < .0030, n) - SKY) * .05); free = open_air(F > 0); F[~free & (F > 0)] = -h; log(f'  sky seen, {time.time() - t0:.0f} s', flush=True)          # the hollow between the shell of iron and the muscle, where nobody can look in
    del D; v, f = level(F, o, h); a, b, c = (v[f[:, i]] for i in range(3)); nn = np.cross(b - a, c - a); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-20; P2 = np.concatenate([(a + b + c) / 3, a]); N2 = np.tile(nn, (2, 1)); log(f'  path of the ball: {len(f)} triangles, {time.time() - t0:.0f} s', flush=True)
    free = F > 0; del F; e = reach_of(free, top / h); G = np.where(free, r, -3 * h).astype(np.float32); near = ~free & (e * h < top); del e
    for big, own, sub in slabs(n[0], 0): ij = np.argwhere(near[own]); ij[:, 0] += own.start; G[tuple(ij.T)] = r - far(P2, N2, h * .3, o + ij * h, top)
    if deep: G -= .0018 * np.clip(ndimage.gaussian_filter((reach_of(G < -.0045, 4) > 2.5).astype(np.float32), .8), 0, 1)          # sheets of iron thinner than a cell would be torn to shreds by the grid: 1.8 mm more on either side
    del near, free; v, f = level(G, o, h); del G; v, f = biggest(v, f); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / 2
    if (np.cross(v[f[:, 0]], v[f[:, 1]]) * v[f[:, 2]]).sum() < 0: f = f[:, ::-1]
    k = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); _, cnt = np.unique(k[:, 0].astype(np.int64) * len(v) + k[:, 1], return_counts=True); d = cKDTree(P).query(v, workers=4)[0]
    log(f'  {name}: {len(v)} points, {len(f)} triangles, {ar:.2f} m2, edges not shared by two: {(cnt != 2).sum()}, holes through it: {(2 - (len(v) - len(cnt) + len(f))) / 2:.0f}; distance from the sculpt: half under {np.median(d) * 1000:.1f} mm, 95 of 100 under {np.percentile(d, 95) * 1000:.1f} mm, {time.time() - t0:.0f} s', flush=True); np.savez(f'{W}solid_{name}.npz', v=v.astype(np.float32), f=f.astype(np.int32))


def biggest(v, f):
    """loose crumbs of the cell grid dropped (the muscles are two pieces: everything over a hundredth of the largest stays)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]]); l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v),) * 2), directed=False)[1]; s = np.bincount(l); ok = s > s.max() * .01; k = ok[l]; new = np.cumsum(k) - 1; return v[k], new[f[k[f[:, 0]]]]


if __name__ == '__main__': [solid(n) for n in sys.argv[1:]]

"""ASTRA R08, refinement: small sculpting toolbox (distance fields of the original's own forms, surface nets, noise, mesh helpers).  Metres, Z up, he faces -Y."""
import sys
import numpy as np
from scipy import ndimage as ND, sparse as SP
from scipy.spatial import cKDTree
sys.dont_write_bytecode = True
_L = np.random.default_rng(8).random((64, 64, 64)).astype(np.float32)
unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-12)
units = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def noise(P, f, seed=0):
    """smooth noise, -1..1, f = bumps per metre (a number or one per axis)"""
    q = np.asarray(P, np.float32) * np.asarray(f, np.float32) + np.random.default_rng(seed + 100).random(3).astype(np.float32) * 64; i = np.floor(q).astype(np.int32); t = q - i; t = t * t * (3 - 2 * t); i &= 63; j = (i + 1) & 63
    x0, y0, z0, x1, y1, z1 = i[..., 0], i[..., 1], i[..., 2], j[..., 0], j[..., 1], j[..., 2]; u, v, w = t[..., 0], t[..., 1], t[..., 2]
    a = _L[x0, y0, z0] * (1 - u) + _L[x1, y0, z0] * u; b = _L[x0, y1, z0] * (1 - u) + _L[x1, y1, z0] * u; c = _L[x0, y0, z1] * (1 - u) + _L[x1, y0, z1] * u; d = _L[x0, y1, z1] * (1 - u) + _L[x1, y1, z1] * u
    return ((a * (1 - v) + b * v) * (1 - w) + (c * (1 - v) + d * v) * w) * 2 - 1


def fbm(P, f, n=3, seed=0, gain=.5):
    o, a, s = 0, 1, 0; f = np.asarray(f, float)
    for k in range(n): o = o + a * noise(P, f * 2.03 ** k, seed + 17 * k); s += a; a *= gain
    return o / s * 1.4


def tris(V, F):
    """polygons -> triangles"""
    return np.array([(f[0], f[k], f[k + 1]) for f in F for k in range(1, len(f) - 1)])


def tri_dist(P, A, B, C):
    """distance from points to their triangle"""
    ab, ac, ap = B - A, C - A, P - A; n = np.cross(ab, ac); nn = np.maximum((n * n).sum(1), 1e-20); w = (np.cross(ab, ap) * n).sum(1) / nn; v = (np.cross(ap, ac) * n).sum(1) / nn; ins = (v >= 0) & (w >= 0) & (v + w <= 1); d = np.abs((ap * n).sum(1)) / np.sqrt(nn); e = np.full(len(P), 9.)
    for a, b in ((A, B), (B, C), (C, A)): q = b - a; t = np.clip(((P - a) * q).sum(1) / np.maximum((q * q).sum(1), 1e-20), 0, 1); e = np.minimum(e, np.linalg.norm(P - a - q * t[:, None], axis=1))
    return np.where(ins, d, e)


def solid(V, T, lo, shape, h):
    """which grid points are inside a closed mesh (counting crossings along z)"""
    acc = np.zeros((shape[0], shape[1], shape[2] + 1), np.int16); V = np.asarray(V, float) + 1.37e-6
    for t in T:
        A, B, C = V[t]; a, b = (np.minimum(np.minimum(A, B), C)[:2] - lo[:2]) / h, (np.maximum(np.maximum(A, B), C)[:2] - lo[:2]) / h; i0, j0 = np.maximum(np.ceil(a).astype(int), 0); i1, j1 = np.minimum(np.floor(b).astype(int), np.array(shape[:2]) - 1)
        if i1 < i0 or j1 < j0: continue
        I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing='ij'); x, y = lo[0] + I * h, lo[1] + J * h; den = (B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])
        if abs(den) < 1e-14: continue
        u = ((x - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (y - A[1])) / den; v = ((B[0] - A[0]) * (y - A[1]) - (x - A[0]) * (B[1] - A[1])) / den; ok = (u >= 0) & (v >= 0) & (u + v < 1); z = A[2] + u * (B[2] - A[2]) + v * (C[2] - A[2]); k = np.clip(np.ceil((z - lo[2]) / h).astype(int), 0, shape[2]); np.add.at(acc, (I[ok], J[ok], k[ok]), 1)
    return np.cumsum(acc, 2)[:, :, :shape[2]] % 2 == 1


def sample(V, T, d):
    """points spread over triangles about every d metres, with the triangle they came from"""
    P, I = [], []
    for k, t in enumerate(T):
        A, B, C = V[t]; n = max(1, int(np.ceil(max(np.linalg.norm(B - A), np.linalg.norm(C - A), np.linalg.norm(C - B)) / d))); a, b = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); ok = a + b <= n; a, b = a[ok] / n, b[ok] / n; P.append(A + a[:, None] * (B - A) + b[:, None] * (C - A)); I.append(np.full(len(a), k))
    return np.concatenate(P), np.concatenate(I)


class Grid:
    """a box of distance values; everything outside a part's own margin counts as far away"""
    def __init__(s, lo, hi, h, far=.08): s.lo, s.h, s.far = np.asarray(lo, float), h, far; s.n = tuple(int(np.ceil(x)) + 1 for x in (np.asarray(hi) - s.lo) / h); s.D = np.full(s.n, far, np.float32)

    def box(s, lo, hi): a = np.clip(np.floor((np.asarray(lo) - s.lo) / s.h).astype(int), 0, s.n); b = np.clip(np.ceil((np.asarray(hi) - s.lo) / s.h).astype(int) + 1, 0, s.n); return tuple(slice(i, j) for i, j in zip(a, b))

    def pts(s, sl): return np.stack(np.meshgrid(*[s.lo[k] + np.arange(q.start, q.stop) * s.h for k, q in enumerate(sl)], indexing='ij'), -1).astype(np.float32)

    def poly(s, V, F, m=.075):
        """signed distance to one closed polygon mesh, in its own part of the grid"""
        V = np.asarray(V, float); T = tris(V, F); sl = s.box(V.min(0) - m, V.max(0) + m); P = s.pts(sl); sh = P.shape[:3]; P = P.reshape(-1, 3); S, I = sample(V, T, .010); d, i = cKDTree(S).query(P, k=2, distance_upper_bound=m + .01, workers=-1); ok = d[:, 0] < m; o = np.full(len(P), s.far, np.float32); q = P[ok].astype(float); best = np.full(len(q), 9.)
        for c in range(2): j = np.minimum(i[ok, c], len(I) - 1); t = T[I[j]]; best = np.minimum(best, tri_dist(q, V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]))
        o[ok] = np.minimum(best, s.far); o = o.reshape(sh); ins = solid(V, T, s.lo + [q.start * s.h for q in sl], sh, s.h); return sl, np.where(ins, -o, o)

    def func(s, lo, hi, fn): sl = s.box(lo, hi); return sl, fn(s.pts(sl)).astype(np.float32)

    def add(s, r, k=.03): sl, d = r; s.D[sl] = smin(s.D[sl], d, k)

    def cut(s, r, k=.01): sl, d = r; s.D[sl] = -smin(-s.D[sl], d, k)

    def at(s, P): return ND.map_coordinates(s.D, ((np.asarray(P) - s.lo) / s.h).T, order=1, mode='nearest')


def smin(a, b, k): t = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - t) + a * t - k * t * (1 - t)


def capsule(P, a, b, ra, rb=None): a, b = np.asarray(a, np.float32), np.asarray(b, np.float32); q = b - a; t = np.clip(((P - a) @ q) / (q @ q), 0, 1); return np.linalg.norm(P - a - t[..., None] * q, axis=-1) - (ra + (0 if rb is None else (rb - ra) * t))


def obox(P, c, R, half, r): q = np.abs((P - np.asarray(c, np.float32)) @ np.asarray(R, np.float32).T) - (np.asarray(half, np.float32) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def nets(D, lo, h):
    """surface nets: an even quad mesh of the zero level (inside is negative)"""
    s = D < 0; n = D.shape; c = np.zeros([k - 1 for k in n], np.int8)
    for a in (0, 1):
        for b in (0, 1):
            for e in (0, 1): c += s[a:n[0] - 1 + a, b:n[1] - 1 + b, e:n[2] - 1 + e]
    act = (c > 0) & (c < 8); I = np.argwhere(act); idx = np.full(act.shape, -1, np.int32); idx[act] = np.arange(len(I)); pos, w = np.zeros((len(I), 3)), np.zeros(len(I)); K = [(a, b, e) for a in (0, 1) for b in (0, 1) for e in (0, 1)]
    for p in K:
        for ax in range(3):
            if p[ax]: continue
            q = list(p); q[ax] = 1; d0, d1 = D[tuple((I + p).T)], D[tuple((I + q).T)]; x = (d0 < 0) != (d1 < 0); t = d0 / np.where(x, d0 - d1, 1); o = np.tile(np.array(p, float), (len(I), 1)); o[:, ax] = t; pos[x] += o[x]; w[x] += 1
    V = np.asarray(lo) + (I + pos / w[:, None]) * h; Q = []
    for ax in range(3):
        b, e = (ax + 1) % 3, (ax + 2) % 3; A = [slice(None)] * 3; B = [slice(None)] * 3; A[ax] = slice(0, n[ax] - 1); B[ax] = slice(1, None); x = s[tuple(A)] != s[tuple(B)]; x[tuple([slice(None) if k != b else 0 for k in range(3)])] = False; x[tuple([slice(None) if k != e else 0 for k in range(3)])] = False; x[tuple([slice(None) if k != b else -1 for k in range(3)])] = False; x[tuple([slice(None) if k != e else -1 for k in range(3)])] = False
        J = np.argwhere(x); g = lambda db, de: idx[tuple((J - np.eye(3, dtype=int)[b] * db - np.eye(3, dtype=int)[e] * de).T)]; q = np.stack([g(1, 1), g(0, 1), g(0, 0), g(1, 0)], 1); f = ~s[tuple(J.T)]; q[f] = q[f][:, ::-1]; Q.append(q)
    return V.astype(np.float32), np.concatenate(Q).astype(np.int32)


def largest(V, Q, keep=.02):
    """drops loose crumbs"""
    i = np.concatenate([Q[:, 0], Q[:, 1], Q[:, 2]]); j = np.concatenate([Q[:, 1], Q[:, 2], Q[:, 3]]); n, l = SP.csgraph.connected_components(SP.coo_matrix((np.ones(len(i), np.int8), (i, j)), shape=(len(V),) * 2), directed=False); c = np.bincount(l); ok = c[l] > keep * c.max(); m = np.cumsum(ok) - 1; return V[ok], m[Q[ok[Q[:, 0]]]].astype(np.int32), int((c > keep * c.max()).sum())


def smoother(n, Q): i = Q.ravel(); j = np.roll(Q, -1, 1).ravel(); A = SP.csr_matrix((np.ones(2 * len(i), np.float32), (np.r_[i, j], np.r_[j, i])), shape=(n, n)); A.data[:] = 1; d = np.maximum(np.asarray(A.sum(1)).ravel(), 1); return SP.diags((1 / d).astype(np.float32)) @ A


def smooth(V, S, n=2, a=.5, b=-.52):
    for _ in range(n): V = V + a * (S @ V - V); V = V + b * (S @ V - V)
    return V


def divide(V, Q):
    """each quad becomes four"""
    n = len(V); E = np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1).reshape(-1, 2), 1); k, inv = np.unique(E[:, 0].astype(np.int64) * n + E[:, 1], return_inverse=True); em = (V[k // n] + V[k % n]) / 2; fm = V[Q].mean(1); e = inv.reshape(-1, 4) + n; c = np.arange(len(Q)) + n + len(k); W = np.concatenate([V, em, fm]).astype(np.float32); p = np.roll(e, 1, 1); return W, np.stack([Q, e, np.repeat(c[:, None], 4, 1), p], -1).reshape(-1, 4).astype(np.int32)


def normals(V, Q): a, b = V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]; n = np.cross(a, b); o = np.zeros((len(V), 3)); [np.add.at(o, Q[:, k], n) for k in range(4)]; return units(o).astype(np.float32)


def areas(V, Q): a = np.linalg.norm(np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]), axis=1) / 8; return sum(np.bincount(Q[:, k], a, len(V)) for k in range(4))


def spline(P, n):
    P = np.asarray(P, float); P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); t = np.linspace(0, len(P) - 3, n); i = np.minimum(t.astype(int), len(P) - 4); f = (t - i)[:, None]; a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def frames(P, hint):
    T = np.gradient(P, axis=0); T = units(T); x = np.asarray(hint, float); X = []
    for t in T: x = x - (x @ t) * t; x = x / max(np.linalg.norm(x), 1e-9); X.append(x)
    X = np.array(X); return T, X, np.cross(T, X)


def sweep(P, R, sides, hint=(0, 0, 1), rad=None, close=True):
    """a tube along P; R radii per ring; rad(i_ring_fraction, angle) -> radius factor"""
    P = np.asarray(P, float); n = len(P); T, X, Y = frames(P, hint); a = np.arange(sides) * 2 * np.pi / sides; t = np.linspace(0, 1, n); A, TT = np.meshgrid(a, t); r = np.asarray(R, float).reshape(-1, 1) * (1 if rad is None else rad(TT, A)); V = P[:, None] + (X[:, None] * np.cos(A)[..., None] + Y[:, None] * np.sin(A)[..., None]) * r[..., None]; V = V.reshape(-1, 3); i = np.arange(n - 1)[:, None] * sides; j = np.arange(sides)[None]; k = (j + 1) % sides; Q = np.stack([i + j, i + k, i + sides + k, i + sides + j], -1).reshape(-1, 4)
    if close:
        c0, c1 = len(V), len(V) + 1; V = np.concatenate([V, P[:1], P[-1:]]); j = np.arange(0, sides); k = (j + 1) % sides; e = (n - 1) * sides; Q = np.concatenate([Q, np.stack([np.full(sides, c0), k, j, j], 1), np.stack([np.full(sides, c1), e + j, e + k, e + k], 1)])
    tt, aa = np.concatenate([TT.ravel(), [0, 1]]) if close else TT.ravel(), np.concatenate([A.ravel(), [0, 0]]) if close else A.ravel(); return V, Q, tt, aa


class Bag:
    """many small meshes joined into one, with values per corner point"""
    def __init__(s): s.V, s.Q, s.A, s.n = [], [], {}, 0

    def add(s, V, Q, **a):
        s.V.append(np.asarray(V, np.float32)); s.Q.append(np.asarray(Q, np.int32) + s.n); s.n += len(V)
        for k, v in a.items(): s.A.setdefault(k, []).append(np.broadcast_to(np.asarray(v, np.float32), (len(V),)).copy())

    def get(s): return np.concatenate(s.V), np.concatenate(s.Q), {k: np.concatenate(v) for k, v in s.A.items()}

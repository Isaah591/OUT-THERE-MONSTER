"""Purple Monster V4: a small volume-sculpting kit.

A `Clay` is an ordered list of strokes. Every stroke is a distance function with a bounding box, blended into (or carved out of)
what is already there with its own softness k: a small k leaves a crease between two forms, a large k melts them together.
World frame: Z up, the creature faces -Y, its left is +X. Units are metres.
"""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
from multiprocessing import Pool
import numpy as np

FAR = .5


def rot(x=0, y=0, z=0):
    """rotation matrix (degrees), applied x, then y, then z"""
    a, b, c = np.radians([x, y, z])
    X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def aim(a, b, up=(0, 0, 1)):
    """rotation whose local Z runs from a to b and whose local X is square to `up`"""
    z = np.array(b, float) - a; z /= np.linalg.norm(z)
    x = np.cross(up, z)
    x = np.array([1., 0, 0]) if np.linalg.norm(x) < 1e-6 else x / np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], 1)


def curve(pts, n=10):
    """Catmull-Rom through rows of numbers (points, with radii as extra columns)"""
    p = np.array(pts, float); p = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]
    out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.r_[np.concatenate(out), p[-2:-1]]


class Ell:
    """ellipsoid: centre, radii, rotation"""
    def __init__(s, c, r, R=None):
        s.c, s.r, s.R = np.array(c, np.float32), np.array(r, np.float32), np.eye(3, dtype=np.float32) if R is None else np.array(R, np.float32)
        e = np.sqrt(((s.R * s.r) ** 2).sum(1)); s.lo, s.hi = s.c - e, s.c + e

    def __call__(s, P):
        q = (P - s.c) @ s.R
        k0 = np.sqrt(((q / s.r) ** 2).sum(1)); k1 = np.sqrt(((q / s.r ** 2) ** 2).sum(1)) + 1e-9
        return k0 * (k0 - 1) / k1

    def flip(s): return Ell(s.c * (-1, 1, 1), s.r, np.diag([-1, 1, 1]) @ s.R @ np.diag([-1, 1, 1]))


class Tube:
    """tube along a curve, rows (x, y, z, r); squash (axis, factor) flattens it along a direction"""
    def __init__(s, rows, n=8, smooth=True, squash=None):
        s.q = np.array(curve(rows, n) if smooth and len(rows) > 2 else rows, np.float32)
        s.sq = squash
        s.M = np.eye(3, dtype=np.float32)
        if squash:
            a = np.array(squash[0], float); a /= np.linalg.norm(a); s.M = (np.eye(3) + (1 / squash[1] - 1) * np.outer(a, a)).astype(np.float32)
        r = s.q[:, 3:4] * (max(1, squash[1]) if squash else 1); s.lo, s.hi = (s.q[:, :3] - r).min(0), (s.q[:, :3] + r).max(0)

    def __call__(s, P):
        A = s.q[:, :3] @ s.M; r = s.q[:, 3]; P = P @ s.M
        d = np.full(len(P), 9, np.float32)
        for i in range(len(A) - 1):
            ab = A[i + 1] - A[i]; q = P - A[i]
            t = np.clip(q @ ab / (ab @ ab + 1e-12), 0, 1); q = q - t[:, None] * ab
            np.minimum(d, np.sqrt((q * q).sum(1)) - (r[i] + (r[i + 1] - r[i]) * t), out=d)
        return d * (min(1, s.sq[1]) if s.sq else 1)

    def flip(s):
        o = object.__new__(Tube); o.q = s.q * np.array([-1, 1, 1, 1], np.float32); o.sq = s.sq; o.M = np.diag([-1, 1, 1]).astype(np.float32) @ s.M @ np.diag([-1, 1, 1]).astype(np.float32)
        o.lo, o.hi = s.lo.copy(), s.hi.copy(); o.lo[0], o.hi[0] = -s.hi[0], -s.lo[0]
        return o


class Almond:
    """an eye-shaped opening: centre p, looking along n, long axis u, half length L, half width W. mode 'cut': a pit `depth` deep;
    mode 'lid': a soft roll of radius `depth` along its edge"""
    def __init__(s, p, n, u, L, W, depth, mode='cut', skew=.0):
        n = np.array(n, float) / np.linalg.norm(n); u = np.array(u, float) - n * np.dot(n, u); u /= np.linalg.norm(u)
        s.p, s.M, s.L, s.W, s.depth, s.mode, s.skew = np.array(p, float), np.stack([u, np.cross(n, u), n], 1), L, W, depth, mode, skew
        e = L + 2 * depth; s.lo, s.hi = s.p - e, s.p + e

    def outline(s, P):
        """signed distance to the outline (negative inside), and height above the plane"""
        q = (P - s.p) @ s.M; x, y, w = q[:, 0], q[:, 1], q[:, 2]
        y = y - s.skew * s.W * np.cos(np.clip(x / s.L, -1, 1) * np.pi / 2) ** 2
        r = (s.L ** 2 + s.W ** 2) / (2 * s.W); d = r - s.W; x, y = np.abs(x), np.abs(y)
        return np.where((x - s.L) * d > y * s.L, np.hypot(x - s.L, y), np.hypot(x, y + d) - r), w

    def __call__(s, P):
        d, w = s.outline(P)
        if s.mode == 'lid': return np.sqrt(d * d + w * w) - s.depth
        a, b = d, np.abs(w) - s.depth; k = .008; m = np.maximum(a, b); return m + np.clip(k - np.abs(a - b), 0, None) ** 2 / (4 * k)


class Tooth:
    """a flat incisor from root to tip: narrow neck, broad crown, chisel edge"""
    def __init__(s, root, tip, out, w):
        a, b = np.array(root, float), np.array(tip, float); s.L = np.linalg.norm(b - a); z = (b - a) / s.L; o = np.array(out, float); o = o - z * (o @ z); o /= np.linalg.norm(o)
        s.a, s.M, s.w = a.astype(np.float32), np.stack([np.cross(o, z), o, z], 1).astype(np.float32), w; s.q = np.r_[[(*a, w)], [(*b, w)]]
        s.lo, s.hi = np.minimum(a, b) - w * 1.3, np.maximum(a, b) + w * 1.3

    def __call__(s, P):
        q = (P - s.a) @ s.M; t = np.clip(q[:, 2] / s.L, 0, 1); r = .0032
        hw = np.interp(t, (0, .30, .62, .90, 1), (.50, .62, .92, 1, .93)) * s.w - r; ht = np.interp(t, (0, .45, .8, 1), (.52, .56, .40, .16)) * s.w
        y = q[:, 1] - .10 * s.w * np.sin(t * np.pi) + .12 * s.w * (q[:, 0] / s.w) ** 2 * 2                      # crowns bulge, faces curve round
        d = np.stack([np.abs(q[:, 0]) - hw, np.abs(y) - np.maximum(ht - r, .0002), np.abs(q[:, 2] - s.L / 2) - s.L / 2 + r], 1)
        return np.sqrt((np.clip(d, 0, None) ** 2).sum(1)) + np.minimum(d.max(1), 0) - r


class Spindle:
    """a muscle: from origin a to insertion b, bowed by `out`, thickest at `peak`; both ends run into the limb and disappear"""
    def __init__(s, a, b, r, out=(0, 0, 0), peak=.42, ends=.30):
        s.a, s.b, s.out = [np.array(q, np.float32) for q in (a, b, out)]; s.r, s.peak, s.ends = r, peak, ends
        p = np.stack([s.a + (s.b - s.a) * t + s.out * s.bow(t) for t in np.linspace(0, 1, 9)]); s.lo, s.hi = p.min(0) - r, p.max(0) + r

    def bow(s, t):
        """0 at both ends, 1 at the peak, smooth throughout"""
        g = np.log(.5) / np.log(s.peak); return np.sin(np.pi * np.clip(t, 0, 1) ** g) ** 1

    def __call__(s, P):
        ab = s.b - s.a; L = np.sqrt(ab @ ab); t = np.clip((P - s.a) @ ab / (L * L), 0, 1); w = s.bow(t)
        q = P - s.a - t[:, None] * ab - w[:, None] * s.out; e = 1e-3; dw = (s.bow(t + e) - s.bow(t - e)) / (2 * e)
        o = s.out - ab * (s.out @ ab) / (L * L); k = np.sqrt(1 + (o @ o + (s.r * (1 - s.ends)) ** 2) * dw * dw / (L * L))
        return (np.sqrt((q * q).sum(1)) - s.r * (s.ends + (1 - s.ends) * w)) / k

    def flip(s): return Spindle(s.a * (-1, 1, 1), s.b * (-1, 1, 1), s.r, s.out * (-1, 1, 1), s.peak, s.ends)


def muscle(a, b, r, out=(0, 0, 0), peak=.42, *_): return Spindle(a, b, r, out, peak)


def line(a, b, ra, rb): return Tube([(*a, ra), (*b, rb)], smooth=False)


class Clay:
    def __init__(s): s.ops = []

    def add(s, f, k=.03, both=False): s._do('+', f, k, both); return s
    def cut(s, f, k=.02, both=False): s._do('-', f, k, both); return s

    def _do(s, o, f, k, both):
        s.ops.append((o, f, k))
        if both: s.ops.append((o, f.flip(), k))

    def at(s, P):
        """field at loose points"""
        P = np.asarray(P, np.float32); D = np.full(len(P), FAR, np.float32)
        for o, f, k in s.ops:
            m = k + .02; i = np.flatnonzero(((P > f.lo - m) & (P < f.hi + m)).all(1))
            if not len(i): continue
            d, F = f(P[i]), D[i]
            D[i] = np.minimum(F, d) - np.clip(k - np.abs(F - d), 0, None) ** 2 / (4 * k) if o == '+' else np.maximum(F, -d) + np.clip(k - np.abs(F + d), 0, None) ** 2 / (4 * k)
        return D

    def bounds(s, pad=.03):
        a = [f for o, f, _ in s.ops if o == '+']
        return np.min([f.lo for f in a], 0) - pad, np.max([f.hi for f in a], 0) + pad

    def slab(s, lo, n, h):
        """field on a block of n cells from lo"""
        D = np.full(n, FAR, np.float32)
        for o, f, k in s.ops:
            m = k + 2 * h
            a = np.clip(np.floor((f.lo - m - lo) / h).astype(int), 0, n); b = np.clip(np.ceil((f.hi + m - lo) / h).astype(int) + 1, 0, n)
            if (b <= a).any(): continue
            sl = tuple(slice(i, j) for i, j in zip(a, b))
            X = np.stack(np.meshgrid(*[np.arange(i, j, dtype=np.float32) * h + l for i, j, l in zip(a, b, lo)], indexing='ij'), -1)
            F = D[sl]; B = 10; sh = X.shape[:3]
            if X.size > 60000:                                            # look at blocks of cells first and leave out those far from the stroke
                c = [np.minimum(np.arange(0, q, B) + B / 2, q - 1).astype(int) for q in sh]; near = f(X[np.ix_(*c)].reshape(-1, 3)).reshape([len(q) for q in c]) < 1.35 * (k + h * B * .87 + h)
                M = near
                for ax in range(3): M = np.repeat(M, B, ax)
                M = M[:sh[0], :sh[1], :sh[2]]; d = np.full(sh, FAR + k, np.float32)
                if M.any(): d[M] = f(X[M])
            else: d = f(X.reshape(-1, 3)).reshape(sh).astype(np.float32)
            if o == '+': D[sl] = np.minimum(F, d) - np.clip(k - np.abs(F - d), 0, None) ** 2 / (4 * k)
            else: D[sl] = np.maximum(F, -d) + np.clip(k - np.abs(F + d), 0, None) ** 2 / (4 * k)
        return D

    def field(s, h, lo=None, hi=None, procs=4):
        a, b = s.bounds(); lo = a if lo is None else np.array(lo, float); hi = b if hi is None else np.array(hi, float)
        n = np.ceil((hi - lo) / h).astype(int); w = max(8, n[0] // 24)
        jobs = [(lo + (i * h, 0, 0), (min(w, n[0] - i), n[1], n[2]), h) for i in range(0, n[0], w)]
        global _C; _C = s
        with Pool(procs) as p: D = np.concatenate(p.map(_slab, jobs, chunksize=1), 0)
        return D, lo


def _slab(j): return _C.slab(*j)


def mesh(D, lo, h, largest=True):
    from skimage.measure import marching_cubes, label
    v, f, _, _ = marching_cubes(np.pad(D, 1, constant_values=FAR), 0.0)
    v = (v - 1) * h + lo; f = f[:, ::-1]
    if largest:
        import scipy.sparse as sp
        from scipy.sparse.csgraph import connected_components
        _, c = connected_components(sp.coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2), False)
        keep = c == np.bincount(c).argmax(); ix = np.cumsum(keep) - 1; f = ix[f[keep[f[:, 0]]]]; v = v[keep]
    t = v[f]
    if np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() < 0: f = f[:, ::-1]
    return v, f


class Chunk:
    """a carved block: the hull of a few corner points with its edges rounded off; gives broad, stylised planes"""
    def __init__(s, pts, r=.02):
        from scipy.spatial import ConvexHull
        p = np.array(pts, float); e = np.unique(ConvexHull(p).equations.round(6), axis=0); s.n, s.o, s.r = e[:, :3].astype(np.float32), e[:, 3].astype(np.float32), r; s.lo, s.hi = p.min(0), p.max(0)

    def __call__(s, P):
        a = P @ s.n.T + s.o; m = a.max(1); k = s.r * .5; return m + k * np.log(np.exp((a - m[:, None]) / k).sum(1))

    def flip(s):
        o = object.__new__(Chunk); o.n, o.o, o.r = s.n * np.array((-1, 1, 1), np.float32), s.o, s.r; o.lo, o.hi = s.lo.copy(), s.hi.copy(); o.lo[0], o.hi[0] = -s.hi[0], -s.lo[0]; return o

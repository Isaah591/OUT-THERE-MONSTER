"""Horror directions: tools that take the approved sculpt (s_x_arms) apart and build something else from its own flesh.

Rope    a smooth path with a direction round it; Flesh.along() lays a limb from one rope onto another, with all its tears and plates
Flesh   a closed piece of sculpt: points, triangles, colours. parts() gives trunk, head, arms and legs, each closed where it was cut off
Clay    a fine grid: pieces are fused in it, cavities carved out of it, and one closed skin is taken off again; colours come from the nearest piece of the original
Coordinates: metres, the creature faces -Y, its left is +X, the ground is z = 0.
"""
import os
import numpy as np
import scipy.spatial
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from pm5_shape import step
from pm5_noise import noise
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); KEEP = ('c', 'r', 'micro', 'eye', 'k')
unit = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
bell = lambda x, c, w: np.exp(-((x - c) / w) ** 2)


def normals(v, f): c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.stack([np.bincount(f.ravel(), np.repeat(c[:, i], 3), len(v)) for i in range(3)], 1); return unit(n)


def turn(axis, deg):
    a = unit(np.array(axis, float)); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def raw(x, c=(.0066, .0016, .0028)):
    """dried flesh in long streaks: what shows wherever there is no hide"""
    s = .55 + .45 * noise(x * (1, 1, .22), .016, 1) + .25 * noise(x, .05, 3); return (np.array(c) * np.clip(s, .12, 1.5)[:, None]).astype(np.float32)


class Rope:
    """rows: x, y, z, thickness (1 = as it was), turn round the path in degrees. Row i of one rope answers to row i of the other"""
    def __init__(s, rows, ref=(0, -1, 0), soft=.05):
        q = np.array([list(r) + [1, 0][len(r) - 3:] for r in rows], float); n = len(q); m = 60 * (n - 1) + 1; s.u = np.linspace(0, n - 1, m); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; g = PchipInterpolator(np.arange(n), a)(s.u); p = np.stack([np.interp(g, a, q[:, i]) for i in range(3)], 1); fine = np.linspace(0, a[-1], 600); w = soft / (a[-1] / 599)
        for i in range(3): h = np.interp(fine, a, q[:, i]); e = np.pad(h, 200, mode='reflect', reflect_type='odd'); p[:, i] = np.interp(g, fine, ndimage.gaussian_filter1d(e, w)[200:-200])
        s.p = p; s.t = unit(np.gradient(p, axis=0)); s.w = PchipInterpolator(np.arange(n), q[:, 3])(s.u); s.r = np.radians(PchipInterpolator(np.arange(n), q[:, 4])(s.u)); e = np.array(ref, float); N = []
        for t in s.t: e = unit(e - t * (t @ e)); N.append(e)
        s.a = np.array(N); s.b = np.cross(s.t, s.a); s.len = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    def find(s, x):
        """place on the rope and offsets from it"""
        j = cKDTree(s.p).query(x, workers=4)[1]; d = x - s.p[j]; l = (d * s.t[j]).sum(1); L = s.len[j] + l; u = np.interp(L, s.len, s.u); over = np.where(L < 0, L, np.where(L > s.len[-1], L - s.len[-1], 0)); i = np.clip(u * 60, 0, len(s.u) - 1.001); k = i.astype(int); f = (i - k)[:, None]; at = lambda g: g[k] * (1 - f) + g[k + 1] * f; d = x - at(s.p); return u, (d * at(s.a)).sum(1), (d * at(s.b)).sum(1), over
    def put(s, u, a, b, over):
        i = np.clip(u * 60, 0, len(s.u) - 1.001); k = i.astype(int); f = (i - k)[:, None]; at = lambda g: g[k] * (1 - f) + g[k + 1] * f; w, r = (at(q[:, None])[:, 0] for q in (s.w, s.r)); c, d = np.cos(r), np.sin(r); return at(s.p) + ((a * c - b * d) * w)[:, None] * at(s.a) + ((a * d + b * c) * w)[:, None] * at(s.b) + (over * w)[:, None] * at(s.t)


class Flesh:
    def __init__(s, v, f, **k): s.v, s.f = np.asarray(v, float), np.asarray(f); s.k = k
    @property
    def n(s): return normals(s.v, s.f)
    def copy(s, v=None): return Flesh((s.v if v is None else v).copy(), s.f, **{a: b.copy() for a, b in s.k.items()})
    def cut(s, keep):
        """only the points marked; every opening this leaves is closed with a flat lid"""
        f = s.f[keep[s.f].all(1)]; g = np.unique(f); i = np.full(len(s.v), -1); i[g] = np.arange(len(g)); f = i[f]; v = s.v[g]; k = {a: b[g] for a, b in s.k.items()}; e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]].astype(np.int64); t, i = np.unique(e.min(1) * len(v) + e.max(1), return_inverse=True); w = np.bincount(i, np.where(e[:, 0] < e[:, 1], 1, -1), len(t)).astype(int); t = np.repeat(t, abs(w)); w = np.repeat(w, abs(w)); o = np.c_[t // len(v), t % len(v)]; o[w < 0] = o[w < 0][:, ::-1]
        if len(o):
            from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
            l = connected_components(coo_matrix((np.ones(len(o)), (o[:, 0], o[:, 1])), (len(v),) * 2), directed=False)[1][o[:, 0]]; _, l = np.unique(l, return_inverse=True); c = np.stack([np.bincount(l, v[o[:, 0], j]) for j in range(3)], 1) / np.bincount(l)[:, None]; F, V, Q = [f], [v], [k]; n = len(v)
            for j in range(l.max() + 1):          # rings from the rim to the middle, fine enough to be sculpted on, in the colour of raw flesh
                e = o[l == j]; rim, at = np.unique(e, return_inverse=True); at = at.reshape(-1, 2); R = v[rim]; m = int(np.clip(np.linalg.norm(R - c[j], axis=1).max() / .006, 1, 40)); T = np.linspace(0, 1, m + 1)[1:-1]; x = (R[None] * (1 - T[:, None, None]) + c[j] * T[:, None, None]).reshape(-1, 3); x = np.r_[x, c[j:j + 1]]; N = len(rim); w = unit(np.cross(v[e[:, 1]] - c[j], v[e[:, 0]] - c[j]).sum(0)); d = np.r_[np.repeat(np.sin(np.pi * np.minimum(T * 1.4, .5)), N), 1.]; x = x + w * (d * (.012 + .010 * noise(x * (1, 1, .3), .028, 3) + .007 * noise(x, .05, 4)))[:, None]; ring = np.concatenate([rim[None], n + np.arange(N * (m - 1)).reshape(m - 1, N)], 0); mid = n + N * (m - 1)
                for a, b in zip(ring[:-1], ring[1:]): F += [np.c_[a[at[:, 1]], a[at[:, 0]], b[at[:, 0]]], np.c_[a[at[:, 1]], b[at[:, 0]], b[at[:, 1]]]]
                F.append(np.c_[ring[-1][at[:, 1]], ring[-1][at[:, 0]], np.full(len(at), mid)]); V.append(x); q = {a: np.repeat(b[rim[:1]], len(x), 0).astype(np.float32) for a, b in k.items()}; q['c'] = raw(x); q['r'] = np.full(len(x), .90, np.float32); q['micro'] = q['k'] = np.zeros(len(x), np.float32); Q.append(q); n += len(x)
            f, v = np.concatenate(F), np.concatenate(V); k = {a: np.concatenate([q[a] for q in Q]) for a in k}
        return Flesh(v, f, **k)
    def along(s, a, b, more=None):
        """from rope a onto rope b; more(u, a, b) may change the offsets on the way"""
        u, x, y, o = a.find(s.v)
        if more: x, y = more(u, x, y)
        return s.copy(b.put(u, x, y, o))
    def move(s, by=(0, 0, 0), turn=np.eye(3), about=(0, 0, 0), size=1.): about = np.array(about, float); return s.copy((s.v - about) @ turn.T * size + about + np.array(by, float))
    def flip(s): q = s.copy(s.v * (-1, 1, 1)); q.f = q.f[:, ::-1].copy(); return q
    def tint(s, m, grey=0.): c = s.k['c']; l = c.mean(1, keepdims=True); s.k['c'] = ((c * (1 - grey) + l * grey) * np.array(m)).astype(np.float32); return s


def join(*p): o = np.cumsum([0] + [len(q.v) for q in p]); return Flesh(np.concatenate([q.v for q in p]), np.concatenate([q.f + i for q, i in zip(p, o)]), **{k: np.concatenate([q.k[k] for q in p]) for k in p[0].k})


def baseline():
    """the approved sculpt and, for every point, 0 trunk, 1 and 2 right and left arm, 3 and 4 legs, 5 head"""
    d = np.load(W + '/s_x_arms.npz'); raw = np.load(W + '/q_dread.npz')['part'].astype(int); p = np.load(W + '/refine_base.npz')['part'].astype(int); v = d['v']; p[raw == 5] = 5; k = (p != 5) & (v[:, 1] < -.30) & (v[:, 2] < 1.35) & (v[:, 2] > .50); p[k] = np.where(v[k, 0] < 0, 1, 2); return Flesh(v, d['f'], **{a: d[a] for a in KEEP}), p


class Clay:
    """signed distance (metres, inside negative, exact near the surface) on a grid with cells of h"""
    def __init__(s, lo, hi, h=.0035): s.h = h; s.lo = np.array(lo, float) + h * .37; s.dim = tuple(np.ceil((np.array(hi) - lo) / h).astype(int)); s.F = np.full(s.dim, 4 * h, np.float32); s.src = []
    def inside(s, q):
        """which cells lie inside: for every upright line of cells, how many skins lie above"""
        v = (q.v - s.lo) / s.h; t = v[q.f]; X, Y, Z = s.dim; lo = np.ceil(t[..., :2].min(1)).astype(int); hi = np.floor(t[..., :2].max(1)).astype(int); D = np.zeros((X, Y, Z + 1), np.int8); n = (hi - lo).max(0) + 1; every = np.flatnonzero((hi >= lo).all(1)); big = every[(hi - lo)[every].max(1) > 1]
        def side(g, a, b):
            """which side of an edge a place lies on, worked out the same way for both triangles that share the edge: so nothing leaks, however steep they stand"""
            c, d = np.minimum(a, b), np.maximum(a, b); p, q_ = v[c, :2], v[d, :2]; return ((q_[:, 0] - p[:, 0]) * (g[:, 1] - p[:, 1]) - (q_[:, 1] - p[:, 1]) * (g[:, 0] - p[:, 0]) >= 0) ^ (a > b)
        for i in range(n[0]):
            for j in range(n[1]):
                m = big if max(i, j) > 1 else every; k = m[(hi[m, 0] - lo[m, 0] >= i) & (hi[m, 1] - lo[m, 1] >= j)]; g = lo[k] + (i, j); o = (g >= 0).all(1) & (g < (X, Y)).all(1); k, g = k[o], g[o]; f = q.f[k]; e = [side(g, f[:, a], f[:, (a + 1) % 3]) for a in range(3)]; up = e[0] & e[1] & e[2]; o = up | ~(e[0] | e[1] | e[2]); k, g, up = k[o], g[o], up[o]
                T = t[k]; a, b, r = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], g - T[:, 0, :2]; w = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; w = np.where(np.abs(w) < 1e-9, 1e-9, w); z = T[:, 0, 2] + (r[:, 0] * b[:, 1] - r[:, 1] * b[:, 0]) / w * a[:, 2] + (a[:, 0] * r[:, 1] - a[:, 1] * r[:, 0]) / w * b[:, 2]; z = np.clip(np.ceil(np.clip(z, T[..., 2].min(1), T[..., 2].max(1))).astype(int), 0, Z); np.add.at(D, (g[:, 0], g[:, 1], z), np.where(up, -1, 1).astype(np.int8))
        return np.cumsum(D, axis=2, dtype=np.int8)[..., :Z] > 0
    def add(s, *pieces, soft=0.):
        """fuses pieces with what is there; soft: how wide the seam is filled"""
        for q in pieces:
            I = s.inside(q); n = q.n; band = np.zeros(s.dim, bool); c = np.round((q.v - s.lo) / s.h).astype(int); k = ((c >= 3) & (c < np.array(s.dim) - 3)).all(1); band[tuple(c[k].T)] = True; e = c[k]; p = q.v + n * s.h * 1.6; g = np.clip(np.round((p - s.lo) / s.h).astype(int), 0, np.array(s.dim) - 1); out = ~I[tuple(g.T)] | (np.random.default_rng(0).random(len(p)) < 0); band = ndimage.binary_dilation(band, iterations=3); at = np.argwhere(band); x = s.lo + s.h * at; t = cKDTree(q.v[out]); d, j = t.query(x, k=3, workers=4); m = n[out]; a = 1 / (d + .2 * s.h) ** 2; near = np.abs((((x[:, None] - q.v[out][j]) * m[j]).sum(2) * a).sum(1) / a.sum(1)); near = np.minimum(np.maximum(near, d[:, 0] * .35), 4 * s.h); G = np.where(I, -4 * s.h, 4 * s.h).astype(np.float32); ii = I[band]; G[band] = np.where(ii, -near, near)
            if soft: s.blend(G, soft)
            else: np.minimum(s.F, G, out=s.F)
            s.src.append((q.v, n, q.k))
        return s
    def blend(s, G, soft):
        """union with a filled seam: both distances are taken wide, on a coarser grid, only where the two come near each other"""
        a, b = s.wide(s.F), s.wide(G); near = (a < soft) & (b < soft); np.minimum(s.F, G, out=s.F); h = np.clip(.5 + .5 * (b - a) / soft, 0, 1); f = b * (1 - h) + a * h - soft * h * (1 - h); f = np.where(near, np.minimum(a, b) - f, 0).astype(np.float32); f = ndimage.gaussian_filter(f, 1.0); s.F -= s.up(f)
    def wide(s, F, k=2): from_ = F[::k, ::k, ::k]; i = from_ < 0; return ((ndimage.distance_transform_edt(~i) - ndimage.distance_transform_edt(i)) * s.h * k).astype(np.float32)
    def up(s, g, k=2):
        for ax in range(3): n = s.dim[ax]; x = np.arange(n) / k; i = np.minimum(x.astype(int), g.shape[ax] - 1); j = np.minimum(i + 1, g.shape[ax] - 1); w = (x - i).astype(np.float32).reshape([-1 if a == ax else 1 for a in range(3)]); g = np.take(g, i, ax) * (1 - w) + np.take(g, j, ax) * w
        return g
    def points(s, k=None): i = np.argwhere(np.ones(s.dim, bool) if k is None else k); return i, s.lo + s.h * i
    def carve(s, fun, lo, hi):
        """takes fun(points) < 0 away inside a box"""
        a, b = np.clip(((np.array(q, float) - s.lo) / s.h).astype(int), 0, s.dim) if False else (np.clip(((np.array(q, float) - s.lo) / s.h).astype(int), 0, np.array(s.dim)) for q in (lo, hi)); sl = tuple(slice(i, j) for i, j in zip(a, b)); F = s.F[sl]
        for z in range(0, F.shape[2], 40): g = np.stack(np.meshgrid(*[np.arange(i, j) for i, j in zip((a[0], a[1], a[2] + z), (b[0], b[1], min(b[2], a[2] + z + 40)))], indexing='ij'), -1).reshape(-1, 3); q = fun(s.lo + s.h * g).reshape(F[:, :, z:z + 40].shape); F[:, :, z:z + 40] = np.maximum(F[:, :, z:z + 40], np.clip(-q, -4 * s.h, 4 * s.h))
    def skin(s, least=4000):
        """the surface, without loose crumbs, coloured from the nearest pieces"""
        from skimage.measure import marching_cubes; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        v, f, _, _ = marching_cubes(s.F, 0., spacing=(s.h,) * 3, allow_degenerate=False); v = v + s.lo; f = f.astype(np.int64)
        if np.einsum('ij,ij->', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])) < 0: f = f[:, ::-1]
        l = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2), directed=False)[1]; c = np.bincount(l); keep = c[l] >= max(least, 0); s.lost = int((~keep).sum()); s.pieces = int((c >= least).sum()); i = np.cumsum(keep) - 1; f = i[f[keep[f[:, 0]]]]; v = v[keep]; n = normals(v, f); V = np.concatenate([a for a, _, _ in s.src]); N = np.concatenate([a for _, a, _ in s.src]); d, j = cKDTree(V).query(v, k=4, workers=4); w = 1 / (d + .0006) ** 2 * (np.clip((N[j] * n[:, None]).sum(2), 0, 1) + .02); w /= w.sum(1)[:, None]; k = {}
        for a in KEEP: q = np.concatenate([c[a] for _, _, c in s.src]); k[a] = ((q[j] * w[..., None]).sum(1) if q.ndim > 1 else (q[j] * w).sum(1)).astype(np.float32)
        out = Flesh(v, f, **k); out.far = d[:, 0]; return out


def save(kind, q): np.savez(f'{W}/s_{kind}.npz', v=q.v.astype(np.float32), f=q.f.astype(np.int32), n=q.n.astype(np.float32), **{a: q.k[a].astype(np.float32) for a in KEEP})


def fill(C, spots, soft=.030, rest=.003, rough=.006):
    """fills the creases where pieces meet, inside the given balls (x, y, z, radius), as if the hide had grown across; hollows are filled, nothing that stands out is touched"""
    w = C.wide(C.F, 2); g = ndimage.gaussian_filter(w, soft / (2 * C.h)); i = np.argwhere(np.abs(g) < .03); x = C.lo + 2 * C.h * i; m = np.zeros(len(x))
    for q in spots: m = np.maximum(m, step(1 - np.linalg.norm(x - np.array(q[:3]), axis=1) / q[3], 0, .45))
    d = np.maximum(w[tuple(i.T)] - g[tuple(i.T)] - rest, 0) * m; d -= np.where(d > .004, rough * (.5 + .5 * noise(x * (1, 1, .35), .035, 2)) * m, 0); D = np.zeros_like(w); D[tuple(i.T)] = np.maximum(d, 0); wide = C.up(w - D); lift = C.up(D) > .0012; np.copyto(C.F, np.clip(np.minimum(C.F, wide), -4 * C.h, 4 * C.h), where=lift); return C


def dark(q, at=.007, to=.016, c=(.0066, .0016, .0028)):
    """surfaces that did not exist before (cut walls, insides, grown seams) get the colour of raw, dried flesh, without any shine"""
    m = step(q.far, at, to)[:, None]; q.k['c'] = (q.k['c'] * (1 - m) + raw(q.v, c) * m).astype(np.float32); q.k['r'] = (q.k['r'] * (1 - m[:, 0]) + .92 * m[:, 0]).astype(np.float32); [q.k.__setitem__(a, (q.k[a] * (1 - m[:, 0])).astype(np.float32)) for a in ('micro', 'k')]; return m[:, 0]


def crease(q, C, w, a=.005, along=(0, 0, 1), long=.055, short=.013, seed=0):
    """folds across a limb where the hide has been stretched along it, and lumps that break up long streaks; w: how strongly, per point"""
    n = q.n; g = np.array(along, float); x = q.v + .012 * np.stack([noise(q.v, .07, i) for i in range(3)], 1); t = (x @ g)[:, None] * g; y = (x - t) / long + t / short; r = 1 - np.abs(noise(y, 1., seed)); f = -a * np.clip(r - .72, 0, 1) / .28 + a * 1.1 * noise(q.v, .045, seed + 1) + a * .5 * noise(q.v, .020, seed + 2); q.v = q.v + n * (f * w)[:, None]; return q

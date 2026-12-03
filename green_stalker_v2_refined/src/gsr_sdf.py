"""Green Stalker v2 refinement - signed-distance-field toolkit (numpy) and marching-cubes mesher.

Convention: a field D(P) is negative inside the solid, positive outside, about a distance in metres.
Every function takes points P as an (n, 3) float64 array and returns (n,) arrays.

mesh_field() evaluates a field on a fine grid only near its surface: it first samples the grid at
blocks of 4 x 4 x 4 voxels, keeps the blocks the surface can pass through (by the Lipschitz bound) and
evaluates the full field only there, then runs scikit-image's marching cubes."""
import math
import numpy as np
from skimage.measure import marching_cubes

# ----------------------------------------------------------------------------- noise

_M = np.uint64(0xFFFFFFFF)


def _hash(ix, iy, iz, seed):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ np.int64((seed * 2654435761) & 0xFFFFFFFF)
    h = h.astype(np.uint64) & _M
    h ^= h >> np.uint64(13)
    h = (h * np.uint64(1274126177)) & _M
    h ^= h >> np.uint64(16)
    return h


def _u01(h):
    return (h & np.uint64(0xFFFFFF)).astype(np.float64) * (1.0 / float(0xFFFFFF))


def vnoise(P, seed=0):
    """Value noise in [-1, 1] (quintic fade)."""
    P = np.asarray(P, np.float64)
    i = np.floor(P)
    f = P - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    i = i.astype(np.int64)
    out = np.zeros(len(P))
    x0, y0, z0 = i[:, 0], i[:, 1], i[:, 2]
    for dx in (0, 1):
        wx = u[:, 0] if dx else 1 - u[:, 0]
        for dy in (0, 1):
            wxy = wx * (u[:, 1] if dy else 1 - u[:, 1])
            for dz in (0, 1):
                w = wxy * (u[:, 2] if dz else 1 - u[:, 2])
                out += w * _u01(_hash(x0 + dx, y0 + dy, z0 + dz, seed))
    return out * 2 - 1


def fbm(P, scale, octaves=4, gain=0.5, lac=2.03, seed=0):
    """Fractal sum of value noise, about [-1, 1]; scale = 1 / feature size (per axis allowed)."""
    Q = np.asarray(P, np.float64) * np.asarray(scale, np.float64)
    amp, tot, norm = 1.0, np.zeros(len(Q)), 0.0
    for o in range(octaves):
        tot += amp * vnoise(Q, seed + 17 * o)
        norm += amp
        amp *= gain
        Q = Q * lac + 31.7
    return tot / norm


def ridged(P, scale, octaves=3, seed=0):
    """1 at the zero lines of an fbm, falling to 0 away from them (crack networks)."""
    return 1.0 - np.abs(fbm(P, scale, octaves, seed=seed))


def cells(P, scale, seed=0, jitter=0.85):
    """Cellular noise: distance to the nearest and second-nearest feature points (metres), and a
    random number in [0, 1) per nearest cell."""
    Q = np.asarray(P, np.float64) * scale
    i = np.floor(Q).astype(np.int64)
    f = Q - i
    n = len(Q)
    F1 = np.full(n, 1e9)
    F2 = np.full(n, 1e9)
    cid = np.zeros(n)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                cx, cy, cz = i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz
                hx = _u01(_hash(cx, cy, cz, seed))
                hy = _u01(_hash(cx, cy, cz, seed + 101))
                hz = _u01(_hash(cx, cy, cz, seed + 202))
                d2 = ((dx + 0.5 + jitter * (hx - 0.5) - f[:, 0]) ** 2 + (dy + 0.5 + jitter * (hy - 0.5) - f[:, 1]) ** 2
                      + (dz + 0.5 + jitter * (hz - 0.5) - f[:, 2]) ** 2)
                closer = d2 < F1
                F2 = np.where(closer, F1, np.minimum(F2, d2))
                F1 = np.where(closer, d2, F1)
                cid = np.where(closer, _u01(_hash(cx, cy, cz, seed + 303)), cid)
    return np.sqrt(F1) / scale, np.sqrt(F2) / scale, cid


def hash01(k, seed=0):
    """Random numbers in [0, 1) for integer arrays k."""
    k = np.asarray(k, np.int64)
    return _u01(_hash(k, k * 7 + 3, k * 13 + 5, seed))


# ----------------------------------------------------------------------------- shaping helpers


def sstep(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def smin(a, b, k):
    """Polynomial smooth minimum (union) with blend radius k."""
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    """Smooth maximum (intersection / subtraction) with blend radius k."""
    return -smin(-a, -b, k)


# ----------------------------------------------------------------------------- primitives


def sphere(P, c, r):
    return np.linalg.norm(P - np.asarray(c, float), axis=1) - r


def ellipsoid(P, c, rad):
    """Approximate SDF of an axis-aligned ellipsoid (good near the surface)."""
    q = (P - np.asarray(c, float)) / np.asarray(rad, float)
    k0 = np.linalg.norm(q, axis=1)
    k1 = np.linalg.norm(q / np.asarray(rad, float), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def rbox(P, c, half, r):
    """Axis-aligned box with rounded edges (radius r); half = half-extents including the rounding."""
    q = np.abs(P - np.asarray(c, float)) - (np.asarray(half, float) - r)
    return np.linalg.norm(np.maximum(q, 0.0), axis=1) + np.minimum(q.max(1), 0.0) - r


def rrect2(x, y, hx, hy, r):
    """2D rounded rectangle (arrays allowed for hx, hy, r)."""
    qx = np.abs(x) - (hx - r)
    qy = np.abs(y) - (hy - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def capsule(P, a, b, r):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1) - r


def capsule_t(P, a, b):
    """Parameter along a segment (0 at a, 1 at b) and the distance to it."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return t, np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def cylinder(P, a, b, r, round_=0.0):
    """Finite cylinder between a and b (flat ends, optional rounded rims)."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ab = b - a
    L = np.linalg.norm(ab)
    u = ab / L
    t = (P - a) @ u
    rad = np.linalg.norm(P - a - t[:, None] * u, axis=1)
    dx = rad - (r - round_)
    dy = np.abs(t - L / 2) - (L / 2 - round_)
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - round_


def plane(P, p0, n):
    n = np.asarray(n, float)
    n = n / np.linalg.norm(n)
    return (P - np.asarray(p0, float)) @ n


# ----------------------------------------------------------------------------- frames


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def frame_from_z(z_axis, x_hint=(1, 0, 0)):
    """Rotation whose columns are local x, y, z, with local z along z_axis and local x as close to x_hint."""
    z = np.asarray(z_axis, float)
    z = z / np.linalg.norm(z)
    x = np.asarray(x_hint, float)
    x = x - (x @ z) * z
    x = x / np.linalg.norm(x)
    y = np.cross(z, x)
    return np.stack([x, y, z], 1)


class Frame:
    """Local frame: world = R @ local + o (R's columns are the local axes in world space)."""

    def __init__(self, o=(0, 0, 0), R=None):
        self.o = np.asarray(o, float)
        self.R = np.eye(3) if R is None else np.asarray(R, float)

    def to_local(self, P):
        return (np.asarray(P, float) - self.o) @ self.R

    def to_world(self, Pl):
        return np.asarray(Pl, float) @ self.R.T + self.o

    def dir_to_world(self, Vl):
        return np.asarray(Vl, float) @ self.R.T


# ----------------------------------------------------------------------------- mesher


def mesh_field(fn, lo, hi, h, block=4, lips=1.6, chunk=2_000_000, verbose=True):
    """Mesh the zero level of fn over the box [lo, hi] at voxel size h.

    Returns (V, F): vertices (in fn's coordinates) and triangles, outward-facing."""
    lo = np.asarray(lo, float)
    hi = np.asarray(hi, float)
    shape = np.ceil((hi - lo) / h).astype(int) + 1
    hc = h * block
    cshape = (shape - 1 + block - 1) // block + 1
    ax = [lo[d] + hc * np.arange(cshape[d]) for d in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    Dc = np.empty(len(G))
    for s in range(0, len(G), chunk):
        Dc[s:s + chunk] = fn(G[s:s + chunk])
    Dc = Dc.reshape(cshape)
    thr = lips * hc * math.sqrt(3) / 2 + 1e-6
    # a block is active if any of its 8 corners is near (or the corners disagree in sign)
    A = np.abs(Dc) < thr
    sg = Dc < 0
    act = np.zeros(cshape - 1, bool)
    anyneg = np.zeros(cshape - 1, bool)
    allneg = np.ones(cshape - 1, bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                sl = (slice(dx, cshape[0] - 1 + dx), slice(dy, cshape[1] - 1 + dy), slice(dz, cshape[2] - 1 + dz))
                act |= A[sl]
                anyneg |= sg[sl]
                allneg &= sg[sl]
    act |= anyneg & ~allneg
    # fine grid filled with the sign of the nearest coarse sample
    idx = [np.clip(np.rint(np.arange(shape[d]) / block).astype(int), 0, cshape[d] - 1) for d in range(3)]
    D = np.where(sg[np.ix_(*idx)], -thr, thr).astype(np.float32)
    # fine voxels of active blocks (block b covers voxels b*block .. b*block+block; a voxel on a
    # block boundary belongs to the blocks on both sides)
    blo, bhi = [], []
    for d in range(3):
        i = np.arange(shape[d])
        h_ = np.minimum(i // block, cshape[d] - 2)
        l_ = np.minimum(np.where((i % block == 0) & (i > 0), i // block - 1, h_), cshape[d] - 2)
        blo.append(l_)
        bhi.append(h_)
    fine = np.zeros(shape, bool)
    for cx in (blo[0], bhi[0]):
        for cy in (blo[1], bhi[1]):
            for cz in (blo[2], bhi[2]):
                fine |= act[np.ix_(cx, cy, cz)]
    ii = np.nonzero(fine)
    n = len(ii[0])
    if verbose:
        print("    grid %s, %.1f M voxels evaluated (%.0f%%)" % (tuple(shape), n / 1e6, 100 * n / np.prod(shape)))
    for s in range(0, n, chunk):
        sl = slice(s, s + chunk)
        P = np.stack([lo[d] + h * ii[d][sl] for d in range(3)], 1)
        D[ii[0][sl], ii[1][sl], ii[2][sl]] = fn(P)
    if D.min() >= 0 or D.max() <= 0:
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    V, F, _, _ = marching_cubes(D, level=0.0, spacing=(h, h, h), allow_degenerate=False)
    V = V + lo
    # skimage's winding for a negative-inside field already faces outward (checked: positive volume)
    return V, F


def clean(V, F):
    """Drop unreferenced vertices and tiny loose pieces (fewer than 40 triangles)."""
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    n = len(V)
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n))
    nc, lab = connected_components(A, directed=False)
    flab = lab[F[:, 0]]
    cnt = np.bincount(flab, minlength=nc)
    keep = cnt[flab] >= 40
    F = F[keep]
    used = np.zeros(n, bool)
    used[F.reshape(-1)] = True
    remap = -np.ones(n, int)
    remap[used] = np.arange(used.sum())
    return V[used], remap[F]


def vertex_normals(V, F):
    N = np.zeros_like(V)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

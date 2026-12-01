"""Green Stalker - vectorised 3D value noise (numpy), for weathering the high-detail geometry.
Deterministic: the same point and seed always give the same value."""
import numpy as np

_M = np.uint64(0xFFFFFFFF)


def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) ^ (seed * 2654435761)
    h = h.astype(np.uint64) & _M
    h ^= h >> np.uint64(13)
    h = (h * np.uint64(1274126177)) & _M
    h ^= h >> np.uint64(16)
    return (h & np.uint64(0xFFFFFF)).astype(np.float64) / float(0xFFFFFF)


def vnoise(P, seed=0):
    """Value noise in [-1, 1] at points P (n, 3)."""
    P = np.asarray(P, np.float64)
    i = np.floor(P)
    f = P - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    i = i.astype(np.int64)
    out = np.zeros(len(P))
    for dx in (0, 1):
        wx = u[:, 0] if dx else 1 - u[:, 0]
        for dy in (0, 1):
            wy = u[:, 1] if dy else 1 - u[:, 1]
            for dz in (0, 1):
                wz = u[:, 2] if dz else 1 - u[:, 2]
                out += wx * wy * wz * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out * 2 - 1


def fbm(P, scale, octaves=4, gain=0.5, lac=2.03, seed=0):
    """Fractal sum, about [-1, 1]."""
    P = np.asarray(P, np.float64) * scale
    amp, tot, norm = 1.0, np.zeros(len(P)), 0.0
    for o in range(octaves):
        tot += amp * vnoise(P, seed + 17 * o)
        norm += amp
        amp *= gain
        P = P * lac + 31.7
    return tot / norm


def sstep(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)

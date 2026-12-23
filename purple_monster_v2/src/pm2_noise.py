"""Livid (Purple Monster V2): small tileable value noise for numpy (values about -1..1)."""
import numpy as np
from scipy import ndimage as ni

_N = 48
_lat = []
for _sd in range(6):
    _r = np.random.default_rng(900 + _sd).random((_N, _N, _N))
    _u = ni.zoom(np.pad(_r, 2, mode='wrap'), 2, order=3, grid_mode=True, mode='grid-constant')[4:-4, 4:-4, 4:-4]
    _u = (_u - _u.mean()) / _u.std() / 2.2
    _lat.append(np.clip(_u, -1.4, 1.4).astype(np.float32))


def noise(P, scale, ch=0, off=0.0):
    """P in metres, scale: feature size in metres (scalar or 3-vector)."""
    q = (P / scale + 11.3 + off) * 2
    return ni.map_coordinates(_lat[ch], q.T, order=1, mode='grid-wrap').astype(np.float64)


def fbm(P, scale, ch=0, octaves=3):
    v, a, s = 0, 1, 0
    for o in range(octaves):
        v = v + a * noise(P, scale / 2 ** o, (ch + o) % 6, 7.1 * o); s += a; a *= .5
    return v / s

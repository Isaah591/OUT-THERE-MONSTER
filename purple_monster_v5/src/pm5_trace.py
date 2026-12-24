"""Purple Monster V5, step 1: traces the concept drawing.

    python pm5_trace.py CONCEPT.png OUT.npz
The concept shows the creature from the front, the side and the back. Its tinted patches are separated from the neutral background and turned into maps in metres:
for every point of the front (x, z), back (x, z) and side (y, z) plane the distance to the nearest patch edge (positive on a patch), and how light the drawing is there.
The drawing itself and these maps are not part of the repository.
"""
import sys
import numpy as np, scipy.ndimage as nd
from PIL import Image

K = .002182                                      # metres per pixel in the front view: 2.40 m from the soles to the crown
#          pixel box                 m/px       px of x|y=0  px of z=0  direction  thresholds (tint, light)
VIEWS = dict(front=((0, 118, 672, 1275), K, 360.0, 1260.0, 1, 1.5, 5.0), side=((674, 462, 922, 910), .001869 * 3, 672 + 320 / 3, 470 + 1303 / 3, -1, 1.5, 6.3), back=((946, 474, 1187, 908), .001975 * 3, 945 + 345 / 3, 480 + 1266 / 3, -1, 1.5, 6.3))
GRID = dict(front=(-.80, .74), back=(-.80, .74), side=(-.70, .46)); ZMAX, H = 2.50, .002


def drop(m, n):
    """removes specks smaller than n"""
    lb, _ = nd.label(m); c = np.bincount(lb.ravel()); c[0] = n; return m & (c[lb] >= n)


def trace(img, out):
    a = np.asarray(Image.open(img).convert('RGB')).astype(np.float32); L = a.mean(2); P = (a[..., 0] + a[..., 2]) / 2 - a[..., 1]; a = L.copy(); a[:425, 632:] = 0; q = P.copy(); q[:425, 632:] = 0
    r = {}
    for n, (box, k, c0, f0, dr, ts, tl) in VIEWS.items():
        A, B = (q, a) if n == 'front' else (P, L); s, l = nd.gaussian_filter(B * 0 + A, 1.0), nd.gaussian_filter(B, 1.0); x0, y0, x1, y1 = box; z = 4
        s, l, raw = (nd.zoom(t[y0:y1, x0:x1], z, order=1) for t in (s, l, nd.gaussian_filter(B, .6))); hi = (s > ts * 1.5) & (l > tl * 1.25); lo = (s > ts * .75) & (l > tl * .86); lb, _ = nd.label(lo); ok = np.bincount(lb.ravel(), hi.ravel()) > 60; ok[0] = False
        m = ok[lb]; m = drop(m, 40 * z * z); m = ~drop(~m, (95 if n == 'front' else 24) * z * z); m = nd.gaussian_filter(m.astype(np.float32), 2.2) > .5; m = drop(m, 40 * z * z)
        d = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) * k / z
        g0, g1 = GRID[n]; X, Z = np.meshgrid(np.arange(g0, g1, H), np.arange(-.02, ZMAX, H), indexing='ij'); u = ((X / k * dr + c0) - x0) * z; w = ((f0 - Z / k) - y0) * z
        t = lambda v, o=1, cv=0.: nd.map_coordinates(v, [w, u], order=o, mode='constant', cval=cv).astype(np.float32)
        r[n] = np.clip(t(d, 1, -.06), -.06, .06); lum = nd.gaussian_filter(raw, 3.0); mid = nd.gaussian_filter(raw * m, 26) / (nd.gaussian_filter(m.astype(np.float32), 26) + .02); r[n + '_l'] = t(np.clip(lum / (mid + 1.5) - 1, -1, 1.5) * m)
        if n == 'front': far = (X < -.746) | (X > .672) | (Z > 2.445)
        else: far = (Z > 2.455) | (Z < .004)
        r[n][far] = np.minimum(r[n][far], -.03)                                                                                   # lettering and frames round the drawings
        ys, xs = np.nonzero(r[n] > 0); print(n, 'covers', (xs.min() * 0 + ys.min() * H + g0).round(3), (ys.max() * H + g0).round(3), 'height', (xs.min() * H - .02).round(3), (xs.max() * H - .02).round(3))
    np.savez_compressed(out, **r)


if __name__ == '__main__': trace(*sys.argv[1:3])

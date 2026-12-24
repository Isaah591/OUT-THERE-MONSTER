"""python pm5_match.py SCULPT.npz [OUT.png]: how well the outline and the gaps in the hide agree with the drawing, seen from the front, back and side

The outlines come from the traced maps (the drawing itself is not needed). A few centimetres of closing join the drawing's torn pieces into one outline before the overlap is measured.
"""
import sys
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw
T = np.load('../model/work/trace.npz'); d = np.load(sys.argv[1]); v, f = d['v'].astype(float), d['f']; k = d['k'] if 'k' in d else (d['m'] > 0).astype(float); H = .004
def raster(a, z, y, g):
    """nearest surface seen along the view: a, z picture axes, y depth (small = near)"""
    n = (int(1.60 / H), int(2.52 / H)); t = f; s = np.concatenate([np.stack([a, z, y, k], 1)[t] @ np.eye(4)]); o = [] ; w = np.array([(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)])
    for q in w: o.append((s * q[None, :, None]).sum(1))
    o = np.concatenate(o); i = ((o[:, 0] - g) / H).astype(int); j = ((o[:, 1] + .02) / H).astype(int); ok = (i >= 0) & (j >= 0) & (i < n[0]) & (j < n[1]); c = i[ok] * n[1] + j[ok]; r = np.argsort(-o[ok, 2], kind='stable'); D = np.full(n[0] * n[1], np.nan); D[c[r]] = o[ok, 3][r]; return D.reshape(n)
def big(m): l, n = ndimage.label(m); c = np.bincount(l.ravel()); return (c > 400)[l] & m
def fill(m): l, n = ndimage.label(~m); c = np.bincount(l.ravel()); return m | ((c < 500)[l] & ~m)          # holes under 80 square centimetres belong to the body; the gaps beside the arms and between the legs do not
out = []
for name, a, y, g in (('front', v[:, 0], v[:, 1], -.80), ('back', v[:, 0], -v[:, 1], -.80), ('side', v[:, 1], v[:, 0], -.70)):
    zz = v[:, 2].copy()
    if name == 'front': b = (v[:, 0] > .04) & (zz < .9) & ((v[:, 0] < .40) | (zz < .45)); zz[b] = zz[b] + .045 * np.clip(1 - zz[b] / .9, 0, 1)
    R = raster(a, zz, y, g); M = T[name][::2, ::2]; n = [min(R.shape[i], M.shape[i]) for i in (0, 1)]; R, M = R[:n[0], :n[1]], M[:n[0], :n[1]]; S = np.isfinite(R); r = ndimage.distance_transform_edt
    close = lambda m, e: r(r(~np.pad(m, 20)) * H <= e) * H > e; C = fill(big(close(M > 0, .022)[20:-20, 20:-20])); S2 = fill(big(close(S, .022)[20:-20, 20:-20])); best = (0, 0, 0)
    for dx in range(-14, 15, 2 if name != 'front' else 100):
        q = np.roll(C, dx, 0); u = (q & S2).sum() / (q | S2).sum(); best = max(best, (u, dx, 0))
    if name == 'front': best = ((C & S2).sum() / (C | S2).sum(), 0, 0)
    q = np.roll(C, best[1], 0); m = np.roll(M > 0, best[1], 0); both = q & S; hide = np.nan_to_num(R) > .5; e = r(~(q ^ ndimage.binary_erosion(q))) * H; es = S2 ^ ndimage.binary_erosion(S2); e2 = r(~es) * H; eq = q ^ ndimage.binary_erosion(q); both_ways = np.r_[e[es], e2[eq]]
    print(f'{name:5s} outline overlap {best[0]:.3f}  shift {best[1] * H * 100:+.1f} cm  distance between outlines, both ways: median {np.median(both_ways) * 1000:.0f} mm, 90 % within {np.percentile(both_ways, 90) * 1000:.0f} mm; hide and gaps agree on {(hide[both] == m[both]).mean():.3f}; visible hide against drawn hide {(hide & S & (q | m) & m).sum() / ((hide & S) | m).sum():.3f}')
    I = np.zeros((*n, 3), np.uint8); I[q & S2] = (70, 60, 78); I[q & ~S2] = (220, 120, 40); I[~q & S2] = (60, 150, 220); I[both & hide & m] = (150, 120, 165); I[both & hide & ~m] = (60, 90, 120); I[both & ~hide & m] = (150, 60, 50); I[both & ~hide & ~m] = (25, 22, 28); out.append(np.transpose(I, (1, 0, 2))[::-1])
if len(sys.argv) > 2: h = min(i.shape[0] for i in out); Image.fromarray(np.concatenate([i[-h:] for i in out], 1)).save(sys.argv[2])

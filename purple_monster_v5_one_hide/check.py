"""what changed and what did not:   python check.py BEFORE.npz AFTER.npz      (the joined sculpt before, and the result of src/onehide.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../purple_monster_v5/src']; sys.dont_write_bytecode = True
import numpy as np, scipy.spatial; import pm5_build as B
KD = scipy.spatial.cKDTree; a, b = (dict(np.load(p)) for p in sys.argv[1:3]); N = len(a['v']); va, vb = a['v'].astype(float), b['v'].astype(float); zn, app = a['zone'], a['src'] >= 0; hide = app & (zn == 0); hand = np.abs(va[:, 0]) > .35; mv = np.linalg.norm(vb[:N] - va, axis=1) * 1000
q = ~app & (zn == 0); d = np.where(app, 0, 9.); d[q] = KD(va[hide]).query(va[q], workers=4, distance_upper_bound=.3)[0]; far = q & (d > .185); say = lambda *x: print(*x, flush=True)
say('points', N, '->', len(vb), '| the old ones keep place in the list:', bool((b['zone'][:N] == zn).all() and (b['src'][:N] == a['src']).all()))
for name, m in (('teeth', zn == 4), ('gums and mouth', zn == 2), ('raw rims', zn == 3), ('eye sockets', zn == 1), ('body beyond 18.5 cm of head and hands', far)): say(f'{name}: {m.sum()} points, moved {(mv[m] > 0).sum()}, colour or shine changed {((np.abs(a["c"] - b["c"][:N]).max(1) > 0) | (a["r"] != b["r"][:N]) | (a["micro"] != b["micro"][:N]))[m].sum()}')
f = b['f'].astype(np.int64); M = len(vb); E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); c = np.unique(E[:, 0] * M + E[:, 1], return_counts=True)[1]; D = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); say('open edges', (c == 1).sum(), 'edges with more than two sides', (c > 2).sum(), 'sides that disagree on inside and outside', len(D) - len(np.unique(D[:, 0] * M + D[:, 1])))
for name, m in (('head', hide & ~hand), ('hands', hide & hand), ('strip of body beside them', q & (d <= .185))): say(f'{name}: moved by the relief, mm: half of the points up to {np.median(mv[m]):.2f}, 95 % up to {np.quantile(mv[m], .95):.2f}, furthest {mv[m].max():.2f}')
# the outline from four sides: pictures of the solid shape at 1 mm a dot
def outline(v, f, ax, lo):
    p = ((v[:, ax] - lo) / .001); t = p[f]; im = np.zeros((2600, 2200), bool); n = np.ceil(np.maximum(np.linalg.norm(t[:, 1] - t[:, 0], axis=1), np.maximum(np.linalg.norm(t[:, 2] - t[:, 0], axis=1), np.linalg.norm(t[:, 2] - t[:, 1], axis=1))) * 1.5).astype(int).clip(1, 40)
    for k in np.unique(n):
        s = t[n == k]
        for i in range(k + 1):
            for j in range(k + 1 - i): w = (s[:, 0] * i + s[:, 1] * j + s[:, 2] * (k - i - j)) / k; im[w[:, 1].astype(int).clip(0, 2599), w[:, 0].astype(int).clip(0, 2199)] = 1
    return im
from scipy import ndimage as nd
for name, ax in (('front', [0, 2]), ('side', [1, 2]), ('above', [0, 1])):
    lo = va[:, ax].min(0) - .02; near = lambda v, f: f[(np.abs(v[f[:, 0], 0]) > .33) | (v[f[:, 0], 2] > 1.7)]; A, C = outline(va, near(va, a['f'].astype(np.int64)), ax, lo), outline(vb, near(vb, f), ax, lo); x = A ^ C; da, dc = nd.distance_transform_edt(~A), nd.distance_transform_edt(A); e = np.r_[da[C & ~A], dc[A & ~C]]
    edge = A & ~nd.binary_erosion(A); far_ = nd.distance_transform_edt(~(C & ~nd.binary_erosion(C)))[edge]; say(f'outline of head and arms, {name}: size {A.sum()} -> {C.sum()} dots ({(C.sum() / A.sum() - 1) * 100:+.2f} %); the edge shifted by up to {np.quantile(far_, .5):.1f} mm for half of it, {np.quantile(far_, .95):.1f} for 95 %, {far_.max():.1f} at most')
def turned(v, f, z):
    g = f[(z[f] == 0).all(1)]; n = np.cross(v[g[:, 1]] - v[g[:, 0]], v[g[:, 2]] - v[g[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-30; return int(((n * B.normals(v, f)[g].mean(1)).sum(1) < -.2).sum()), len(g)
say('triangles of the hide turned over against their surroundings (of all): before %d of %d, after %d of %d' % (turned(va, a['f'].astype(np.int64), zn) + turned(vb, f, b['zone'])))
# the surface in numbers: head, hands, and the body
def look(z, v, f, near):
    n = len(v); A = B.laplace(f, n).tocsr().astype(np.float32); t = v[f]; h = np.bincount(f.ravel(), np.linalg.norm(t - t[:, [1, 2, 0]], axis=2).ravel(), n) / np.maximum(np.bincount(f.ravel(), minlength=n), 1); w = h ** 2; k = np.minimum(1, (.0016 / np.maximum(h, 1e-5)) ** 2)[:, None].astype(np.float32); x = v.astype(np.float32); s = B.normals(v, f).astype(np.float32)
    for i in range(int((.009 / .0016) ** 2 / 1.5)): x = x + k * (A @ x - x); s = s + k * (A @ s - s) if i < 9 else s
    fine = ((v - x) * s).sum(1) / np.linalg.norm(s, axis=1) * 1000; return fine, w
for tag, z in (('before', a), ('after', b)):
    v = z['v'].astype(float); ff = z['f'].astype(np.int64); app_ = np.zeros(len(v), bool); app_[:N] = hide; app_[N:] = 1; d_ = np.r_[d, np.zeros(len(v) - N)]; fine, w = look(z, v, ff, d_); hd = np.abs(v[:, 0]) > .35; edge = KD(v[(z['zone'] > 0) & (z['zone'] < 4)]).query(v, workers=4, distance_upper_bound=.012)[0] > .0119
    for name, m in (('head', app_ & ~hd & edge), ('hands', app_ & hd & edge), ('body', (z['zone'] == 0) & (d_ > .185) & (v[:, 2] > .15))):
        W = w[m] / w[m].sum(); r, l = z['r'][m], z['c'][m].mean(1); o = np.argsort(r); R = r[o][np.searchsorted(np.cumsum(W[o]), [.1, .5, .9])]; C_ = (z['c'][m] * W[:, None]).sum(0); L = (l * W).sum(); F = fine[m]; g = (F * W).sum(); say(f'{tag:6} {name:5}: fine relief {np.sqrt((W * (F - g) ** 2).sum()):.2f} mm | roughness 10/50/90 % {R[0]:.2f} {R[1]:.2f} {R[2]:.2f} | colour {C_[0]:.4f} {C_[1]:.4f} {C_[2]:.4f} | spread of lightness {np.sqrt((W * (l - L) ** 2).sum()) / L:.2f} | light kept in the hollows, mean {(z["micro"][m] * W).sum():.2f}')

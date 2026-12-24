"""Purple Monster V5, step 2: the sculpt before its fine relief.

    python pm5_build.py OUT.npz VOXEL ["(lo)" "(hi)"]
A dark, sunken core; on it the hide, only where the drawing shows it, with ragged lifted edges; shreds that stand out from the outline; sockets, jaw and hands.
Saved per vertex: m (distance to the edge of the hide, negative in a gap), b (height above the smooth body), e2 (distance to the edge of the upper layer), and distances to teeth, strands, digits and sockets.
"""
import os, sys, time
import numpy as np, scipy.sparse as sp
from scipy import ndimage
from scipy.spatial import cKDTree
from multiprocessing import Pool
from skimage.measure import marching_cubes
import pm5_shape as S
from pm5_shape import step, smin
from pm5_noise import noise
smax = lambda a, b, k: -smin(-a, -b, k)
G = {}; INSET = .011


def prepare():
    S.grid(); G['map'] = {k: (ndimage.gaussian_filter(v, 4.0) * 1.5 if k.endswith('_l') else v) for k, v in np.load('../model/work/trace.npz').items()}; D, p = S._G['D'], S._G['part']; n = D.shape
    y = D.argmin(1); G['ymid'] = ndimage.gaussian_filter((S.LO[1] + S.STEP * y).astype(np.float32), 1.6); G['front2'] = ndimage.gaussian_filter(D.min(1), .8)          # depth of the outline seen from the front
    Q = np.where((p == 1) | (p == 2) | (p == 6), .2, D); x = Q.argmin(0); G['xmid'] = ndimage.gaussian_filter((S.LO[0] + S.STEP * x).astype(np.float32), 3.0); G['side2'] = ndimage.gaussian_filter(D.min(0), .8)
    for a, b in (('ymid', 'yst'), ('xmid', 'xst')): g = np.gradient(G[a], S.STEP); G[b] = np.sqrt(1 + g[0] ** 2 + g[1] ** 2).astype(np.float32)          # how steeply a sheet climbs there
    G['teeth'] = sum(S.teeth(), []); G['chin'] = [S.Tube(c) for c in S.CHIN]; G['threads'] = [S.Tube(c) for c in S.THREADS]; G['shreds'] = [Shred(*q) for q in S.SHREDS]; G['digits'] = [S.Tube(d) for d in S.DIGITS]


def tr(name, a, z, o=1): g = -.70 if name.startswith('side') else -.80; return ndimage.map_coordinates(G['map'][name], [(a - g) / .002, (z + .02) / .002], order=o, mode='nearest').astype(np.float64)
def flat(k, a, z, i): return ndimage.map_coordinates(G[k], [(a - S.LO[i]) / S.STEP, (z - S.LO[2]) / S.STEP], order=1, mode='nearest')
def undrop(P): return np.where((P[:, 0] > .04) & (P[:, 2] < .9) & ((P[:, 0] < .40) | (P[:, 2] < .45)), P[:, 2] + .045 * np.clip(1 - P[:, 2] / .9, 0, 1), P[:, 2])       # the left foot was brought down to the floor


def shards(P, size, share, seed):
    """islands with angular, torn outlines: distance to their edge, positive inside. Long downwards, like something that has been hanging"""
    k = (size, seed)
    if k not in G:
        r = np.random.default_rng(seed); n = [int(np.ceil(e / size)) for e in (1.7, 1.4, 2.7 / 1.5)]; q = np.stack(np.meshgrid(*[np.arange(i) for i in n], indexing='ij'), -1).reshape(-1, 3) + r.uniform(-.48, .48, (np.prod(n), 3)); G[k] = q * size, r.random(len(q))
    q, u = G[k]; W = P + .30 * size * np.stack([noise(P, size * 1.1, i, seed) for i in range(3)], 1); W = (W + (.88, .80, .1)) * (1, 1, 1 / 1.5); on = u < share; a, i = cKDTree(q[on]).query(W); b, j = cKDTree(q[~on]).query(W); s = np.linalg.norm(q[on][i] - q[~on][j], axis=1); return (b * b - a * a) / (2 * s)


class Shred:
    """a torn strip of hide lying on the body: its root is part of the body, its lower edge is ripped and stands off"""
    def __init__(s, view, a, z0, b, z1, w, off):
        t = np.linspace(0, 1, 7); u, z = a + (b - a) * t, z0 + (z1 - z0) * t; g = dict(b=np.linspace(.48, -.70, 300), f=np.linspace(-.70, .48, 300), s=np.linspace(-.80, .10, 300))[view]; P = []
        for i in range(7):
            q = np.c_[np.full(300, u[i]), g, np.full(300, z[i])] if view != 's' else np.c_[g, np.full(300, u[i]), np.full(300, z[i])]; k = np.argmax(S.look(q) < 0); P.append(q[k])
        P = np.array(P); n = S.grad(P); s.n = ndimage.uniform_filter1d(n, 3, axis=0, mode='nearest'); s.p = P + n * (-.004 + off * t[:, None] ** 1.5); s.w, s.id = w, int(abs(a * 7919 + z0 * 104729)) % 97; s.lo, s.hi = s.p.min(0) - w, s.p.max(0) + w; s.len = float(np.linalg.norm(P[-1] - P[0]))

    def __call__(s, P):
        d = np.full(len(P), 9.); T, L, H = (np.zeros(len(P)) for _ in range(3))
        for i in range(6):
            ab = s.p[i + 1] - s.p[i]; q = P - s.p[i]; t = np.clip(q @ ab / (ab @ ab), 0, 1); r = q - t[:, None] * ab; e = np.linalg.norm(r, axis=1); k = e < d; n = s.n[i] + (s.n[i + 1] - s.n[i]) * t[:, None]; n = n - (n @ ab)[:, None] * ab / (ab @ ab); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; h = (r * n).sum(1)
            sd = np.sign((np.cross(ab, n) * r).sum(1)); d[k] = e[k]; T[k] = (i + t[k]) / 6; H[k] = h[k]; L[k] = (sd * np.sqrt(np.clip(e ** 2 - h ** 2, 0, None)))[k]
        a = np.abs(L); w = s.w * .5 * (.95 - .30 * T) + .013 * noise(P, .060, 1, s.id) + .008 * noise(P, .022, 2, s.id); saw = np.abs(((L / s.w * 2.3 + s.id * .37 + .35 * noise(P, .05, 3, s.id)) % 1) * 2 - 1); end = (T - (1 - .42 * saw - .12 * noise(P, .03, 4, s.id))) * s.len * .8
        H = H + .12 * a * a / s.w + .007 * noise(P, .045, 5, s.id); return np.maximum(np.maximum(np.abs(H) - (.0075 - .004 * T), a - w), np.maximum(end, d - s.w))


def fingers(P):
    """the fingers are torn hide to their tips: outline from the drawing, thickness from the tubes"""
    z = undrop(P); out = np.full(len(P), .05)
    for D in S.DIGITS:
        q = S.Tube(D).q; lo, hi = (q[:, :3] - q[:, 3:]).min(0) - .05, (q[:, :3] + q[:, 3:]).max(0) + .05; i = np.flatnonzero(((P > lo) & (P < hi)).all(1))
        if not len(i): continue
        v = P[i]; d = np.full(len(v), 9.); y0, r0 = np.zeros(len(v)), np.zeros(len(v))
        for a, b in zip(q[:-1], q[1:]):
            ab = (b - a)[[0, 2]]; w = v[:, [0, 2]] - a[[0, 2]]; t = np.clip(w @ ab / (ab @ ab + 1e-12), 0, 1); e = np.linalg.norm(w - t[:, None] * ab, axis=1); k = e < d; d[k] = e[k]; y0[k] = (a[1] + (b[1] - a[1]) * t)[k]; r0[k] = (a[3] + (b[3] - a[3]) * t)[k]
        r = np.maximum(r0, .010); e = np.minimum(tr('front', v[:, 0], z[i]) + .0016 * noise(v, .014, 2) + .002, r + .020 - d); c = np.clip(e / r, 0, 1); th = r * (.18 + .82 * np.sqrt(1 - (1 - c) ** 2)) * (1 + .16 * noise(v, .035, 3)); f = np.maximum(np.abs(v[:, 1] - y0) - th, -e) * .8
        core = np.sqrt(d * d + (v[:, 1] - y0) ** 2) - .66 * r0 + .0025 * noise(v, .02, 1); out[i] = np.minimum(out[i], smin(f, core, .006))
    return out


def near(fs, v, cap=.05):
    d = np.full(len(v), cap)
    for f in fs:
        i = np.flatnonzero(((v > f.lo - cap) & (v < f.hi + cap)).all(1))
        if len(i): d[i] = np.minimum(d[i], f(v[i]))
    return d


def hide(P, n, part):
    """distance to the edge of the hide, taken from the three views; each view counts where the surface faces it"""
    w = .010 * np.stack([noise(P, .07, i, 3.1) for i in range(3)], 1); z = undrop(P); a = np.abs(n)
    F = tr('front', P[:, 0] + w[:, 0] * (1 - a[:, 1]), z + w[:, 2] * (1 - a[:, 1])) - .10 * step(n[:, 1], .02, .50)
    sh = np.select([part == 5, part == 0, (part == 3) | (part == 4)], [.060, .030, .045], 0.); B = tr('back', P[:, 0] - sh + w[:, 0], P[:, 2] + w[:, 2]) - .10 * step(-n[:, 1], .02, .50)
    s = tr('side', P[:, 1] + w[:, 1], P[:, 2] + w[:, 2]) - .10 * step(-a[:, 0], -.80, -.45); m = np.maximum(np.maximum(F, B), s)
    o = flat('front2', P[:, 0], P[:, 2], 0); m = np.minimum(m, F + .12 * step(a[:, 1], .30, .60) + .12 * step(-o, .006, .018))        # at the outline the front view decides alone
    m = np.where(part == 6, np.maximum(m, .03), m); return m + .0022 * noise(P, .030, 1) + .0008 * noise(P, .012, 2)


def lumps(P, n, part):
    """how the drawing's own lumps and folds rise and fall, from the view the surface faces (about -1..1)"""
    z = undrop(P); w = np.stack([np.clip(-n[:, 1], 0, 1), np.clip(n[:, 1], 0, 1), np.abs(n[:, 0]) * .8], 1) ** 3 + 1e-4; sh = np.select([part == 5, part == 0, (part == 3) | (part == 4)], [.060, .030, .045], 0.)
    v = np.stack([tr('front_l', P[:, 0], z), tr('back_l', P[:, 0] - sh, P[:, 2]), tr('side_l', P[:, 1], P[:, 2])], 1); return np.tanh(2.2 * (v * w).sum(1) / w.sum(1))


def cavities(P):
    """the three sockets, wider inside than at the rim: distance to them, how deep a point lies in one, and how close it is to a rim (1 = on it)"""
    d, sink, ring = np.full(len(P), .2), np.full(len(P), -.1), np.full(len(P), 9.)
    for (c, r, yaw), y0 in zip(S.SOCKETS, G['rim']):
        t = np.radians(yaw); o = np.array([c[0], y0, c[1]]); w = np.array([np.sin(t), -np.cos(t), .10]); w /= np.linalg.norm(w); u = np.array([np.cos(t), np.sin(t), 0]); v = np.cross(w, u) * -1; q = P - o; h = q @ w; a, b = q @ u, q @ v
        k = 1 + .22 * step(-h, .012, .06) - .75 * step(-h, .075, .125); an = np.arctan2(b, a); rag = 1 + .03 * np.sin(3 * an + yaw) + .05 * noise(np.c_[np.cos(an), np.sin(an), 0 * an + yaw] * .05, .035, 3) + .06 * noise(np.c_[np.cos(an), np.sin(an), 0 * an + yaw] * .05, .014, 1)
        e = (np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2) / (k * rag) - 1) * r[0]; d = np.minimum(d, np.maximum(e, -h - .125)); g = np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2); sink = np.where((g < k * rag * 1.25) & (-h < .16), np.maximum(sink, -h), sink); ring = np.where(np.abs(h) < .10, np.minimum(ring, g), ring)
    return d, sink, ring


def rims():
    """where the face lies at each socket"""
    out = []
    for c, r, yaw in S.SOCKETS:
        y = np.linspace(-.45, -.15, 200); P = np.c_[np.full(200, c[0]), y, np.full(200, c[1])]; out.append(float(y[np.argmax(S.look(P) < 0)]))
    return out


def flaps(P):
    """shreds of hide that stand out from the body in the drawing, as thin torn sheets"""
    z = undrop(P); o = flat('front2', P[:, 0], P[:, 2], 0); m = tr('front', P[:, 0], z); y = flat('ymid', P[:, 0], P[:, 2], 0) + .020 * noise(P * (1, 0, 1), .09, 4) - .10 * np.clip(o, 0, .08); t = .0045 + .20 * np.clip(m, 0, .045)
    a = np.maximum(np.maximum(np.abs(P[:, 1] - y) / flat('yst', P[:, 0], P[:, 2], 0) - t, -m), -(o + .024)) + .1 * ((np.abs(P[:, 0]) > .40) & (P[:, 2] < .93) & (P[:, 2] > .55) & (near(G['digits'], P, .08) < .06))
    o = flat('side2', P[:, 1], P[:, 2], 1); m = tr('side', P[:, 1], P[:, 2]); x = flat('xmid', P[:, 1], P[:, 2], 1) + .035 * noise(P * (0, 1, 1), .10, 5); t = .004 + .75 * np.clip(m, 0, .045); ok = ((P[:, 2] > .85) | (P[:, 1] > .05) | (P[:, 2] < .32)) & ~((P[:, 1] < -.10) & (P[:, 2] > 1.78) & (P[:, 2] < 2.12))          # the jaw is built on its own
    b = np.maximum(np.maximum(np.abs(P[:, 0] - x) / flat('xst', P[:, 1], P[:, 2], 1) - t, -m), -(o + .024)) + np.where(ok, 0, .1); return np.minimum(a, b)


def jaw(P):
    """jaw, strands and the torn upper edge of the mouth: thin forms wrapped in the ragged hide the drawing shows there"""
    r = near(G['chin'], P) + .0058 * noise(P, .022, 1) + .0036 * noise(P, .010, 3); t = near(G['threads'], P) + .0015 * noise(P, .02, 1); x, z = P[:, 0], P[:, 2]; m = tr('front', x, z) + .0012 * noise(P, .012, 2); th = .003 + .42 * np.clip(m, 0, .022) + .0025 * noise(P * (1, 0, 1), .018, 1)
    u = (x - .035) / .10; up = np.maximum(np.maximum(np.abs(P[:, 1] + .366 - .046 * u * u - .9 * np.clip(z - 2.068, 0, None) - .006 * noise(P * (1, 0, 1), .04, 2)) - th, -m), np.maximum(np.abs(x - .028) - .105, np.maximum(z - 2.100, 1.985 - z)))
    l, h = np.interp(z, (1.86, 1.89, 1.94, 2.0, 2.09), (.0, -.045, -.085, -.108, -.118)), np.interp(z, (1.86, 1.89, 1.95, 2.02, 2.09), (.085, .095, .112, .130, .150)); u = (x - .02) / .12
    lo = np.maximum(np.maximum(np.abs(P[:, 1] + .294 - .055 * u * u - .012 * noise(P * (1, 0, 1), .05, 4)) - th, -m), np.maximum(np.maximum(l - x, x - h), np.maximum(z - 2.09, 1.862 - z))); return smin(np.minimum(r, t), np.minimum(up, lo), .006)


def combine(P):
    """the finished surface at loose points, and what the skin step needs to know about them"""
    D = S.look(P) + INSET; part = S.look(P, 'part', 0); n = S.grad(P); m = hide(P, n, part); c, sink, ring = cavities(P); rim = step(-ring, -1.75, -1.35); m = np.where((part == 5) & (rim > 0), np.maximum(m, -.030 + .060 * rim), m); mouth = step(-np.abs(P[:, 0] - .022), -.105, -.085) * step(-np.abs(P[:, 2] - 1.985), -.062, -.050) * step(-P[:, 1], .10, .14); m = m - .10 * mouth; head = part == 5; hand = part == 6
    rec = np.where(hand, .004, np.where(head, .018, np.where(part >= 3, .026, .028))) * (1 + .25 * noise(P, .10, 3)); core = D + rec + .022 * step(-P[:, 2], -.05, -.005)
    cu = np.clip(.65 + .9 * noise(P, .13, 4), .15, 1.4); lift = (.011 * cu) * np.exp(-(np.clip(m, 0, None) / .020) ** 2) * ~hand; bend = .008 * noise(P, .16, 5) * ~hand
    lu = lumps(P, n, part) * step(m, .0, .012) * ~hand * np.where(head, .55, 1); bend = bend + (.0080 + .003 * np.abs(n[:, 0]) + .004 * np.clip(n[:, 1], 0, 1)) * lu; a = D - lift - bend; h = smax(smax(a, -m, .0025), -(a + .0075 + 1.1 * np.clip(m - .008, 0, None)), .003)
    s2, s3 = shards(P, .105, .48, 3), shards(P, .135, .38, 8); s2[head] = shards(P[head], .054, .56, 5); s3[head] = shards(P[head], .066, .48, 9); face = np.where(head, step(ring, 1.15, 1.55), 1); bk = (part == 0) & (n[:, 1] > .25); s2[bk] = shards(P[bk], .072, .52, 5); s3[bk] = shards(P[bk], .092, .44, 9); thin = np.where(head, 1 - .75 * step(n[:, 1], -.25, .30), 1); e2 = np.minimum(s2, m - .006) - .5 * hand - .05 * (1 - face); e3 = np.minimum(np.minimum(s3, m - .012), e2 - .010); h2 = smax(smax(D - bend - np.where(head, .0125, .0105) * thin - np.where(head | bk, .010, .006) * thin * cu * np.exp(-(np.clip(e2, 0, None) / .02) ** 2), -e2, .003), -(D - bend + .004), .004); h3 = smax(smax(D - bend - np.where(head, .0225, .0195) * thin - np.where(head | bk, .015, .010) * thin * cu * np.exp(-(np.clip(e3, 0, None) / .025) ** 2), -e3, .003), -(D - bend - .004), .004)
    F = smin(core, h, .005); F = smin(F, h2, .003); F = smin(F, h3, .003); F = smin(F, flaps(P), .006); F = smin(F, near(G['shreds'], P, .04), .006);
    j = jaw(P); t = near(G['teeth'], P) + .0022 * noise(P, .016, 1) + .0016 * noise(P, .008, 3); F = smin(F, fingers(P), .008); F = smax(F, -c, .005); F = smin(smin(F, j, .010), t, .008); return F, m, e2, sink


def _slab(j):
    lo, n, h = j; q = (np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) * h + lo); F = np.full(len(q), .03, np.float32); D = S.look(q); F[D < 0] = -.03
    i = np.flatnonzero((np.abs(D) < .062) | (np.abs(flat('front2', q[:, 0], q[:, 2], 0)) < .09) & (D < .10) & (D > 0) | ((np.abs(q - (.01, -.27, 2.05)) < (.24, .20, .28)).all(1)))
    for a in range(0, len(i), 300000): F[i[a:a + 300000]] = np.clip(combine(q[i[a:a + 300000]])[0], -.03, .03)
    return F.reshape(n)


def _vert(P): F, m, e, c = combine(P); return np.stack([S.look(P), m, e, c, near(G['teeth'], P), jaw(P), fingers(P), S.look(P, 'part', 0), near(G['shreds'], P), flaps(P)], 1).astype(np.float32)


def normals(v, f):
    t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); o = np.zeros_like(v)
    for i in range(3):
        for j in range(3): o[:, j] += np.bincount(f[:, i], n[:, j], len(v))
    return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-12)


def laplace(f, n):
    i, j = np.r_[f[:, 0], f[:, 1], f[:, 2]], np.r_[f[:, 1], f[:, 2], f[:, 0]]; A = sp.coo_matrix((np.ones(len(i) * 2, np.float32), (np.r_[i, j], np.r_[j, i])), (n, n)).tocsr(); A.data[:] = 1; return sp.diags(1 / np.asarray(A.sum(1)).ravel()).astype(np.float32) @ A


def smooth(v, f, it):
    A = laplace(f, len(v))
    for _ in range(it): v = v + .5 * (A @ v - v); v = v - .52 * (A @ v - v)
    return v


def whole(v, f):
    """keeps the pieces that belong to the body and drops crumbs"""
    c, l = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2), directed=False); k = np.bincount(l); ok = l == k.argmax(); g = f[ok[f[:, 0]]]; new = np.cumsum(ok) - 1; print('pieces', c, 'dropped', round(1 - ok.mean(), 4)); return v[ok], new[g]


if __name__ == '__main__':
    t0 = time.time(); out, h = sys.argv[1], float(sys.argv[2]); box = [np.array(eval(q), float) for q in sys.argv[3:5]]; prepare(); G['rim'] = rims(); print('prepared', f'{time.time() - t0:.0f} s', np.round(G['rim'], 3), flush=True)
    a, b = box or (np.array([-.80, -.70, -.02]), np.array([.72, .48, 2.50])); n = np.ceil((b - a) / h).astype(int); w = max(4, n[2] // 64)
    with Pool(4) as p: F = np.concatenate(p.map(_slab, [(a + (0, 0, i * h), (n[0], n[1], min(w, n[2] - i)), h) for i in range(0, n[2], w)], chunksize=1), 2)
    print('field', F.shape, f'{time.time() - t0:.0f} s', flush=True); box or np.savez(os.path.join(os.path.dirname(os.path.abspath(out)), 'field.npz'), F=F, a=a, h=h); F = np.pad(F, 1, constant_values=.03); v, f, _, _ = marching_cubes(F, 0.); del F; f = f[:, ::-1] if False else f; v = ((v - 1) * h + a).astype(np.float32); v, f = whole(v, f); v = smooth(v, f, 3).astype(np.float32)
    N = normals(v, f)
    if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * v[f[:, 0]]).sum() < 0: f = f[:, ::-1]; N = -N
    with Pool(4) as p: K = np.concatenate(p.map(_vert, np.array_split(v.astype(float), max(4, len(v) // 60000)), chunksize=1))
    np.savez(out, v=v, f=f.astype(np.int32), n=N.astype(np.float32), **{k: K[:, i] for i, k in enumerate(('d', 'm', 'e2', 'hole', 'teeth', 'chin', 'digit', 'part', 'shred', 'flap'))}); print('vertices', len(v), 'triangles', len(f), f'{time.time() - t0:.0f} s', v.min(0).round(3), v.max(0).round(3))

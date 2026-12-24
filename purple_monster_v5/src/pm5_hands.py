"""Purple Monster V5, hands without fingers: the forearm itself hardens into hooked claws.

    python pm5_hands.py DESIGN OUT.npz VOXEL [box]        DESIGN: twin | scythe | rake        box: only the two hands, for quick looks
The body is the sculpt of pm5_build.py, unchanged. Its field is computed once and kept; only the space around the old fingers is worked out again, without them and with the claws.
"""
import os, sys, time
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from multiprocessing import Pool
from skimage.measure import marching_cubes
import pm5_shape as S
import pm5_build as B
from pm5_shape import step, smin
from pm5_noise import noise
WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); H = {}
BOX = [(np.array([-.84, -.56, .40]), np.array([-.36, .04, 1.12])), (np.array([.28, -.76, .40]), np.array([.76, -.18, 1.16]))]
ridge = lambda x, w: np.exp(-(x / w) ** 2)
#   each claw: rows of place (x, y, z), half depth in the plane of the hook, half thickness across it; then where the torn hide ends on it (0 root, 1 tip)
CLAWS = dict(
    twin=[[(-.625, -.08, 1.01, .085, .080), (-.643, -.205, .885, .105, .088), (-.658, -.310, .765, .096, .076), (-.636, -.385, .650, .073, .056), (-.564, -.402, .562, .046, .036), (-.456, -.318, .522, .003, .003)],
          [(-.595, -.16, .965, .062, .056), (-.526, -.275, .915, .060, .050), (-.458, -.355, .850, .047, .039), (-.424, -.385, .770, .029, .025), (-.454, -.345, .690, .003, .003)],
          [(-.670, -.23, .860, .045, .040), (-.716, -.285, .775, .032, .028), (-.739, -.300, .690, .003, .003)]],
    scythe=[[(-.625, -.08, 1.01, .085, .080), (-.643, -.205, .885, .108, .088), (-.666, -.315, .755, .102, .074), (-.650, -.402, .620, .086, .056), (-.574, -.432, .518, .062, .040), (-.474, -.370, .470, .034, .024), (-.394, -.262, .492, .003, .003)],
            [(-.589, -.33, .720, .048, .036), (-.530, -.372, .672, .030, .024), (-.494, -.350, .605, .003, .003)],
            [(-.568, -.24, .880, .052, .046), (-.502, -.300, .835, .032, .028), (-.474, -.305, .770, .003, .003)]],
    rake=[[(-.640, -.08, 1.01, .080, .080), (-.671, -.215, .880, .084, .076), (-.690, -.325, .760, .074, .064), (-.686, -.402, .650, .061, .050), (-.642, -.425, .550, .036, .031), (-.564, -.352, .488, .003, .003)],
          [(-.610, -.10, 1.00, .080, .080), (-.606, -.235, .870, .082, .076), (-.606, -.345, .750, .076, .066), (-.586, -.425, .640, .062, .051), (-.526, -.448, .548, .036, .031), (-.439, -.372, .500, .003, .003)],
          [(-.587, -.12, .980, .070, .065), (-.548, -.255, .885, .070, .064), (-.519, -.345, .790, .062, .056), (-.486, -.398, .705, .045, .040), (-.419, -.352, .628, .003, .003)]])
LEFT = dict(
    twin=[[(.572, -.34, 1.04, .070, .070), (.587, -.440, .915, .086, .074), (.590, -.528, .800, .082, .066), (.576, -.596, .690, .063, .049), (.520, -.612, .602, .040, .032), (.428, -.535, .558, .003, .003)],
          [(.553, -.38, .990, .052, .050), (.493, -.465, .930, .051, .043), (.436, -.526, .865, .040, .034), (.408, -.548, .790, .025, .022), (.440, -.510, .712, .003, .003)],
          [(.612, -.46, .890, .036, .032), (.644, -.510, .810, .026, .022), (.658, -.525, .730, .003, .003)]],
    scythe=[[(.572, -.34, 1.04, .070, .070), (.587, -.440, .915, .090, .074), (.598, -.533, .790, .087, .064), (.584, -.608, .660, .074, .049), (.516, -.632, .562, .054, .036), (.423, -.575, .510, .030, .021), (.353, -.478, .530, .003, .003)],
            [(.533, -.545, .755, .041, .031), (.480, -.580, .705, .027, .022), (.450, -.560, .645, .003, .003)],
            [(.540, -.44, .930, .045, .040), (.478, -.490, .885, .028, .025), (.442, -.495, .822, .003, .003)]],
    rake=[[(.590, -.34, 1.04, .066, .068), (.614, -.450, .910, .071, .064), (.622, -.543, .795, .063, .055), (.616, -.606, .690, .052, .043), (.572, -.622, .597, .031, .027), (.500, -.552, .540, .003, .003)],
          [(.565, -.36, 1.02, .068, .068), (.559, -.468, .895, .070, .064), (.548, -.560, .780, .064, .055), (.526, -.622, .675, .052, .043), (.470, -.636, .594, .031, .027), (.393, -.562, .548, .003, .003)],
          [(.550, -.38, 1.00, .060, .056), (.511, -.485, .905, .060, .055), (.474, -.558, .815, .052, .046), (.442, -.600, .735, .037, .033), (.383, -.550, .665, .003, .003)]])
SLEEVE = dict(twin=(.50, .46, .30), scythe=(.44, .20, .25), rake=(.52, .47, .50))


class Claw:
    """a hook with an oval section, deeper in the plane it curves in than across it"""
    def __init__(s, rows, m=300):
        r = np.array(rows, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:, :3], axis=0), axis=1))]; s.len = t[-1]; q = PchipInterpolator(t, r)(np.linspace(0, t[-1], m)); s.p, s.a, s.b = q[:, :3], np.maximum(q[:, 3], .003), np.maximum(q[:, 4], .003)
        T = np.gradient(s.p, axis=0); s.T = T / np.linalg.norm(T, axis=1)[:, None]; B0 = np.linalg.svd(s.p - s.p.mean(0))[2][2]; W = B0 - (s.T @ B0)[:, None] * s.T; s.W = W / np.linalg.norm(W, axis=1)[:, None]; s.N = np.cross(s.W, s.T); s.tree = cKDTree(s.p); s.id = int(abs(r[0].sum()) * 1e4) % 89

    def __call__(s, P):
        """distance; how far along (0..1); direction round the claw as a point on a circle; distance along in metres"""
        e, i = s.tree.query(P); r = P - s.p[i]; u, w, l = (r * s.N[i]).sum(1), (r * s.W[i]).sum(1), (r * s.T[i]).sum(1); a, b = s.a[i], s.b[i]; q = np.sqrt((u / a) ** 2 + (w / b) ** 2) + 1e-9; g = np.sqrt((u / a ** 2) ** 2 + (w / b ** 2) ** 2) / q + 1e-9
        d = np.where(q > .15, (q - 1) / np.maximum(g, 1 / np.maximum(a, b)), -np.minimum(a, b)); end = (i == 0) | (i == len(s.p) - 1); d = np.where(end, np.sqrt(np.maximum(d, 0) ** 2 + l * l) + np.minimum(d, 0) * (np.abs(l) < 1e-9), d); return d, i / (len(s.p) - 1), np.c_[u / a / q, w / b / q], i / (len(s.p) - 1) * s.len


def setup(design): H['claws'] = [[Claw(r) for r in D[design]] for D in (CLAWS, LEFT)]; H['sleeve'] = SLEEVE[design]


def hand(P):
    """the claw structure at loose points: distance, how far towards a tip (0..1), 1 where the torn hide still covers it, depth of the splits (0..1)"""
    n = len(P); out = np.full(n, .2); tt, cov, cut = np.zeros(n), np.zeros(n), np.zeros(n)
    for side, C in enumerate(H['claws']):
        lo, hi = BOX[side]; i = np.flatnonzero(((P > lo - .02) & (P < hi + .02)).all(1))
        if not len(i): continue
        v = P[i]; base = np.full(len(v), .3); edge = np.full(len(v), -.3); T = np.zeros(len(v)); G = np.zeros(len(v)); best = np.full(len(v), 9.); warp = .010 * np.stack([noise(v, .11, k, 5 + side) for k in range(3)], 1)
        for c, s0 in zip(C, H['sleeve']):
            d, t, o, s = c(v + warp); q = np.c_[o * .055, s / 5.5]; g1 = noise(q, .026, 1, c.id) + .35 * noise(q, .012, 2, c.id); fade = step(t, .02, .22); thin = 1 - .75 * step(t, .55, 1.); split = ridge(noise(q, .050, 3, c.id), .11) * step(t, .25, .5) * (1 - step(t, .82, .97))
            flake = step(noise(np.c_[o * .055, s * .55], .034, 4, c.id + 7) + .3 * g1, .10, .20) * fade; d = d - .0085 * thin * fade * (np.abs(g1) * 1.5 - .45) + .014 * split * thin + .0050 * flake * thin - .009 * noise(v, .055, 4, c.id) * thin          # long dried ridges, a few deep splits, flaked layers, uneven swelling
            jag = .5 * noise(np.c_[o * .055, s * .15], .040, 0, c.id) + .16 * noise(np.c_[o * .055, s * .6], .022, 4, c.id); e = (t - s0 - .34 * jag - .06 * g1) * c.len; k = .040 * (1 - step(t, .25, .75)) + .006; near = d < best; best = np.where(near, d, best); T = np.where(near, t, T); G = np.where(near, split * fade, G); edge = np.where(near, e, edge); base = smin(base, d, k)
        curl = np.exp(-(np.clip(-edge, 0, None) / .022) ** 2); s2 = B.shards(v, .070, .50, 21 + side); up = .0055 * noise(v, .06, 5, 3)
        h1 = B.smax(base - .0085 - .0085 * curl - up, edge, .003); e2 = np.minimum(s2, -edge - .020); h2 = B.smax(base - .0165 - up - .007 * np.exp(-(np.clip(e2, 0, None) / .02) ** 2), -e2, .003); F = smin(smin(base, h1, .003), h2, .003); j = F < out[i]; k = i[j]; out[k] = F[j]; tt[k] = T[j]; cut[k] = G[j]; cov[k] = step(-edge[j], -.002, .003)
    return out, tt, cov, cut


def old_digits(P): return B.near(H['old'], P, .12)

def bare():
    """the body's measures without the old fingers. Loose hide is placed with the approved body's own measures, so that it stays where it was, and keeps away from where the fingers were"""
    H['old'] = [S.Tube(d) for d in S.DIGITS]; S.grid(); B.prepare(); B.G['rim'] = B.rims(); c = os.path.join(WORK, 'bare.npz'); S.DIGITS = []; S._G.clear()
    if os.path.exists(c): S._G.update(np.load(c).items())
    else: S._make(); np.savez(c, **S._G)
    f = B.flaps

    def flaps(P):                                                        # scraps that lay on the fingers go with them
        i = np.flatnonzero((np.abs(P[:, 0]) > .40) & (P[:, 2] < .99) & (P[:, 2] > .50)); o = f(P)
        if len(i): q = S.look(P[i], 'part', 0); o[i] += .1 * ((B.near(H['old'], P[i], .12) < .098) & (q != 3) & (q != 4))
        return o
    B.flaps = flaps


def join(P):
    """arm without fingers + claws; and what the skin needs"""
    F, m, e2, c = B.combine(P); d, t, cov, cut = hand(P); return smin(F, d, .016), F, d, t, cov, cut, m, e2, c


def _block(j):
    lo, n, h = j; q = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) * h + lo; F = np.full(len(q), .03, np.float32); D = S.look(q); d = hand(q)[0]; F[D < 0] = -.03; i = np.flatnonzero((np.abs(D) < .062) | (np.abs(d) < .05) | (d < 0) | ((D > 0) & (D < .10)))
    for a in range(0, len(i), 200000): F[i[a:a + 200000]] = np.clip(join(q[i[a:a + 200000]])[0], -.03, .03)
    return F.reshape(n), old_digits(q).reshape(n).astype(np.float32), np.clip(d, -.1, .1).reshape(n).astype(np.float32)


def region(lo, hi, h, pool):
    n = np.ceil((hi - lo) / h).astype(int); w = max(4, n[2] // 24); R = pool.map(_block, [(lo + (0, 0, i * h), (n[0], n[1], min(w, n[2] - i)), h) for i in range(0, n[2], w)], chunksize=1); return [np.concatenate([r[k] for r in R], 2) for k in range(3)]


def surface(F, a, h):
    F = np.pad(F, 1, constant_values=.03); v, f, _, _ = marching_cubes(F, 0.); v = ((v - 1) * h + a).astype(np.float32); v, f = B.whole(v, f); v = B.smooth(v, f, 3).astype(np.float32); N = B.normals(v, f)
    if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * v[f[:, 0]]).sum() < 0: f = f[:, ::-1]; N = -N
    return v, f, N


def _vert(P):
    F, F0, d, t, cov, cut, m, e2, c = join(P); on = step(F0 - d, -.004, .004); return np.stack([S.look(P), m, e2, c, B.near(B.G['teeth'], P), B.jaw(P), np.full(len(P), .05), S.look(P, 'part', 0), B.near(B.G['shreds'], P), B.flaps(P), on, t, cov, cut], 1).astype(np.float32)
NAMES = ('d', 'm', 'e2', 'hole', 'teeth', 'chin', 'digit', 'part', 'shred', 'flap', 'claw', 'along', 'cover', 'cut')


if __name__ == '__main__':
    t0 = time.time(); design, out, h = sys.argv[1], sys.argv[2], float(sys.argv[3]); setup(design); bare(); print('ready', f'{time.time() - t0:.0f} s', flush=True); V, FF, NN, base = [], [], [], 0
    with Pool(4) as p:
        if len(sys.argv) > 4:
            for lo, hi in BOX: F = region(lo, hi, h, p)[0]; v, f, N = surface(F, lo, h); V.append(v); FF.append(f + base); NN.append(N); base += len(v)
            v, f, N = np.concatenate(V), np.concatenate(FF), np.concatenate(NN)
        else:
            K = np.load(os.path.join(WORK, 'field.npz')); F, a = K['F'], K['a']; assert abs(float(K['h']) - h) < 1e-9
            F = np.pad(F, ((24, 24), (24, 0), (0, 0)), constant_values=.03); a = a - (24 * h, 24 * h, 0)
            for lo, hi in BOX:                                           # whole steps of the body's grid; away from the old fingers and the claws the numbers come out as they were
                i0 = np.floor((lo - a) / h).astype(int).clip(0); i1 = np.minimum(np.ceil((hi - a) / h).astype(int), F.shape); G = region(a + i0 * h, a + i1 * h - h * .5, h, p)[0]; s = tuple(slice(x, x + n) for x, n in zip(i0, G.shape)); O = F[s]; face = np.ones(G.shape, bool); face[1:-1, 1:-1, 1:-1] = False
                gap = np.abs(np.clip(G, -.03, .03) - np.clip(O, -.03, .03))[face & (np.minimum(np.abs(G), np.abs(O)) < .012)]; print('step where the new part meets the body, mm: 99 %', (np.quantile(gap, .99) * 1000).round(3), 'max', (gap.max() * 1000).round(3), 'over .5 mm', int((gap > .0005).sum()), 'of', len(gap), 'points', flush=True); bad = np.argwhere(face & (np.abs(np.clip(G, -.03, .03) - np.clip(O, -.03, .03)) > .0005) & (np.minimum(np.abs(G), np.abs(O)) < .012)); print('   ', (bad.min(0) * h + a + i0 * h).round(3), (bad.max(0) * h + a + i0 * h).round(3)) if len(bad) else None; F[s] = G
            v, f, N = surface(F, a, h)
        K = np.zeros((len(v), len(NAMES)), np.float32); new = np.ones(len(v), bool)
        if len(sys.argv) < 5:                                            # every point that is still where the body has it keeps the body's own data, so its skin comes out the same
            b = np.load(os.path.join(WORK, 'p1.npz')); e, i = cKDTree(b['v']).query(v, workers=4, distance_upper_bound=1e-6); new = ~(e < 1e-6); i = np.where(new, 0, i)
            for k, q in enumerate(NAMES[:10]): K[:, k] = b[q][i]
            print('body points kept', int((~new).sum()), 'new', int(new.sum()), 'highest new', v[new, 2].max().round(3), f'{time.time() - t0:.0f} s', flush=True)
        q = v[new].astype(float); K[new] = np.concatenate(p.map(_vert, np.array_split(q, max(4, len(q) // 20000)), chunksize=1))
    np.savez(out, v=v, f=f.astype(np.int32), n=N.astype(np.float32), **{k: K[:, i] for i, k in enumerate(NAMES)}); print(design, 'vertices', len(v), 'triangles', len(f), f'{time.time() - t0:.0f} s')

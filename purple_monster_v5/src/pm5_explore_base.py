"""Exploration on the original heavy body, shared part: reshaping tools, the hide laid back on, and the original's own pose.

The starting point is the approved heavy sculpt itself (pm5_dread.py). An approach pulls, adds and presses on its form; what an approach does not touch stays point for point the original.
Head and pincers are guarded: they are taken from the approved sculpt's own field and keep their exact place.
"""
import os, sys, time
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import pm5_shape as S
import pm5_build as B
import pm5_dread as D
import pm5_dread_finish as F
from pm5_shape import step, smin
from pm5_build import smax
from pm5_noise import noise
W = D.WORK; BASE = {}


def base():
    """the original's form on its 6 mm grid (after the shoulders were knitted), its parts, and what is guarded"""
    if not BASE:
        c = W + '/explore_base.npz'
        if not os.path.exists(c):
            import pm5_body as Y
            D.prepare(); q = S._G; n = q['D'].shape; ax = [S.LO[i] + S.STEP * np.arange(n[i]) for i in range(3)]; g = np.zeros(n, np.float32); lo, hi = [np.round((np.array(k) - S.LO) / S.STEP).astype(int) for k in ((-.40, -.50, 1.74), (.40, .30, 2.52))]; b = tuple(slice(max(0, i), min(j, k)) for i, j, k in zip(lo, hi, n)); P = np.stack(np.meshgrid(*[ax[i][b[i]] for i in range(3)], indexing='ij'), -1).reshape(-1, 3); g[b] = Y.share(P).reshape(g[b].shape)
            a = np.load(W + '/q_dread.npz'); claw = cKDTree(a['v'][a['claw'] > .35][::3]); i = np.argwhere(np.ones(n, bool)[:, :, :200]); P = S.LO + S.STEP * i; k = (np.abs(P[:, 0]) > .36) & (P[:, 2] > .4) & (P[:, 2] < 1.2); e = claw.query(P[k], workers=4, distance_upper_bound=.09)[0]; t = tuple(i[k].T); g[t] = np.maximum(g[t], 1 - step(np.minimum(e, .09), .010, .065)); np.savez(c, D=q['D'], part=q['part'], guard=g)
        BASE.update(np.load(c).items())
    return BASE


class Form:
    """the original's form under the hands: grab() collects pulls, then add(), cut() and rough() work on the result"""
    def __init__(s):
        o = base(); s.D0, s.F, s.part, s.guard = o['D'], o['D'].astype(np.float64).copy(), o['part'].copy(), o['guard']; s.n = s.F.shape; s.ax = [S.LO[i] + S.STEP * np.arange(s.n[i]) for i in range(3)]; s.U = np.zeros((3,) + s.n, np.float32); s.tight, s.bare, s.sinews = [], [], True          # bones the hide is stretched over, bones that lie bare in open places

    def box(s, lo, hi, m):
        a = [max(0, int(np.floor((lo[i] - m - S.LO[i]) / S.STEP))) for i in range(3)]; b = [min(s.n[i], int(np.ceil((hi[i] + m - S.LO[i]) / S.STEP)) + 1) for i in range(3)]; k = tuple(slice(i, j) for i, j in zip(a, b)); return k, np.stack(np.meshgrid(*[s.ax[i][k[i]] for i in range(3)], indexing='ij'), -1).reshape(-1, 3)

    def grab(s, c, r, v):
        """pulls the flesh round c (reach r, one number or three) by v, like a sculptor's grab brush"""
        c, r = np.array(c, float), np.broadcast_to(np.array(r, float), 3); k, P = s.box(c - r, c + r, 0); e = np.clip(1 - (((P - c) / r) ** 2).sum(1), 0, 1) ** 2
        for i in range(3):
            if v[i]: s.U[i][k] += (v[i] * e).reshape(s.U[i][k].shape).astype(np.float32)

    def pull(s):
        """carries out what was grabbed"""
        i = np.meshgrid(*[np.arange(k, dtype=np.float32) for k in s.n], indexing='ij', copy=False); q = [i[k] - s.U[k] / S.STEP for k in range(3)]; s.F = ndimage.map_coordinates(s.F, q, order=1, mode='nearest', output=np.float64); s.part = ndimage.map_coordinates(s.part, q, order=0, mode='nearest')

    here = lambda s, p: ndimage.map_coordinates(s.F, ((np.asarray(p, float) - S.LO) / S.STEP).T, order=1, mode='nearest')

    def add(s, fn, k=.02, idx=None, m=.06):
        b, P = s.box(fn.lo, fn.hi, m); d = fn(P).reshape(s.F[b].shape); t = (d < s.F[b]) & (d < .03)
        if idx is not None: s.part[b] = np.where(t, idx, s.part[b])
        s.F[b] = smin(s.F[b], d, k)

    def cut(s, fn, k=.02, m=.06): b, P = s.box(fn.lo, fn.hi, m); s.F[b] = smax(s.F[b], -fn(P).reshape(s.F[b].shape), k)
    def lay(s, rows, sink=.3, k=.016, idx=None, ends=.9): q = rest(rows, s.here, sink, ends); s.add(Cord(q), k, idx); return q
    def bone(s, rows, sink=.0, k=.020, ends=.9): q = s.lay(rows, sink, k, None, ends); s.tight.append(q); return q
    def groove(s, rows, k=.018, depth=.25): s.cut(Cord(rest(rows, s.here, -depth, -.8)), k)

    def close(s, reach=.030):
        """closed-in pits and cavities go; long grooves stay"""
        inner = ndimage.binary_fill_holes(s.F < 0) & (s.F >= 0); s.F[inner] = -.02

    def done(s):
        s.close(); s.F = s.D0 * s.guard + s.F * (1 - s.guard); return s.F.astype(np.float32), s.part


def rest(rows, f, sink=.35, ends=.9, it=8):
    """lays a cord or bone onto the surface: its middle lies `sink` of its thickness below it, its ends deeper, so that they run out into the hide"""
    r = np.array(rows, float); t = np.linspace(-1, 1, len(r)) if len(r) > 1 else np.zeros(1); k = sink + (ends - sink) * np.abs(t) ** 3; p = r[:, :3].copy(); e = .008
    for _ in range(it): g = np.stack([f(p + d) - f(p - d) for d in np.eye(3) * e], 1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; p -= np.clip(f(p) + k * r[:, 3], -.02, .02)[:, None] * g
    return np.c_[p, r[:, 3]]


class Cord:
    """a tapering tube like Tube of pm5_shape.py, measured from closely set points on its middle line: many strands at once stay quick"""
    def __init__(s, rows):
        q = np.array(rows, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; t = t + np.arange(len(t)) * 1e-9; s.q = PchipInterpolator(t, q)(np.linspace(0, t[-1], max(2, int(t[-1] / .004)))); s.lo, s.hi = (s.q[:, :3] - s.q[:, 3:]).min(0), (s.q[:, :3] + s.q[:, 3:]).max(0); s.t = cKDTree(s.q[:, :3])
    def __call__(s, P): e, j = s.t.query(P, workers=4, distance_upper_bound=s.q[:, 3].max() + .09); return np.where(np.isfinite(e), np.minimum(e, 9) - s.q[np.minimum(j, len(s.q) - 1), 3], .2)


class Ell:
    """an ellipsoid, turned about the z and x axis (degrees)"""
    def __init__(s, c, r, yaw=0, tilt=0, roll=0): s.c, s.r = np.array(c, float), np.array(r, float); s.R = F.rot(tilt, roll, yaw); e = np.sqrt(((s.R * s.r) ** 2).sum(1)); s.lo, s.hi = s.c - e, s.c + e
    def __call__(s, P): q = (P - s.c) @ s.R / s.r; e = np.linalg.norm(q, axis=1); return (e - 1) * e / (np.linalg.norm(q / s.r, axis=1) + 1e-9)


class Sheet:
    """a slab spanned over a net of points (rows of x, y, z), thickness per point or one number"""
    def __init__(s, net, r, fine=5):
        n = np.array(net, float); r = np.broadcast_to(np.array(r, float), n.shape[:2]); q = np.concatenate([n, r[..., None]], 2); z = [ndimage.zoom(q[..., i], (((q.shape[0] - 1) * fine + 1) / q.shape[0], ((q.shape[1] - 1) * fine + 1) / q.shape[1]), order=1 if min(q.shape[:2]) < 3 else 2, grid_mode=False, mode='nearest') for i in range(4)]; s.p = np.stack([a.ravel() for a in z], 1); s.lo, s.hi = (s.p[:, :3] - s.p[:, 3:]).min(0), (s.p[:, :3] + s.p[:, 3:]).max(0); s.t = cKDTree(s.p[:, :3])
    def __call__(s, P): e, j = s.t.query(P, k=6, workers=4, distance_upper_bound=.25); j = np.minimum(j, len(s.p) - 1); w = 1 / (e + .004) ** 3; w /= w.sum(1)[:, None] + 1e-12; c = (s.p[j] * w[:, :, None]).sum(1); return np.where(np.isfinite(e[:, 0]), np.minimum(np.linalg.norm(P - c[:, :3], axis=1) - c[:, 3], .2), .2)


# ------------------------------------------------------------------------------------------------ the original's own pose
POSED = {}
def posed():
    """what the pose did to every point of the original: bone shares, bone matrices, the small moves before and after"""
    if not POSED:
        c = W + '/explore_pose.npz'
        if not os.path.exists(c):
            a = np.load(W + '/q_dread.npz'); d = dict(a); v = np.load(W + '/sk_dread.npz')['v'].astype(float); f = d['f']; A = B.laplace(f, len(v)); g = F.gaunt(d, v) - v
            for _ in range(60): g = A @ g
            w = F.weights(d, v, f); M = F.bones(); n = list(w); o = sum(w[k][:, None] * ((v + g) @ M[k][:3, :3].T + M[k][:3, 3]) for k in n); z = np.load(W + '/s_dread.npz')['v'][:, 2] - o[:, 2]
            np.savez(c, v=a['v'], g=g.astype(np.float32), w=np.stack([w[k] for k in n], 1).astype(np.float32), M=np.stack([M[k] for k in n]), lift=z.astype(np.float32))          # lift: the last stretch in height
        POSED.update(np.load(c).items()); POSED['t'] = cKDTree(POSED['v'])
    return POSED


def pose(x, v, f, h):
    """the original's pose on a reshaped sculpt. x: its points, v: the same points with the relief of the skin. Points that are still the original's get exactly its movement, new ones the movement of their surroundings"""
    p = posed(); e, j = p['t'].query(x, k=4, workers=4); w = 1 / (e + 1e-6) ** 2; w[e[:, 0] < 2e-6] = (1, 0, 0, 0); w /= w.sum(1)[:, None]; mix = lambda q: (q[j].astype(np.float32) * w.reshape(w.shape + (1,) * (q.ndim - 1)).astype(np.float32)).sum(1); K = np.concatenate([mix(p['w']), mix(p['g']), mix(p['lift'])[:, None]], 1).astype(np.float32); k = np.flatnonzero(e[:, 0] > .0045)
    if len(k):
        A = B.laplace(f, len(x))[k]
        for _ in range(int(260 * (.0035 / h) ** 2)): K[k] = .1 * K[k] + .9 * (A @ K)
    n = p['w'].shape[1]; W_ = K[:, :n] / K[:, :n].sum(1)[:, None]; q = v + K[:, n:n + 3]; o = np.zeros_like(q)
    for i in range(n): o += W_[:, i, None] * (q @ p['M'][i][:3, :3].T + p['M'][i][:3, 3])
    o[:, 2] += K[:, -1]; return o


# ------------------------------------------------------------------------------------------------ the hide, laid back on
def origin(P):
    """where a point of the reshaped body lay on the original: first back along the pulls, then straight down onto the original's surface. The drawn hide, its gaps and folds stay at their places this way"""
    q = P - np.stack([S.look(P, k) for k in ('ux', 'uy', 'uz')], 1)
    for _ in range(3): q = q - np.clip(S.look(q, 'D0'), -.03, .03)[:, None] * S.grad(q, 'soft0')
    return q


def dress(make, taut=(.40, .80), lumps=.6, open_=None):
    """the approved layers of hide on a reshaped form. make: builds the form; taut: how far the hide shrinks onto the body, in general and over the bones; open_: strips that cross openings"""
    from multiprocessing import Pool
    import pm5_mass_base as M, pm5_polish as Q
    G = B.G; t0 = time.time(); D.prepare(); D0, soft0 = S._G['D'], S._G['soft']; s = make(); F_, part = s.done(); near = {k: s.U[i] for i, k in enumerate(('ux', 'uy', 'uz'))}; S._G.update(D=F_, part=part, soft=ndimage.gaussian_filter(F_, 3.0), D0=D0, soft0=soft0, guard=s.guard, **near); print('form ready', f'{time.time() - t0:.0f} s', flush=True)
    hide, lu, plain = B.hide, B.lumps, D.combine; tight = [S.Tube(q) for q in s.tight]; G['sinews'] = Q.sinews() if s.sinews else []; bare = [S.Tube(q) for q in s.bare]

    def lay(P, n, part):
        m = hide(origin(P), n, part); return m if open_ is None else open_(P, n, part, m)

    def combine(P):
        F, m, e, sink, deep = plain(P); d = S.look(P); p = S.look(P, 'part', 0); free = 1 - np.clip(S.look(P, 'guard') * 1.5, 0, 1)
        if bare: b = B.near(bare, P, .06) + .0030 * noise(P, .022, 1) + .0014 * noise(P, .009, 2); F = np.where(free > .5, smin(F, smax(b, d + .010, .006), .007), F)          # in open places bone lies bare
        shut = step(m, .006, .018) * (p != 5); F = smin(F, d + .0145 + .0025 * noise(P, .04, 3) + .06 * (1 - shut * free), .004); k = np.flatnonzero((F < .04) & (F > -.06) & (free > .01))
        if len(k):
            q = P[k]; w = np.full(len(k), taut[0]); w = np.maximum(w, taut[1] * (1 - step(B.near(tight, q, .03), -.004, .022))) if tight else w; w = w * free[k] * (p[k] != 5) * step(m[k], -.004, .010) * step(q[:, 2], .20, .45); F = F.copy(); F[k] += w * (d[k] + B.INSET - .003 + .0030 * noise(q, .020, 1) + .0014 * noise(q, .008, 2) - F[k])
        return F, m, e, sink, deep
    B.hide, D.combine = lay, combine; B.lumps = lambda P, n, part: lumps * lu(origin(P), n, part)
    with Pool(4) as p: M.fewer(p, 900)
    on = (np.abs(F_) < Q.BAND).astype(np.float32); m = ndimage.gaussian_filter(np.clip(G["M"], -.030, .030) * on, 1.3, truncate=3) / np.maximum(ndimage.gaussian_filter(on, 1.3, truncate=3), 1e-3); G['M'] = np.where(on > 0, m, G['M']).astype(np.float32); S._G['M'] = G['M']          # closing small gaps leaves edges with the steps of the grid: calmed here
    return s, bare, F_


def sculpt(make, out, h, **look):
    """the whole sculpt: form, hide, approved head and pincers"""
    from multiprocessing import Pool
    import pm5_body as Y, pm5_mass_base as M, pm5_hands as T, pm5_polish as Q
    t0 = time.time(); s, bare, F_ = dress(make, **look)
    A, Z = Q.A, Q.Z; n = np.ceil((Z - A) / h).astype(int); w = max(3, n[2] // 64); print('hide settled', f'{time.time() - t0:.0f} s', flush=True)
    with Pool(4) as p: F = np.concatenate(p.map(D._slab, [(A + (0, 0, i * h), (n[0], n[1], min(w, n[2] - i)), h) for i in range(0, n[2], w)], chunksize=1), 2)
    print('field', f'{time.time() - t0:.0f} s', flush=True); F = Y.splice(M.pockets(Q.sturdy(F, h), h, A), h, A); np.save(out.replace('.npz', '_field.npy'), F.astype(np.float16)); v, f, N = T.surface(F, A, h); v = B.smooth(v, f, 5).astype(np.float32); N = B.normals(v, f); print('surface', f'{time.time() - t0:.0f} s', flush=True)
    with Pool(4) as p: K = np.concatenate(p.map(D._vert, np.array_split(v.astype(float), max(4, len(v) // 50000)), chunksize=1))
    np.savez(out, v=v, f=f.astype(np.int32), n=N.astype(np.float32), origin=np.array(A), voxel=h, bones=np.concatenate([t.q for t in bare]) if bare else np.zeros((1, 4)) - 9, **{k: K[:, i] for i, k in enumerate(D.NAMES)}); np.savez(out.replace('.npz', '_form.npz'), D=F_); print('vertices', len(v), 'triangles', len(f), f'{time.time() - t0:.0f} s', flush=True)


def finish(src, skin, out):
    """colour as on the original; head point by point from the approved model; then the original's pose"""
    import pm5_body_finish as BF
    t0 = time.time(); d = dict(np.load(src)); d['field'] = src.replace('.npz', '_field.npy'); s = dict(np.load(skin)); v, f, x = s['v'].astype(float), s['f'], d['v'].astype(float); w, i, j, g, same = BF.approved(x); a, b, sk = np.load(W + '/q_dread.npz'), np.load(W + '/s_dread.npz'), np.load(W + '/sk_dread.npz')['v'].astype(float)
    c, r, micro, _ = F.colour(d, s); mixin = lambda new, old: new[i] + (w[i] if new.ndim == 1 else w[i, None]) * ((old[j].astype(float) * (g if new.ndim == 1 else g[:, :, None])).sum(1) - new[i]); c[i], r[i], micro[i] = mixin(c, b['c']), mixin(r, b['r']), mixin(micro, b['micro']); v = v.copy(); v[i] += w[i, None] * (x[i] + ((sk - a['v'])[j] * g[:, :, None]).sum(1) - v[i])
    q = d['bones']; e, k = cKDTree(q[:, :3]).query(x, workers=4, distance_upper_bound=.06); bone = step(-(np.minimum(e, 1) - q[np.minimum(k, len(q) - 1), 3]), -.007, .001) * step(-d['m'], .002, .010) * (x[:, 2] < 1.9) * (d['claw'] < .02); c = F.mix(c, F.lin((44, 30, 30)), .55 * bone)
    o = pose(x, v, f, float(d['voxel'])); print('height', np.ptp(o[:, 2]).round(3), 'lowest', o[:, 2].min().round(3), 'width', np.ptp(o[:, 0]).round(3)); np.savez(out, v=o.astype(np.float32), f=f, n=B.normals(o, f).astype(np.float32), c=c.astype(np.float32), r=np.asarray(r, np.float32), micro=np.asarray(micro, np.float32), eye=s['eye'], k=s['k']); print('done', f'{time.time() - t0:.0f} s')

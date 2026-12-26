"""Refining the original heavy body in place: its own surface is moved, nothing is laid on it.

Every point of the approved sculpt (pm5_dread.py, in its final stance) stays the same point, with its tears, plates and colour; it is only shifted a little along the outward direction of the body below it.
What rises is balanced by what sinks beside it, so mass and outline stay those of the original. Points of the approved head and of the pincers have the share 0 and do not move at all.
Coordinates: the finished stance, metres, the creature faces -Y, its left is +X.
"""
import os
import numpy as np
import scipy.spatial
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.sparse import csr_matrix, coo_matrix
from scipy.spatial import cKDTree
from pm5_shape import step
from pm5_noise import noise
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work')
VIEW = dict(F=0, B=180, R=-90, L=90)          # from the front, the back, its right, its left


def normals(v, f): n = np.zeros_like(v); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], c) for i in range(3)]; return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-20)


def base():
    """the original with, for every point: outward direction of the body, part, share it may move, and a coarse net for smoothing. Worked out once"""
    c = W + '/refine_base.npz'
    if not os.path.exists(c):
        import pm5_explore_base as X, pm5_shape as S, pm5_body as Y
        a, s, o, p = (np.load(f'{W}/{k}.npz') for k in ('q_dread', 's_dread', 'explore_base', 'explore_pose')); x = a['v'].astype(float); at = lambda g, order=1: ndimage.map_coordinates(g, ((x - S.LO) / S.STEP).T, order=order, mode='nearest')
        D = ndimage.gaussian_filter(o['D'], 4.0); G = np.stack([ndimage.map_coordinates(D, ((x + e - S.LO) / S.STEP).T, order=1, mode='nearest') - ndimage.map_coordinates(D, ((x - e - S.LO) / S.STEP).T, order=1, mode='nearest') for e in np.eye(3) * .012], 1); G /= np.linalg.norm(G, axis=1)[:, None] + 1e-9
        w = p['w'] / p['w'].sum(1)[:, None]; n = sum(w[:, i, None] * (G @ p['M'][i][:3, :3].T) for i in range(w.shape[1])); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        part = a['part'].astype(int); free = 1 - step(at(o['guard']), .0, .45); free[(part == 5) | (part == 6) | (a['claw'] > .02) | Y.kin()['head']] = 0
        near = np.where(part == 6, np.where(x[:, 0] < 0, 1, 2), part); f = s['f']; v = s['v'].astype(float); ar = np.zeros(len(v)); t = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 6; [np.add.at(ar, f[:, i], t) for i in range(3)]
        np.savez(c, n=n.astype(np.float32), part=near.astype(np.int8), free=free.astype(np.float32), area=ar.astype(np.float32), m=a['m'], d=at(o['D']))
    b = dict(np.load(c)); s = np.load(W + '/s_dread.npz'); b.update(v=s['v'].astype(float), f=s['f'], sn=s['n'].astype(float)); return b


class Net:
    """the surface thinned out to a net, for smoothing over the distance sg that never jumps to another part or to the other side of a limb"""
    def __init__(s, b, sg):
        cell = max(.007, sg / 3); v, n = b['v'], b['n'].astype(float); k = np.floor(v / cell).astype(np.int64) + 400; key = ((k[:, 0] * 1200 + k[:, 1]) * 1200 + k[:, 2]) * 8 + b['part']; _, s.i = np.unique(key, return_inverse=True); s.area = b['area'].astype(float) + 1e-9; s.a = np.bincount(s.i, s.area); c = np.stack([s.down(v[:, i]) for i in range(3)], 1); m = np.stack([s.down(n[:, i]) for i in range(3)], 1); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-9; g = s.down(b['part'] * 1.0); t = cKDTree(c)
        q = t.query_pairs(2.3 * sg, output_type='ndarray'); d = np.linalg.norm(c[q[:, 0]] - c[q[:, 1]], axis=1); w = np.exp(-.5 * (d / sg) ** 2) * np.clip((m[q[:, 0]] * m[q[:, 1]]).sum(1), 0, 1) * np.where(np.abs(g[q[:, 0]] - g[q[:, 1]]) < .1, 1, .35); o = w > 1e-3; q, w = q[o], w[o]; l = np.arange(len(c)); I, J, V = np.r_[q[:, 0], q[:, 1], l], np.r_[q[:, 1], q[:, 0], l], np.r_[w, w, np.ones(len(c))]; V = V * s.a[J]; M = coo_matrix((V, (I, J)), (len(c),) * 2).tocsr(); M.data /= np.repeat(np.asarray(M.sum(1)).ravel(), np.diff(M.indptr)); s.M = M
        e, j = t.query(v, k=5, workers=4); w = np.exp(-(e / cell) ** 2) * np.clip((m[j] * n[:, None]).sum(2), 0, 1) ** 2 * (np.abs(g[j] - b['part'][:, None]) < .1) + 1e-9; s.back = csr_matrix(((w / w.sum(1)[:, None]).ravel(), j.ravel(), np.arange(len(v) + 1) * 5), (len(v), len(c)))

    def down(s, q): return np.bincount(s.i, s.area * q) / s.a
    def smooth(s, q): return s.back @ (s.M @ s.down(q))


class Body:
    """the original under the hands. Strokes are drawn as seen in a view: F front and B back as (x, z), R and L sides as (y, z); they land on the surface of the given parts"""
    def __init__(s):
        s.b = base(); s.v, s.n, s.f, s.part, s.free, s.area = (s.b[k] for k in ('v', 'n', 'f', 'part', 'free', 'area')); s.n = s.n.astype(float); s.nets = {}; s.a = np.zeros(len(s.v)); s.g = np.zeros_like(s.v); s.flat = np.zeros(len(s.v)); s.cleft = np.zeros(len(s.v)); s.core = 1 - step(s.b['m'], -.004, .004); c = W + '/refine_soft.npz'
        if not os.path.exists(c): np.savez(c, sm=np.stack([s.wide(s.v[:, i], .03) for i in range(3)], 1).astype(np.float32), l=s.lumps().astype(np.float32))
        c = np.load(c); s.sm, s.l = c['sm'].astype(float), c['l'].astype(float)

    def wide(s, q, sg):
        if sg not in s.nets: s.nets[sg] = Net(s.b, sg)
        return s.nets[sg].smooth(q)

    def land(s, view, pts, parts):
        """drawn points (two numbers and more per row) onto the surface; the extra numbers are kept"""
        P = np.array(pts, float); a = np.radians(VIEW[view]); w = np.array([np.sin(a), -np.cos(a), 0]); ax = 0 if view in 'FB' else 1; k = np.flatnonzero(np.isin(s.part, parts) & (s.n @ w > .15)); t = cKDTree(s.sm[k][:, [ax, 2]]); out = []
        for q in P:
            r = .012
            while True:
                j = t.query_ball_point(q[:2], r)
                if len(j) > 12: break
                r *= 1.5
                if r > .2: raise ValueError(f'nothing at {view} {q[:2]}')
            j = k[j]; d = s.sm[j] @ w; h = d > np.quantile(d, .90) - .03; out.append(s.sm[j[h]].mean(0))
        return np.c_[np.array(out), P[:, 2:]]

    def line(s, view, pts, parts, wide):
        """for every point near the line: distance across it (signed: to the left of the drawn direction, seen from outside, is positive), place along it (0..1), extra numbers along it"""
        q = pts if view is None else s.land(view, pts, parts); q = np.array(q, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; u = np.linspace(0, t[-1], max(6, int(t[-1] / .004))); c = PchipInterpolator(t, q)(u); d = np.gradient(c[:, :3], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
        k = np.flatnonzero(np.isin(s.part, parts) & (s.free > 0)); e, j = cKDTree(c[:, :3]).query(s.sm[k], workers=4, distance_upper_bound=wide); o = np.isfinite(e); k, j = k[o], j[o]; r = s.sm[k] - c[j, :3]; n = s.n[k]; h = (r * n).sum(1); r = r - h[:, None] * n; m = np.cross(n, d[j]); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-9; x = (r * m).sum(1); l = (r * d[j]).sum(1); mid = s.n[s.near(c[:, :3])]; ok = (n * mid[j]).sum(1) > -.1
        return k[ok], np.sign(x[ok]) * np.sqrt(x[ok] ** 2 + l[ok] ** 2), (u[j] / t[-1])[ok], c[j[ok], 3:]

    def near(s, p):
        if not hasattr(s, 't'): s.t = cKDTree(s.sm[::7])
        return s.t.query(p, workers=4)[1] * 7

    ends = staticmethod(lambda u, e=.22: step(u, -.02, e) * step(1 - u, -.02, e))
    # rows of all strokes: two drawn coordinates, half width, height (metres)
    def mass(s, view, rows, parts, e=.30):
        """a muscle belly: broad, flat on top"""
        k, x, u, q = s.line(view, rows, parts, max(r[2] for r in rows) * 1.05); t = np.clip(np.abs(x) / q[:, 0], 0, 1); s.a[k] += q[:, 1] * (1 - t ** 2.4) ** 2 * s.ends(u, e)
    def bone(s, view, rows, parts, e=.20):
        """a bone or a tendon close under the hide"""
        k, x, u, q = s.line(view, rows, parts, max(r[2] for r in rows) * 3); s.a[k] += q[:, 1] * np.exp(-(x / q[:, 0]) ** 2) * s.ends(u, e)
    def rift(s, view, rows, parts, e=.25):
        """the furrow where two muscles meet"""
        k, x, u, q = s.line(view, rows, parts, max(r[2] for r in rows) * 3); g = np.exp(-(x / q[:, 0]) ** 2) * s.ends(u, e); s.a[k] -= q[:, 1] * g; s.cleft[k] = np.maximum(s.cleft[k], g * q[:, 1] / .014)
    def edge(s, view, rows, parts, e=.20, side=1):
        """the border of a muscle or of the ribs: the surface rises gently up to it on one side (left of the drawn direction) and drops on the other"""
        k, x, u, q = s.line(view, rows, parts, max(r[2] for r in rows) * 5.5); x = x * side; w, h = q.T; g = h * np.where(x > 0, step(x, -.6 * w, .6 * w) * np.exp(-np.clip(x, 0, None) / (2.6 * w)), step(x, -.6 * w, .6 * w)) - .75 * h * np.exp(-((x + 1.1 * w) / (.9 * w)) ** 2); s.a[k] += g * s.ends(u, e); s.cleft[k] = np.maximum(s.cleft[k], np.exp(-((x + 1.1 * w) / (.8 * w)) ** 2) * s.ends(u, e) * h / .014)
    def knob(s, view, p, parts, r, h, bare=1.0):
        c = s.land(view, [p], parts)[0] if view else np.array(p, float); k = np.flatnonzero(np.isin(s.part, parts)); d = np.linalg.norm((s.sm[k] - c[:3]) / np.broadcast_to(r, 3), axis=1); o = d < 1; s.a[k[o]] += h * (1 - d[o] ** 2) ** 2 * (1 - (1 - bare) * s.core[k[o]])
    def grab(s, c, r, m, parts):
        """moves everything round c by m: for the few places where the form itself has to be put right"""
        k = np.flatnonzero(np.isin(s.part, parts)); d = np.linalg.norm((s.sm[k] - np.array(c, float)) / np.broadcast_to(np.array(r, float), 3), axis=1); o = d < 1; s.g[k[o]] += np.array(m, float) * ((1 - d[o] ** 2) ** 2)[:, None]
    def calm(s, view, p, parts, r, h):
        """how far the accidental lumps of the original (3 to 12 cm wide) step back round a point, so that the forms below can be read; the rough surface itself stays"""
        c = s.land(view, [p], parts)[0]; k = np.flatnonzero(np.isin(s.part, parts)); d = np.linalg.norm((s.sm[k] - c[:3]) / np.broadcast_to(r, 3), axis=1); o = d < 1; s.flat[k[o]] = np.maximum(s.flat[k[o]], h * (1 - d[o] ** 2))

    def lumps(s):
        """height of the original's accidental lumps"""
        q = lambda sg: np.stack([s.wide(s.v[:, i], sg) for i in range(3)], 1); m = ((q(.015) - q(.060)) * s.n).sum(1); return m - s.wide(m, .10)

    def finish(s, balance=.10, most=.046, gain=3.2, calm=1.5):
        """balances rise against fall, limits both, and moves the points"""
        a = s.a * gain; a = a - s.wide(a, balance); a = most * np.tanh(a / most) - np.clip(s.flat * calm, 0, .85) * s.l; lap = s.around(); q = a[:, None] * s.n + s.g
        for _ in range(14): q = .5 * (q + lap @ q)
        q = q * s.free[:, None]; return s.v + q, q

    def around(s):
        if not hasattr(s, 'A'): f, n = s.f, len(s.v); A = coo_matrix((np.ones(len(f) * 6), (f[:, [0, 1, 1, 2, 2, 0]].ravel(), f[:, [1, 0, 2, 1, 0, 2]].ravel())), (n, n)).tocsr(); A.data /= np.repeat(np.asarray(A.sum(1)).ravel(), np.diff(A.indptr)); s.A = A
        return s.A

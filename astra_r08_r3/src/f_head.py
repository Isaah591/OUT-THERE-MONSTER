"""ASTRA R08, third round: skull and lower jaw (the original's own blocks, sockets and mouth line) as one form, the gums, and the throat.
    python f_head.py -> work/form_head.npz, work/gums.npz, work/throat.npz"""
import os, pickle, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path[:0] = [HERE, f'{REPO}/experimental_02/src']; sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import head as HD  # noqa: E402
from f_form import axes, bellies, carve, cavity, chain, original, slab, streak, wounds  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402


def skull(m, t0):
    G = R.Grid((-.42, -1.90, 1.60), (.42, -.90, 2.92), .005, .06); parts = {p['name']: p['coarse'] for p in m.parts if p['group'] == 'head'}; S, SK, SG = [], [], []; order = ['skull', 'nasal', 'forehead_a', 'forehead_b', 'crown_a', 'crown_b', 'temple_R', 'occiput_a', 'zygo_R', 'zygo_L', 'brow_R', 'brow_L', 'occiput', 'hinge_R', 'hinge_L', 'jaw']; K = dict(occiput=.05, hinge_R=.035, hinge_L=.035, jaw=.012)
    for n in order:
        co = parts[n]; V, F = co.arrays(), list(co.F); kind = list(co.kind)
        if n == 'skull': r = parts['socket_rims']; k = len(V); V = np.concatenate([V, r.arrays()]); F += [[i + k for i in f] for f in r.F]; kind += ['socket'] * len(r.F)
        if hasattr(co, 'src') and n not in ('skull', 'jaw'): k = len(co.src[1]); F += [[i + k for i in f][::-1] for f in F[:len(co.src[0])]]; kind += ['plate'] * len(co.src[0])   # the original's slabs have no underside
        sl, d = G.poly(V, F, .05); P = G.pts(sl); d = d + (.0022 * R.fbm(P, 6, 2, 61) if n != 'jaw' else .0025 * R.fbm(P, 9, 2, 62)); G.add((sl, d), K.get(n, .0045)); T = R.tris(V, F); own = np.repeat(np.arange(len(F)), [len(f) - 2 for f in F]); q, i = R.sample(V, T, .012); S.append(q); SK.append(np.array([dict(plate=0, core=0, socket=1, void=2, gum=3).get(kind[j], 0) for j in own[i]])); print(n, round(time.time() - t0, 1), flush=True)
    from scipy import ndimage as ND; Fm = G.D.copy(); D = G.D; Fl = np.zeros(G.n, np.float32); Fr = np.full(G.n, .06, np.float32); ws = [w for p in m.parts if p['group'] == 'head' for w in wounds(p)]
    for i, w in enumerate(ws):                                   # his old head wounds, opened the same way as on the body
        r = 1.35 * max(w['L'], w['W']) + .04; sl = G.box(w['c'] - r, w['c'] + r); P = G.pts(sl); from f_form import opening, shards_; e = shards_(P, Fm[sl], opening(P, w, 140 + i), 140 + i, size=.026, amp=.010); cavity(G, Fm, D, Fl, sl, e, w['a'], min(.030, .012 + .32 * min(w['L'], w['W'])), 760 + 7 * i, .010, SHELL=.0105)
    for i, r in enumerate(q for q in m.info['rods'] if q['host'] == 'skull'):
        c, d = np.asarray(r['base'], float), R.unit(r['dir']); sl = G.box(c - .09, c + .09); P = G.pts(sl); q = P - c.astype(np.float32); t = q @ d.astype(np.float32); v = q - t[..., None] * d.astype(np.float32); u = R.unit(np.cross(d, (1., 0, 0))); an = np.arctan2(v @ np.cross(d, u).astype(np.float32), v @ u.astype(np.float32)); cavity(G, Fm, D, Fl, sl, np.where(np.abs(t) < .08, r['r'] + .006 + .015 * np.abs(np.sin(1.5 * an + i)) ** 2.5 + .006 * R.noise(P, 30, 790 + i) - np.linalg.norm(v, axis=-1), -.2).astype(np.float32), d, .018, 795 + 3 * i, .005, SHELL=.0105)
    G.D = ND.gaussian_filter(D, .45); V, Q = R.nets(G.D, G.lo, .005); V, Q, nc = R.largest(V, Q, .05); M = R.smoother(len(V), Q); V = R.smooth(V, M, 1); V, Q = R.divide(V, Q); M = R.smoother(len(V), Q); V = R.smooth(V, M, 2).astype(np.float32)
    d, i = cKDTree(np.concatenate(S)).query(V, workers=-1); kd = np.concatenate(SK)[i]; ix = ((V - G.lo) / .005).T; at = lambda F: ND.map_coordinates(F, ix, order=1, mode='nearest').astype(np.float32); dF, lf = at(Fm), at(Fl); opened = (dF < -.004) | (lf > .3); kd = np.where(opened, 0, kd); no = (kd > 0).astype(np.float32); fl = np.isin(kd, (2, 3)).astype(np.float32)
    for _ in range(3): no, fl = M @ no, M @ fl
    up = HD.Hd(0, 0, 1); g = np.tile(HD.Hd(0, 1, .2), (len(V), 1)); jaw = np.array([HD.Hl(p)[2] for p in V[::50]]); RP = np.array([HD.rim_point(u)[0] for u in np.linspace(0, 1, 60)]); RT = np.array([HD.rim_point(u)[1] for u in np.linspace(0, 1, 60)]); dj, ij = cKDTree(RP).query(V, workers=-1); hl = (V - HD.HEAD['origin']) @ HD.frame()[2] / HD.HEAD['scale'] ** 2; w = (dj < .16) & (hl < -.03); g[w] = RT[ij[w]]
    np.savez(f'{ROOT}/work/form_head.npz', V=V, Q=Q, grain=g.astype(np.float32), noplate=no.astype(np.float32), fleshy=fl.astype(np.float32), socket=(kd == 1), d=dF, r=np.full(len(V), .06, np.float32), fl=lf); print('skull', len(V), 'pieces', nc, round(time.time() - t0, 1))


def chain(G, P, r, k, flat=1.0, hint=None, seed=0):
    P = np.asarray(P, float); r = np.broadcast_to(r, (len(P),)); m = r.max() + .035
    if flat < 1: T, X, Y = R.frames(P, hint)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        def f(Z):
            if flat < 1: x = X[i].astype(np.float32); Z = Z + ((Z - a.astype(np.float32)) @ x)[..., None] * x * (1 / flat - 1)
            return R.capsule(Z, a, b, r[i], r[i + 1]) * (1 if flat == 1 else .75)
        G.add(G.func(np.minimum(a, b) - m, np.maximum(a, b) + m, f), k)


def gums(m, t0):
    """one body of gum instead of beads on ropes: it rises round every root, shrinks back unevenly and is scored by old tears"""
    G = R.Grid((-.36, -1.84, 1.64), (.36, -1.18, 2.50), .0036, .035); up = np.array([c for c in HD.CORDS if c['bucket'] is m.bucket('head_gums', 'gum', smooth=True) and len(c['P']) >= 30], dtype=object)
    for c in up: chain(G, c['P'][::2] if len(c['P']) > 40 and c['flat'] == 1 else c['P'], (c['R'][::2] if len(c['P']) > 40 and c['flat'] == 1 else c['R']) * (.80 if c['flat'] == 1 else .92), .014, c['flat'], c['hint'])
    print('gum bands', len(up), round(time.time() - t0, 1)); rg = np.random.default_rng(3)
    for s in m.info['teeth']:
        d, r = s['dir'], s['r']; h = rg.uniform(-.004, .024) + .2 * r; a, b = s['root'] - d * .024, s['root'] + d * h; G.add(G.func(np.minimum(a, b) - .07, np.maximum(a, b) + .07, lambda P: R.capsule(P, a, b, r + .0042, r + .0006)), .022)
    sl = G.box(G.lo, G.lo + 9); P = G.pts(sl); G.D += (.0060 * R.fbm(P * (1, 1, .30), 44, 3, 63) + .0064 * np.abs(R.noise(P * (1, 1, .14), 78, 64)) - .0006).astype(np.float32); del P
    P = G.pts(sl) - HD.HEAD['origin'].astype(np.float32); f = [e.astype(np.float32) / HD.HEAD['scale'] ** 2 for e in HD.frame()]; x, h = P @ f[0], P @ f[2]; G.D = np.maximum(G.D, np.where(P @ f[1] < .17, h - np.interp(x, HD.COLX, HD.LIP).astype(np.float32) - .020, -9)).astype(np.float32); del P, x, h   # nothing of it shows in the eye sockets
    V, Q = R.nets(G.D, G.lo, .0036); V, Q, nc = R.largest(V, Q, .02); V = R.smooth(V, R.smoother(len(V), Q), 2).astype(np.float32); np.savez(f'{ROOT}/work/gums.npz', V=V, Q=Q); print('gums', len(V), 'pieces', nc, round(time.time() - t0, 1))


def throat(m, t0):
    """the gullet: ringed, sunken and dark, in place of the hanging slabs"""
    S = m.info['throat_sheet']; n, k = S.shape[:2]; from scipy import ndimage as ND; u, v = np.meshgrid(np.linspace(0, n - 1, 260), np.linspace(0, k - 1, 90), indexing='ij'); V = np.stack([ND.map_coordinates(S[..., a], [u, v], order=3, mode='nearest') for a in range(3)], -1); x, vv = np.linspace(-1, 1, 260)[:, None], np.linspace(0, 1, 90)[None]; du, dv = np.gradient(V, axis=0), np.gradient(V, axis=1); N = R.units(np.cross(du, dv)); fw = HD.Hd(0, -1, 0); N *= np.sign((N @ fw).mean()); P = V.reshape(-1, 3); w = R.fbm(P, 9, 2, 65).reshape(260, 90); ring = np.abs(np.sin(vv * 17 + 2.2 * w)) ** .6; pl = np.abs(np.sin(x * 26 + 3 * w)); V = V + N * ((.018 * ring + .009 * pl * R.step(1, .75, vv)) * np.clip(np.sin(np.pi * vv), 0, 1) ** .5 + .006 * R.noise(P, 40, 66).reshape(260, 90) - .020 * np.sin(np.pi * vv) * (1 - x * x))[..., None]; i = (np.arange(259)[:, None] * 90 + np.arange(89)[None]).ravel(); F = np.stack([i, i + 1, i + 91, i + 90], 1); np.savez(f'{ROOT}/work/throat.npz', V=V.reshape(-1, 3).astype(np.float32), Q=F, deep=(np.sin(np.pi * vv) * (1 - .5 * x * x)).ravel().astype(np.float32)); print('throat', round(time.time() - t0, 1))


if __name__ == '__main__':
    t0 = time.time(); m = original()
    for w in sys.argv[1:] or ('skull', 'gums', 'throat'): dict(skull=skull, gums=gums, throat=throat)[w](m, t0)

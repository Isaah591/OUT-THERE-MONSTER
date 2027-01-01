"""ASTRA R08, third round: the surface.  Large plates that follow the body, each with its own flat face, age and seam; rust that lifts in layers where water and wounds have got at it, quiet iron where they have not; muscle with cords and fibres.
    python f_skin.py body|head      -> work/skin_NAME.npz (V, Q, N and per-point values for the colours)"""
import os, pickle, sys, time
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
W = ROOT + '/work/'
n3 = lambda V, f, s: np.stack([R.noise(V, f, s + i) for i in range(3)], -1)
hsh = lambda a, k=0: np.modf(np.abs(np.sin(np.asarray(a, float) * 127.1 + k * 311.7)) * 43758.5453)[0]


def seeds(P, N, rad, rg):
    """points spread so that no two are nearer than the local plate size"""
    i = rg.permutation(len(P))[:30000]; p, n, r = P[i], N[i], rad[i]; T = cKDTree(p); ok = np.ones(len(i), bool); o = []
    for k in range(len(i)):
        if not ok[k]: continue
        o.append(i[k]); j = np.array(T.query_ball_point(p[k], r[k])); ok[j[(n[j] @ n[k]) > .35]] = False
    return np.array(o)


def plates(V, N, g, rad, rg):
    """every point's plate, its neighbour across the nearest seam and the distance to that seam"""
    S = seeds(V, N, rad, rg); w = V + .034 * n3(V, 5, 40) + .012 * n3(V, 16, 43) + .0045 * n3(V, 48, 46); E = lambda P, n, a: np.c_[P - .30 * (P * a).sum(1)[:, None] * a * 0, n * .11]; A, B = E(V[S], N[S], g[S]), E(w, N, g); T = cKDTree(A); d, i = T.query(B, 2, workers=-1); q = np.linalg.norm(A[i[:, 1]] - A[i[:, 0]], axis=1); return S, i[:, 0], i[:, 1], (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.maximum(q, 1e-4))


def fibres(V, N, c, g, k=1.):
    """relief of bare muscle: cords, fibres on the cords, a few burst blisters; c: a near point of the strand, g: its direction"""
    q = V - c; a = (q * g).sum(1)[:, None]; w = q - .95 * a * g + .006 * n3(V, 14, 60); b1 = 1 - 2 * np.abs(R.noise(w, 52, 61)); b2 = 1 - 2 * np.abs(R.noise(w, 125, 62)); b3 = R.noise(w, 300, 63); return k * (.0046 * b1 + .0024 * b2 + .0007 * b3 + .0030 * R.step(.55, .85, R.noise(V, 30, 64))), np.clip(.5 + .5 * b1, 0, 1) * np.clip(.6 + .4 * b2, 0, 1)


def run(name):
    t0 = time.time(); z = np.load(f'{W}form_{name}.npz'); V, Q, d, r, fl, g = (z[k] for k in ('V', 'Q', 'd', 'r', 'fl', 'grain')); I = pickle.load(open(W + 'info.pkl', 'rb')); head = name == 'head'; k = .62 if head else 1.; rg = np.random.default_rng(6 if head else 5); M = R.smoother(len(V), Q); sh = np.clip(1 - np.maximum(fl, r < .012), 0, 1).astype(np.float32); sh = (M @ sh)[:, None]; V = (V + sh * (R.smooth(V, M, 7) - V)).astype(np.float32); N0 = R.normals(V, Q); N = N0.copy()
    for _ in range(7): N = R.units(M @ N).astype(np.float32)
    raw = ((r < .006) & (r < d + .004)).astype(np.float32); fl = np.maximum(fl, raw); deep = R.step(-.005 * k, -.011 * k, d) * (1 - raw); no = z['noplate'] if 'noplate' in z else np.zeros(len(V), np.float32)
    for _ in range(2): fl = M @ fl
    out = (1 - np.clip(np.maximum(fl, deep), 0, 1)) * (1 - no); hard = out > .5; soft = V[(~hard) & (no < .5)][::3]; rim = np.full(len(V), .3); rim[hard] = np.minimum(cKDTree(soft).query(V[hard], distance_upper_bound=.3, workers=-1)[0], .3); print('masks', round(time.time() - t0, 1), flush=True)
    low = R.step(.36, .18, V[:, 2]) if not head else np.zeros(len(V)); limb = R.step(.38, .48, np.abs(V[:, 0] - .0)) if not head else np.zeros(len(V)); legs = R.step(1.34, 1.24, V[:, 2]) * (1 - limb) if not head else 0
    rad = np.full(len(V), .150) if head else .350 - .075 * limb - .100 * np.maximum(legs, 0) - .095 * low; g = R.units(g - (g * N).sum(1)[:, None] * N); S, a, b, se = plates(V, N, g, rad, rg); n = len(S); se = np.where(hard, se, .2); age, lev = rg.random(n), rg.normal(0, 1, n); print(name, 'plates', n, round(time.time() - t0, 1), flush=True)
    # every plate has a face of its own
    wg = hard * np.clip(se / .02, 0, 1) + 1e-6; cnt = np.bincount(a, wg, n); C = np.stack([np.bincount(a, wg * V[:, i], n) for i in range(3)], 1) / cnt[:, None]; Nn = R.units(np.stack([np.bincount(a, wg * N[:, i], n) for i in range(3)], 1)); tilt = R.units(Nn + rg.normal(0, .030, (n, 3))); q = ((C[a] - V) * tilt[a]).sum(1) / np.maximum((N * tilt[a]).sum(1), .55); flat = .62 * np.clip(q, -.007 * k, .013 * k) * R.step(.35, .75, (N * tilt[a]).sum(1)); H = flat + .0022 * k * lev[a]
    # seams: cracked open, one plate over the other, or rusted together
    key = np.minimum(a, b) * 4099 + np.maximum(a, b); ty = hsh(key, 1); up = (hsh(a, 2) > hsh(b, 2)); nz, n2, n4 = R.noise(V, 24, 70), R.noise(V, 60, 71), R.noise(V, 9, 72); sj = np.maximum(se + .0045 * k * nz - .010 * k * R.step(.35, .85, R.noise(V, 31, 73)), 0); crack = (ty < .30); lap = (ty >= .30) & (ty < .80)
    w = (.0030 + .0030 * np.clip(n4, -1, 1)) * k; gr = np.exp(-(sj / np.maximum(w, .0010)) ** 2) * R.step(-.15, .25, n4); H = H - np.where(crack, .0105 * k * gr, 0) + np.where(lap & up, .0080 * k * np.clip(1 - se / (.085 * k), 0, 1) * R.step(0, .0022, sj), 0) - np.where(lap & ~up, .0050 * k * np.exp(-(se / (.007 * k)) ** 2), 0) + np.where(~crack & ~lap, .0030 * k * np.exp(-(se / (.010 * k)) ** 2) * (.4 + nz), 0)
    # rust that lifts off in layers
    rt = np.full(len(V), 9.)
    for q in [q for q in I['rods'] if (q['host'] == 'skull') == head]: e = V - q['base']; rt = np.minimum(rt, np.where((N @ q['dir']) > -.2, np.linalg.norm(e - np.outer(e @ q['dir'], q['dir']), axis=1) / q['r'] + 4 * np.maximum(np.abs(e @ q['dir']) - .08, 0) / q['r'], 9))
    Mx = np.clip(.10 + .62 * R.fbm(V, 2.6 / k, 3, 75) + .62 * np.exp(-rim / (.050 * k)) + .30 * np.exp(-se / (.020 * k)) + .40 * R.step(5, 1.5, rt) + .22 * low + .24 * (age[a] - .5), 0, 1); cs = V[rg.permutation(np.flatnonzero(hard))[:int(hard.sum() * 1.1e-5 / (.016 * k) ** 2)]]; ci = cKDTree(cs).query(V + .004 * n3(V, 60, 84), workers=-1)[1]; nf = .5 + .40 * R.fbm(V, 7.5 / k, 3, 76, .5) + .13 * (rg.random(len(cs))[ci] - .5) + .03 * R.noise(V, 75, 77); edge = np.full(len(V), .05); gone = np.zeros(len(V))
    for j, th in enumerate((.10, .27, .44, .60)): x = Mx * 1.05 - th - nf * .62 + .16; e = x / 7.5 * k; gone += R.step(-.0011, .0011, e); edge = np.minimum(edge, np.abs(e) + .0004)
    lip = np.exp(-(edge / .0016) ** 2) * R.step(-.2, .5, R.noise(V, 15, 85)); H = H - .0050 * k * gone + .0024 * k * lip; gn = gone / 4; H = H + k * (.0011 * R.fbm(V, 27, 3, 78) - .0052 * R.step(.34, .78, R.noise(V, 62, 79)) * (.25 + .75 * Mx) - .0024 * R.step(.28, .75, R.noise(V, 130, 80)) * (.35 + .65 * gn) + .0026 * R.step(.25, .8, R.fbm(V, 46, 2, 86)) * R.step(.15, .6, Mx) + .0030 * R.fbm(V, 15 / k, 3, 87) * R.step(.1, .6, Mx))
    cell = R.noise(V, 19 / k, 404) + .5 * R.noise(V, 47 / k, 405); hole = R.step(.72, .84, cell - .38 * (1 - np.clip(Mx * 1.5, 0, 1))) * R.step(.006, .016, rim); H = H - .015 * k * hole; edge = np.where((hole > .05) & (hole < .6), .0005, edge)
    # torn rims: some curl out, some have slumped; round the rods they always stand up
    cu = np.clip(R.step(-.05, .55, R.noise(V, 7.5, 81)) + R.step(4.2, 2.2, rt), 0, 1); H = H + k * np.exp(-rim / (.020 * k)) * (.0135 * cu - .0040 * (1 - cu)) * np.clip(.75 + .6 * nz, 0, 1.4); edge = np.minimum(edge, np.where(hard, rim * .6, .05)); H = H * out
    # muscle
    c0, g0 = np.zeros_like(V), np.tile(np.float32((0, 0, 1)), (len(V), 1)); f = np.flatnonzero(fl > .02); ws = [q for q in I['wounds'] if (q['part'] in I['headparts']) == head] + ([I['rent']] if I.get('rent') and not head else []); wc = np.array([q['c'] for q in ws]); dw = np.linalg.norm(V[f][:, None] - wc[None], axis=2) / np.array([max(q['L'], q['W']) for q in ws]); j = dw.argmin(1); wa = np.array([q['a'] for q in ws]); use = dw.min(1) < 1.35; c0[f] = np.where(use[:, None], wc[j], 0.); dirs = R.units(rg.normal(0, 1, (60, 3))); dirs[:, 2] = np.abs(dirs[:, 2]); g0[f] = np.where(use[:, None], wa[j], dirs[np.abs(g[f] @ dirs.T).argmax(1)])
    if 'raw' in I and I['raw'] and not head:
        m = np.flatnonzero(raw > .5); A = np.concatenate([P[:-1] for P, _ in I['raw']]); B = np.concatenate([P[1:] for P, _ in I['raw']]); num = np.concatenate([np.full(len(P) - 1, i) for i, (P, _) in enumerate(I['raw'])]); ln = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))][:-1] for P, _ in I['raw']]); dd, jj = cKDTree((A + B) / 2).query(V[m], 4, workers=-1); best = np.full(len(m), 9.)
        for c_ in range(4): j_ = jj[:, c_]; e_ = B[j_] - A[j_]; t_ = np.clip(((V[m] - A[j_]) * e_).sum(1) / (e_ * e_).sum(1), 0, 1); p_ = A[j_] + t_[:, None] * e_; x_ = np.linalg.norm(V[m] - p_, axis=1); w_ = (x_ < best) & (x_ < .07); best[w_] = x_[w_]; k_ = m[w_]; c0[k_] = p_[w_] - np.c_[num[j_[w_]] * .37, np.zeros(w_.sum()), (ln[j_] + t_ * np.linalg.norm(e_, axis=1))[w_] * .07]; g0[k_] = 0
    fh, cord = fibres(V, N, c0.astype(np.float32), g0.astype(np.float32), .8 if head else 1.); H = H + np.clip(fl, 0, 1) * (1 - no) * fh; cord = np.where(fl > .02, cord, 0); H = H + deep * (1 - np.clip(fl, 0, 1)) * (1 - no) * .0016 * R.fbm(V, 40, 3, 83); H = H + .18 * (M @ H - H)
    U = (V + N * H[:, None]).astype(np.float32); U = R.smooth(U, M, 1, .30, -.31).astype(np.float32); o = dict(edge=edge, rim=rim, seam=np.where(crack | lap, se, .2), crack=np.where(crack, gr, 0), tone=age[a], gone=gn, wet=Mx, flesh=np.clip(fl, 0, 1) * (1 - no), raw=raw, deep=deep, cord=cord, rod=rt, hole=hole, H=H, no=no)
    N2 = R.normals(U, Q); col = np.array([.17, .11, .08]) + (.10 * age[a])[:, None] * np.array([1, .6, .4]); e = np.exp(-edge / .003)[:, None]; col = col * (1 - e) + e * np.array([.45, .19, .06]); q = o['flesh'][:, None]; col = col * (1 - q) + q * (np.array([.10, .012, .012]) + cord[:, None] * np.array([.16, .03, .02])); q = (deep * (1 - o['flesh']))[:, None]; col = col * (1 - .7 * q); col = col * (1 - .8 * (o['crack'][:, None]))
    np.savez(f'{W}skin_{name}.npz', V=U, Q=Q, N=N2, base=V, col=col.astype(np.float32), **{x: np.asarray(y, np.float32) for x, y in o.items()}); print('skin', name, 'raised', round(float(H.max()), 4), 'sunk', round(float(H.min()), 4), 'flesh share', round(float((o['flesh'] > .5).mean()), 3), round(time.time() - t0, 1))


if __name__ == '__main__': sys.path.append(f'{os.path.dirname(ROOT)}/experimental_02/src'); run(sys.argv[1])

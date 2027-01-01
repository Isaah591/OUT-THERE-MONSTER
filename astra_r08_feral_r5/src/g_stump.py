"""ASTRA R08, feral rework, fifth round: what one sees in the cut of the short arm, finer than the body's own mesh: meat hacked through bundle by bundle, two crushed bones broken off level with it, splinters of bone and iron driven into it, severed vessels, rags.  Its back lies hidden inside the arm.
    python g_stump.py [STEP]      -> work/form_stump.npz   (then g_skin.py stump)"""
import os, sys
import numpy as np
from scipy import ndimage as ND
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_plan as G  # noqa: E402
from g_form import chain, near, say  # noqa: E402


def turn(a, b, c): ca, sa, cb, sb, cc, sc = *(f(v) for v in (a,) for f in (np.cos, np.sin)), *(f(v) for v in (b,) for f in (np.cos, np.sin)), *(f(v) for v in (c,) for f in (np.cos, np.sin)); return np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]) @ np.array([[cc, 0, sc], [0, 1, 0], [-sc, 0, cc]])


def grow(h):
    q = G.STUMP; c, ax, fc, x, y = (q[k] for k in ('c', 'axis', 'face', 'x', 'y')); g = R.Grid(c - .20, c + .20, h, .08); X = g.pts(g.box(c - 1, c + 1)); v = X - c.astype(np.float32); pl, u, w, al = (v @ np.float32(e) for e in (fc, x, y, ax)); k_ = -(x @ fc) / (ax @ fc), -(y @ fc) / (ax @ fc)
    on = lambda a, b, o=0.: c + a * x + b * y + ax * (a * k_[0] + b * k_[1]) + fc * o                    # a place in the plane of the cut, o above it
    new = lambda: R.Grid(g.lo, c + .20, h, .08); sec = np.stack([u, w, 0 * u], -1); M, Bn, I = new(), new(), new(); lines = []
    # the blow did not go through evenly: a step across the meat, a deep notch, the rest torn
    wave = .012 * R.fbm(sec, 11, 2, 301) - .034 * np.exp(-((u * .82 + w * .57 - .020) / .0085) ** 2) * R.step(-.02, .05, w * .82 - u * .57 + .03) + np.where(u * .35 + w * .94 > .012 + .008 * R.noise(sec, 30, 306), .011, 0.)
    bristle = .0042 * R.noise(sec, 105, 302) + .0032 * np.abs(R.noise(sec, 190, 303)) + .0022 * R.noise(X, 260, 304)            # single fibres, each torn at its own height
    for m in G.M:                                                                 # the arm's own masses, so that the meat fills the sleeve as the arm did
        if min(np.linalg.norm(np.asarray(m['P'], float) - c, axis=1)) < .45 and m['P'][0][0] > .3: sl, D = chain(g, np.asarray(m['P'], float), np.asarray(m['R'], float), m=.05); M.D[sl] = R.smin(M.D[sl], D, .026)
    arm = M.D + .0015 + .004 * R.fbm(X, 20, 2, 300) + .0018 * np.abs(R.noise(sec, 90, 299)); d1, d2, own = np.full(g.n, 9., np.float32), np.full(g.n, 9., np.float32), np.zeros(g.n, np.int16); sw = sec + .007 * np.stack([R.noise(sec, 28, 310 + j) for j in range(3)], -1); cen = []
    for i, (a, d, r, o) in enumerate(q['mus']): a = np.radians(a); k = d * np.cos(a), d * np.sin(a); cen.append(k); e = np.hypot(sw[..., 0] - k[0], sw[..., 1] - k[1]) - r; n_ = e < d1; d2 = np.where(n_, d1, np.minimum(d2, e)); own = np.where(n_, i, own); d1 = np.where(n_, e, d1); p = on(*k); lines.append(np.array([p - ax * .12, p + ax * .05]))
    gap = np.clip(1 - (d2 - d1) / .009, 0, 1); rg = np.random.default_rng(40); tl = rg.normal(0, .20, (len(cen), 2)); cen = np.array(cen); hgt = np.array([m[3] for m in q['mus']])[own] + tl[own, 0] * (u - cen[own, 0]) + tl[own, 1] * (w - cen[own, 1]) - .014 * gap ** 1.5; M.D = np.maximum(arm + .005 * gap ** 2, pl - (hgt + wave + bristle)).astype(np.float32)
    # bones: a thick wall round rotten marrow, crushed: the edge broken in teeth of different height, one side gone, split down its length; all of it level with the meat
    for i, b in enumerate(q['bones']):
        p = on(*b['at']); e = R.unit(ax + b['lean'][0] * x + b['lean'][1] * y); bx = R.unit(np.cross(y, e) * np.cos(b['rot']) + np.cross(e, np.cross(y, e)) * np.sin(b['rot'])); by = np.cross(e, bx); z = X - p.astype(np.float32); s_, t_ = (z @ np.float32(bx)) / b['r'][0], (z @ np.float32(by)) / b['r'][1]; rr = np.sqrt(s_ ** 2 + t_ ** 2); an = np.arctan2(t_, s_); m = min(b['r']); ring = np.stack([np.cos(an), np.sin(an), 0 * an], -1)
        edge = b['out'] + .0050 * R.noise(ring, 1.6, 340 + i) + .0130 * (.55 - np.abs(R.noise(ring, 2.1, 342 + i)) * 1.6) + .0018 * R.noise(ring, 7.5, 344 + i)          # long splinters, not crumbs
        for a_, dp, wd in b['gone']: edge -= dp * np.clip(1.25 - np.abs(np.angle(np.exp(1j * (an - a_)))) / wd, 0, 1)
        D = np.maximum((rr * (1 + .09 * R.noise(ring, 1.5, 346 + i)) - 1) * m + .0012 * np.abs(R.noise(ring, 9., 347 + i)), pl - edge); D = np.maximum(D, -(np.maximum((rr - b['wall'] - .06 * R.noise(ring, 4, 348 + i)) * m, -(pl - b['marrow'] - .006 * R.noise(X, 75, 350 + i) - .002 * R.noise(X, 170, 352 + i)))))
        for a_, wd in b['split']: D = np.maximum(D, np.minimum(.0022 * wd - np.abs(np.angle(np.exp(1j * (an - a_ - .12 * R.noise(X, 40, 354 + i))))) * rr * m, pl + .045))
        Bn.D[:] = np.minimum(Bn.D, np.maximum(D, -al - .13)); M.D[:] = np.maximum(M.D, np.where(rr < 2.2, pl - (b['out'] - b['bare'] + .85 * (rr - 1) * m + bristle), -9.))          # the meat has drawn back from the bone
    # splinters: angular bits of the bones, driven in at every angle
    for i, (a, d, o, L, t) in enumerate(q['chips']):
        a = np.radians(a); p = on(d * np.cos(a), d * np.sin(a), o).astype(np.float32); s = g.box(p - L, p + L); rg = np.random.default_rng(500 + i); T = turn(*rg.uniform(0, 6.28, 3)).T * 1.; N = np.array([[1, .25, 0], [-1, .1, .2], [.15, 1, .2], [-.3, -1, 0], [.1, .2, 1], [0, -.3, -1], [.9, .7, .3], [-.8, .6, -.4]]) + rg.normal(0, .18, (8, 3)); N = R.units(N) @ T; off = np.array([.5, .42, t, t, t * .7, t * .7, .36, .34]) * L * rg.uniform(.8, 1.1, 8); D = np.max((X[s] - p) @ N.T.astype(np.float32) - off.astype(np.float32), -1) + .0007 * R.noise(X[s], 200, 520 + i); Bn.D[s] = np.minimum(Bn.D[s], D)
    # scraps of his iron, torn off the sleeve and pressed into the meat
    for i, (a, d, o, L, B, tilt) in enumerate(q['scraps']):
        a = np.radians(a); ou = np.cos(a) * x + np.sin(a) * y; p = on(d * np.cos(a), d * np.sin(a), o); n = R.unit(ou * np.cos(tilt) + fc * np.sin(tilt)); lx = R.unit(ax - (ax @ n) * n); ly = np.cross(n, lx); s = g.box(p - .07, p + .07); z = X[s] - p.astype(np.float32); a1, b1, n1 = z @ np.float32(lx), z @ np.float32(ly), z @ np.float32(n); n1 = n1 - 5.5 * a1 ** 2 + 4. * b1 ** 2; a1, b1 = a1 + .006 * R.noise(X[s], 45, 360 + i) + .003 * R.noise(X[s], 120, 361 + i), b1 + .006 * R.noise(X[s], 45, 362 + i) + .003 * R.noise(X[s], 120, 363 + i); e = np.maximum(np.abs(a1) - L / 2, np.abs(b1) - B / 2 * (1.1 - .9 * (a1 / L + .5))); I.D[s] = np.minimum(I.D[s], np.maximum(np.abs(n1) - .0032 - .0008 * R.noise(X[s], 70, 364 + i), e))
    # vessels, cut through: short hollow ends
    V_ = new()
    for i, (a, d, r, o) in enumerate(q['vessels']):
        a = np.radians(a); p = on(d * np.cos(a), d * np.sin(a), o); rg = np.random.default_rng(80 + i); e = R.unit(ax + .5 * rg.normal(0, .6, 3)); s, D = chain(g, np.array([p - ax * .05, p - e * .012, p + e * .008]), np.array([r, r, r * 1.12]), n=12, m=.02); z = X[s] - p.astype(np.float32); hh = z @ np.float32(e); D = np.maximum(D, hh - .004 - .003 * R.noise(X[s], 150, 370 + i)); rd = np.linalg.norm(z - hh[..., None] * np.float32(e), axis=-1); D = np.maximum(D, -np.maximum(rd - r * .52, -hh - .012)); V_.D[s] = np.minimum(V_.D[s], D)
    # rags: torn sheets of muscle and its skin, hanging where the last of the arm tore instead of being cut; broad and thin, never round
    Rg = new()
    for i, (a, d, L, B, lean) in enumerate(q['rags']):
        a = np.radians(a); ou = np.cos(a) * x + np.sin(a) * y; p = on(d * np.cos(a), d * np.sin(a), -.012); t = np.linspace(0, 1, 7); rg = np.random.default_rng(90 + i); C = np.array([p - ax * .03 + (ax * .030 * min(1, 2.2 * k) * (1 - .25 * k) + np.array([lean * k, .010 * np.sin(4 * k + i), -L * k ** 1.25])) for k in t]); s, D0 = chain(g, C, np.full(7, .002), n=40, m=.05); z = X[s]; cd, _, cs, cc, ct = near(z.reshape(-1, 3), [R.spline(C, 30)]); ln = np.linalg.norm(np.diff(R.spline(C, 30), axis=0), axis=1).sum(); f = (cs / ln).reshape(z.shape[:3]); e = z - cc.reshape(z.shape).astype(np.float32); ct = ct.reshape(z.shape); side = R.units(np.cross(ct, ou)); nn = np.cross(side, ct); b1, n1 = (e * side).sum(-1), (e * nn).sum(-1); b1 = b1 + .008 * R.noise(z, 34, 380 + i); wd = B / 2 * np.clip(1.25 - f, .0, 1) ** .5 * (1 + .30 * R.noise(np.stack([f * 7, b1 * 30, 0 * f], -1), 1., 390 + i))
        D = np.maximum(np.abs(n1 - .004 * np.sin(b1 * 130 + i)) - .0042 * (1 - .45 * f) - .0010 * R.noise(z, 120, 385 + i), np.abs(b1) - wd); D = np.maximum(D, (f - .97) * ln - .016 * R.noise(np.stack([b1 * 75, 0 * f, 0 * f], -1), 1., 398 + i)); Rg.D[s] = np.minimum(Rg.D[s], np.where(np.abs(e).max(-1) < .049, D, .08))
    F = R.smin(M.D, np.minimum(V_.D, Rg.D), .003); F = np.maximum(F, -al - .13); D = np.minimum(np.minimum(F, I.D), Bn.D).astype(np.float32); say('stump grid', g.n, 'arm', round(float(M.D.min()), 3))
    V, Q = R.nets(D, g.lo, h); V, Q, pcs = R.largest(V, Q, .5); at = lambda A: ND.map_coordinates(A, ((V - g.lo) / h).T, order=1, mode='nearest'); dI, dF, dB = at(I.D), at(F), at(Bn.D); mat = np.argmin(np.stack([dI, dF, dB]), 0).astype(np.int8); dist, mi, ms, mc, mt = near(V, lines); P = at(pl)
    deep = np.full(len(V), 0., np.float32)
    for b in q['bones']: z = V - on(*b['at']); e = R.unit(ax + b['lean'][0] * x + b['lean'][1] * y); r_ = np.linalg.norm(z - (z @ e)[:, None] * e, axis=1); deep = np.maximum(deep, R.step(.84, .62, r_ / min(b['r'])) * R.step(.004, -.016, P))
    clot = np.clip(.15 + 1.1 * R.fbm(V, 22, 3, 400) + .7 * R.step(.0, -.02, P) + .5 * R.noise(V, 70, 401), 0, 1); np.savez(W + 'form_stump.npz', V=V.astype(np.float32), Q=Q, mat=mat, td=np.zeros(len(V), np.float32), plate=np.zeros(len(V), np.int32), edge=np.full(len(V), .02, np.float32), mus=mi.astype(np.int32), along=ms.astype(np.float32), c=mc.astype(np.float32), g=mt.astype(np.float32), dark=deep * .62, clot=clot.astype(np.float32)); say('stump', len(V), 'pieces', pcs, [int((mat == i).sum()) for i in range(3)])


if __name__ == '__main__': grow(float(sys.argv[1]) if len(sys.argv) > 1 else .0021)

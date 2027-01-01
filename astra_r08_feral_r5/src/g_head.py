"""ASTRA R08, feral rework, fifth round: head C put in order.  Hull -> the bare half of the skull -> muscles -> few large slabs of iron -> a socket round every tooth; one closed surface, built straight and wrung at the end.
    python g_head.py C [STEP]      -> work/form_head_C.npz, work/info_head_C.pkl
Head space in real metres: u to his left, v forward, w up, zero between the eyes."""
import os, pickle, sys
import numpy as np
from scipy import ndimage as ND
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_form as F  # noqa: E402
import heads as HD  # noqa: E402
from g_form import say  # noqa: E402


def axes(a):
    """columns: where u, v, w point in the world, for a head turned by yaw, pitch, roll (degrees)"""
    y, p, r = np.radians(a); c, s = np.cos, np.sin; Rz = np.array([[c(y), -s(y), 0], [s(y), c(y), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]]); Ry = np.array([[c(r), 0, s(r)], [0, 1, 0], [-s(r), 0, c(r)]]); return Rz @ Rx @ Ry @ np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1]], float)


class Place:
    """from head space to the world and back"""
    def __init__(s, S): s.o = np.array(S['at'], float); s.k = S.get('scale', 1.); s.A = axes(S['turn']) * s.k
    def world(s, p): return s.o + np.atleast_2d(p) @ s.A.T
    def local(s, p): return (np.atleast_2d(p) - s.o) @ s.A / s.k ** 2


def poly2(P, V):
    """signed distance to a flat polygon (inside negative)"""
    d = np.full(len(P), 9., np.float32); ins = np.zeros(len(P), bool)
    for i in range(len(V)):
        a, b = V[i], V[(i + 1) % len(V)]; e = b - a; w = P - a; t = np.clip((w @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(w - t[:, None] * e, axis=1)); c = (a[1] > P[:, 1]) != (b[1] > P[:, 1]); ins ^= c & (P[:, 0] < (b[0] - a[0]) * (P[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(ins, -d, d)


def slab(g, B, q, i):
    """one broken slab of iron: an outline laid on the skull, as thick as armour, flatter than what it covers, tilted or lifted where the head has pushed it off"""
    P = np.array(q['P'], float); p, nn = F.snap(P, B, g.lo, g.h); p = P if q.get('loose') else p; c = p.mean(0); n = R.unit(nn.mean(0)) if q.get('n') is None else R.unit(np.array(q['n'], float)); x = R.unit(np.cross((0, 0, 1.) if abs(n[2]) < .8 else (0, 1., 0), n)); y = np.cross(n, x); pol = np.stack([(p - c) @ x, (p - c) @ y], 1); m = .07; sl = g.box(p.min(0) - m, p.max(0) + m); X = g.pts(sl); sh = X.shape[:3]; X = X.reshape(-1, 3); e = X - c.astype(np.float32); a = np.stack([e @ x, e @ y], 1).astype(np.float32); rg = np.random.default_rng(100 + i); j = q.get('jag', 1.)
    w = a + j * .0100 * np.stack([R.fbm(X, 13, 2, 400 + 3 * i), R.fbm(X, 13, 2, 401 + 3 * i)], 1) + j * .0060 * np.stack([R.noise(X, 42, 402 + i), R.noise(X, 42, 430 + i)], 1) + j * .0026 * np.stack([R.noise(X, 105, 403 + i), R.noise(X, 105, 431 + i)], 1); d2 = poly2(w, pol); pl = (e @ n).astype(np.float32); f = B[sl].ravel(); fl = q.get('flat', .45); mid = np.median((p - c) @ n); s = f * (1 - fl) + np.clip(pl - mid, -.05, .05) * fl; t = q.get('tilt'); off = q.get('off', .012) + (np.clip(a @ np.array([np.dot(t, x), np.dot(t, y)], np.float32), -.03, .07) if t is not None else 0) + .0035 * R.noise(X, 9, 450 + i); th = q.get('th', .013) * .62 + .0022 * R.noise(X, 22, 460 + i); pe = q.get('peel', 0.); off = off + pe * np.exp(-np.clip(-d2, 0, 1) / .022) * np.clip(.5 + .9 * R.noise(X, 11, 455 + i), 0, 1.3); z = np.abs(s - off) - th
    D = np.maximum(z, d2); r = .0022; k = np.maximum(z + r, 0) ** 2 + np.maximum(d2 + r, 0) ** 2; D = np.where((z > -r) & (d2 > -r), np.sqrt(k) - r, D)          # worn edges
    for _ in range(q.get('holes', 0)): hc = p[rg.integers(len(p))] * .55 + c * .45 + rg.normal(0, .015, 3); D = np.maximum(D, rg.uniform(.008, .018) * (1 + .5 * R.noise(X, 60, 470 + i)) - np.linalg.norm(X - hc, axis=1))
    D = np.where(np.abs(pl - mid) > .16, .1, D); return sl, np.minimum(D, .1).reshape(sh).astype(np.float32), d2.reshape(sh)


def strand(g, q, rg):
    """a strand of muscle or sinew: thick where it holds on, thin where it is stretched"""
    P, r = np.array([x[:3] for x in q], float), np.array([x[3] for x in q], float); return F.chain(g, P, r, n=max(14, 7 * len(P)), m=.05)


def grow(name, step):
    S = HD.design(name); pl = Place(S); rg = np.random.default_rng(S.get('seed', 6)); h = step; lo, hi = np.array((-.36, -.56, -.74)), np.array((.36, .36, .36)); g = R.Grid(lo, hi, h, .10); n = g.n; new = lambda: (lambda q: (setattr(q, 'n', n), setattr(q, 'D', np.full(n, .10, np.float32)), q)[2])(R.Grid(lo, hi, h, .10)); X = g.pts(g.box(lo, hi)); say('head grid', n)
    up, jw = new(), new()                                                          # the smooth masses of skull and jaw
    for q in S['hull']: up.add(strand(g, q['P'], rg), q.get('k', .035))
    for q in S['jaw']: jw.add(strand(g, q['P'], rg), q.get('k', .030))
    B = np.minimum(up.D, jw.D); say('hull')
    # cavities: sockets, nose, mouth; each an uneven hollow
    cut = np.full(n, -1., np.float32); dark = np.full(n, .1, np.float32); icut = np.full(n, -1., np.float32)
    for i, q in enumerate(S['cuts']):
        c, r, A = np.array(q['c'], float), np.array(q['r'], float), axes(q.get('turn', (0, 0, 0))); sl = g.box(c - r.max() - .05, c + r.max() + .05); Y = X[sl] - c.astype(np.float32); Y = Y @ (A @ np.diag([1, -1, 1])).astype(np.float32); e = np.linalg.norm(Y / r.astype(np.float32), axis=-1); d = (e - 1) * r.min() + q.get('rough', .006) * R.fbm(X[sl], 24, 2, 500 + i); cut[sl] = np.maximum(cut[sl], -d); icut[sl] = np.maximum(icut[sl], -(d + q.get('iron', .0)))
        if q.get('dark', True): dark[sl] = np.minimum(dark[sl], d + q.get('dk', .004))
    # bare bone
    bn = new()
    for q in S['bone']: bn.add(strand(g, q['P'], rg), q.get('k', .012))
    for t in S['teeth']:
        d = R.unit(t['d']); a = t['p'] + d * .006; bare = t['ang'] > 0 and t['row'] == 'row'
        if bare: bn.add(F.chain(g, np.array([a - d * .060, a - d * .020, a - d * (0 if bare else .016)]), np.array([t['r'] * .78, t['r'] * (1.16 if bare else .9), t['r'] * (1.20 if bare else .9)]), n=8, m=.05), .008 if bare else .002)          # the root stands out under the bone, the socket has a rim
    for i, q in enumerate(S['bare']):
        c, r = np.array(q['c'], np.float32), np.array(q['r'], np.float32); sl = g.box(c - r - .04, c + r + .04); e = (np.linalg.norm((X[sl] - c) / r, axis=-1) - 1) * r.min() + .010 * R.fbm(X[sl], 16, 2, 900 + i) + .004 * R.noise(X[sl], 60, 920 + i); bn.D[sl] = np.minimum(bn.D[sl], np.maximum((jw.D if q['on'] == 'jaw' else up.D)[sl] - .0025, e))
    nb = np.flatnonzero((np.abs(bn.D) < .03).ravel()); Y = X.reshape(-1, 3)[nb]; bn.D.ravel()[nb] += (.0016 * R.fbm(Y, 20, 2, 31) + .0012 * R.noise(Y, 80, 32) + .0045 * np.clip(R.noise(Y, 62, 33) - .42, 0, 1)).astype(np.float32); bn.D = np.maximum(bn.D, cut + .001)
    for i, c in enumerate(S['splits']):
        L, _ = F.snap(R.spline(np.array(c, float), 24), B, lo, h); sl = g.box(L.min(0) - .04, L.max(0) + .04); Y = X[sl].reshape(-1, 3); Y = Y + .008 * np.stack([R.fbm(Y, 26, 2, 180 + k) for k in range(3)], -1); cd, _, cs, _, _ = F.near(Y, [L]); ln = np.linalg.norm(np.diff(L, axis=0), axis=1).sum(); w = (.0062 * np.clip(np.minimum(cs, ln - cs) / .04, .1, 1) - cd).reshape(bn.D[sl].shape); bn.D[sl] = np.maximum(bn.D[sl], np.minimum(w, bn.D[sl] + .012))
    say('bone')
    # flesh: the hull itself, muscles over it, gums
    mus, gum, thr = new(), new(), new(); cords = []
    for q in S['mus']: mus.add(strand(g, q['P'], rg), q.get('k', .004)); cords.append(np.array([x[:3] for x in q['P']], float))
    for q in S['throat']: thr.add(strand(g, q['P'], rg), q.get('k', .012))
    for t in S['teeth']: d = R.unit(t['d']); k_ = (rg.uniform(.004, .012) if t['ang'] > 0 and t['row'] == 'row' else rg.uniform(.001, .006)) + .12 * t['r']; gum.add(F.chain(g, np.array([t['p'] - d * .016, t['p'] + d * k_]), np.array([t['r'] + .0030, t['r'] + .0006]), n=6, m=.05), .004)
    for q in S['gum']: gum.add(strand(g, q['P'], rg), q.get('k', .012))
    gum.D += (.0020 * R.fbm(X * np.float32((1, 1, .35)), 40, 3, 73) + .0016 * np.abs(R.noise(X * np.float32((1, 1, .2)), 74, 74)) - .0004).astype(np.float32); thr.D += .0045 * np.abs(R.noise(X * np.float32((1, 1, .3)), 34, 75)) + .0018 * R.noise(X * np.float32((1, 1, .3)), 60, 76)
    Ff = np.maximum(B + .004 + .003 * R.fbm(X, 18, 2, 77), cut); Ff = R.smin(Ff, mus.D, .006); Ff = np.maximum(Ff, icut * 0 + cut - .0); Ff = R.smin(Ff, np.minimum(gum.D, thr.D), .004); rings = new(); [rings.add(strand(g, q['P'], rg), .005) for q in S['rings']]; cords += [np.array([x[:3] for x in q['P']], float) for q in S['rings']]; Ff = R.smin(Ff, rings.D, .006); q = S['lid']; c, r, f_ = np.array(q['c'], float), q['r'], R.unit(np.array(q['look'], float)); sl = g.box(c - .085, c + .085); Y = X[sl] - c.astype(np.float32); ro = np.linalg.norm(Y, axis=-1); e1 = R.unit(np.cross(f_, (0, 0, 1.))); e2 = np.cross(e1, f_); ha, hb, sl_ = q['open']; a_, b_ = np.arctan2(Y @ np.float32(e1), Y @ np.float32(f_)), np.arcsin(np.clip((Y @ np.float32(e2)) / np.maximum(ro, 1e-4), -1, 1)); a1, b1 = a_ * np.cos(sl_) + b_ * np.sin(sl_), -a_ * np.sin(sl_) + b_ * np.cos(sl_)
    op = (np.abs(b1 + .05 * np.sin(a1 * 5)) / hb + np.abs(a1 / ha) ** 1.7 - 1) * hb + .17 * R.noise(Y, 44, 91) + .09 * R.noise(Y, 105, 92) - .22 * np.clip(R.noise(Y * np.float32((1, .2, 1)), 70, 93) - .25, 0, 1); th = .0026 + .012 * np.clip(op, 0, .55); sk = np.maximum(np.abs(ro - r - th * .8 - .0012 - .0022 * R.fbm(Y, 46, 2, 94)) - th, -op * r); sk = np.where((Y @ np.float32(f_)) > -.01, sk, .1); lid = new(); lid.D[sl] = sk
    solid = np.minimum(bn.D, Ff); o0 = lo + h * np.array([q_.start for q_ in sl]); val = lambda A, p, o_=lo: ND.map_coordinates(A, ((np.atleast_2d(p) - o_) / h).T, order=1, mode='nearest')
    for th, k_ in S['strings']:                                                      # each string: from just outside the edge of the tear straight to the nearest bone in its direction, and into it
        u = np.cos(th) * e1 + np.sin(th) * e2; a = np.arange(.30, 1.40, .02); arc = c + (r + .005) * (np.cos(a)[:, None] * f_ + np.sin(a)[:, None] * u); in_ = arc[np.argmax(val(op, arc, o0) > (.08 if k_ < 1.08 else -.12))]; s_ = np.arange(.010, .120, .0015); best = None
        for ph in (.10, 0, -.10, -.20, -.32, -.45, -.60, -.80, -1.0):          # the front edge of the socket first, so that the string spans the gap
            ray = in_ + s_[:, None] * (np.cos(ph) * u + np.sin(ph) * f_); hit = np.flatnonzero(val(solid, ray) < -.005)
            if best is None and len(hit) and s_[hit[0]] < (.085 if ph > -.5 else .12): best = (s_[hit[0]], ray[hit[0]])
        assert best, 'a string finds no bone'; out = best[1]; mid = (in_ + out) / 2 - .002 * f_; p_ = [(*out, .0092 * k_), (*mid, .0046 * k_), (*in_, .0064 * k_)]; lid.add(strand(g, p_, rg), .006); cords.append(np.array([x[:3] for x in p_], float)); say('string', round(float(np.degrees(th))), 'length mm', round(1000 * float(np.linalg.norm(out - in_)) * pl.k), 'depth of its end in the bone mm', round(-1000 * float(val(solid, out)[0]) * pl.k, 1))
    lid.D = np.maximum(lid.D, np.minimum(1, cut * 0 - 1)); ball = new(); ball.D[sl] = ro - r - .0006; lid.D = np.where((ball.D < 0), .02, lid.D); Ff = R.smin(Ff, lid.D, .007); say('flesh')
    # iron
    I = np.full(n, .10, np.float32); own = np.full(n, -1, np.int16); edge = np.full(n, .2, np.float32)
    for i, q in enumerate(S['iron']):
        sl, d, d2 = slab(g, jw.D if q.get('on') == 'jaw' else up.D if q.get('on') == 'up' else B, q, i); d = np.maximum(d, icut[sl] - (1 if q.get('whole') else 0)); w = d < I[sl]; I[sl] = np.where(w, d, I[sl]); own[sl] = np.where(w, i, own[sl]); edge[sl] = np.where(w, -d2, edge[sl])
    wide = ND.gaussian_filter(I, .010 / h); proud = np.clip(wide - I, 0, .02); I = I + proud * np.clip(.40 + .9 * R.fbm(X, 18, 2, 63) + .5 * R.noise(X, 50, 64), 0, 1.2) * .8
    for i, c in enumerate(S['cracks']):                                              # thin, forked, deep
        L, _ = F.snap(R.spline(np.array(c, float), 24), B, lo, h); sl = g.box(L.min(0) - .05, L.max(0) + .05); Y = X[sl].reshape(-1, 3); Y = Y + .009 * np.stack([R.fbm(Y, 24, 2, 80 + k) for k in range(3)], -1); cd, _, cs, _, _ = F.near(Y, [L]); ln = np.linalg.norm(np.diff(L, axis=0), axis=1).sum(); w = .0042 * np.clip(np.minimum(cs, ln - cs) / .03, .1, 1) - cd; I[sl] = np.maximum(I[sl], np.minimum(w, .012 - np.abs(I[sl])).reshape(I[sl].shape) * 1. if False else np.maximum(I[sl], np.minimum(w.reshape(I[sl].shape), I[sl] + .016)))
    say('iron'); D = np.minimum(np.minimum(Ff, I), bn.D).astype(np.float32)
    for _ in range(2): thin = (ND.uniform_filter((D < 0).astype(np.float32), 9) < .05) & (D < h); D[thin] = np.maximum(D[thin], .5 * h)
    V, Q = R.nets(D, lo, h); V, Q, pcs = R.largest(V, Q, .004); say('skin', len(V), 'pieces', pcs); at = lambda A, p=V, o=1: ND.map_coordinates(A, ((p - lo) / h).T, order=o, mode='nearest'); dI, dF, dB, dG, dT = at(I), at(Ff), at(bn.D), at(gum.D), at(thr.D); mat = np.argmin(np.stack([dI, dF, dB]), 0).astype(np.int8); soft = np.flatnonzero(mat == 1); iron = np.flatnonzero(mat == 0); td = np.full(len(V), -.02, np.float32); td[iron] = cKDTree(V[soft]).query(V[iron], workers=-1)[0]
    lines = [R.spline(c, 10) for c in cords]; dist, mi, ms, mc, mt = F.near(V, lines); Vw = HD.wring(V); cw = HD.wring(mc); tw = R.units(HD.wring(mc + .01 * mt) - cw); inner = R.step(.010, -.004, dT) * (dT < np.minimum(dG, dI) + .004)
    run = np.min([F.near(V + .006 * np.stack([R.noise(V, 40, 96 + k) for k in range(3)], -1), [R.spline(np.array(d, float), 16)])[0] for d in S['drips']], 0) + .004 * R.noise(V, 90, 99)
    np.savez(f'{W}form_head_{name}.npz', V=pl.world(Vw).astype(np.float32), Q=Q, mat=mat, fs=at(B).astype(np.float32), td=td, tn=np.zeros(len(V), np.int16), plate=np.maximum(at(own.astype(np.float32), V, 0), 0).astype(np.int32), edge=np.clip(at(edge), 0, .2).astype(np.float32), top=np.zeros(len(V), np.float32), mus=mi.astype(np.int32), along=ms.astype(np.float32), c=pl.world(cw).astype(np.float32), g=(tw @ pl.A.T / pl.k).astype(np.float32), dI=dI, dF=dF, dB=dB, gum=dG, wall=dT, uvw=V.astype(np.float32), lid=at(lid.D).astype(np.float32), dark=np.maximum.reduce([R.step(.006, -.014, at(dark)), .97 * inner, .80 * R.step(.0125, .0015, run) * (mat != 1), .95 * R.step(S['hollow']['r'], .6 * S['hollow']['r'], np.linalg.norm(V - np.float32(S['hollow']['c']), axis=1)) * (mat == 1)]).astype(np.float32))
    eyes = [dict(c=pl.world(e['c'])[0], r=e['r'] * pl.k, look=pl.A / pl.k @ R.unit(np.array(e['look'], float)), kind=e['kind']) for e in S['eyes']]
    T = [dict(t, p=HD.wring(t['p'])[0], d=HD.along(t['p'], t['d']), bd=HD.along(t['p'], t['bd'])) for t in S['teeth']]; pickle.dump(dict(tears=[], eyes=eyes, h=h, teeth=T, rods=S['rods'], place=(pl.o, pl.A)), open(f'{W}info_head_{name}.pkl', 'wb')); say('head', name, 'size', np.ptp(pl.world(Vw), axis=0).round(3), [int((mat == i).sum()) for i in range(3)])


if __name__ == '__main__': grow(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .006)

"""ASTRA R08, feral rework, fifth round: the teeth and eyes of a head design; every tooth has grown wrong in its own way.      python g_teeth.py NAME      -> work/teeth_NAME.npz, work/eyes_NAME.npz"""
import os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
T_, R_ = np.array([0, .05, .12, .25, .40, .56, .71, .84, .94, 1.]), np.array([.96, 1.02, 1.00, .94, .83, .675, .485, .295, .130, .0])      # the original's dagger outline, a little fuller at the gum and drawn finer at the point


def facets(rg, hard):
    """the cross section of one tooth: a splinter with flat sides and blunt edges instead of a round cone; hard 0 (round) .. 1 (all edges)"""
    m = int(rg.integers(4, 7)); an = (np.arange(m) + rg.uniform(-.28, .28, m)) * 2 * np.pi / m; ap = rg.uniform(.80, 1., m)
    def f(A):
        q = np.full(np.shape(A), 9.)
        for a, p in zip(an, ap): c = np.cos(A - a); q = np.where(c > .05, np.minimum(q, p / np.maximum(c, .05)), q)
        return (1 - hard) + hard * np.minimum(q, 1.30)
    m_ = f(np.linspace(0, 6.283, 90)).mean(); return lambda A: f(A) / m_


def shape(t, n=60):
    """the axis and thickness of a tooth and of whatever grows out of it, in its own directions (along, bend, across): a list of (path, widths, flatness, blunt).
    plain | sabre (curved all the way) | hooked | blade (flat, broad) | needle | snapped (broken through) | slab (short, broad, ragged) | kinked (broke once and grew on at an angle) | cork (screwed round itself) | knot (swollen in rings) | curl (turned back on itself) | fork (splits in two) | fused (two grown together, parting)"""
    L, r, bend, kind = t['L'] + .014, t['r'], t['bend'], t['kind']; rg = np.random.default_rng(1000 + 7 * t['no']); u = np.linspace(0, 1, n); sg = np.sign(bend) or 1; w = np.interp(u * (.60 if kind == 'snapped' else .42 if kind == 'slab' else 1), T_, R_); w = np.convolve(np.r_[w[0], w, w[-1]], [.25, .5, .25], 'valid'); fl = rg.uniform(.78, .95); x, b, k = u * L, bend * u ** 2, rg.normal(0, .010) * L * np.sin(u * 3.1) + rg.normal(0, .010) * L * np.sin(u * 6.2)
    if kind == 'hooked': b = b + .10 * L * R.step(.50, 1., u) ** 2 * sg
    if kind == 'sabre': b = b + .10 * L * sg * u ** 2
    if kind == 'blade': fl = .50; w = w * (1 + .035 * np.sin(u * 17 + 1) * (1 - u))
    if kind == 'needle': w = np.interp(u, [0, .06, .3, .7, 1], [1.25, 1.15, .95, .62, 0]); k = k + .030 * L * np.sin(u * rg.uniform(4, 7) + rg.uniform(0, 6)) * u; b = b + .022 * L * np.sin(u * rg.uniform(5, 8)) * u
    if kind == 'slab': fl = .46; w = w * (1 + .07 * np.sin(u * 9 + rg.uniform(0, 6)))
    if kind == 'kinked':                                                          # the break healed in a lump, and the rest went its own way
        s, ph, q = rg.uniform(.40, .52), np.radians(rg.uniform(26, 40)), rg.uniform(-.9, .9); m = np.maximum(u - s, 0) * L; x = x - m * (1 - np.cos(ph)); b = b + m * np.sin(ph) * np.cos(q) * sg; k = k + m * np.sin(ph) * np.sin(q); w = w * (1 + .30 * np.exp(-((u - s) / .045) ** 2)) * np.where(u > s, .90, 1)
    if kind == 'cork': a = u * rg.uniform(7.5, 9.5) * rg.choice((-1, 1)); am = .038 * L * np.minimum(u / .15, 1) * (1 - .5 * u); b = b + am * (np.cos(a) - 1); k = k + am * np.sin(a)
    if kind == 'knot': w = w * (1 + sum(z * np.exp(-((u - c) / .050) ** 2) for z, c in zip(rg.uniform(.10, .20, 3), (.20, .42, .63)))) * .94; k = k + .030 * L * np.sin(u * 6.6 + .3)
    if kind == 'curl': th = np.radians(rg.uniform(125, 155)) * u ** 1.5; x, b = np.r_[0, np.cumsum(np.cos(th[:-1]))] * L / (n - 1), sg * np.r_[0, np.cumsum(np.sin(th[:-1]))] * L / (n - 1)
    P = np.stack([x, b, k], 1); w = r * np.maximum(w, .02); o = [(P, w, fl, kind in ('snapped', 'slab'))]
    if kind == 'fork':                                                            # from one trunk two points, unequal, spread like a split branch
        s = int(.40 * n); m = np.maximum(u - u[s], 0) * L; d = rg.uniform(.34, .46); o[0][0][:, 2] += m * .20; o[0][1][:] *= 1 + .16 * np.exp(-((u - u[s]) / .07) ** 2); v = np.linspace(0, 1, n); ln = (1 - u[s]) * L * .74; o.append((P[s - 4] + np.stack([v * ln, .10 * ln * v * sg, -(d * ln * v) - .10 * ln * v ** 2], 1), w[s] * .80 * np.maximum(np.interp(v, T_, R_), .02), .9, False))
    if kind == 'fused': v = np.linspace(0, 1, n); ln = L * .66; o.append((np.stack([v * ln, -.15 * r * np.ones(n) + .10 * ln * v ** 2 * sg, -r * 1.12 - .20 * ln * np.maximum(v - .45, 0) ** 1.3 * 2], 1), .74 * r * np.maximum(np.interp(v, T_, R_), .02), .85, False))
    return o


def frame(t): d = R.unit(t['d']); b = np.asarray(t['bd'], float); b = R.unit(b - (b @ d) * d); return np.stack([d, b, np.cross(d, b)])


def tooth(t, rg, sides=30):
    """the surfaces of one tooth, in head space: growth rings, edges, splits; the broken ones end in a slanting, splintered face with a hollow core"""
    M = frame(t); p0 = t['p'] - M[0] * .014; out = []
    for j, (P, w, fl, blunt) in enumerate(shape(t)):
        P = p0 + P @ M; n = len(P); hard = {'needle': .35, 'plain': .62, 'sabre': .66}.get(t['kind'], .85); fc, ph, tw = facets(rg, hard), rg.uniform(0, 6.28), rg.uniform(-.6, .6) + (7.5 if t['kind'] == 'cork' else 0); v = np.linspace(0, 1, n); w = w * (1 + .026 * np.sin(v * rg.uniform(22, 38) + ph) * (1 - v)); sd = int(rg.integers(900))
        V, Q, tt, aa = R.sweep(P, w, sides, hint=M[2] if fl < .6 else M[1], rad=lambda T, A: fc(A + tw * T) * (1 + .020 * np.sin(11 * (A + tw * T) + ph)) * np.sqrt(np.cos(A) ** 2 + (fl * np.sin(A)) ** 2) / np.sqrt(.5 + .5 * fl ** 2)); C = P[np.minimum((tt * (n - 1)).round().astype(int), n - 1)]; o = R.units(V - C + 1e-9); ww = np.interp(tt, v, w)
        V = V + o * (ww * (.075 * R.fbm(V, 42, 3, sd) - .16 * np.clip(R.noise(V, 55, sd + 5) - .45, 0, 1) * np.minimum(1, tt * 4)))[:, None]          # worn, nicked along the edges
        if blunt: e = R.step(.74, 1., tt); sl = np.cos(aa - ph) * .9 + .6 * np.cos(3 * aa + ph) + .45 * np.cos(7 * aa + 1); V = V + M[0] * (e * t['r'] * (.75 if t['kind'] == 'slab' else .55) * np.where(tt < 1, sl, 0))[:, None]; V[-1] -= M[0] * t['r'] * .8
        if t['kind'] in ('chipped', 'blade', 'knot'):
            for _ in range(rg.integers(1, 4)): s, a = rg.uniform(.25, .72), rg.uniform(0, 6.28); dent = np.exp(-((tt - s) / .035) ** 2) * np.clip(np.cos(aa - a), 0, 1) ** 4; V = V - o * (dent * ww * .42)[:, None]
        out.append((V, Q, tt, P))
    return out


def teeth(name):
    """every tooth of the design"""
    I = pickle.load(open(f'{W}info_head_{name}.pkl', 'rb')); o, A_ = I['place']; wo = lambda p: o + np.atleast_2d(p) @ A_.T; B = R.Bag(); rec = []; k = np.linalg.norm(A_[0])
    for i, t in enumerate(I['teeth']):
        rg = np.random.default_rng(5000 + 11 * t['no']); tone = {'needle': .24, 'stray': .34}.get(t['row'], .50) + (.10 if t['row'] == 'needle' else .30) * rg.normal(); S = tooth(t, rg)
        for j, (V, Q, tt, P) in enumerate(S): B.add(wo(V), Q, t=(.18 + .82 * tt if j and t['kind'] == 'fork' else tt) * (.8 if t['kind'] in ('snapped', 'slab') else 1), tone=tone, id=i)
        P = S[0][3]; rec.append(dict(root=wo(t['p'])[0], tip=wo(P[-1])[0], L=t['L'] * k, r=t['r'] * k, row=t['jaw'], place=t['row'], kind=t['kind'], lean=float(np.degrees(np.arccos(np.clip(abs(R.unit(P[-1] - P[0])[2]), 0, 1))))))
    V, Q, a = B.get(); np.savez(f'{W}teeth_{name}.npz', V=V, Q=Q, mat=np.full(len(V), 3, np.int8), **a); pickle.dump(rec, open(f'{W}teeth_{name}.pkl', 'wb')); l = np.array([x['L'] for x in rec]); print('teeth', len(rec), 'length middle', np.median(l).round(3), 'longest', l.max().round(3))


def eyes(name):
    """the ball itself: not round any more, dented and a little collapsed; only what shows through the tear matters.  ex, ey: place on it, seen along its look (-1 .. 1)"""
    B = R.Bag()
    for i, e in enumerate(pickle.load(open(f'{W}info_head_{name}.pkl', 'rb'))['eyes']):
        a, b = np.meshgrid(np.linspace(0, np.pi, 90), np.arange(120) * 2 * np.pi / 120, indexing='ij'); z = e['look']; x = R.unit(np.cross(z, (0, 0, 1))); y = np.cross(x, z); P = (np.sin(a) * np.cos(b))[..., None] * x + (np.sin(a) * np.sin(b))[..., None] * y + np.cos(a)[..., None] * z; d = P.reshape(-1, 3); rr = e['r'] * (1 - .030 + .030 * R.noise(d, 1.6, 77) - .05 * np.clip(R.noise(d, 2.6, 78) - .2, 0, 1)); V = np.asarray(e['c']) + rr[:, None] * d; k = np.arange(120); r = np.arange(89)[:, None] * 120; Q = np.stack([r + k, r + 120 + k, r + 120 + (k + 1) % 120, r + (k + 1) % 120], -1).reshape(-1, 4); B.add(V, Q, ang=a.ravel(), ex=(np.sin(a) * np.cos(b)).ravel(), ey=(np.sin(a) * np.sin(b)).ravel(), id=0)
    V, Q, a = B.get(); a['pol'] = np.stack([a.pop('ex'), a.pop('ey'), 0 * a['id']], 1); np.savez(f'{W}eyes_{name}.npz', V=V, Q=Q, mat=np.full(len(V), 5, np.int8), **a)


if __name__ == '__main__': teeth(sys.argv[1]); eyes(sys.argv[1])

"""ASTRA R08, feral rework, fourth round: the teeth and eyes of a head design.      python g_teeth.py NAME      -> work/teeth_NAME.npz, work/eyes_NAME.npz"""
import os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
T_, R_ = np.array([0, .05, .12, .25, .40, .56, .71, .84, .94, 1.]), np.array([.96, 1.02, 1.00, .94, .83, .675, .485, .295, .130, .0])      # the original's dagger outline, a little fuller at the gum and drawn finer at the point


def tooth(root, d, L, r, rg, bend, bd, kind):
    """a dagger of a tooth: thick at the gum, slightly flattened, bent its own way, with growth lines, a worn or chipped edge; kind: plain | chipped | hooked | twisted | sabre (curved all the way) | blade (flat and broad) | snapped (broken off) | twin (a second point grows out of its side)"""
    n, sides = 40, 20; t = np.linspace(0, 1, n); d = R.unit(d); bd = R.unit(bd - (bd @ d) * d); k2 = np.cross(d, bd); wob = rg.normal(0, .006, 2) * L + (np.array([0, .032 * L * rg.choice((-1, 1))]) if kind == 'twisted' else 0); hook = .085 * L * R.step(.55, 1., t) ** 2 * (np.sign(bend) or 1) if kind == 'hooked' else .10 * L * np.sign(bend) * t ** 2 if kind == 'sabre' else 0; P = root + np.outer(t * L, d) + np.outer(bend * t ** 2 + hook, bd) + np.outer(wob[0] * np.sin(t * 3.1) + wob[1] * np.sin(t * 6.2), k2)
    w = np.interp(t * (.60 if kind == 'snapped' else 1), T_, R_); w = np.convolve(np.r_[w[0], w, w[-1]], [.25, .5, .25], 'valid'); w = r * np.maximum(w, .02) * (1 + .030 * np.sin(t * rg.uniform(20, 34) + rg.uniform(0, 6)) * (1 - t)); ph, tw = rg.uniform(0, 6.28), rg.uniform(-.5, .5) * (3 if kind == 'twisted' else 1); fl, rd = (.56 if kind == 'blade' else rg.uniform(.80, .95)), rg.uniform(.02, .05)
    V, Q, tt, aa = R.sweep(P, w, sides, hint=k2 if kind == 'blade' else bd, rad=lambda T, A: (1 + rd * np.cos(3 * (A + tw * T) + ph) + .018 * np.sin(9 * A + 5 * T + ph)) * np.sqrt(np.cos(A + tw * T) ** 2 + (fl * np.sin(A + tw * T)) ** 2) / np.sqrt(.5 + .5 * fl ** 2)); C = P[np.minimum((tt * (n - 1)).round().astype(int), n - 1)]; o = R.units(V - C + 1e-9); V = V + o * (r * .05 * R.fbm(V, 42, 3, int(rg.integers(900))) * (1 - .6 * tt))[:, None]
    if kind == 'snapped':                                                          # broken straight through: a slanting, splintered end with a hollow core
        e = R.step(.80, 1., tt); sl = np.cos(aa - ph) * .9 + .55 * np.cos(3 * aa + ph) + .35 * np.cos(7 * aa); V = V + d * (e * r * .55 * np.where(tt < 1, sl, 0))[:, None]; V[-1] -= d * r * .8
    if kind == 'chipped':                                                          # a flake broken from one edge near the point: the tooth keeps its length
        for _ in range(rg.integers(1, 3)): s, a = rg.uniform(.30, .66), rg.uniform(0, 6.28); dent = np.exp(-((tt - s) / .040) ** 2) * np.clip(np.cos(aa - a), 0, 1) ** 4; V = V - o * (dent * np.interp(tt, t, w) * .40)[:, None]
    return V, Q, tt, P


def teeth(name):
    """every tooth of a design, each one with its own bend, twist and damage"""
    I = pickle.load(open(f'{W}info_head_{name}.pkl', 'rb')); o, A_ = I['place']; wo = lambda p: o + np.atleast_2d(p) @ A_.T; rg = np.random.default_rng(21); B = R.Bag(); rec = []; kinds = np.array(['plain'] * 7 + ['chipped'] * 5 + ['hooked'] * 4 + ['twisted'] * 4)
    for i, t in enumerate(I['teeth']):
        kind = t.get('kind') or rg.choice(kinds); d = R.unit(t['d']); tone = .50 + .30 * rg.normal(); V, Q, tt, P = tooth(t['p'] - d * .014, d, t['L'] + .014, t['r'], rg, t['bend'], t['bd'], kind)
        B.add(wo(V), Q, t=tt * (.8 if kind == 'snapped' else 1), tone=tone, id=i)
        if kind == 'twin': k_ = int(len(P) * .34); e = R.unit(d + .42 * R.unit(np.cross(d, t['bd']))); v, q, t2, _ = tooth(P[k_] - e * .010, e, t['L'] * .36, t['r'] * .50, rg, .004, t['bd'], 'plain'); B.add(wo(v), q, t=.35 + .65 * t2, tone=tone, id=i)
        rec.append(dict(root=wo(t['p'])[0], tip=wo(P[-1])[0], L=t['L'] * np.linalg.norm(A_[0]), r=t['r'] * np.linalg.norm(A_[0]), row=t['jaw'], kind=str(kind)))
    V, Q, a = B.get(); np.savez(f'{W}teeth_{name}.npz', V=V, Q=Q, mat=np.full(len(V), 3, np.int8), **a); pickle.dump(rec, open(f'{W}teeth_{name}.pkl', 'wb')); l = np.array([x['L'] for x in rec]); print('teeth', len(rec), 'length middle', np.median(l).round(3), 'longest', l.max().round(3))


def eyes(name):
    B = R.Bag()
    for i, e in enumerate(pickle.load(open(f'{W}info_head_{name}.pkl', 'rb'))['eyes']):
        a, b = np.meshgrid(np.linspace(0, np.pi, 40), np.arange(48) * 2 * np.pi / 48, indexing='ij'); z = e['look']; x = R.unit(np.cross(z, (0, 0, 1))); y = np.cross(x, z); P = (np.sin(a) * np.cos(b))[..., None] * x + (np.sin(a) * np.sin(b))[..., None] * y + np.cos(a)[..., None] * z; V = np.asarray(e['c']) + e['r'] * P.reshape(-1, 3); k = np.arange(48); r = np.arange(39)[:, None] * 48; Q = np.stack([r + k, r + 48 + k, r + 48 + (k + 1) % 48, r + (k + 1) % 48], -1).reshape(-1, 4); B.add(V, Q, ang=a.ravel() / e['iris'], px=np.cos(b).ravel(), py=np.sin(b).ravel(), id=e['kind'])
    V, Q, a = B.get(); a['pol'] = np.stack([a.pop('px'), a.pop('py'), a['id']], 1); np.savez(f'{W}eyes_{name}.npz', V=V, Q=Q, mat=np.full(len(V), 5, np.int8), **a)


if __name__ == '__main__': teeth(sys.argv[1]); eyes(sys.argv[1])

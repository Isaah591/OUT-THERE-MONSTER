"""ASTRA R08, feral rework, second round: his own 67 teeth, every one in its place from the game, each one now a tooth of its own; and the eyes.      python g_teeth.py      -> work/teeth.npz, work/eyes.npz"""
import os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_head as H  # noqa: E402
T_, R_ = np.array([0, .05, .12, .25, .40, .56, .71, .84, .94, 1.]), np.array([.96, 1.02, 1.00, .94, .83, .675, .485, .295, .130, .0])      # the original's dagger outline, a little fuller at the gum and drawn finer at the point


def tooth(root, d, L, r, rg, bend, bd, kind):
    """a dagger of a tooth: thick at the gum, slightly flattened, bent its own way, with growth lines, a worn or chipped edge; kind: plain | chipped | hooked | twisted"""
    n, sides = 40, 20; t = np.linspace(0, 1, n); d = R.unit(d); bd = R.unit(bd - (bd @ d) * d); k2 = np.cross(d, bd); wob = rg.normal(0, .006, 2) * L; hook = .050 * L * R.step(.62, 1., t) ** 2 if kind == 'hooked' else 0; P = root + np.outer(t * L, d) + np.outer(bend * t ** 2 + hook, bd) + np.outer(wob[0] * np.sin(t * 3.1) + wob[1] * np.sin(t * 6.2), k2)
    w = np.interp(t, T_, R_); w = np.convolve(np.r_[w[0], w, w[-1]], [.25, .5, .25], 'valid'); w = r * np.maximum(w, .02) * (1 + .030 * np.sin(t * rg.uniform(20, 34) + rg.uniform(0, 6)) * (1 - t)); ph, tw = rg.uniform(0, 6.28), rg.uniform(-.5, .5) * (3 if kind == 'twisted' else 1); fl, rd = rg.uniform(.78, .95), rg.uniform(.02, .055)
    V, Q, tt, aa = R.sweep(P, w, sides, hint=bd, rad=lambda T, A: (1 + rd * np.cos(3 * (A + tw * T) + ph) + .018 * np.sin(9 * A + 5 * T + ph)) * np.sqrt(np.cos(A + tw * T) ** 2 + (fl * np.sin(A + tw * T)) ** 2) / np.sqrt(.5 + .5 * fl ** 2)); C = P[np.minimum((tt * (n - 1)).round().astype(int), n - 1)]; o = R.units(V - C + 1e-9); V = V + o * (r * .05 * R.fbm(V, 42, 3, int(rg.integers(900))) * (1 - .6 * tt))[:, None]
    if kind == 'chipped':                                                          # a flake broken from one edge near the point: the tooth keeps its length
        for _ in range(rg.integers(1, 3)): s, a = rg.uniform(.30, .66), rg.uniform(0, 6.28); dent = np.exp(-((tt - s) / .040) ** 2) * np.clip(np.cos(aa - a), 0, 1) ** 4; V = V - o * (dent * np.interp(tt, t, w) * .40)[:, None]
    return V, Q, tt, P


def teeth():
    rg = np.random.default_rng(21); B = R.Bag(); rec = []; kinds = np.array(['plain'] * 10 + ['chipped'] * 4 + ['hooked'] * 3 + ['twisted'] * 3); A = np.array([t['root'] for t in H.O['teeth']])
    for i, t in enumerate(H.O['teeth']):
        front = t['L'] > .22 and t['r'] > .0235; grow = rg.choice((1., 1.02, 1.05, 1.10, 1.18), p=(.30, .25, .20, .15, .10)); kind = rg.choice(kinds); d = R.unit(t['dir'] + rg.normal(0, .045, 3)); L = t['L'] * grow; V, Q, tt, P = tooth(t['root'] - d * .012, d, L + .012, t['r'] * (rg.uniform(.96, 1.08) if front else rg.uniform(.84, .98)), rg, t['bend'] * rg.uniform(.25, 1.05), t['bd'] + rg.normal(0, .25, 3), kind)
        B.add(H.world(V), Q, t=tt, tone=.62 + .20 * rg.normal() - .18 * (not front), id=i); rec.append(dict(root=H.world(t['root'])[0], tip=H.world(P[-1])[0], L=L * H.S_, game=t['L'] * H.S_, r=t['r'] * H.S_, row=t['jaw'], kind=str(kind)))
    V, Q, a = B.get(); np.savez(W + 'teeth.npz', V=V, Q=Q, mat=np.full(len(V), 3, np.int8), **a); pickle.dump(rec, open(W + 'teeth.pkl', 'wb')); l = np.array([x['L'] for x in rec]); print('teeth', len(rec), 'length mean', l.mean().round(3), 'longest', l.max().round(3))


def eyes():
    B = R.Bag()
    for i, e in enumerate(pickle.load(open(W + 'info_head.pkl', 'rb'))['eyes']):
        a, b = np.meshgrid(np.linspace(0, np.pi, 40), np.arange(48) * 2 * np.pi / 48, indexing='ij'); z = e['look']; x = R.unit(np.cross(z, (0, 0, 1))); y = np.cross(x, z); P = (np.sin(a) * np.cos(b))[..., None] * x + (np.sin(a) * np.sin(b))[..., None] * y + np.cos(a)[..., None] * z; V = np.asarray(e['c']) + e['r'] * P.reshape(-1, 3); k = np.arange(48); r = np.arange(39)[:, None] * 48; Q = np.stack([r + k, r + 48 + k, r + 48 + (k + 1) % 48, r + (k + 1) % 48], -1).reshape(-1, 4); B.add(V, Q, ang=a.ravel() / e['iris'], px=np.cos(b).ravel(), py=np.sin(b).ravel(), id=i)
    V, Q, a = B.get(); a['pol'] = np.stack([a.pop('px'), a.pop('py'), a['id']], 1); np.savez(W + 'eyes.npz', V=V, Q=Q, mat=np.full(len(V), 5, np.int8), **a)


if __name__ == '__main__': teeth(); eyes()

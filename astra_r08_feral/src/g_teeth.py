"""ASTRA R08, feral rework: teeth and eyes.      python g_teeth.py      -> work/teeth.npz, work/eyes.npz
Long, crooked, crowded, no two alike; every one at least as long as the game's in its place.  Sizes in head space."""
import os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_head as H  # noqa: E402


def tooth(root, d, L, r, rg, bend, bd, broken=False, n=22, sides=14):
    """one tooth: thick worn root, a crooked shaft with ridges, a drawn-out point"""
    t = np.linspace(0, 1, n); d = R.unit(d); bd = np.asarray(bd, float); bd = R.unit(bd - (bd @ d) * d); k2 = R.unit(np.cross(d, bd)); wob = rg.normal(0, .020, 2) * L; P = root + np.outer(t * L, d) + np.outer(bend * L * t ** 2, bd) + np.outer(wob[0] * np.sin(t * 3.1) + wob[1] * np.sin(t * 6.2), k2); rr = r * (1 - t ** 1.55) ** .80 * (1 + .10 * np.exp(-((t - .05) / .05) ** 2)); rr = np.maximum(rr, .0009)
    if broken: k = int(n * rg.uniform(.50, .70)); P, rr, t = P[:k], rr[:k], t[:k]; rr = rr * np.r_[np.ones(k - 1), .55]
    ph, rd, fl = rg.uniform(0, 6.28), rg.uniform(.03, .08), rg.uniform(.74, .95); V, Q, tt, aa = R.sweep(P, rr, sides, hint=bd, rad=lambda T, A: (1 + rd * np.cos(3 * A + ph + 2 * T) + .03 * np.sin(7 * A + 9 * T)) * (1 - (1 - fl) * np.abs(np.sin(A)))); return V, Q, tt * t[-1], P


def arch(line, n, lo, hi, rg, jit=.25):
    L = R.spline(line, 200); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; u = np.linspace(lo, hi, n) + rg.normal(0, jit * (hi - lo) / n, n); return np.stack([np.interp(u * s[-1], s, L[:, k]) for k in range(3)], 1), u


def teeth():
    rg = np.random.default_rng(77); B = R.Bag(); rec = []; low = pickle.load(open(W + 'info_head.pkl', 'rb'))['lowgum']
    #            line, count, from..to, length range, thickness, which way, row
    up_len = [.24, .30, .22, .34, .27, .385, .25, .36, .23, .400, .29, .24, .37, .22, .32, .26, .21]; lo_len = [.21, .27, .23, .33, .25, .365, .28, .22, .370, .25, .34, .23, .30, .25, .20]
    def row(line, lens, a, b, down, r0, inn, tone, spread, tag):
        p, u = arch(line, len(lens), a, b, rg)
        for i, (q, x, l) in enumerate(zip(p, u, lens)):
            side = np.clip(q[0] / .2, -1.2, 1.2); out = R.unit(np.array([q[0] * 1.0, max(q[1] + .05, .02), 0])); d = np.array([0, 0, -1. if down else 1.]) + out * (spread * rg.uniform(.1, 2.1)) + np.array([rg.normal(0, .21), rg.normal(0, .10), 0]) - np.array([side * (.18 if down else .12), 0, 0]); l = l / H.SC[2] * rg.uniform(.97, 1.08); r = r0 * (.72 + 1.15 * l) * rg.uniform(.88, 1.18); root = q - out * inn + np.array([0, 0, .012 if down else -.012]); bend = rg.uniform(-.08, .24); bd = -out if rg.random() < .7 else rg.normal(0, 1, 3); br = rg.random() < .05; V, Q, t, P = tooth(root, d, l, r, rg, bend, bd, br); B.add(H.world(V), Q, t=t, tone=tone + .25 * rg.normal(), id=len(rec)); rec.append(dict(root=H.world(root)[0], tip=H.world(P[-1])[0], L=float(np.linalg.norm(np.diff(H.world(P), axis=0), axis=1).sum()), r=r, row=tag))
    row(H.LIP + (0, .004, -.016), up_len, .17, .83, True, .0272, .0, .5, .16, 'upper'); row(low + (0, .006, .014), lo_len, .24, .76, False, .0268, .0, .45, .15, 'lower')
    row(H.LIP * (.86, .84, 1) + (0, -.008, -.012), [.21, .26, .22, .28, .21, .27, .23, .29, .21, .25, .22, .26, .20], .20, .80, True, .0175, .012, .0, .03, 'upper inner'); row(low * (.85, .84, 1) + (0, -.01, .012), [.20, .25, .22, .27, .21, .26, .23, .28, .21, .24, .21, .22], .26, .74, False, .0175, .012, .0, .03, 'lower inner')
    # strays: through the chin, out of the lip, sideways at the corners
    for q, d, l, r in (((-.13, .165, -.575), (-.45, .75, .55), .13, .017), ((.085, .205, -.615), (.25, .9, .35), .14, .017), ((.02, .225, -.64), (.05, .85, -.35), .125, .015), ((-.225, .03, -.065), (-.65, .55, -.60), .15, .017), ((.222, .05, -.04), (.60, .60, -.65), .17, .018), ((.232, -.05, -.27), (.75, .55, .35), .13, .016), ((-.05, .262, -.075), (-.25, .7, -.75), .16, .016), ((-.215, .03, -.37), (-.7, .6, .45), .12, .015), ((.050, .250, -.085), (.18, .80, -.55), .12, .014), ((-.150, .150, -.470), (-.10, .30, 1.), .31, .027), ((.168, .185, -.100), (.10, .28, -1.), .36, .029), ((.045, .235, -.560), (.14, .22, 1.), .27, .023)):
        d = np.array(d, float); V, Q, t, P = tooth(np.array(q) - R.unit(d) * .02, d, l / H.SC[2], r * 1.1, rg, rg.uniform(.10, .28), (0, .2, 1 if d[2] > 0 else -1)); B.add(H.world(V), Q, t=t, tone=.4 + .25 * rg.normal(), id=len(rec)); rec.append(dict(root=H.world(np.array(q))[0], tip=H.world(P[-1])[0], L=float(np.linalg.norm(np.diff(H.world(P), axis=0), axis=1).sum()), r=r, row='stray'))
    V, Q, a = B.get(); np.savez(W + 'teeth.npz', V=V, Q=Q, mat=np.full(len(V), 3, np.int8), **a); pickle.dump(rec, open(W + 'teeth.pkl', 'wb')); l = np.array([x['L'] for x in rec]); print('teeth', len(rec), 'length mean', l.mean().round(3), 'longest', l.max().round(3))


def eyes():
    B = R.Bag()
    for i, e in enumerate(pickle.load(open(W + 'info_head.pkl', 'rb'))['eyes']):
        a, b = np.meshgrid(np.linspace(0, np.pi, 40), np.arange(48) * 2 * np.pi / 48, indexing='ij'); z = e['look']; x = R.unit(np.cross(z, (0, 0, 1))); y = np.cross(x, z); P = (np.sin(a) * np.cos(b))[..., None] * x + (np.sin(a) * np.sin(b))[..., None] * y + np.cos(a)[..., None] * z; V = np.asarray(e['c']) + e['r'] * P.reshape(-1, 3); k = np.arange(48); r = np.arange(39)[:, None] * 48; Q = np.stack([r + k, r + 48 + k, r + 48 + (k + 1) % 48, r + (k + 1) % 48], -1).reshape(-1, 4); B.add(H.world(V), Q, ang=a.ravel(), id=i)
    V, Q, a = B.get(); np.savez(W + 'eyes.npz', V=V, Q=Q, mat=np.full(len(V), 5, np.int8), **a)


if __name__ == '__main__': teeth(); eyes()

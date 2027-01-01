"""ASTRA R08, feral rework, sixth round: the relief of the surface at the scale of the mesh (layers of rust, cords of muscle, splits in the bone) and what the colours need to know at every point.
    python g_skin.py body|head_NAME      -> work/skin_NAME.npz"""
import os, pickle, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_form as F  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402


def run(name):
    t0 = time.time(); z = np.load(f'{W}form_{name}.npz'); V, Q, mat = z['V'], z['Q'], z['mat']; head = name.startswith('head'); stump = name == 'stump'; k = .58 if head else .5 if stump else 1.; I = dict(tears=[]) if stump else pickle.load(open(f'{W}info_{name}.pkl', 'rb')); S = R.smoother(len(V), Q); rg = np.random.default_rng(3); w = [(mat == i).astype(np.float32) for i in range(3)]
    for _ in range(2): w = [S @ x for x in w]
    iron, flesh, bone = w; V = R.smooth(V, S, 2, .45, -.46).astype(np.float32); N = R.normals(V, Q)
    for _ in range(3): N = R.units(S @ N).astype(np.float32)
    lap = lambda m: (lambda x: [x := S @ x for _ in range(m)][-1])(V); cav = [((lap(m) - V) * N).sum(1) for m in (3, 14)]                             # > 0 in hollows, < 0 on edges
    g, c = z['g'], z['c']; q = V - c; fib = np.c_[q * 1. + (z['mus'] % 97)[:, None] * np.array([.37, .11, .23]), z['along']]; fc = (fib[:, :3] + .0).astype(np.float32); al = z['along']; X = fc + np.c_[np.zeros(len(V)), np.zeros(len(V)), al * .045] + .004 * np.stack([R.noise(V, 16, 60 + i) for i in range(3)], -1); cord = 1 - 2 * np.abs(R.noise(X, 40 / k, 61)); fine = 1 - 2 * np.abs(R.noise(X, 96 / k, 62)); gum = z['gum'] < .004 if head else z['clot'] if stump else np.zeros(len(V), bool)
    Hf = k * (.0088 * cord + .0036 * fine + .0020 * R.noise(V, 30 / k, 63)); Hf = Hf * np.where(z['wall'] < .006, .25, 1) if head else Hf; Hf = Hf * .45 if stump else np.where(gum, k * (.0030 * R.fbm(V, 60 / k, 2, 64) + .003 * R.step(.3, .8, R.noise(V, 45 / k, 65))), Hf)
    P = V + .008 * k * np.stack([R.noise(V, 30 / k, 70 + i) for i in range(3)], -1); n1, n2 = R.fbm(P, 6.5 / k, 4, 73, .55), R.fbm(P, 17 / k, 3, 74, .55); rnd = rg.random(z['plate'].max() + 2)[z['plate']]; edge = np.minimum(z['edge'], .2); wear = np.exp(-edge / (.030 * k)) + np.exp(-np.maximum(z['td'], 0) / (.05 * k)); M = .5 + .55 * n1 + .22 * n2 + .22 * (rnd - .5) + .16 * np.minimum(wear, 1); ter = sum(R.step(-.018, .018, M - th) for th in (.36, .55, .74, .92)) / 4          # layers that have come away
    Hi = -k * .0075 * ter + k * (.0022 * R.fbm(V, 34 / k, 3, 75) - .0060 * R.step(.52, .80, R.noise(P, 42 / k, 76)) * R.step(.35, .7, M) + .0042 * R.fbm(V, 9 / k, 2, 77)); Hb = k * (.0030 * (1 - 2 * np.abs(R.noise(X * np.float32((1, 1, .4)), 70 / k, 80))) - .0026 * R.step(.35, .75, R.noise(V, 55, 81)))
    Hb = Hb * .4 if stump else Hb; H = iron * Hi + flesh * Hf + bone * Hb; H = H - .25 * (H - S @ H); H = H * np.where(z['way'] > -.010, .12, 1) if 'way' in z.files else H; U = (V + N * H[:, None]).astype(np.float32); U[:, 2] = np.maximum(U[:, 2], .001); TT = I['tears']; td = z['td']; dr = td.copy(); Vu = V if not head else z['uvw']; up = np.array([0, 0, 1.])
    dr = dr * 2.2 if head else dr; wet = cKDTree(V[(mat == 1) & (np.arange(len(V)) % 5 == 0)]) if head else None
    for s, a in () if stump else ((.05, .012), (.11, .028), (.19, .05)): dr = np.minimum(dr, (wet.query(V + up * s * .5, workers=-1)[0] * 2.4 + a) if head else F.tears(Vu + up * s, TT)[0] + a)                                         # blood has run down from every tear
    run_ = R.noise(V, (34 / k, 34 / k, 2.2), 90) * .5 + .5; blood = np.clip(1.15 - dr / (.050 * k), 0, 1) * R.step(.30, .62, run_ + .35 * np.exp(-np.maximum(td, 0) / .02)) * iron
    if not head:                                                                     # the arm that was hacked off: dried blood on the iron round the stump, thinning out up the forearm
        q_ = V - F.G.STUMP['c']; far = np.linalg.norm(q_, axis=1) + .30 * np.clip(-(q_ @ F.G.STUMP['axis']), 0, 1) * (R.noise(V, 30, 92) * .5 + .5); blood = np.maximum(blood, np.clip(1.5 * R.step(.235, .10, far) * (.55 + .6 * R.noise(V, 21, 91)), 0, 1) * iron * (V[:, 0] > .45))
    o = dict(mat=np.stack([flesh, bone, gum * flesh], 1), a1=np.stack([np.clip(M, 0, 1.4), ter, blood], 1), a2=np.stack([np.clip(cav[0] / .0030 / k, -1, 1), np.clip(cav[1] / .012 / k, -1, 1), rnd], 1), fib=np.c_[X[:, :2] + X[:, 2:3] * .31, X[:, 2] + .0], cord=np.clip(.5 + .5 * cord, 0, 1), dark=z['dark'] if 'dark' in z.files else np.zeros(len(V)), dry=R.step(.020, .002, z['lid']) if 'lid' in z.files else np.zeros(len(V)))
    if 'wj' in z.files: o['wj'] = z['wj']
    np.savez(f'{W}skin_{name}.npz', V=U, Q=Q, **{a: np.asarray(b, np.float32) for a, b in o.items()}); print('skin', name, len(V), round(time.time() - t0, 1))


if __name__ == '__main__': run(sys.argv[1])

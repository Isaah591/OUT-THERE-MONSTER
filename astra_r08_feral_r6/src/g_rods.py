"""ASTRA R08, feral rework, sixth round (the body is unchanged since the fifth): the rusted rods, and the straps of sinew that still cross the tears.    python g_rods.py [trim | head NAME]      -> work/rods.npz, work/sinew.npz, work/hrods_NAME.npz"""
import os, pickle, sys
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_plan as G  # noqa: E402


def rod(a, b, r, kind, rg, back, bend):
    u = R.unit(b - a); L = np.linalg.norm(b - a) + back; x = R.unit(np.cross(u, (.3, .2, 1) if abs(u[2]) < .8 else (1, .2, 0))); y = np.cross(u, x); n = max(60, int(L / .004)); t = np.linspace(0, 1, n); s = t * L; o = x * np.cos(rg.uniform(0, 6.3)) + y * np.sin(rg.uniform(0, 6.3)); c = a - u * back + np.outer(s, u) + np.outer(bend * np.clip((s - back * 1.) / (L - back), 0, 1) ** 2, o); S = 28; an = np.arange(S) * 2 * np.pi / S; A, T = np.meshgrid(an, s); pit = R.fbm(np.stack([np.cos(A) * r * 1., np.sin(A) * r * 1., T], -1) + rg.random(3) * 9, 46, 3, 3)
    q = 1 + .10 * pit - .22 * R.step(.45, .8, pit)
    if kind == 'rebar': q = q + .15 * np.clip(np.cos((T / .021 + A / np.pi * .5) * 2 * np.pi), 0, 1) ** 3 * (np.abs(np.sin(A)) > .2) + .10 * (np.abs(np.sin(A)) < .17)
    else: q = q + .09 * np.exp(-((T - back - .55 * (L - back)) / .012) ** 2)
    cut = .5 * r * (np.cos(an * 1 + rg.uniform(0, 6)) + .5 * np.cos(an * 3 + 1)) ; V = c[:, None] + (np.cos(A) * q * r)[..., None] * x + (np.sin(A) * q * r)[..., None] * y; V[-1] += np.outer(cut, u); V[0] -= np.outer(cut, u); V = V.reshape(-1, 3); i = np.arange(n - 1)[:, None] * S; k = np.arange(S); Q = np.stack([i + k, i + (k + 1) % S, i + S + (k + 1) % S, i + S + k], -1).reshape(-1, 4); t_ = np.repeat(s, S); N = len(V); add, qq = [], []
    for e, sg in ((n - 1, 1), (0, -1)):                                          # ends: a pipe is hollow, a bar is cut off
        ring = e * S + k; cen = c[e]; m = N + len(add) * S
        if kind == 'pipe': inn = V[ring] * .62 + cen * .38; dp = inn - sg * u * .05; add += [inn, dp]; qs = [(ring, m + k), (m + k, m + S + k)]; f = np.stack([m + S + k, m + S + (k + 1) % S, m + S + (k + S // 2) % S, m + S + (k + S // 2) % S], 1)[:0]
        else: inn = V[ring] * .5 + cen * .5 + u * sg * rg.normal(0, .003, (S, 1)); add += [inn]; qs = [(ring, m + k)]; f = np.zeros((0, 4), int)
        for p, q_ in qs: z = np.stack([p, np.roll(p, -1), np.roll(q_, -1), q_], 1); qq.append(z if sg > 0 else z[:, ::-1])
        last = (m + S + k) if kind == 'pipe' else m + k; h = S // 2; z = np.stack([last[:h - 1], last[1:h], last[::-1][:h - 1][np.arange(h - 1)], last[::-1][:h - 1]], 1); z = np.array([(last[j], last[j + 1], last[S - 2 - j], last[S - 1 - j]) for j in range(h - 1)]); qq.append(z if sg > 0 else z[:, ::-1])
    V = np.concatenate([V] + add); Q = np.concatenate([Q] + qq); return V, Q, np.concatenate([t_, np.full(len(V) - N, 0.)]) - back


def rods():
    rg = np.random.default_rng(5); B = R.Bag()
    for i, q in enumerate(G.RODS): V, Q, t = rod(q['a'], q['b'], q['r'], q['k'], rg, q.get('back', .10), rg.uniform(.0, .030) if i not in (0, 6) else .012); B.add(V, Q, t=t, id=i)
    V, Q, a = B.get(); np.savez(W + 'rods.npz', V=V.astype(np.float32), Q=Q, mat=np.full(len(V), 4, np.int8), **a); print('rods', len(G.RODS))


def head_rods(name):
    """the rods through the head of a design, given in head space"""
    I = pickle.load(open(f'{W}info_head_{name}.pkl', 'rb')); o, A_ = I['place']; w = lambda p: o + A_ @ np.array(p, float); rg = np.random.default_rng(15); B = R.Bag()
    for i, q in enumerate(I['rods']): V, Q, t = rod(w(q['a']), w(q['b']), q['r'], q['k'], rg, q.get('back', .05), rg.uniform(0, .020)); B.add(V, Q, t=t, id=i)
    V, Q, a = B.get(); np.savez(f'{W}hrods_{name}.npz', V=V.astype(np.float32), Q=Q, mat=np.full(len(V), 4, np.int8), **a); print('head rods', len(I['rods']))


def sinew():
    """straps from torn edge to torn edge, drawn tight; some have snapped"""
    rg = np.random.default_rng(8); B = R.Bag(); z = np.load(W + 'form_body.npz'); I = pickle.load(open(W + 'info_body.pkl', 'rb')); V, td, tn, mat = z['V'], z['td'], z['tn'], z['mat']; n = 0; ALL = None
    for i, q in enumerate(I['tears']):
        if q['n'] == 'rod': continue
        k = np.flatnonzero((tn == i) & (mat == 0) & (np.abs(td - .010) < .012) & (z['fs'] < .05))
        if len(k) < 60: continue
        L = np.linalg.norm(np.diff(q['P'], axis=0), axis=1).sum(); a = R.unit(q['P'][-1] - q['P'][0]); m = int(np.clip(L / .045, 4, 16)); T = cKDTree(V[k]); ALL = ALL or cKDTree(V)
        for _ in range(m):
            p = V[k[rg.integers(len(k))]]; c = np.array([q['P'][np.argmin(np.linalg.norm(q['P'] - p, axis=1))]])[0]; o = 2 * c - p + a * rg.normal(0, .05); d, j = T.query(o)
            if d > .06: continue
            e = V[k[j]]; l = np.linalg.norm(e - p)
            if l < .04: continue
            nn = R.unit(q['N'][np.argmin(np.linalg.norm(q['P'] - p, axis=1))]); t = np.linspace(0, 1, 9)[:, None]; P = p + (e - p) * t - nn * (.012 + .012 * np.sin(np.pi * t)) + rg.normal(0, .010, 3) * np.sin(np.pi * t); r = rg.uniform(.0030, .0085)
            for s in range(rg.integers(1, 4)):
                P2 = P + rg.normal(0, r * 1.5, 3) * (s > 0); r2 = r * (1 if s == 0 else rg.uniform(.3, .6)); cut = rg.random() < .25; P3 = R.spline(P2, 18); P3 = P3[:int(18 * rg.uniform(.35, .6))] if cut else P3; tt = np.linspace(0, 1, len(P3))
                if cut: P3 = P3 + np.outer(tt ** 2, nn * .02 + np.array([0, 0, -.045]))
                v, qd, tv, _a = R.sweep(P3, r2 * ((.75 + .9 * (2 * np.abs(tt - .5)) ** 3) if not cut else 1.3 - .9 * tt), 8, rad=lambda T_, A_: 1 + .15 * np.sin(3 * A_ + 6 * T_)); hold = [ALL.query(x)[0].min() for x in (v[:8], v[-8:])]
                if hold[0] > .003 or not cut and hold[1] > .003: continue                 # only what really hangs on him
                B.add(v, qd, t=tv, id=n); n += 1
    V, Q, a = B.get(); np.savez(W + 'sinew.npz', V=V, Q=Q, mat=np.full(len(V), 1, np.int8), **a); print('straps', n)


def trim():
    """after the relief of the skin is known: drops straps that no longer touch it, and those of the hand that has been cut off"""
    from scipy import sparse as SP
    z = np.load(W + 'sinew.npz'); d = {k: z[k] for k in z.files}; V, Q = d['V'], d['Q']; i = Q[:, :3].ravel(); j = Q[:, 1:].ravel(); n, l = SP.csgraph.connected_components(SP.coo_matrix((np.ones(len(i), np.int8), (i, j)), shape=(len(V),) * 2), directed=False); m = np.full(n, 9.); np.minimum.at(m, l, cKDTree(np.load(W + 'skin_body.npz')['V']).query(V, workers=-1)[0]); c_ = np.stack([np.bincount(l, V[:, k], n) for k in range(3)], 1) / np.bincount(l, minlength=n)[:, None] - G.STUMP['c']; m[(np.linalg.norm(c_, axis=1) < .25) & (c_ @ G.STUMP['face'] > 0)] = 9.          # those that held the hand went with it
    ok = (m < .006)[l]; r = np.cumsum(ok) - 1; d = {k: (r[Q[ok[Q[:, 0]]]] if k == 'Q' else v[ok] if len(v) == len(V) else v) for k, v in d.items()}; np.savez(W + 'sinew.npz', **d); print('straps kept', int((m < .006).sum()), 'of', n)


if __name__ == '__main__': trim() if 'trim' in sys.argv else head_rods(sys.argv[2]) if 'head' in sys.argv else (rods(), sinew())

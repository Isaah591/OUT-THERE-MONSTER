"""ASTRA R08, feral rework, second round: what he strikes and stands with.  No fingers: splintered bones, torn strips of iron and bent bars that have burst out of the ends of his arms; cracked nails on the feet.    python g_claws.py      -> work/claws.npz"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
BAG = R.Bag()


def put(V, Q, t, bone, tone):
    """adds a piece with the values the hide's material needs"""
    n = len(V); one = np.ones(n); BAG.add(V, Q, m0=0 * one, m1=one * bone, m2=0 * one, p0=one * .55 + .3 * tone, p1=one * .35, p2=np.clip(1 - t * 2.2, 0, 1) * .75, q0=.55 * np.clip(1 - t * 3, 0, 1), q1=.5 * np.clip(1 - t * 3, 0, 1), q2=one * tone, t=t)


def line(P, n, kink):
    """a path that bends at its breaks"""
    P = np.array(P, float); a = R.spline(P, n); s = np.linspace(0, len(P) - 1, n); i = np.minimum(s.astype(int), len(P) - 2); f = (s - i)[:, None]; return a * (1 - kink) + (P[i] * (1 - f) + P[i + 1] * f) * kink


def shard(P, r, seed, flat=.62, tip=.0015, snapped=False):
    """a long splinter of bone: uneven edges all the way, a step where a piece has broken off, drawn out to a point"""
    rg = np.random.default_rng(seed); n = 70; C = line(P, n, .55); t = np.linspace(0, 1, n); w = r * (1 + .12 * np.sin(t * 5 + seed)) * (1 - t ** 1.7) ** .9; s = rg.uniform(.42, .62); w = w * (1 - .22 * R.step(s, s + .035, t)) + tip
    if snapped: k = int(n * .74); C, t, w = C[:k], t[:k], w[:k]
    m = rg.integers(5, 7); an = np.sort((np.arange(m) + rg.uniform(-.25, .25, m)) * 2 * np.pi / m); ap = rg.uniform(.78, 1., m); tw = rg.uniform(-.7, .7)

    def rad(T, A):
        q = 9.; A = A + tw * T
        for a, p in zip(an, ap): c = np.cos(A - a); q = np.where(c > .05, np.minimum(q, p / np.maximum(c, .05)), q)
        return np.minimum(q, 1.35) * np.sqrt(np.cos(A) ** 2 + (flat * np.sin(A)) ** 2)
    V, Q, tt, aa = R.sweep(C, w, 40, hint=(0, 0, 1), rad=rad); d = R.units(V - C[np.minimum((tt * (len(C) - 1)).round().astype(int), len(C) - 1)]); V = V + d * (r * .16 * R.fbm(V, 30, 3, seed) - r * .24 * R.step(.35, .7, R.noise(V, (26, 26, 26), seed + 1)))[:, None] * np.clip(1.15 - tt, 0, 1)[:, None]; put(V, Q, tt * t[-1], 1, rg.random())


def rib(P, r, nn, seed, flat=.52, cut=.10):
    """a broken rib or blade: a clean curve, flat, worn, the end snapped off on the slant"""
    rg = np.random.default_rng(seed); n = 60; C = R.spline(np.array(P, float), n); t = np.linspace(0, 1, n); w = np.interp(t, np.linspace(0, 1, len(r)), r) * (1 + .10 * np.sin(t * 7 + seed)); w = np.maximum(w, r[0] * .30 * (t < .97) + .004); V, Q, tt, aa = R.sweep(C, w, 28, hint=nn, rad=lambda T, A: np.sqrt((np.cos(A)) ** 2 * 1.35 + (flat * np.sin(A)) ** 2) * (1 + .05 * np.cos(3 * A + seed))); ax = R.unit(C[-1] - C[-6]); e = np.clip((tt - .93) / .07, 0, 1); V = V + np.outer(e * r[0] * .8 * np.sin(aa * 2 + seed) * rg.uniform(.5, 1.1), ax) + (r[0] * .10 * R.fbm(V, 28, 3, seed))[:, None] * R.units(V - C[np.minimum((tt * (n - 1)).round().astype(int), n - 1)]); put(V, Q, tt, 1, rg.random())


def strip(P, w, seed):
    """a strip torn out of his own iron and curled into a hook"""
    rg = np.random.default_rng(seed); n = 60; C = line(P, n, .35); t = np.linspace(0, 1, n); V, Q, tt, aa = R.sweep(C, w * (1 - t ** 2.2) ** .8 + .002, 24, hint=(.3, .2, 1), rad=lambda T, A: np.abs(np.cos(A)) ** .5 * (1 + .30 * R.noise(np.stack([T * 9, np.sign(np.cos(A)), 0 * T], -1), 1.7, seed)) * .92 + .16); put(V, Q, tt * .6, 0, rg.random())


def bar(P, r, seed):
    """a reinforcing bar, bent over"""
    n = 150; C = line(P, n, .15); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; V, Q, tt, aa = R.sweep(C, np.full(n, r), 20, rad=lambda T, A: 1 + .16 * np.clip(np.cos((T * s[-1] / .021 + A / np.pi * .5) * 2 * np.pi), 0, 1) ** 3 + .10 * (np.abs(np.sin(A)) < .17) + .10 * R.noise(np.stack([T * 20, np.cos(A), np.sin(A)], -1), 2., seed)); put(V, Q, tt * .6, 0, .2)


def claws():
    # long arm
    shard([(-1.058, -1.313, 0.518), (-1.084, -1.487, 0.358), (-1.079, -1.609, 0.179), (-1.045, -1.688, 0.002)], 0.0602, 1); shard([(-1.120, -1.301, 0.500), (-1.224, -1.429, 0.330), (-1.271, -1.504, 0.150), (-1.254, -1.545, 0.002)], 0.0499, 2); shard([(-1.093, -1.354, 0.449), (-1.154, -1.516, 0.302), (-1.179, -1.580, 0.184)], 0.0344, 3, snapped=True); shard([(-1.029, -1.373, 0.423), (-1.012, -1.524, 0.257), (-0.999, -1.570, 0.139)], 0.0258, 4); shard([(-1.094, -1.301, 0.381), (-1.145, -1.267, 0.201), (-1.150, -1.275, 0.030)], 0.0327, 5)
    bar([(-0.988, -1.283, 0.522), (-0.949, -1.411, 0.392), (-0.898, -1.515, 0.272), (-0.872, -1.527, 0.131), (-0.885, -1.498, 0.055)], 0.0193, 6); strip([(-1.009, -1.296, 0.424), (-0.901, -1.273, 0.273), (-0.854, -1.302, 0.132), (-0.875, -1.354, 0.012)], 0.0430, 7)
    # short arm
    shard([(0.682, -0.949, 1.204), (0.702, -1.139, 1.158), (0.718, -1.252, 1.080), (0.702, -1.311, 0.946)], 0.0499, 11); shard([(0.646, -0.954, 1.183), (0.616, -1.118, 1.144), (0.581, -1.200, 1.059), (0.587, -1.234, 0.961)], 0.0413, 12); shard([(0.686, -0.915, 1.134), (0.663, -0.984, 1.033), (0.629, -1.038, 0.949)], 0.0327, 13); shard([(0.707, -1.005, 1.117), (0.742, -1.143, 1.073), (0.752, -1.186, 1.010)], 0.0258, 15, snapped=True); strip([(0.728, -0.951, 1.194), (0.770, -1.073, 1.157), (0.808, -1.147, 1.092), (0.798, -1.182, 1.004)], 0.0378, 14)
    # feet: cracked nails, and a heel bone that has come through
    # no two feet, no two nails alike: one grown far too long, one a stump, one gone with the toe torn open, one of iron
    toes = {0: ((-.115, -.50, 'long', .040), (-.038, -.565, 'stump', .038), (.040, -.545, 'iron', .034), (.112, -.47, 'nail', .030)), 1: ((-.115, -.50, 'stump', .034), (-.038, -.565, 'nail', .036), (.040, -.545, 'long', .042), (.112, -.47, 'iron', .030))}
    for s, x, y0 in ((0, -.255, 0.), (1, .465, .52)):
        for i, (dx, tip, kind, r) in enumerate(toes[s]):
            a, y = x + dx * 1.24, y0 + tip; e = dx * (1.72 if kind == 'long' else 1.42); out = {'long': .235, 'nail': .125, 'iron': .165, 'stump': .09}[kind]; path = [(a, y + .10, .060), (x + e * .95, y + .10 - .45 * (out + .1), .078 if kind == 'long' else .062), (x + e, y + .10 - .82 * (out + .1), .050 if kind == 'long' else .034), (x + e * 1.02, y - out, .003)]
            strip(path, r * .95, 80 + 10 * s + i) if kind == 'iron' else shard(path, r, 30 + 10 * s + i, flat=.75, snapped=kind == 'stump')
        shard([(x, y0 + .03, .115), (x + .012, y0 + .13, .12), (x + .02, y0 + .180, .050)], .046, 38 + 10 * s, snapped=s == 1)
    import pickle
    for i, q in enumerate(pickle.load(open(W + 'info_body.pkl', 'rb'))['bones']):
        if q.get('n') == 'rib': rib(q['P'], q['R'] * .92, q['nn'], 60 + i)
        if q.get('n') == 'spine': rib(q['P'], q['R'], q['nn'], 90 + i, flat=.42)
    V, Q, a = BAG.get(); V[:, 2] = np.maximum(V[:, 2], .0015); z = np.zeros(len(V)); np.savez(W + 'claws.npz', V=V.astype(np.float32), Q=Q, mat=np.stack([a['m0'], a['m1'], a['m2']], 1), a1=np.stack([a['p0'], a['p1'], a['p2']], 1), a2=np.stack([a['q0'], a['q1'], a['q2']], 1), fib=V.astype(np.float32), cord=z.astype(np.float32), dark=z.astype(np.float32)); print('claws', len(V))


if __name__ == '__main__': claws()

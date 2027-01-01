"""ASTRA R08, feral rework: what he strikes and stands with.  No fingers: splintered bones, torn strips of iron and bent bars that have burst out of the ends of his arms; cracked nails on the feet.    python g_claws.py      -> work/claws.npz"""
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
    rg = np.random.default_rng(seed); n = 60; C = R.spline(np.array(P, float), n); t = np.linspace(0, 1, n); w = np.interp(t, np.linspace(0, 1, len(r)), r) * (1 + .10 * np.sin(t * 7 + seed)); w = np.maximum(w, r[0] * .30 * (t < .97) + .004); V, Q, tt, aa = R.sweep(C, w, 28, hint=nn, rad=lambda T, A: np.sqrt((np.cos(A)) ** 2 * 1.35 + (flat * np.sin(A)) ** 2) * (1 + .05 * np.cos(3 * A + seed))); ax = R.unit(C[-1] - C[-6]); e = np.clip((tt - .93) / .07, 0, 1); V = V + np.outer(e * r[0] * 1.2 * np.sin(aa * 2 + seed) * rg.uniform(.5, 1.1), ax) + (r[0] * .10 * R.fbm(V, 28, 3, seed))[:, None] * R.units(V - C[np.minimum((tt * (n - 1)).round().astype(int), n - 1)]); put(V, Q, tt, 1, rg.random())


def strip(P, w, seed):
    """a strip torn out of his own iron and curled into a hook"""
    rg = np.random.default_rng(seed); n = 60; C = line(P, n, .35); t = np.linspace(0, 1, n); V, Q, tt, aa = R.sweep(C, w * (1 - t ** 2.2) ** .8 + .002, 24, hint=(.3, .2, 1), rad=lambda T, A: np.abs(np.cos(A)) ** .5 * (1 + .30 * R.noise(np.stack([T * 9, np.sign(np.cos(A)), 0 * T], -1), 1.7, seed)) * .92 + .16); put(V, Q, tt * .6, 0, rg.random())


def bar(P, r, seed):
    """a reinforcing bar, bent over"""
    n = 150; C = line(P, n, .15); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; V, Q, tt, aa = R.sweep(C, np.full(n, r), 20, rad=lambda T, A: 1 + .16 * np.clip(np.cos((T * s[-1] / .021 + A / np.pi * .5) * 2 * np.pi), 0, 1) ** 3 + .10 * (np.abs(np.sin(A)) < .17) + .10 * R.noise(np.stack([T * 20, np.cos(A), np.sin(A)], -1), 2., seed)); put(V, Q, tt * .6, 0, .2)


def claws():
    # long arm
    shard([(-1.07, -1.30, .52), (-1.10, -1.60, .36), (-1.095, -1.81, .18), (-1.055, -1.945, .002)], .070, 1); shard([(-1.16, -1.28, .50), (-1.28, -1.50, .33), (-1.335, -1.63, .15), (-1.315, -1.70, .002)], .058, 2); shard([(-1.12, -1.34, .46), (-1.19, -1.62, .31), (-1.22, -1.73, .19)], .040, 3, snapped=True); shard([(-1.03, -1.36, .44), (-1.01, -1.62, .27), (-.995, -1.70, .15)], .030, 4); shard([(-1.12, -1.26, .38), (-1.18, -1.20, .20), (-1.185, -1.215, .03)], .038, 5)
    bar([(-.97, -1.26, .52), (-.925, -1.48, .39), (-.865, -1.66, .27), (-.835, -1.68, .13), (-.850, -1.63, .055)], .0225, 6); strip([(-1.00, -1.26, .42), (-.875, -1.22, .27), (-.820, -1.27, .13), (-.845, -1.36, .012)], .050, 7)
    # short arm
    shard([(0.825, -0.900, 1.260), (0.847, -1.106, 1.210), (0.864, -1.229, 1.125), (0.847, -1.293, 0.979)], .058, 11); shard([(0.775, -0.900, 1.240), (0.742, -1.079, 1.197), (0.704, -1.168, 1.105), (0.711, -1.205, 0.999)], .048, 12); shard([(0.830, -0.840, 1.180), (0.806, -0.916, 1.071), (0.769, -0.974, 0.979)], .038, 13); shard([(0.860, -0.950, 1.180), (0.898, -1.100, 1.132), (0.908, -1.147, 1.064)], .030, 15, snapped=True); strip([(0.890, -0.900, 1.250), (0.935, -1.032, 1.210), (0.976, -1.113, 1.139), (0.966, -1.151, 1.044)], .044, 14)
    # feet: cracked nails, and a heel bone that has come through
    # no two feet, no two nails alike: one grown far too long, one a stump, one gone with the toe torn open, one of iron
    toes = {0: ((-.115, -.50, 'long', .040), (-.038, -.565, 'stump', .038), (.040, -.545, 'iron', .034), (.112, -.47, 'nail', .030)), 1: ((-.115, -.50, 'stump', .034), (-.038, -.565, 'nail', .036), (.040, -.545, 'long', .042), (.112, -.47, 'iron', .030))}
    for s, x, y0 in ((0, -.255, 0.), (1, .465, .52)):
        for i, (dx, tip, kind, r) in enumerate(toes[s]):
            a, y = x + dx * 1.24, y0 + tip; e = dx * (1.72 if kind == 'long' else 1.42); out = {'long': .235, 'nail': .125, 'iron': .165, 'stump': .09}[kind]; path = [(a, y + .10, .060), (x + e * .95, y + .10 - .45 * (out + .1), .078 if kind == 'long' else .062), (x + e, y + .10 - .82 * (out + .1), .050 if kind == 'long' else .034), (x + e * 1.02, y - out, .003)]
            strip(path, r * .95, 80 + 10 * s + i) if kind == 'iron' else shard(path, r, 30 + 10 * s + i, flat=.75, snapped=kind == 'stump')
        shard([(x, y0 + .03, .115), (x + .012, y0 + .13, .12), (x + .02, y0 + .215, .055)], .046, 38 + 10 * s, snapped=s == 1)
    import pickle
    for i, q in enumerate(pickle.load(open(W + 'info_body.pkl', 'rb'))['bones']):
        if q.get('n') == 'rib': rib(q['P'], q['R'] * .92, q['nn'], 60 + i)
        if q.get('n') == 'spine': rib(q['P'], q['R'], q['nn'], 90 + i, flat=.42)
    V, Q, a = BAG.get(); V[:, 2] = np.maximum(V[:, 2], .0015); z = np.zeros(len(V)); np.savez(W + 'claws.npz', V=V.astype(np.float32), Q=Q, mat=np.stack([a['m0'], a['m1'], a['m2']], 1), a1=np.stack([a['p0'], a['p1'], a['p2']], 1), a2=np.stack([a['q0'], a['q1'], a['q2']], 1), fib=V.astype(np.float32), cord=z.astype(np.float32), dark=z.astype(np.float32)); print('claws', len(V))


if __name__ == '__main__': claws()

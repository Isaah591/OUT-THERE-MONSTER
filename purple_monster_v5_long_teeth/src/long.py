"""the outer row grown long. The same sixteen teeth as GAUNT in purple_monster_v5_predator_teeth/src/tables.py (the starved wolf): same places on the jaw, same kinds, same order, same seeds; only longer, a little fuller so that none turns into a needle, and
more crooked, as teeth are that never stopped growing. No tooth is added.
    python long.py SET ...        in a work folder with gum.npz and head_base.npz; writes shells_SET.npz and box_SET.npz for purple_monster_v5_teeth_grotesque/src/join.py"""
import os, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path[:0] = [HERE, REPO + '/purple_monster_v5_predator_teeth/src']
import numpy as np, fangs, tables, forms as F
from fangs import Blade


class Fang(fangs.Fang):
    """a fang with the damage a long life leaves on a long crown. bites: larger pieces broken off its edges, besides the small chips"""
    bites = 0

    def aged(s, d, th, a, b, t, u, Q, size, ridge):
        """long cracks wide enough for the grid they are cut on (.55 mm); the narrower ones of the short teeth came out as strings of beads on a long crown. They end before the thin point"""
        L, s.lines = s.lines, []; d, en, tar, cr = fangs.Fang.aged(s, d, th, a, b, t, u, Q, size, ridge); s.lines = L; o = np.zeros(len(a)); z = np.stack([t, t * 0, t * 0], -1) + s.seed
        for i, (th0, k0, k1) in enumerate(L): w = fangs.ang(th - th0 - .45 * F.noise(z + i, .022, 2) - .12 * F.noise(z + i, .009, 1)) * np.maximum(size, .002); o = np.maximum(o, fangs.bell(w, .00080 + .00025 * np.clip(F.noise(Q, .009, 3), -1, 1)) * F.step(u, k0, k0 + .10) * (1 - F.step(u, k1 - .10, k1 + .02)))
        o = o * fangs.step(size, .0032, .0058); return d + .00055 * o, en, tar, np.maximum(cr, .9 * o)

    def scoop(s):
        fangs.Fang.scoop(s); g = np.random.default_rng(s.seed + 911); e = s.bare / 1000; at = g.permutation(s.bites) if s.bites else []
        for i in range(s.bites):
            u = .30 + .58 * (at[i] + g.uniform(.2, .8)) / s.bites; j = g.uniform(0., .35); th = (np.pi - j, j)[(i + s.seed) % 2]; q = s.rad(np.array([u]))[0]; rc = g.uniform(.0100, .0160); dp = min(g.uniform(.0020, .0032), .32 * q); r1 = q + rc - dp; s.scoops.append((np.cos(th) * r1, np.sin(th) * s.fl * r1, e + u * (s.L - e), rc, g.uniform(.38, .60)))


# a line: place along the jaw (mm, its left is +, the middle of the mouth 24), mm behind the rim, the tooth (width in mm, ...), lean(length, side, tip, back into the mouth, hook), turn in degrees


def lean(h, side, tip, back, hook=0.):
    """a tooth that has grown askew: leans steadily towards tip, swung to one side half way (side), the last third hooked by a further hook mm"""
    return [(tip * .30 + side * .8, -back * .12, h * .33), (tip * .62 + side, back * .22, h * .66), (tip + hook, back, h)]


def LONG():
    """about half as long again"""
    U = [
        (-42, 4, Blade(32, 12, [(-.06, 1., .80), (.68, .56, .42), (-.74, .44, .38)], valley=.28, bare=9, wear=1, chips=2, eaten=.6), lean(56, -3, 1, 6), 10),
        (-21, 2, Fang(13, p=.80, bare=9, wear=1, chips=2, tone=.2), lean(45, -4, -9, 6), 10),
        (-9, 1, Fang(24, .84, .80, bare=17, wear=.8, chips=5, bites=2, cracks=4, eaten=.9), lean(112, -9, -4, 18, 4), -8),
        (11, 3, Fang(13, .88, .78, spade=.2, bare=9, wear=1, chips=2, cracks=1, eaten=.6), lean(66, -1, 3, 12, 1), 20),
        (19, -2, Fang(11, .92, .76, spade=.4, bare=9, wear=2.5, chips=1, tone=.25), lean(40, 1, -2, 0), -28),
        (30, 2, Fang(14, .88, .78, spade=.1, bare=11, wear=1, chips=3, bites=1, cracks=2, eaten=.8), lean(84, 3, -5, 8, -4), 8),
        (47, 0, Fang(16, .86, .80, bare=11, wear=.8, chips=3, cracks=2, eaten=.7), lean(72, 4, 2, 10, -4), -8),
        (66, 1, Fang(23, .84, .80, bare=18, wear=1.2, chips=5, bites=2, cracks=4, eaten=1., tartar=.75), lean(104, 11, 5, 17, -5), 16),
        (83, 4, Blade(29, 12, [(.04, 1., .80), (-.70, .52, .40), (.76, .40, .36)], valley=.28, bare=9, wear=1.5, chips=2, tone=.1), lean(50, 3, -1, 5), -14)]
    L = [
        (-20, 4, Blade(26, 11, [(-.04, 1., .80), (.72, .50, .40), (-.74, .40, .36)], valley=.28, bare=8, wear=1, chips=1), lean(47, -3, -2, 4), 8),
        (1, 3, Fang(21, .86, .80, bare=14, wear=.8, chips=4, bites=1, cracks=4, eaten=.8), lean(100, -5, 16, 14, 5), 8),
        (14, 3, Fang(10.5, .95, .76, spade=.4, bare=7, wear=2, chips=1), lean(35, 0, 2, 2), -18),
        (21, -1, Fang(12, .90, .78, spade=.2, bare=9, wear=1, chips=2, cracks=1, tone=.15), lean(60, 2, 9, 3), 26),
        (33, 1, Fang(11, .95, .76, spade=.3, bare=8, wear=1, chips=1), lean(43, 1, 3, 3), -8),
        (51, 3, Fang(22, .86, .80, bare=14, wear=.8, chips=4, bites=2, cracks=4, eaten=.9, snap=(10, 170, 2.0)), lean(110, 7, -8, 15, -5), -12),
        (70, 5, Blade(26, 11, [(.0, 1., .80), (-.72, .46, .38), (.74, .38, .36)], valley=.28, bare=8, wear=1, chips=2), lean(43, 3, 0, 4), -10)]
    return U, L


def OVERGROWN():
    """up to twice as long and more: the big teeth cross in the middle of the mouth"""
    U = [
        (-42, 4, Blade(33, 13, [(-.06, 1., .80), (.68, .52, .42), (-.74, .42, .38)], valley=.26, bare=10, wear=1, chips=3, cracks=1, eaten=.6), lean(68, -4, 3, 8), 10),
        (-21, 2, Fang(14, p=.78, bare=10, wear=1, chips=2, cracks=1, tone=.2), lean(58, -6, -13, 9), 10),
        (-9, 1, Fang(26, .84, .78, bare=20, wear=.8, chips=6, bites=3, cracks=5, eaten=1.), lean(134, -11, -5, 22, 6), -8),
        (11, 3, Fang(14.5, .88, .76, spade=.1, bare=12, wear=1, chips=4, bites=1, cracks=3, eaten=.8), lean(90, -1, 2, 17, 2), 20),
        (19, -2, Fang(12, .92, .76, spade=.3, bare=10, wear=2.5, chips=2, tone=.25), lean(52, 1, -3, 0), -28),
        (30, 2, Fang(15.5, .86, .77, bare=13, wear=1, chips=4, bites=2, cracks=3, eaten=.9), lean(114, 5, -4, 10, -6), 8),
        (47, 0, Fang(18, .85, .78, bare=13, wear=.8, chips=4, bites=1, cracks=3, eaten=.8, snap=(9, 20, 1.5)), lean(92, 4, 4, 15, -4), -8),
        (66, 1, Fang(25, .84, .78, bare=20, wear=1.2, chips=6, bites=3, cracks=5, eaten=1., tartar=.8), lean(125, 13, 3, 21, -8), 16),
        (83, 4, Blade(30, 13, [(.04, 1., .80), (-.70, .50, .40), (.76, .38, .36)], valley=.26, bare=10, wear=1.5, chips=3, tone=.1), lean(60, 4, -3, 7), -14)]
    L = [
        (-20, 4, Blade(27, 12, [(-.04, 1., .80), (.72, .48, .40), (-.74, .38, .36)], valley=.26, bare=9, wear=1, chips=2), lean(57, -3, 1, 5), 8),
        (1, 3, Fang(23, .86, .78, bare=16, wear=.8, chips=5, bites=2, cracks=4, eaten=.9), lean(120, -6, 21, 16, 7), 8),
        (14, 3, Fang(11.5, .93, .76, spade=.3, bare=8, wear=2, chips=1), lean(46, 0, 4, 3), -18),
        (21, -1, Fang(14, .88, .76, bare=11, wear=1, chips=3, bites=1, cracks=2, eaten=.8, tone=.12), lean(82, 3, 12, 6, 4), 26),
        (33, 1, Fang(12, .93, .76, spade=.2, bare=9, wear=1, chips=2, cracks=1), lean(56, 1, 4, 4), -8),
        (51, 3, Fang(24, .86, .78, bare=16, wear=.8, chips=5, bites=2, cracks=5, eaten=1., snap=(11, 170, 2.0)), lean(134, 8, -11, 17, -7), -12),
        (70, 5, Blade(27, 12, [(.0, 1., .80), (-.72, .44, .38), (.74, .36, .36)], valley=.26, bare=9, wear=1, chips=2), lean(53, 3, -1, 6), -10)]
    return U, L


ALL = dict(LONG=LONG, OVERGROWN=OVERGROWN)
if __name__ == '__main__':
    fangs.F.paint = fangs.paint
    for n in sys.argv[1:]:
        S, h = tables.lay(ALL[n](), 231); F.build(S, n + os.environ.get('TAG', ''), h)
        for i, a in enumerate(S):          # do two teeth run into each other, or a tooth into the flesh further on?
            k = (a.t > .012) & (a.t < a.L); free = F.G.flesh(a.C[k]) if hasattr(F.G, 'flesh') else np.array([1.]); r = a.R * (1 - a.t[k] / a.L) ** .7
            if (free < r * .6).any(): j = np.argmin(free - r); print(f'  tooth at {np.round(a.root * 1000)}: {free[j] * 1000:.1f} mm from flesh, {a.t[k][j] * 1000:.0f} mm along it')
            for b in S[:i]:
                m = (b.t > .004) & (b.t < b.L); d = np.linalg.norm(a.C[k][:, None] - b.C[m][None], axis=2); u, w = np.unravel_index(d.argmin(), d.shape); s = r[u] + b.R * (1 - b.t[m][w] / b.L) ** .7
                if d[u, w] < s * .8: print(f'  tooth at {np.round(a.root * 1000)} runs into the one at {np.round(b.root * 1000)}: middles {d[u, w] * 1000:.1f} mm apart, thickness {s * 1000:.1f}, {a.t[k][u] * 1000:.0f} mm along it')

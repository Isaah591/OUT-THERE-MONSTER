"""more teeth behind the outer row. The outer row is a set of purple_monster_v5_predator_teeth (default GAUNT, the starved wolf), laid with its own seeds so that every tooth of it stays the one already shown; behind it come
teeth of the same kinds (Fang, Blade), rooted in the palate and on the floor of the mouth.
    python layers.py SET ...        in a work folder with gum.npz and head_base.npz; writes shells_SET.npz and box_SET.npz for purple_monster_v5_teeth_grotesque/src/join.py.    OUTER=CAT ... another outer row"""
import os, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path[:0] = [HERE, REPO + '/purple_monster_v5_predator_teeth/src']
import numpy as np, fangs, tables, forms as F
from fangs import Fang, Blade
from tables import bow

def f(w, bare=6, **k):
    """an ordinary old tooth of the back rows"""
    q = dict(wear=1, chips=1 + (w > 13), cracks=int(w > 12), eaten=.6, tartar=.6); q.update(k); return Fang(w, q.pop('flat', .86), q.pop('p', .78), bare=bare, **q)


def put(table, seed):
    """places in mm: x along the jaw (its left is +, the middle of the mouth 24), depth behind the rim. The deeper a tooth stands, the duller it is"""
    S = []
    for up, rows, n in (('U', table[0], 0), ('L', table[1], 40)):
        for i, (x, b, t, path, turn) in enumerate(rows): t.tone = min(.55, t.tone + .0026 * max(0, b - 20)); S.append(t.row(up, x, b, path, turn, seed + n + i))
    return S


def SECOND():
    """one uneven second row, standing in the gaps of the first"""
    U = [
        (-30, 26, f(14, 7), bow(45, -3, 5, 8), 12),
        (3, 25, f(17, 9, chips=2, cracks=2), bow(66, 5, 11, 9), -14),
        (24, 32, f(14, 7, wear=2), bow(59, -4, -6, 8), 22),
        (39, 24, f(17, 9), bow(64, -4, -3, 13), 8),
        (57, 33, f(15, 8, snap=(9, 200, 1.4)), bow(63, 4, -7, 8), -18),
        (77, 26, f(13, 6), bow(45, -4, -10, 7), 10)]
    L = [
        (-10, 26, f(13, 6), bow(42, 2, 7, 6), -10),
        (15, 31, f(15, 8), bow(55, -5, -5, 9), 16),
        (27, 22, f(13, 6, wear=2.2, tone=.15), bow(43, 4, 8, 5), -20),
        (39, 32, f(17, 9, chips=3, cracks=2), bow(62, 2, -6, 11), 6),
        (62, 25, f(13, 6), bow(43, -3, -9, 6), -14)]
    return U, L


def SHARK():
    """row behind row, as in a shark: three more in the palate, two more on the floor, each set between the teeth of the one before and reaching a little further than it; no two neighbours alike"""
    U = [
        (-31, 24, f(15, 7), bow(44, -2, 5, 9), 10),
        (3, 22, f(20, 10, chips=3, cracks=2, eaten=.8), bow(66, 4, 10, 11), -12),
        (24, 29, f(12, 7, wear=2.5, tone=.12), bow(45, -4, -9, 6), 22),
        (39, 23, f(18, 9, chips=2, cracks=2), bow(65, 3, -4, 13), -8),
        (57, 30, f(15, 8, snap=(11, 190, 1.3)), bow(64, -3, 7, 8), 16),
        (77, 24, f(14, 6), bow(45, -3, -10, 8), -10),
        (-9, 60, f(16, 8), bow(62, 4, 7, 8), 14),
        (15, 71, f(15, 8, chips=2), bow(68, -5, -3, 10), -20),
        (29, 53, f(20, 10, chips=3, cracks=2, eaten=.8), bow(79, 5, 6, 11), 8),
        (45, 58, f(15, 8, wear=2), bow(68, -5, -5, 9), -14),
        (69, 52, f(17, 8), bow(64, 3, -9, 10), 20),
        (1, 108, f(16, 8), bow(72, 5, 8, 6), 14),
        (22, 101, f(19, 10, chips=2, cracks=2), bow(86, -4, 5, 9), -12),
        (47, 100, f(18, 9), bow(82, 5, 4, 7), 18),
        (69, 102, f(15, 8, wear=2), bow(73, -4, -8, 7), -16)]
    L = [
        (-11, 24, f(14, 6), bow(41, 3, 9, 8), -12),
        (9, 26, f(17, 8, chips=2, cracks=2), bow(54, -4, -5, 11), 10),
        (27, 21, f(12, 6, wear=2, tone=.12), bow(36, 3, 7, 5), -22),
        (41, 28, f(18, 9, chips=2, cracks=2), bow(60, 4, -4, 12), 8),
        (62, 23, f(14, 6), bow(42, -3, -10, 7), 14),
        (2, 54, f(14, 7), bow(49, 4, 6, 8), 16),
        (21, 50, f(18, 9), bow(65, -5, -2, 10), -10),
        (34, 58, f(14, 7, snap=(8, 170, 1.4)), bow(56, 4, 5, 6), 24),
        (49, 49, f(16, 8), bow(60, -3, -7, 9), -14)]
    return U, L


def WITHIN():
    """a second, narrower mouth behind the first, with four big canines, small front teeth and tearing teeth of its own"""
    U = [
        (-9, 64, Blade(24, 13, [(-.06, 1., .88), (.74, .46, .40), (-.76, .38, .36)], valley=.30, bare=9, wear=1, chips=1), bow(62, 3, 8, 5), 14),
        (17, 50, f(23, 13, chips=3, cracks=3, eaten=.8), bow(85, -8, 1, 11), -8),
        (31, 58, f(14, 8, flat=.92, p=.74, spade=.3), bow(63, 2, 4, 4), 16),
        (41, 55, f(13, 8, flat=.92, p=.74, spade=.3, wear=2), bow(56, -2, -4, 4), -18),
        (56, 51, f(22, 12, chips=3, cracks=2, eaten=.8), bow(81, 9, -4, 12), 12),
        (75, 62, Blade(23, 13, [(.04, 1., .88), (-.72, .46, .40)], valley=.30, bare=9, wear=1, chips=1), bow(59, -3, -9, 5), -12)]
    L = [
        (1, 53, Blade(19, 12, [(-.04, 1., .88), (.74, .44, .38)], valley=.30, bare=7, wear=1, chips=1), bow(46, 3, 6, 4), 10),
        (18, 36, f(20, 10, chips=2, cracks=2), bow(68, -8, -3, 10), 8),
        (29, 43, f(11, 6, flat=.94, p=.74, spade=.4, wear=1.5), bow(39, 1, 3, 3), -16),
        (37, 41, f(11, 6, flat=.94, p=.74, spade=.4, tone=.1), bow(44, -1, -3, 3), 18),
        (48, 37, f(21, 10, chips=3, cracks=2, eaten=.8), bow(73, 8, -3, 11), -10),
        (70, 42, Blade(19, 12, [(0., 1., .88), (-.74, .42, .38)], valley=.30, bare=7, wear=1, chips=1), bow(47, -3, -6, 4), -10)]
    return U, L


def CROWDED():
    """no rows at all: new teeth have broken through in crooked clumps, at any depth, leaning across each other, big beside stunted, with bare dark gaps between the clumps"""
    U = [
        (4, 23, f(21, 11, chips=3, cracks=3, eaten=.9), bow(76, 9, 20, 9), -16),
        (-9, 42, f(15, 8), bow(62, -6, 3, 9), 24),
        (18, 47, f(14, 7), bow(62, -9, -14, 8), 12),
        (-8, 82, f(15, 8), bow(66, 6, 10, 6), -26),
        (27, 31, f(15, 9, snap=(11, 200, 1.), tone=.1), bow(58, -4, -8, 5), 20),
        (41, 27, f(19, 10, chips=3, cracks=2), bow(72, -11, -19, 11), 10),
        (50, 45, f(17, 9), bow(80, 7, 15, 9), -14),
        (58, 31, f(14, 8), bow(56, -7, -18, 8), 26),
        (32, 60, f(16, 8, wear=1.6), bow(74, 9, 12, 8), -20),
        (17, 93, f(18, 9, chips=2, cracks=2), bow(85, -7, 4, 8), 12),
        (47, 102, f(16, 8), bow(80, -8, -5, 7), 18),
        (78, 26, f(15, 7), bow(54, -8, -21, 7), 12),
        (70, 52, f(14, 7), bow(62, 6, 8, 8), -24),
        (-31, 26, f(15, 7), bow(49, -4, 10, 8), 14)]
    L = [
        (13, 28, f(19, 10, chips=3, cracks=2), bow(66, -9, -7, 10), 14),
        (22, 46, f(14, 7), bow(58, 8, 13, 7), -22),
        (3, 55, f(13, 7), bow(48, -6, -5, 6), 18),
        (42, 27, f(20, 10, chips=3, cracks=3, eaten=.9), bow(72, -4, -13, 11), -8),
        (52, 42, f(14, 7), bow(56, 8, 11, 8), 20),
        (27, 60, f(16, 8, snap=(9, 180, 1.2)), bow(65, -6, -7, 7), -16),
        (29, 19, f(11, 6, wear=2.5, tone=.12), bow(33, 4, 7, 3), 26),
        (63, 25, f(14, 6), bow(44, -6, -17, 5), 10),
        (-11, 25, f(13, 6), bow(43, 3, 4, 7), -12)]
    return U, L


INNER = dict(SECOND=(SECOND, 531), SHARK=(SHARK, 631), WITHIN=(WITHIN, 731), CROWDED=(CROWDED, 831))


def main(name):
    fn, seed = INNER[name]; outer, h = tables.ALL[os.environ.get('OUTER', 'GAUNT')](); S = outer + put(fn(), seed); tag = name + os.environ.get('TAG', '')
    F.build(S, tag, h); s = np.load(f'shells_{tag}.npz'); n = len(outer)
    # do the new teeth run into others?
    for i in range(n, len(S)):
        a = S[i]; k = (a.t > .004) & (a.t < a.L)
        for j in range(i):
            b = S[j]; m = (b.t > .004) & (b.t < b.L); d = np.linalg.norm(a.C[k][:, None] - b.C[m][None], axis=2); u, w = np.unravel_index(d.argmin(), d.shape); ra = a.R * (1 - a.t[k][u] / a.L) ** .78; rb = b.R * (1 - b.t[m][w] / b.L) ** .78
            if d[u, w] < (ra + rb) * .82: print(f'  tooth {i} at {np.round(a.root * 1000)} runs into {j} at {np.round(b.root * 1000)}: middles {d[u, w] * 1000:.1f} mm apart, thickness {(ra + rb) * 1000:.1f}')


if __name__ == '__main__':
    fangs.F.paint = fangs.paint
    for q in sys.argv[1:]: main(q)

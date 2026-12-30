"""The tables: one line per tooth, set as in a living predator: small front teeth, a gap, the canine, then tearing teeth towards the corner of the mouth. Left and right differ, as they do in an old animal.
x: place along the jaw in mm, its left is + (middle of the mouth 24; upper jaw about -47 to 92, lower -24 to 75); back: how far behind the rim; path: where the tooth goes from its root
(to its left, back into the mouth, out of the gum), in mm; turn: how far its broad side is turned about itself, in degrees."""
import os
from fangs import Fang, Blade


def bow(h, out, tip, back):
    """a natural curve: swings out to the side first (out), then comes back (tip) and hooks towards the throat (back)"""
    return [(out * .75, -back * .12, h * .33), (out, back * .18, h * .66), (tip, back, h)]


def CAT():
    """an old big cat: four heavy canines lead, small worn front teeth, a clear gap, tearing teeth at the corners"""
    U = [
        (-42, 4, Blade(31, 14, [(-.06, 1., .90), (.74, .44, .40), (-.78, .36, .36)], valley=.30, bare=4, wear=1.5, chips=3, eaten=.6), bow(37, -3, -2, 3), 8),
        (-25, 3, Fang(12, bare=3, wear=2.5, chips=1, tone=.25, tartar=.8), bow(19, -2, 2, 3), 10),
        (-9, 2, Fang(29, .86, .78, bare=7, wear=1, chips=4, cracks=3, facet=(35, 1.6), eaten=.8, tartar=.7), bow(74, -9, -4, 11), -6),
        (12, 2, Fang(13, .9, .72, spade=.4, bare=5, wear=2.5, chips=1), bow(30, -4, -3, 3), 14),
        (22, 0, Fang(10, .95, .7, spade=.7, bare=5, wear=4, chips=1, tone=.35, tartar=.8), bow(20, 2, 4, 1), -24),
        (33, 3, Fang(10.5, .95, .7, spade=.7, bare=4, wear=2, chips=1), bow(26, -1, -3, 2), 12),
        (44, 1, Fang(15, .9, .72, spade=.25, bare=5, wear=1, chips=2), bow(36, 4, 3, 4), -6),
        (64, 2, Fang(26, .84, .80, bare=9, wear=1, chips=3, cracks=3, eaten=.5, snap=(8, 15, 1.7)), bow(66, 10, 8, 10), 12),
        (82, 4, Blade(29, 13, [(.02, 1., .90), (-.76, .42, .38), (.78, .34, .34)], valley=.30, bare=4, wear=3, chips=3, tone=.15, tartar=.8), bow(33, 3, 3, 3), -12)]
    L = [
        (-20, 5, Blade(25, 12, [(.0, 1., .88), (.76, .42, .36), (-.76, .40, .36)], valley=.30, bare=3, wear=2, chips=2), bow(29, -2, -3, 2), 8),
        (2, 4, Fang(25, .88, .76, bare=8, wear=.8, chips=1, cracks=2, eaten=.8), bow(61, -5, -2, 9), 16),
        (16, 2, Fang(9.5, .95, .7, spade=.6, bare=4, wear=2, chips=1, tone=.2), bow(23, -1, -3, 1), -12),
        (24, 0, Fang(9, .95, .7, spade=.7, bare=5, wear=3.5, chips=1, tartar=.9), bow(18, 1, 2, 1), 22),
        (32, 2, Fang(10.5, .95, .7, spade=.5, bare=4, wear=1.5, chips=1), bow(27, 1, 4, 1), -6),
        (50, 4, Fang(26, .88, .76, bare=6, wear=3.5, chips=4, cracks=3, eaten=.9, tartar=.8, facet=(150, 1.4)), bow(57, 7, 1, 9), -10),
        (69, 5, Blade(26, 12, [(-.05, 1., .88), (.76, .38, .36), (-.78, .42, .36)], valley=.30, bare=4, wear=2, chips=2), bow(30, 3, 3, 2), -10)]
    return U, L


def CRUSHER():
    """a bone crusher, built like a hyena or an old bear: short, very thick cones, nearly as strong beside the canines as the canines themselves; ground, cracked, thick with tartar"""
    U = [
        (-41, 4, Blade(29, 18, [(-.10, 1., .86), (.74, .42, .34)], bare=4, wear=4, chips=3, cracks=2, eaten=.8, tartar=.9), bow(34, -3, -4, 2), 6),
        (-10, 3, Fang(34, .88, .75, bare=8, wear=1.2, chips=4, cracks=4, eaten=.9, tartar=.9, facet=(28, 2.2)), bow(65, -8, -6, 8), -8),
        (12, 1, Fang(19, .92, .68, bare=5, wear=2, chips=2, cracks=2, tartar=.8), bow(39, -4, -5, 4), 10),
        (26, 2, Fang(12, .95, .66, spade=.6, bare=5, wear=4, chips=1, tone=.3, tartar=.9), bow(21, 1, 2, 1), -16),
        (38, 1, Fang(18, .92, .66, bare=5, wear=5, chips=2, cracks=2, tartar=.7), bow(32, 2, 4, 3), 6),
        (61, 3, Fang(33, .86, .73, bare=9, wear=1, chips=3, cracks=4, eaten=.7, tartar=.9, snap=(13, 190, 1.25)), bow(66, 8, 9, 9), 10),
        (83, 4, Blade(28, 17, [(.05, 1., .86), (-.76, .46, .34)], bare=4, wear=5, chips=3, cracks=2, tone=.15, tartar=1.), bow(33, 3, 2, 3), -8)]
    L = [
        (-21, 4, Blade(25, 16, [(.0, 1., .86), (.76, .40, .32)], bare=3, wear=3, chips=2, cracks=1, tartar=.9), bow(29, -2, -2, 2), 8),
        (1, 5, Fang(31, .88, .76, bare=8, wear=1, chips=4, cracks=3, eaten=.9, tartar=.8), bow(57, -6, -1, 7), 4),
        (19, 1, Fang(13, .95, .66, spade=.5, bare=5, wear=3, chips=1, tartar=.9), bow(23, -1, -3, 1), -10),
        (31, 1, Fang(14, .95, .68, spade=.4, bare=4, wear=2, chips=1, tone=.2, tartar=.8), bow(28, 2, 3, 2), 12),
        (52, 5, Fang(30, .88, .74, bare=6, wear=2.5, chips=4, cracks=4, eaten=.8, tartar=1., facet=(155, 2.)), bow(51, 7, 3, 8), -10),
        (71, 4, Blade(24, 16, [(-.05, 1., .86), (-.74, .44, .32)], bare=4, wear=4, chips=2, tartar=.9), bow(27, 3, 3, 2), -8)]
    return U, L


def GAUNT():
    """an old, starved wolf: the gums have shrunk back and the long brown roots stand bare; slender hooked canines, tall three-pointed tearing teeth, crowded crooked front teeth"""
    U = [
        (-42, 4, Blade(31, 12, [(-.06, 1., .80), (.68, .58, .42), (-.74, .46, .38)], valley=.30, bare=8, wear=1, chips=2, eaten=.6), bow(44, -4, -3, 4), 10),
        (-21, 2, Fang(12, bare=8, wear=1, chips=1, tone=.2), bow(30, -5, -7, 4), 10),
        (-9, 1, Fang(23, .84, .80, bare=14, wear=.8, chips=3, cracks=2, eaten=.6), bow(78, -10, -2, 15), -8),
        (11, 3, Fang(11, .9, .76, spade=.3, bare=8, wear=1, chips=1), bow(35, 3, 6, 4), 20),
        (19, -2, Fang(10, .92, .74, spade=.5, bare=8, wear=2, chips=1, tone=.25), bow(27, -4, -7, 0), -28),
        (30, 2, Fang(10.5, .92, .74, spade=.5, bare=9, wear=1.5, chips=1), bow(31, 1, -4, 3), 8),
        (47, 0, Fang(14, .88, .78, bare=9, wear=.8, chips=1, cracks=1), bow(43, 5, 6, 5), -8),
        (66, 1, Fang(22, .84, .80, bare=16, wear=1.2, chips=3, cracks=3, eaten=.8, tartar=.7), bow(74, 12, 11, 13), 16),
        (83, 4, Blade(28, 12, [(.04, 1., .80), (-.70, .54, .40), (.76, .42, .36)], valley=.30, bare=8, wear=1.5, chips=2, tone=.1), bow(38, 4, 5, 4), -14)]
    L = [
        (-20, 4, Blade(25, 11, [(-.04, 1., .80), (.72, .52, .40), (-.74, .42, .36)], valley=.30, bare=7, wear=1, chips=1), bow(36, -4, -5, 3), 8),
        (1, 3, Fang(20, .86, .80, bare=13, wear=.8, chips=2, cracks=2), bow(66, -7, 1, 12), 8),
        (14, 3, Fang(9.5, .95, .74, spade=.5, bare=7, wear=2, chips=1), bow(26, 0, -4, 1), -18),
        (21, -1, Fang(9.5, .95, .74, spade=.5, bare=8, wear=1.5, chips=1, tone=.2), bow(30, 2, 5, 0), 26),
        (33, 1, Fang(10, .95, .74, spade=.4, bare=7, wear=1, chips=1), bow(27, 1, -2, 2), -8),
        (51, 3, Fang(21, .86, .80, bare=12, wear=.8, chips=2, cracks=2, eaten=.7, snap=(10, 170, 2.0)), bow(74, 8, 1, 12), -12),
        (70, 5, Blade(25, 11, [(.0, 1., .80), (-.72, .48, .38), (.74, .40, .36)], valley=.30, bare=7, wear=1, chips=2), bow(33, 4, 5, 3), -10)]
    return U, L


def VETERAN():
    """a survivor of many fights, nothing left matches: one great canine, its partner broken long ago, a second tooth pushed in beside it, a wide gap where teeth were lost"""
    U = [
        (-41, 3, Blade(31, 14, [(.02, 1., .88), (-.76, .46, .38), (.78, .34, .34)], valley=.30, bare=5, wear=1, chips=3, cracks=1, eaten=.7), bow(42, -5, -7, 3), 6),
        (-14, 2, Fang(31, .86, .78, bare=9, wear=1, chips=4, cracks=3, eaten=.7, tartar=.7), bow(78, -10, -5, 12), -10),
        (6, 3, Fang(14, .9, .74, bare=6, wear=1, chips=1, tone=.15), bow(41, 5, 10, 5), 16),
        (18, 0, Fang(10, .95, .7, spade=.6, bare=5, wear=4, chips=1, tone=.4, tartar=.9), bow(18, -2, -3, 1), -20),
        (45, 1, Fang(17, .9, .74, bare=6, wear=1, chips=2, cracks=2), bow(47, -4, -10, 5), 8),
        (63, 2, Fang(28, .86, .72, bare=9, wear=1, chips=3, cracks=4, eaten=1., tartar=.9, tone=.2, snap=(30, 12, .9)), bow(68, 7, 8, 9), 12),
        (80, 4, Fang(17, .84, .76, bare=6, wear=1, chips=2, cracks=1), bow(45, 6, 9, 6), -10),
        (92, 7, Fang(11, bare=4, wear=2, chips=1, tone=.3), bow(22, 3, 4, 3), 0)]
    L = [
        (-21, 5, Fang(14, .86, .74, bare=5, wear=1, chips=1), bow(25, -4, -8, 3), 8),
        (1, 4, Fang(24, .88, .78, bare=7, wear=2, chips=4, cracks=3, eaten=.9, tartar=.8), bow(50, -6, -3, 6), 6),
        (16, 2, Fang(12, .92, .72, spade=.3, bare=5, wear=1, chips=1), bow(32, 2, 5, 3), -14),
        (28, 0, Fang(9.5, .95, .7, spade=.6, bare=5, wear=3, chips=1, tone=.35, tartar=.9), bow(18, 0, 2, 1), 18),
        (48, 4, Fang(28, .88, .79, bare=9, wear=1, chips=4, cracks=3, eaten=.8), bow(76, 10, 5, 11), -10),
        (69, 4, Blade(28, 13, [(-.04, 1., .88), (.76, .44, .38), (-.78, .36, .34)], valley=.30, bare=4, wear=1.5, chips=2, cracks=1), bow(35, 4, 5, 2), -10)]
    return U, L


H = float(os.environ.get('TOOTH_H', .00055))          # grid (m); coarser for quick looks          # size of the net the teeth are cut from (m)
def lay(table, seed):
    U, L = table; out = []
    for up, rows in (('U', U), ('L', L)):
        for i, (x, back, tooth, path, turn) in enumerate(rows): out.append(tooth.row(up, x, back, path, turn, seed=seed + i + (60 if up == 'L' else 0)))
    return sorted(out, key=lambda q: -q.R), H          # the big ones stand first


ALL = dict(CAT=lambda: lay(CAT(), 31), CRUSHER=lambda: lay(CRUSHER(), 131), GAUNT=lambda: lay(GAUNT(), 231), VETERAN=lambda: lay(VETERAN(), 331))

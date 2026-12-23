"""Purple Monster V4: the hide.

One thick hide has dried on a body that kept moving. Where the body bends it has split, and the edges have hardened and curl off the dark tissue underneath.
No part of the body looks like the next: the breast and the thighs are bare, taut leather; an old layer has slipped off the hunch and its right arm; its left
shoulder is overgrown with knots and roots; the shins hang in strips. The places are written down in the pixels of the concept's front view.

tears()   balls that bite the hide away          layers()  extra sheets that lie on top          strips()  what hangs loose
"""
import numpy as np
import pm4_shape as S
from scipy.spatial import cKDTree
from pm4_sdf import *
from pm4_noise import noise

_c = None
def anatomy():
    global _c
    if _c is None: _c = S.body()
    return _c


class Grid:
    """the anatomy as a true distance on a 7 mm grid: quick to ask, and right everywhere, also far from the body"""
    def __init__(s, h=.007):
        from scipy import ndimage as ni
        s.h = h; s.lo = np.array((-1.1, -.75, -.12)); n = np.ceil((np.array((1.1, .75, 2.55)) - s.lo) / h).astype(int); D, _ = anatomy().field(h, s.lo, s.lo + n * h)
        o = (ni.distance_transform_edt(D > 0) - ni.distance_transform_edt(D <= 0)) * h - np.sign(D) * h / 2; w = np.clip((np.abs(o) - .008) / .008, 0, 1); s.D = (D * (1 - w) + o * w).astype(np.float32)

    def at(s, P):
        from scipy import ndimage as ni
        return ni.map_coordinates(s.D, ((np.asarray(P) - s.lo) / s.h).T, order=1, mode='nearest')

    def grad(s, P, e=.006):
        g = np.stack([s.at(P + e * u) - s.at(P - e * u) for u in np.eye(3)], 1); return g / (np.linalg.norm(g, axis=1)[:, None] + 1e-9)


_g = None
def grid():
    global _g
    if _g is None: _g = Grid()
    return _g


def land(view, a, b):
    """drop points on the anatomy. F: concept pixels, seen from the front; H: (x, z) of the head frame, seen from the front; B: (x, z) from behind; L, R: (y, z) from its left or right; l, r: the inner side of its left or right limbs"""
    a, b = np.array(a, float), np.array(b, float); n = len(a)
    if view == 'F': x, z = S.px(a, b); P = np.c_[x, np.full(n, -.62), z]; d = (0, 1, 0)
    elif view == 'H': P = np.array([S.H((x, -.42, z)) for x, z in zip(a, b)]); d = S.HR @ np.array((0, 1., 0))
    elif view == 'B': P = np.c_[a, np.full(n, .62), b]; d = (0, -1, 0)
    else:
        s = 1 if view in 'Ll' else -1; o = view in 'LR'; P = np.c_[np.full(n, s * (.95 if o else .30 if b.mean() > .85 else .02)), a, b]; d = (-s if o else s, 0, 0)
    d = np.array(d, float); c = grid(); P0 = P.copy()
    B, best = P.copy(), np.full(n, 9.)
    for _ in range(140):
        f = c.at(P); m = np.abs(f) < best; B[m], best[m] = P[m], np.abs(f[m]); P = P + d * np.clip(f * .8, -.008, .014)[:, None]
    P = B                                                                                          # a point that misses goes to the nearest edge of the body
    for _ in range(40):
        f = c.at(P)
        if (np.abs(f) < .003).all(): break
        P = P - c.grad(P) * np.clip(f, -.03, .03)[:, None]
    if (np.abs(c.at(P)) > .01).any(): raise ValueError(f'misses the body: {view} {P0.round(3).tolist()}')
    return P, d


# (view, [(place, half width in metres)], how ragged)
TEARS = [
    ('F', [(292, 322, .014), (276, 350, .026), (262, 385, .018)]), ('F', [(438, 352, .016), (452, 378, .024), (470, 402, .016)]),                              # either side of the neck
    ('F', [(240, 405, .012), (222, 445, .020), (212, 490, .024), (218, 535, .016)]), ('F', [(474, 430, .012), (484, 480, .021), (482, 530, .020)]),            # chest to arm
    ('F', [(262, 520, .010), (300, 516, .018), (345, 528, .012), (392, 520, .020), (432, 505, .013)]), ('F', [(276, 572, .013), (318, 578, .024), (366, 574, .016), (412, 570, .024), (440, 556, .012)]),       # the hollow belly
    ('F', [(262, 612, .012), (292, 634, .018), (318, 672, .017), (334, 706, .012)]), ('F', [(440, 622, .010), (412, 668, .014), (388, 712, .012)]),            # creases of the hips
    ('F', [(214, 786, .012), (226, 818, .018)]), ('F', [(252, 828, .013), (272, 850, .025), (290, 868, .016)]),                                                # above its right knee
    ('F', [(232, 430, .010), (214, 420, .014)]), ('r', [(.03, 1.74, .014), (.02, 1.62, .026), (.03, 1.50, .020)]), ('l', [(.04, 1.72, .013), (.03, 1.60, .024), (.0, 1.50, .016)]),        # inner side of the upper arms
    ('F', [(232, 992, .016), (238, 1040, .030), (222, 1092, .022)]), ('F', [(152, 1008, .010), (148, 1048, .015)]),
    ('F', [(462, 700, .010), (468, 752, .018), (460, 815, .022), (468, 872, .015)]), ('F', [(470, 1010, .016), (484, 1050, .030), (500, 1092, .018)]), ('F', [(538, 1000, .010), (548, 1040, .015)]),        # its left leg
    ('F', [(178, 455, .010), (182, 505, .017), (166, 548, .015)]), ('F', [(92, 470, .012), (90, 520, .013)]), ('F', [(520, 520, .017), (548, 545, .021), (572, 560, .012)]),     # upper arms
    ('F', [(122, 598, .012), (128, 650, .020), (118, 705, .016)]), ('F', [(596, 640, .017), (620, 662, .019)]), ('F', [(596, 738, .018), (602, 785, .014)]),                     # forearms
    ('r', [(-.02, 1.30, .016), (-.06, 1.20, .020), (-.10, 1.08, .016)]), ('l', [(-.01, 1.28, .013), (-.06, 1.18, .021), (-.11, 1.05, .015)]),
    ('F', [(196, 1118, .008), (186, 1150, .013), (190, 1180, .010)]), ('F', [(502, 1112, .010), (516, 1146, .012)]), ('R', [(.08, .25, .010), (.05, .18, .013)]), ('L', [(.03, .30, .012), (.06, .21, .011)]),                # through the cuffs
    ('F', [(418, 796, .010), (438, 846, .017), (462, 896, .015)]), ('F', [(246, 492, .009), (256, 548, .013), (262, 590, .009)]), ('F', [(458, 556, .010), (450, 606, .010)]),                                    # inside its left thigh, the flanks
    ('H', [(.165, .075, .0045), (.185, .045, .0085), (.190, -.010, .0090), (.188, -.060, .0050)]), ('H', [(-.165, .085, .0040), (-.184, .040, .0075), (-.188, -.020, .0050)]),       # splits at the temples
    ('H', [(-.070, -.255, .0050), (-.110, -.270, .0100), (-.150, -.245, .0070)]), ('H', [(.060, -.330, .0050), (.085, -.290, .0090), (.080, -.255, .0050)]),                                                                               # and in the jaw
    ('F', [(66, 818, .0050), (74, 846, .0110), (84, 876, .0070)]), ('F', [(636, 830, .0060), (628, 862, .0110), (616, 890, .0060)]), ('F', [(168, 1150, .0060), (176, 1176, .0120), (172, 1200, .0060)]), ('F', [(534, 1160, .0060), (528, 1186, .0110), (536, 1206, .0060)]),            # backs of the hands, the feet
    ('B', [(-.115, 1.42, .016), (-.055, 1.405, .024), (.012, 1.42, .014), (.075, 1.40, .024), (.125, 1.415, .014)]),                                           # small of the back
    ('B', [(-.250, 1.60, .013), (-.200, 1.53, .021), (-.150, 1.48, .013)]), ('B', [(.265, 1.66, .012), (.215, 1.57, .018)]),
    ('B', [(-.110, 1.085, .013), (-.175, 1.040, .024), (-.225, .985, .014)]), ('B', [(.120, 1.080, .013), (.185, 1.02, .025), (.205, .93, .016)]),              # under the buttocks
    ('B', [(-.255, .700, .024), (-.290, .665, .016)]), ('B', [(.250, .690, .022), (.285, .720, .015)]), ('B', [(-.315, .44, .015), (-.325, .36, .020)]), ('B', [(.330, .40, .021), (.320, .32, .014)]),
    ('B', [(-.500, 1.47, .016), (-.545, 1.545, .014)]), ('B', [(.505, 1.60, .018), (.520, 1.52, .013)]), ('B', [(-.575, 1.18, .017), (-.585, 1.10, .013)]), ('B', [(.570, 1.13, .020)]),
    ('R', [(.045, 1.34, .013), (.020, 1.26, .020)]), ('L', [(-.02, 1.22, .014), (-.05, 1.14, .021)]), ('R', [(.08, .84, .014), (.07, .76, .020)]), ('L', [(.05, .86, .021), (.03, .95, .014)]),
    ('r', [(.02, .98, .013), (.0, .88, .020)]), ('l', [(.03, .62, .014), (.03, .52, .022)]),
]
WIDER = 2.1                                                        # all tears together
# sheets that wrap whole parts of the body and end in a ragged hem: rows (x, y, z, radius), layer number, thickness, lift of the hem, number of bites
def _both(rows, *a, r=(1, 1), dz=(0, 0)): return [([(s * x, y, z + d, q * k) for x, y, z, q in rows], *a) for s, k, d in ((1, r[0], dz[0]), (-1, r[1], dz[1]))]
LAYERS = [
    ([(-.24, .07, 1.99, .115), (-.40, .055, 1.92, .155), (-.462, .050, 1.76, .140)], 1, .010, .030, 20), ([(-.14, .07, 2.02, .095), (-.29, .05, 1.99, .115), (-.385, .03, 1.95, .105)], 2, .009, .034, 14),                       # its right shoulder: two old layers
    ([(-.22, .19, 1.93, .13), (-.04, .24, 1.96, .15), (.12, .21, 1.90, .120)], 2, .010, .028, 20), ([(-.17, .20, 1.76, .13), (.00, .24, 1.70, .140)], 1, .009, .024, 18),                                      # slipping off the hunch
    ([(-.09, .19, 1.29, .085), (.08, .19, 1.27, .090), (.01, .19, 1.18, .075)], 1, .009, .020, 14), ([(-.125, .0, 1.305, .060), (-.03, -.02, 1.245, .080), (.0, .0, 1.155, .060)], 1, .009, .016, 11),              # pelvis
    ([(-.545, .030, 1.415, .118), (-.560, -.045, 1.27, .124), (-.572, -.090, 1.13, .104)], 1, .010, .032, 18), ([(.548, .020, 1.36, .112), (.556, -.020, 1.29, .110)], 1, .009, .022, 12),                           # forearms: long on its right, a remnant on its left
    ([(.200, .060, 1.10, .150), (.212, .025, .97, .140)], 1, .009, .024, 16), ([(-.262, -.055, .780, .108), (-.270, -.045, .650, .112)], 1, .010, .030, 16),                                                       # its left thigh, its right knee
    ([(.322, .010, .360, .104), (.340, .005, .250, .112)], 1, .010, .030, 16), ([(-.312, .020, .400, .104), (-.336, .030, .285, .108), (-.348, -.010, .200, .096)], 1, .010, .034, 18),                             # shins
    ([(*S.H((.195, .080, .000)), .070), (*S.H((.214, .045, -.110)), .066)], 1, .007, .014, 10),                              # over the hinges of the jaw
]
# (view, place, direction, length, half width, sag, and how far the flap stands away from the body at its end)
STRIPS = [
    ('F', (176, 975), (-.42, .05, -1), .330, .040, .1, .050), ('F', (150, 1085), (-.62, .0, -1), .190, .036, .1, .040), ('F', (128, 1168), (-.75, -.1, -.45), .130, .038, .2, .015),                             # its right shin flares over the foot
    ('F', (536, 1062), (.52, .05, -1), .270, .034, .1, .050), ('F', (560, 1130), (.70, .0, -1), .150, .030, .1, .035), ('F', (286, 958), (.50, -.1, .75), .120, .030, .0, .020),        # its left shin, the knees
    ('F', (52, 660), (-.10, .0, -1), .300, .034, .0, .022), ('F', (636, 690), (.08, .0, -1), .220, .028, .0, .020),                                                        # forearms down to the wrists
                                     # its right shoulder
    ('F', (96, 452), (-.12, .0, -1), .150, .017, .1), ('F', (164, 628), (.25, -.1, -1), .150, .018, .1), ('F', (46, 628), (-.35, .2, -1), .090, .022, .1),
    ('F', (576, 398), (.55, .1, -1), .165, .018, .1), ('F', (556, 690), (-.10, .1, -1), .150, .017, .1),     ('F', (300, 896), (.55, -.1, -.8), .095, .024, .1), ('F', (196, 962), (-.35, -.1, -1), .130, .020, .1),     ('F', (508, 806), (.05, .1, -1), .130, .017, .0), ('F', (414, 940), (-.05, .05, -1), .240, .021, .1), ('F', (512, 984), (.15, -.05, -1), .130, .019, .1),         ('F', (142, 1150), (-.25, -.2, -1), .100, .026, .1), ('F', (206, 1168), (.15, -.4, -1), .085, .024, .1), ('F', (556, 1150), (.3, -.1, -1), .095, .026, .1), ('F', (490, 1160), (-.1, -.4, -1), .080, .022, .1), ('B', (-.33, .19), (0, .5, -1), .08, .026, .1), ('B', (.34, .20), (0, .5, -1), .08, .024, .1),
    ('B', (-.30, 1.80), (-.3, .3, -1), .13, .020, .2), ('B', (.33, 1.82), (.35, .3, -1), .12, .020, .2), ('B', (-.06, 1.68), (0, .25, -1), .085, .019, .2), ('B', (.10, 1.66), (.1, .25, -1), .07, .016, .2), ('B', (-.24, .87), (-.1, .2, -1), .14, .019, .1), ('B', (.33, .52), (.1, .2, -1), .13, .018, .1),
]


def balls():
    """every tear as overlapping balls: the points left standing between two bites are what makes an edge look torn"""
    rng = np.random.default_rng(21); C, R = [], []; T.clear()
    for view, rows in [(v, r) for v, r in TEARS]:
        q = np.array(rows, float); q = curve(q, 6) if len(q) > 2 else np.linspace(q[0], q[-1], 7) if len(q) > 1 else np.repeat(q, 2, 0); P, d = land(view, q[:, 0], q[:, 1]); w = q[:, 2] * WIDER; T.append((P, w, d))
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = 0
        while u <= L[-1] + 1e-6:
            p = np.array([np.interp(u, L, P[:, i]) for i in range(3)]); r = np.interp(u, L, w); C.append(p + rng.normal(0, .10, 3) * r); R.append(r * rng.uniform(.80, 1.12))
            for _ in range(3):
                o = rng.normal(0, 1, 3); o -= d * (o @ d); o /= np.linalg.norm(o); k = rng.uniform(.30, .62); C.append(p + o * r * rng.uniform(.75, 1.25)); R.append(r * k)
            u += r * .55
    return np.array(C, np.float32), np.array(R, np.float32)


T = []


def _down(x, to):
    g = grid()
    for _ in range(8): x = x - g.grad(x[None])[0] * np.clip(g.at(x[None])[0] - to, -.02, .02)
    return x


def strands():
    """dried threads that still bridge the tears"""
    if not T: balls()
    rng = np.random.default_rng(8); o = []
    for P, w, d in T:
        if len(P) < 3: continue
        for k in rng.choice(np.arange(1, len(P) - 1), max(1, len(P) // 8), replace=False):
            t = P[k + 1] - P[k - 1]; t /= np.linalg.norm(t); s = np.cross(t, d); s /= np.linalg.norm(s); s = s + t * rng.uniform(-.8, .8); r = rng.uniform(.0026, .0044); W = w[k] * 1.5
            a, b = P[k] + s * W, P[k] - s * W; g = grid(); a, b = [_down(x, -.012) for x in (a, b)]
            if max(g.at(np.array([a, b]))) > -.006 or np.linalg.norm(a - b) > 5 * W: continue                          # both ends must be rooted in the body
            m = (a + b) / 2 + d * .004 + np.array([0, 0, -.12 * W]); o.append(Tube([(*a, r * 1.6), (*(a * .6 + m * .4), r * .9), (*m, r * .75), (*(b * .6 + m * .4), r), (*b, r * 1.7)], 6))
    return o


def ragged(P): return .0150 * noise(P, .085, 1) + .0085 * noise(P, .036, 5) + .0030 * noise(P, .015, 0)


class Flap:
    """a loose piece of hide: a thin sheet along a curve, rows (x, y, z, half width), with a ragged border that curls"""
    def __init__(s, rows, normal, th=.0088, curl=.35):
        s.q = np.array(curve(rows, 6), np.float32); s.n = unit(np.asarray(normal, float)).astype(np.float32); s.th, s.curl = th, curl; r = s.q[:, 3:4] * 1.5 + .012; s.lo, s.hi = (s.q[:, :3] - r).min(0), (s.q[:, :3] + r).max(0)

    def parts(s, P):
        """height above the middle of the sheet, distance to its border (negative inside)"""
        P = np.asarray(P, np.float32); best = np.full(len(P), 9e9, np.float32); h, b = np.zeros(len(P), np.float32), np.full(len(P), 9., np.float32); w1, w2 = 1 + .42 * noise(P, .034, 1) + .26 * noise(P, .013, 3), .005 * noise(P, .045, 4)
        for a, c in zip(s.q[:-1], s.q[1:]):
            ab = c[:3] - a[:3]; l2 = ab @ ab + 1e-12; t = np.clip((P - a[:3]) @ ab / l2, 0, 1); w = P - a[:3] - t[:, None] * ab; d = (w * w).sum(1); i = d < best
            if not i.any(): continue
            T = ab / np.sqrt(l2); N = unit(s.n - T * (s.n @ T)); best[i] = d[i]; w = w[i]; hh = w @ N; lat = np.sqrt(np.maximum((w * w).sum(1) - hh * hh, 0)); r = (a[3] + (c[3] - a[3]) * t[i]) * w1[i]; h[i] = hh - s.curl * np.minimum(lat / (r + 1e-6), 1.3) ** 2 * r * .5 - w2[i]; b[i] = lat - r
        return h, b

    def __call__(s, P): h, b = s.parts(P); t = np.clip(-b / .018, 0, 1); return np.maximum(np.abs(h) - s.th * .5 * (.58 + .42 * t), b).astype(np.float32)


class Layer:
    """a sheet lying on the hide: everything inside a thick brush stroke, with bites taken out of its hem"""
    def __init__(s, rows, level, th, lift, bites, rng):
        s.f = Tube(rows, 6); s.level, s.th, s.lift = level, th, lift; g = grid(); q = rng.uniform(s.f.lo, s.f.hi, (160000, 3)); q = q[np.abs(s.f(q.astype(np.float32))) < .012]; q = q[np.abs(g.at(q)) < .010]
        C = spread(q, .024, bites); o = s.out(C, s.f); big = np.clip((s.f.hi - s.f.lo).max() / .30, .45, 1); r = rng.uniform(.016, .050, len(C)) * big
        s.bite(C + o * (r * rng.uniform(.0, .75, len(C)))[:, None], r); s.C2, s.R2 = np.zeros((0, 3)), np.zeros(0); s.lo, s.hi = s.f.lo - .01, s.f.hi + .01; s.lobes = []; h = q[np.abs(s(q.astype(np.float32))) < .008]; s.hem = spread(h, .034, 70); s.grow(rng, big); s.mend()

    def bite(s, C, R): s.C, s.R = np.asarray(C, np.float32), np.asarray(R, np.float32); s.tree = cKDTree(s.C)

    def out(s, P, f): e = .006; o = np.stack([f((P + e * u).astype(np.float32)) - f((P - e * u).astype(np.float32)) for u in np.eye(3)], 1); return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-9)

    def grow(s, rng, big):
        """here and there the hem runs out in a broad torn tongue: it belongs to the sheet and lies on the body"""
        g = grid(); O = s.out(s.hem, s); N = g.grad(s.hem) if len(s.hem) else O
        for p, u, n in zip(s.hem, O, N):
            if u[2] > .45 or s.lift < .018 or rng.random() > .12: continue
            d = u - n * (u @ n); d = d / (np.linalg.norm(d) + 1e-9) + np.array((0, 0, -.55)) + rng.normal(0, .25, 3); l = rng.uniform(.045, .120) * big; w = l * rng.uniform(.34, .62); rows = []; x = p - u * w * .8
            for t in (0, .33, .66, 1): rows.append((*x, max(.002, w * np.interp(t, (0, .33, .66, 1), (1, .9, .74, .36)) * rng.uniform(.65, 1.25)))); x = x + unit(d + rng.normal(0, .25, 3)) * l * .4; x = x - g.grad(x[None])[0] * g.at(x[None])[0]
            s.lobes.append(Tube(rows, 4))
        if s.lobes: s.lo, s.hi = np.min([s.lo] + [f.lo for f in s.lobes], 0) - .02, np.max([s.hi] + [f.hi for f in s.lobes], 0) + .02

    def mend(s):
        """close holes in the middle of the sheet and drop crumbs beside it: a sheet has one ragged border and nothing else"""
        from scipy import ndimage as ni
        g = grid(); a = np.maximum(((s.lo - g.lo) / g.h - 6).astype(int), 0); b = ((s.hi - g.lo) / g.h + 7).astype(int); w = np.abs(g.D[tuple(slice(*q) for q in zip(a, b))]) < .0065; ix = np.argwhere(w); P = (ix + a) * g.h + g.lo
        for hole in (1, 0):
            n = s(P.astype(np.float32)) + ragged(P); M = np.zeros(w.shape, bool); M[tuple(ix.T)] = (n > 0) if hole else (n <= 0); lab, k = ni.label(M, np.ones((3, 3, 3))); lab = lab[tuple(ix.T)]; size = np.bincount(lab, minlength=k + 1); size[0] = 0
            for j in np.flatnonzero((size > 0) & (size < min(380, size.max() * .5 if size.max() else 0))):
                q = P[lab == j]; c = q.mean(0); r = np.linalg.norm(q - c, axis=1).max() + .013
                if hole: s.C2, s.R2 = np.r_[s.C2, [c]], np.r_[s.R2, r + .026]
                else: s.bite(np.r_[s.C, [c]], np.r_[s.R, r])

    def above(s, P):
        """1 where the nearest border lies uphill: there the sheet grows out of the hide and has no free edge"""
        e = .006; g = (s.f(P + np.array((0, 0, e), np.float32)) - s.f(P - np.array((0, 0, e), np.float32))) / (2 * e); t = np.clip((g + .10) / .55, 0, 1); return t * t * (3 - 2 * t)

    def __call__(s, P, on=None):
        """on: the same points dropped onto the body"""
        on = P if on is None else on; n = s.f(P); i = np.flatnonzero(n < .03)
        if len(i): d, k = s.tree.query(P[i], k=min(6, len(s.C)), distance_upper_bound=.13); n[i] = np.maximum(n[i], np.where(np.isfinite(d), np.r_[s.R, 0][k] - d, -1).max(1))
        for f in s.lobes:
            i = np.flatnonzero(((on > f.lo - .02) & (on < f.hi + .02)).all(1))
            if len(i): n[i] = np.minimum(n[i], f(on[i]))
        for c, r in zip(s.C2, s.R2): n = np.minimum(n, np.linalg.norm(P - c, axis=1) - r)
        return n.astype(np.float32)


def unit(a): return a / (np.linalg.norm(a) + 1e-9)


def spread(q, gap, n):
    k = []
    for p in q:
        if len(k) >= n: break
        if all(np.linalg.norm(p - x) > gap for x in k): k.append(p)
    return np.array(k).reshape(-1, 3)


def tatters(L):
    """a few long rags that hang off the sheets, no two alike"""
    rng = np.random.default_rng(31); g = grid(); o = []
    for s in L:
        if not len(s.hem): continue
        big = np.clip((s.f.hi - s.f.lo).max() / .32, .35, 1); O = s.out(s.hem, s); N = g.grad(s.hem)
        for p, u, n in zip(s.hem, O, N):
            if u[2] > .35 or s.lift < .024 or rng.random() > .08: continue
            d = u - n * (u @ n); d = d / (np.linalg.norm(d) + 1e-9) * .5 + np.array((0, 0, -1.3)) + n * rng.uniform(.0, .15) + rng.normal(0, .16, 3); d /= np.linalg.norm(d); l = rng.uniform(.060, .150) * big; w = rng.uniform(.011, .024); base = s.level * s.th + s.lift * .45; rows = []; x = p - d * l * .45 + n * (base * .55)
            for t in (0, .25, .5, .75, 1): rows.append((*x, max(.0022, w * np.interp(t, (0, .25, .5, .75, 1), (1.15, .85, 1.0, .62, .30))))); v = d + np.array((0, 0, -.30 * t)) + rng.normal(0, .14, 3); x = x + v / np.linalg.norm(v) * l * 1.45 / 4
            o.append(Flap(rows, n, .0078, rng.uniform(-.2, .7)))
    return o


def layers():
    rng = np.random.default_rng(5); return [Layer(*q, rng) for q in LAYERS]


def strips():
    rng = np.random.default_rng(14); o = []; c = grid()
    for view, (a, b), d, l, w, sag, *flare in STRIPS:
        P, ray = land(view, [a], [b]); p = P[0]; g = c.grad(p[None])[0]; far = flare[0] if flare else 0; face = unit(g * .35 + np.array((0, -1, 0))) if flare else g                 # flaps that stand away show their face to the front
        d = np.array(d, float); d /= np.linalg.norm(d); rows = []; x = p - d * w * 1.4 + g * .002; k = 7; off = .006
        for i in range(k):
            t = i / (k - 1); rows.append((*x, 1.35 * w * np.interp(t, (0, .2, .55, .85, 1), (1.1, .92, .84, .60, .28)) * rng.uniform(.86, 1.14))); dd = d + np.array([0, 0, -sag * t]) + rng.normal(0, .10, 3); x = x + dd / np.linalg.norm(dd) * (l + w) / (k - 1)
            off = .008 + .012 * t + far * t ** 1.3                                                                # they cling to the body, a little proud of it
            for _ in range(6):
                f = c.at(x[None])[0]
                if f < off or (f > off + .02 and d[2] < -.5): x = x + c.grad(x[None])[0] * np.clip(off - f, -.02, .03) * .7
        o.append(Flap(rows, face, .0092, rng.uniform(.1, .6)))
    return o


def cheeks():
    """what is left of the cheeks: bands of dried skin in the corners of the mouth, taut on its left, torn on its right"""
    h = lambda *r: [(*S.H(q[:3]), q[3]) for q in r]; o = []
    for rows, n in ((((.142, -.070, -.085, .020), (.158, -.066, -.140, .0095), (.166, -.066, -.195, .0080), (.176, -.078, -.262, .019)), (.9, -.5, 0)), (((.150, -.030, -.080, .024), (.166, -.020, -.140, .0150), (.174, -.018, -.200, .0140), (.184, -.024, -.250, .022)), (1, -.2, 0)),
                    (((.112, -.118, -.100, .014), (.126, -.112, -.150, .0055), (.138, -.112, -.205, .0050), (.152, -.122, -.262, .013)), (.6, -.8, 0)), (((-.152, -.018, -.070, .024), (-.170, -.010, -.140, .0140), (-.180, -.012, -.195, .0110), (-.188, -.022, -.235, .020)), (-1, -.2, 0)),
                    (((-.140, -.075, -.092, .017), (-.156, -.074, -.135, .0100), (-.160, -.080, -.176, .0040)), (-.9, -.5, 0)), (((-.176, -.070, -.250, .016), (-.172, -.076, -.205, .0085), (-.166, -.084, -.176, .0030)), (-.9, -.5, 0))):
        n = S.HR @ np.array(n, float); o.append(Tube(h(*rows), 7, squash=(n, .50)))
    return o

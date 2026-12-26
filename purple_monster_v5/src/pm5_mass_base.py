"""Heavier body, shared machinery: how the anatomy tables of pm5_mass.py become a sculpt under the approved head. A copy of pm5_body.py with changes, so that the slim body stays as it was.

    python pm5_mass_base.py OUT.npz VOXEL [clay]          clay = only the plain anatomy on a coarse grid, to judge proportions
The head is not modelled here at all. Its surface is taken from the approved sculpt (q_dread.npz and its field) and only the neck, from the jaw line down, is led over into the new body.
Hands: the approved hooked pincers of pm5_hands.py. Hide: the same layers as before, laid on the new body at the same anatomical places.
"""
import os, sys, time
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from multiprocessing import Pool
import pm5_shape as S
import pm5_build as B
import pm5_hands as T
import pm5_polish as Q
import pm5_dread as D
from pm5_shape import step, smin
from pm5_build import smax, G
from pm5_noise import noise
W = D.WORK
# ------------------------------------------------------------------------------------------------ anatomy (metres; creature faces -Y, its left is +X)
#         height, right, left, back, front: high withers, deep narrow rib cage, drawn-in belly, small tucked pelvis
TRUNK = [(2.10, -.11, .12, .17, -.10), (2.04, -.225, .220, .290, -.13), (1.97, -.272, .256, .366, -.138), (1.90, -.274, .256, .384, -.162), (1.80, -.258, .238, .340, -.204), (1.69, -.244, .214, .268, -.216), (1.58, -.226, .176, .200, -.190),
         (1.48, -.214, .138, .160, -.136), (1.37, -.198, .108, .138, -.092), (1.26, -.184, .112, .136, -.080), (1.17, -.160, .120, .134, -.078), (1.115, -.110, .080, .100, -.055), (1.085, -.055, .035, .070, -.030)]          # the rib cage sits crooked on the pelvis: its right flank hangs, the left one is drawn in
#         a limb: place, half depth (front to back), half width
ARM_R = [(-.430, .050, 1.965, .068, .050), (-.444, .062, 1.88, .098, .062), (-.472, .084, 1.76, .116, .082), (-.520, .112, 1.59, .102, .080), (-.556, .142, 1.43, .088, .070), (-.584, .146, 1.325, .098, .080), (-.608, .080, 1.215, .126, .106), (-.621, -.005, 1.105, .118, .104), (-.625, -.080, 1.01, .090, .085)]
ARM_L = [(.392, .030, 1.925, .066, .048), (.403, .040, 1.84, .094, .060), (.431, .026, 1.72, .110, .079), (.468, -.018, 1.56, .096, .076), (.494, -.076, 1.43, .084, .068), (.512, -.128, 1.345, .092, .076), (.535, -.200, 1.235, .115, .097), (.556, -.274, 1.13, .106, .093), (.572, -.340, 1.04, .075, .075)]
LEG_R = [(1.260, -.150, -.050, .100, -.050), (1.180, -.212, -.040, .136, -.090), (1.070, -.260, -.046, .138, -.128), (0.958, -.300, -.074, .126, -.154), (0.862, -.328, -.108, .108, -.156), (0.774, -.348, -.142, .100, -.144), (0.690, -.372, -.160, .108, -.156), (0.600, -.400, -.192, .132, -.128), (0.500, -.430, -.224, .142, -.104), (0.400, -.462, -.254, .136, -.096), (0.310, -.500, -.272, .132, -.112), (0.220, -.552, -.262, .142, -.180)]
LEG_L = [(1.240, .030, .130, .096, -.050), (1.160, .024, .186, .128, -.086), (1.050, .032, .230, .130, -.124), (0.941, .062, .268, .118, -.146), (0.847, .096, .298, .106, -.146), (0.756, .122, .320, .108, -.132), (0.670, .136, .342, .122, -.138), (0.580, .150, .354, .150, -.108), (0.480, .160, .366, .168, -.080), (0.380, .176, .376, .172, -.060), (0.300, .178, .398, .196, -.050), (0.220, .158, .440, .250, -.064)]
#         ridges of bone under the hide: neck to shoulder point (a hard shelf, higher on the right), collar bones
SHELF = [[(-.075, .115, 2.055, .062), (-.205, .130, 2.040, .053), (-.315, .108, 2.018, .041), (-.412, .074, 2.058, .036), (-.474, .056, 2.046, .033)], [(.080, .115, 2.035, .060), (.200, .122, 2.000, .051), (.300, .094, 1.968, .040), (.386, .056, 2.000, .034), (.438, .040, 1.984, .031)],
         [(-.140, -.105, 1.840, .020), (-.176, -.128, 1.896, .026), (-.228, -.122, 1.962, .028), (-.315, -.085, 2.006, .028), (-.448, .010, 2.014, .032)], [(.130, -.105, 1.810, .018), (.166, -.128, 1.864, .025), (.216, -.122, 1.926, .027), (.300, -.085, 1.964, .027), (.418, .002, 1.960, .030)]]
SPINE = [(.000, .200, 2.080), (.014, .335, 1.985), (.028, .384, 1.890), (.038, .345, 1.780), (.030, .275, 1.665), (.006, .214, 1.550), (-.022, .170, 1.440), (-.034, .145, 1.330), (-.026, .135, 1.220)]          # it wanders a little from the middle
BLADES = [((-.130, .34, 1.985), (-.312, .19, 2.000), (-.215, .25, 1.690)), ((.150, .31, 1.905), (.292, .18, 1.935), (.222, .22, 1.680))]          # shoulder blades, flat under the hide: inner, outer and lower corner; the right one is pushed up
#         ribs: side, height at the back and in front, how far they stand out
RIBS = [(-1, 1.860, 1.770, .004), (-1, 1.785, 1.685, .005), (1, 1.835, 1.750, .004), (1, 1.755, 1.665, .005), (-1, 1.712, 1.600, .006), (-1, 1.640, 1.520, .010), (-1, 1.572, 1.462, .013), (1, 1.680, 1.585, .006), (1, 1.618, 1.500, .011), (1, 1.545, 1.462, .009)]
CORDS = [[(-.465, .120, 1.930, .022), (-.490, .165, 1.780, .032), (-.505, .180, 1.600, .026), (-.560, .200, 1.420, .020), (-.580, .216, 1.335, .024)], [(-.465, -.040, 1.900, .020), (-.505, -.022, 1.760, .032), (-.520, .020, 1.590, .024), (-.585, .070, 1.390, .018), (-.625, .020, 1.240, .022)],
         [(-.580, .214, 1.335, .026), (-.600, .160, 1.215, .030), (-.610, .060, 1.090, .024)], [(-.640, .060, 1.290, .022), (-.668, .000, 1.190, .032), (-.672, -.085, 1.080, .024)],
         [(.428, .100, 1.900, .020), (.450, .118, 1.760, .030), (.462, .080, 1.590, .024), (.500, .010, 1.420, .018), (.515, -.058, 1.340, .022)], [(.428, -.050, 1.870, .018), (.468, -.060, 1.740, .030), (.485, -.085, 1.570, .022), (.530, -.150, 1.400, .016), (.565, -.225, 1.270, .020)],
         [(.515, -.060, 1.342, .024), (.535, -.125, 1.235, .026), (.560, -.225, 1.115, .020)], [(.560, -.170, 1.310, .020), (.590, -.250, 1.200, .028), (.600, -.330, 1.105, .020)]]
#         hip bones, tendons of the thighs, knees, shins
LEGS = [[(-.018, .128, 1.270, .036), (-.016, .112, 1.170, .046), (-.014, .080, 1.080, .044), (-.013, .040, 1.045, .034)], [(-.140, -.060, 1.195, .018), (-.160, .025, 1.240, .020), (-.105, .118, 1.250, .018)], [(.112, -.060, 1.180, .016), (.130, .025, 1.220, .018), (.075, .118, 1.235, .016)],
        [(-.120, .135, 1.140, .028), (-.170, .150, 0.984, .032), (-.215, .125, 0.839, .026), (-.245, .120, 0.700, .020)], [(.090, .128, 1.130, .026), (.130, .140, 0.975, .030), (.180, .120, 0.831, .024), (.215, .130, 0.690, .020)],
        [(-.170, -.070, 1.120, .026), (-.195, -.130, 0.966, .034), (-.235, -.148, 0.823, .026), (-.262, -.150, 0.700, .034), (-.300, -.128, 0.610, .024), (-.352, -.112, 0.440, .020)], [(.120, -.068, 1.100, .024), (.150, -.124, 0.949, .032), (.198, -.136, 0.815, .024), (.236, -.136, 0.685, .032), (.255, -.112, 0.590, .022), (.272, -.085, 0.440, .018)]]
#         hollows: place, half size, how soft: above the hip bones, beside the lower spine, behind the hips, under the shoulder shelf, under the collar bones, below the ribs
HOLLOWS = [((-.262, .060, 1.350), (.060, .130, .070), .040), ((.180, .030, 1.390), (.066, .130, .085), .040), ((-.095, .205, 1.400), (.045, .060, .120), .035), ((.045, .205, 1.380), (.045, .060, .120), .035), ((-.225, .160, 1.090), (.060, .070, .090), .040), ((.195, .153, 1.080), (.058, .068, .090), .040),
           ((-.262, -.165, 1.900), (.055, .055, .045), .030), ((.248, -.165, 1.866), (.052, .055, .042), .030), ((-.010, -.200, 1.420), (.130, .100, .110), .045), ((-.268, -.030, 1.800), (.045, .110, .080), .040), ((.250, -.060, 1.700), (.050, .100, .070), .040)]
#         dried web in the armpit, one thick sheet between upper arm and rib cage
WEBS = [((-.235, .050, 1.930), (-.470, .062, 1.890), (-.235, .045, 1.765)), ((.220, .050, 1.905), (.425, .040, 1.860), (.212, .035, 1.750))]
#         what carries the arm: flat mass between rib cage and shoulder, under the shelf
GIRDLE = [[(-.170, .045, 1.915, .135), (-.300, .055, 1.935, .118), (-.385, .055, 1.945, .096), (-.458, .050, 1.935, .078)], [(.170, .045, 1.895, .130), (.290, .055, 1.905, .113), (.355, .045, 1.903, .092), (.422, .035, 1.895, .075)]]
# ------------------------------------------------------------------------------------------------ building the anatomy


class Limb(T.Claw):
    """a limb with an oval section along a path"""
    def __init__(s, rows): super().__init__([(a, b, c, d, w) for a, b, c, d, w in rows]); m = max(s.a.max(), s.b.max()) + .02; s.lo, s.hi = s.p.min(0) - m, s.p.max(0) + m
    def __call__(s, P): return super().__call__(P)[0]


def vertebrae(size=1):
    """the spine as a row of blunt knots, every 6 to 7 cm"""
    p = np.array(SPINE); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, t[-1], 150); q = np.stack([np.interp(u, t, p[:, k]) for k in range(3)], 1); q = ndimage.gaussian_filter1d(q, 5, axis=0, mode='nearest'); knot = np.abs(np.sin(np.pi * u / .078 + 1.1 * np.sin(u * 7))) ** .7 * (.75 + .25 * np.sin(u * 23))
    return S.Tube([(*a, size * (.014 + .016 * k * w)) for a, k, w in zip(q[::3], knot[::3], np.interp(u[::3], (0, .12, .35, .55, .78, .88), (.2, .7, 1, 1.25, 1.1, .1)))], 2)


class Plate:
    """a flat bone with three rounded corners"""
    def __init__(s, c, r): s.c = np.array(c, float); s.r = r; s.lo, s.hi = s.c.min(0) - r, s.c.max(0) + r
    def __call__(s, P):
        a, b, c = s.c; n = np.cross(b - a, c - a); n /= np.linalg.norm(n); h = (P - a) @ n; q = P - h[:, None] * n; ins = np.ones(len(P), bool); e = np.full(len(P), 9.)
        for i, j in ((a, b), (b, c), (c, a)): g = j - i; ins &= np.cross(g, q - i) @ n >= 0; t = np.clip((q - i) @ g / (g @ g), 0, 1); e = np.minimum(e, np.linalg.norm(q - i - t[:, None] * g, axis=1))
        return np.hypot(h, np.where(ins, 0, e)) - s.r


def rib(side, zb, zf, out):
    """a shallow ridge that runs round the flank, falling forwards"""
    a = np.radians(np.linspace(74, -66, 13)); s = S.Stack(TRUNK, 2.3); z = np.interp(np.linspace(0, 1, 13), (0, 1), (zb, zf)) - .012 * np.sin(np.linspace(0, np.pi, 13)); cx, rx, cy, ry = (q(z) for q in s.f); r = .013 + .004 * np.sin(np.linspace(.3, 2.8, 13)); return S.Tube([(x, y, h, k) for x, y, h, k in zip(cx + side * (rx - .013 + out) * np.cos(a), cy + (ry - .013 + out) * np.sin(a), z, r)], 4)


def rest(rows, f, sink=.35, ends=.9, it=8):
    """lays a cord or bone onto the surface: its middle lies `sink` of its thickness below it, its ends deeper, so that they run out into the hide"""
    r = np.array(rows, float); t = np.linspace(-1, 1, len(r)) if len(r) > 1 else np.zeros(1); k = sink + (ends - sink) * np.abs(t) ** 3; p = r[:, :3].copy(); e = .008
    for _ in range(it): g = np.stack([f(p + d) - f(p - d) for d in np.eye(3) * e], 1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; p -= np.clip(f(p) + k * r[:, 3], -.02, .02)[:, None] * g
    return np.c_[p, r[:, 3]]


OLD = {}
def kin():
    """the approved sculpt's points: head and not head. The label of the sculpt stops above the tip of the jaw, so the jaw bone is counted in here"""
    if not OLD:
        q = np.load(W + '/q_dread.npz'); v, head = q['v'], q['part'] == 5; i = np.flatnonzero((v[:, 2] > 1.80) & (v[:, 2] < 1.97) & (np.abs(v[:, 0] - .02) < .17) & (v[:, 1] < -.10)); jaw = np.min([S.Tube(t)(v[i].astype(float)) for t in D.JAW], 0); head[i[jaw < .013]] = True; OLD.update(v=v, part=q['part'], head=head); OLD['th'], OLD['tb'] = cKDTree(q['v'][OLD['head']]), cKDTree(q['v'][~OLD['head']][::3])
    return OLD


def share(P):
    """1 on the head, 0 on the body, falling off over the neck"""
    o = kin(); a, _ = o['th'].query(P, workers=4, distance_upper_bound=.16); b, _ = o['tb'].query(P, workers=4, distance_upper_bound=.16); a, b = np.minimum(a, .16), np.minimum(b, .16); return np.where(a >= .16, 0, step(b - a, -.045, -.004))


def build(h=S.STEP):
    """the new body on a grid of its own: distance and part"""
    n = np.ceil((S.HI - S.LO) / h).astype(int); ax = [S.LO[i] + h * np.arange(n[i]) for i in range(3)]; F = np.full(n, .2, np.float64); near = np.full(n, .2, np.float32); part = np.zeros(n, np.int8)

    def put(fn, lo, hi, k, idx=None, cut=False, m=.08):
        a = [max(0, int(np.floor((lo[i] - m - S.LO[i]) / h))) for i in range(3)]; b = [min(n[i], int(np.ceil((hi[i] + m - S.LO[i]) / h))) for i in range(3)]; s = tuple(slice(i, j) for i, j in zip(a, b)); q = np.stack(np.meshgrid(*[ax[i][s[i]] for i in range(3)], indexing='ij'), -1).reshape(-1, 3); d = fn(q).reshape(F[s].shape)
        if cut: F[s] = smax(F[s], -d, k); return
        d = np.minimum(d, .2)
        if idx is not None: t = d < near[s]; part[s] = np.where(t, idx, part[s]); near[s] = np.minimum(near[s], d)
        F[s] = smin(F[s], d, k)
    tb = lambda q, k, i=None: put(q, q.lo, q.hi, k, i)
    here = lambda p: ndimage.map_coordinates(F, ((p - S.LO) / h).T, order=1, mode='nearest')
    put(S.Stack(TRUNK, 2.25, (.05, .03)), (-.29, -.22, .98), (.27, .32, 2.15), .001, 0); tb(S.Tube(S.NAPE), .06, 0)
    for t in SHELF[:2]: tb(S.Tube(t), .028, 0)
    for t in SHELF[2:]: tb(S.Tube(t), .026)
    for t in BLADES: tb(Plate(np.stack([rest([(*c, .026)], here, k, k)[0, :3] for c, k in zip(t, (.30, .75, .0))]), .026), .040)
    for r in RIBS: tb(rib(*r), .028)
    legs = [S.Stack([r for r in old if r[0] < min(new)[0] - .04] + new, 2.3, (.02, .05), fit) for old, new, fit in ((S.LEG_R, LEG_R, None), (S.LEG_L, LEG_L, S.DOWN))]
    for s, lo, hi, i in ((legs[0], (-.60, -.36, -.03), (-.03, .18, 1.38), 3), (legs[1], (.02, -.18, -.05), (.58, .39, 1.36), 4)): put(s, lo, hi, .055, i)
    for i, t in enumerate(LEGS): tb(S.Tube(rest(t, here, .35 if i else .15)), .022 if i else .055)          # first the wedge of the tail bone
    for c, r, k in HOLLOWS: put(lambda P, c=np.array(c), r=r: D.ell(P, c, r), np.array(c) - r, np.array(c) + r, k, cut=True)
    tb(S.Tube(rest(vertebrae().q[::2], here, .12, 1.)), .016)
    for rows, i in ((ARM_R, 1), (ARM_L, 2)): tb(Limb(rows), .060, i)
    for t in GIRDLE: tb(S.Tube(t), .045)
    for t in WEBS: tb(Plate(t, .040), .050)
    for t in CORDS: tb(S.Tube(rest(t, here, .30)), .018)
    return F.astype(np.float32), part, ax


def anatomy(h=S.STEP):
    """new body, approved head: where the head begins the approved measures take over"""
    F, part, ax = build(h); lo, hi = [np.round((q - S.LO) / h).astype(int) for q in (np.array([-.40, -.50, 1.70]), np.array([.40, .30, 2.52]))]; b = tuple(slice(max(0, i), min(j, k)) for i, j, k in zip(lo, hi, F.shape)); P = np.stack(np.meshgrid(*[ax[i][b[i]] for i in range(3)], indexing='ij'), -1).reshape(-1, 3); w = share(P)
    F[b] = (F[b].ravel() * (1 - w) + S.look(P) * w).reshape(F[b].shape); part[b] = np.where((S.look(P, 'part', 0) == 5) & (w > .5), 5, part[b].ravel()).reshape(F[b].shape); return F, part, ax


E, GRID, OPEN, BARE = {}, 'body_grid', None, []          # measures of both bodies; name of the file with the plain anatomy; more open places and bones in them
def extents(D_, part, h):
    """for every part: how far it reaches at each height (x and y, two sides each)"""
    out = {}
    for i in range(5):
        a = np.full((D_.shape[2], 4), np.nan)
        for z in range(D_.shape[2]):
            k = (D_[:, :, z] < 0) & (part[:, :, z] == i)
            if k.sum() > 20: x, y = np.flatnonzero(k.any(1)), np.flatnonzero(k.any(0)); a[z] = (S.LO[0] + h * x[0], S.LO[0] + h * x[-1], S.LO[1] + h * y[0], S.LO[1] + h * y[-1])
        ok = np.flatnonzero(~np.isnan(a[:, 0])); a = np.stack([np.interp(np.arange(len(a)), ok, a[ok, j]) for j in range(4)], 1); out[i] = ndimage.gaussian_filter1d(a, 4, axis=0, mode='nearest')
    return out


def earlier(P, part):
    """the same anatomical place on the approved body: where in the drawing's hide a point of the new body belongs"""
    q = P.copy(); z = np.clip((P[:, 2] - S.LO[2]) / S.STEP, 0, len(E['old'][0]) - 1)
    for i in range(5):
        k = part == i
        if not k.any(): continue
        a, b = [np.stack([np.interp(z[k], np.arange(len(t[i])), t[i][:, j]) for j in range(4)], 1) for t in (E['new'], E['old'])]
        for j in (0, 1): u = (P[k, j] - (a[:, 2 * j] + a[:, 2 * j + 1]) / 2) / (a[:, 2 * j + 1] - a[:, 2 * j]) * 2; q[k, j] = (b[:, 2 * j] + b[:, 2 * j + 1]) / 2 + u * (b[:, 2 * j + 1] - b[:, 2 * j]) / 2
    return q


CROTCH = np.array([-.012, .050, 1.075]), np.array([.125, .235, .150])
_old = D.combine
def combine(P):
    """the approved layers of hide on the new body, no fold in closed hide deeper than 1.5 cm; in open places spine and ribs lie bare, and between the legs the hide is tight and plain"""
    F, m, e, sink, deep = _old(P); d = S.look(P); b = B.near(G['bones'], P, .06) + .0030 * noise(P, .022, 1) + .0014 * noise(P, .009, 2); F = smin(F, smax(b, d + .013, .006), .007); shut = step(m, .006, .018) * (S.look(P, 'part', 0) != 5); F = smin(F, d + .0145 + .0025 * noise(P, .04, 3) + .06 * (1 - shut), .004); q = 1 - step(np.linalg.norm((P - CROTCH[0]) / CROTCH[1], axis=1), .55, 1.); return F + (d + B.INSET - .004 + .0025 * noise(P * (1, 1, .7), .030, 1) + .0015 * noise(P, .011, 2) - F) * q, np.maximum(m, -.05 + .07 * q), np.where(q > .3, -9, e), sink, deep


def fewer(pool, small=1300):
    """settles the edge of the hide, then closes what is left of small gaps: a few large tears instead of many holes"""
    Q.settle(pool); M, d = G['M'], S._G['D']; l, k = ndimage.label((np.abs(d) < .010) & (M < 0)); size = np.bincount(l.ravel(), minlength=k + 1); size[0] = 10 ** 9; bad = ndimage.binary_dilation(size[l] < small, iterations=4) & (np.abs(d) < Q.BAND); M = np.where(bad, np.maximum(M, .014), M); G['M'] = np.where(np.abs(d) < Q.BAND, ndimage.gaussian_filter(M, .8), M).astype(np.float32); S._G['M'] = G['M']; print('    small gaps closed', int((size < small).sum()), 'left', k - int((size < small).sum()))


SINEWS = [([(-.13, .02, 2.12), (-.26, .05, 2.09), (-.43, .04, 2.09), (-.53, .04, 1.90), (-.55, .08, 1.62), (-.61, .10, 1.42)], .019, .009), ([(-.10, .20, 2.04), (-.22, .28, 1.99), (-.34, .22, 1.92), (-.46, .18, 1.76), (-.55, .20, 1.56), (-.60, .20, 1.40)], .018, .008), ([(-.05, .33, 1.96), (-.15, .34, 1.84), (-.21, .27, 1.70), (-.22, .20, 1.54)], .015, .008),
          ([(.13, .02, 2.09), (.24, .04, 2.04), (.40, .02, 2.02), (.49, .00, 1.84), (.49, -.03, 1.60)], .018, .009), ([(.10, .20, 2.02), (.22, .25, 1.95), (.32, .19, 1.86), (.42, .13, 1.72), (.49, .06, 1.52), (.52, -.02, 1.38)], .018, .008), ([(-.18, .12, 1.22), (-.20, .16, 1.06), (-.24, .13, .86), (-.28, .13, .66), (-.36, .14, .46)], .015, .007),
          ([(.14, .11, 1.20), (.17, .15, 1.04), (.21, .12, .84), (.24, .14, .64), (.28, .17, .44)], .015, .007), ([(-.15, -.06, 1.20), (-.21, -.14, 1.02), (-.25, -.15, .80), (-.30, -.13, .58)], .014, .007), ([(.12, -.06, 1.18), (.17, -.13, 1.00), (.22, -.14, .78), (.26, -.11, .56)], .014, .007)]


def prepare():
    """head and measures of the approved body first, then the new body takes its place"""
    D.prepare(); E['old'] = extents(S._G['D'], S._G['part'], S.STEP); lumps, hide, mantle = B.lumps, B.hide, Q.mantle; F, part, ax = anatomy(); S._G.update(D=F, part=part, soft=ndimage.gaussian_filter(F, 3.0), trunk=ndimage.gaussian_filter((part == 0).astype(np.float32), 5.0)); E['new'] = extents(F, part, S.STEP)

    collar = [S.Tube(t) for t in SHELF[2:]]

    def lay(P, n, part):                                         # the drawn gaps stay at their places, but the pelvis is closed behind: two holes there only drew the eye to it
        m = hide(earlier(P, part), n, part); z = P[:, 2]; shut = np.maximum(step(n[:, 1], -.05, .40) * step(z, .80, .92) * (1 - step(z, 1.30, 1.40)) * np.isin(part, (0, 3, 4)), step(n[:, 1], .0, .35) * step(z, 1.68, 1.74) * np.isin(part, (0, 1, 2))); shut = np.maximum(shut, step(-n[:, 1], -.1, .3) * step(P[:, 0], .12, .18) * step(z, 1.74, 1.80)); shut = np.maximum(shut, step(-np.min([c(P) for c in collar], 0), -.030, -.008) * np.isin(part, (0, 1, 2))); m = np.maximum(m, -.05 + .075 * shut); return m if OPEN is None else OPEN(P, n, part, m)          # and hide is stretched over the collar bones down to the breastbone
    G['bones'] = [S.Tube(rest(q, lambda p: S.look(p) + .034, .15, .8)) for q in [vertebrae(1.25).q[::2]] + [rib(*r).q[::4] for r in RIBS]] + [S.Tube(rest(q, lambda p: S.look(p) + .016, .15, .8)) for q in BARE]; D.combine = combine; B.hide = lay; B.lumps = lambda P, n, part: (.80 - .30 * S.look(P, 'trunk')) * lumps(earlier(P, part), n, part); Q.SINEWS = SINEWS; G['sinews'] = Q.sinews()


def pockets(F, h, A):
    """narrow gaps that run deeper than the hide end in pinholes and tunnels: those are filled up to 8 mm under the surface of the body"""
    k = 9; O = ndimage.maximum_filter(ndimage.minimum_filter(F, k), k); on = np.argwhere((F > -.002) & (F - O > .0005)); t = tuple(on.T); d = np.concatenate([S.look(A + h * p) for p in np.array_split(on, 40)]); w = step(-d, .006, .010) * (S.look(A + h * on, 'part', 0) != 5); F[t] = F[t] * (1 - w) + O[t] * w; print('pockets filled', int((w > .5).sum())); return F


def splice(F, h, A):
    """the approved head goes in from its own field, grid point by grid point; only the neck is mixed. Below the jaw the chest keeps clear of it, so that the bend does not draw threads between them"""
    K = np.load(W + '/q_dread_field.npy').astype(np.float32); assert K.shape == F.shape; lo, hi = [np.round((np.array(q) - A) / h).astype(int) for q in ((-.36, -.48, 1.76), (.36, .24, 2.50))]; b = tuple(slice(i, min(j, k)) for i, j, k in zip(lo, hi, F.shape))
    new, old = F[b].copy(), K[b]; on = np.argwhere((np.abs(new) < .0299) | (np.abs(old) < .0299) | (new * old < 0)); P = A + h * (on + [q.start for q in b]); t = tuple(on.T); w = np.zeros(new.shape, np.float32); w[t] = share(P)
    o = kin(); under = (P[:, 2] < 1.94) & (P[:, 1] < -.14); Q_ = P[under]; da, db = o['th'].query(Q_, workers=4)[0], o['tb'].query(Q_, workers=4)[0]; u = tuple(on[under].T); gap = np.clip(.016 * step(-Q_[:, 2], -1.94, -1.91) * step(-Q_[:, 1], .14, .17) - da, -.03, .03); new[u] = np.maximum(new[u], gap); old = old.copy(); old[u] = np.where(db < da - .001, np.maximum(old[u], gap), old[u])
    F[b] = np.where(w >= 1, old, new * (1 - w) + old * w); return F


def main():
    t0 = time.time(); out, h = sys.argv[1], float(sys.argv[2]); ref = W + '/body_ref.npz'
    if 'clay' in sys.argv:
        if os.path.exists(ref): S._G.update(np.load(ref).items()); T.setup('twin')
        else: D.prepare(); np.savez(ref, **{k: S._G[k] for k in ('D', 'part')})
        F, part, ax = anatomy(h); q = np.stack(np.meshgrid(*ax, indexing='ij'), -1); s = (ax[0] < -.36) | (ax[0] > .28); lim = q[..., 2] < 1.2; lim &= (q[..., 0] < -.36) | (q[..., 0] > .28); P = q[lim]; dh = T.hand(P)[0]; claw = np.zeros(F.shape, np.float32); claw[lim] = step(F[lim] - dh, -.004, .004); F[lim] = smin(F[lim], dh, .016)
        v, f, N = T.surface(np.clip(F, -.03, .03), S.LO, h); from_ = lambda K: ndimage.map_coordinates(K, ((v - S.LO) / h).T, order=0, mode='nearest'); np.savez(out, v=v, f=f, n=N, part=from_(part).astype(np.float32), claw=from_(claw), voxel=h); print('clay', len(v), f'{time.time() - t0:.0f} s'); sys.exit()
    trial = abs(h - float(np.load(W + '/q_dread.npz')['voxel'])) > 1e-6; prepare(); trial or np.savez(W + f'/{GRID}.npz', D=S._G['D']); print('anatomy ready', f'{time.time() - t0:.0f} s', flush=True)          # a trial on a coarser grid has no spliced head
    with Pool(4) as p: fewer(p)
    A, Z = Q.A, Q.Z; n = np.ceil((Z - A) / h).astype(int); w = max(3, n[2] // 64); print('hide settled', f'{time.time() - t0:.0f} s', flush=True)
    with Pool(4) as p: F = np.concatenate(p.map(D._slab, [(A + (0, 0, i * h), (n[0], n[1], min(w, n[2] - i)), h) for i in range(0, n[2], w)], chunksize=1), 2)
    print('field', F.shape, f'{time.time() - t0:.0f} s', flush=True); F = F if trial else splice(pockets(Q.sturdy(F, h), h, A), h, A); np.save(out.replace('.npz', '_field.npy'), F.astype(np.float16)); v, f, N = T.surface(F, A, h); v = B.smooth(v, f, 5).astype(np.float32); N = B.normals(v, f); print('surface', f'{time.time() - t0:.0f} s', flush=True)
    with Pool(4) as p: K = np.concatenate(p.map(D._vert, np.array_split(v.astype(float), max(4, len(v) // 50000)), chunksize=1))
    np.savez(out, v=v, f=f.astype(np.int32), n=N.astype(np.float32), origin=np.array(A), voxel=h, bones=np.concatenate([t.q for t in G['bones']]), **{k: K[:, i] for i, k in enumerate(D.NAMES)}); print('vertices', len(v), 'triangles', len(f), f'{time.time() - t0:.0f} s', v.min(0).round(3), v.max(0).round(3))


if __name__ == '__main__': main()

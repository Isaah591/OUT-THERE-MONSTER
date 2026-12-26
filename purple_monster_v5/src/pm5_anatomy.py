"""The original heavy body with an anatomy: bones and muscle groups laid on its own form, so that mass is added where a body carries it and none is carved away.

    python pm5_anatomy.py sculpt VOXEL          -> q_x_anatomy
    python pm5_anatomy_skin.py                  -> sk_x_anatomy
    python pm5_anatomy.py finish                -> s_x_anatomy: colour, approved head point by point, the original's stance

What the original lacks (measured slice by slice): its legs are thickest at the knee, its upper arms have half the section of its forearms, the waist half that of the chest,
and the seat stands behind the small of the back as a ball of its own. The groups below put the weight into thigh, calf, upper arm, flank and loin and run into each other.
Coordinates are those of the standing sculpt before its pose: metres, the creature faces -Y, its left is +X. The approved head and the pincers are guarded.
"""
import sys, time
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import pm5_shape as S
import pm5_explore_base as X
from pm5_shape import step, smin
from pm5_noise import noise
from pm5_explore_base import Ell
from pm5_explore import normal, rough, spine


class Muscle:
    """a flat spindle along a line: half width across, half thickness outwards, both changing on the way, with shallow clefts between its fibre bundles"""
    def __init__(s, c, n, w, h, fib=0, deep=.004, seed=0, flat=2.0):
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = t + np.arange(len(t)) * 1e-9; u = np.linspace(0, t[-1], max(8, int(t[-1] / .005))); at = lambda q: PchipInterpolator(t, q)(u); s.c, n, s.w, s.h = at(c), at(n), at(w), at(h)
        d = np.gradient(s.c, axis=0); s.d = d / np.linalg.norm(d, axis=1)[:, None]; n = n - (n * s.d).sum(1)[:, None] * s.d; s.n = n / np.linalg.norm(n, axis=1)[:, None]; s.b = np.cross(s.d, s.n); s.u = u / t[-1]; s.len = t[-1]; r = np.maximum(s.w, s.h)[:, None]; s.lo, s.hi = (s.c - r).min(0), (s.c + r).max(0); s.t = cKDTree(s.c); s.fib, s.deep, s.seed, s.flat = fib, deep, seed, flat

    def __call__(s, P):
        out = np.full(len(P), .2); e, j = s.t.query(P, workers=4, distance_upper_bound=max(s.w.max(), s.h.max()) + .07); k = np.flatnonzero(np.isfinite(e)); j = j[k]; q = P[k] - s.c[j]; w, h = s.w[j], s.h[j]; a, b, l = (q * s.b[j]).sum(1), (q * s.n[j]).sum(1), (q * s.d[j]).sum(1); m = np.minimum(w, h); f = s.flat; r = (np.abs(a / w) ** f + np.abs(b / h) ** f + np.abs(l / m) ** f + 1e-12) ** (1 / f); g = np.sqrt((a / w ** 2) ** 2 + (b / h ** 2) ** 2 + (l / m ** 2) ** 2) + 1e-6; d = np.where(r > .15, (r - 1) * np.minimum(r / g, np.maximum(w, h) * 1.2), -m)
        if s.fib:
            x = (a / w * .5 + .5) * s.fib + .55 * noise(P[k], .085, 2, 900 + s.seed) + .3 * np.sin(s.u[j] * 5 + s.seed); i = np.abs(x - np.round(x)) / s.fib * 2 * w; c = np.exp(-(i / .0065) ** 2); on = step(np.sin(np.pi * s.u[j]), .10, .55) * step(noise(P[k], .10, 1, 950 + s.seed), -.10, .45); d = d + s.deep * c * on
        out[k] = d; return out


class Body(X.Form):
    """the original's form, with a limb or the trunk addressed by height and angle"""
    def __init__(s):
        super().__init__(); s.mid = {}
        for i in (1, 2, 3, 4):
            m = (s.D0 < 0) & (s.part == i); a = m.sum((0, 1)); k = np.flatnonzero(a > 40); s.mid[i] = (s.ax[2][k], ndimage.gaussian_filter1d((m.sum(1)[:, k] * s.ax[0][:, None]).sum(0) / a[k], 3), ndimage.gaussian_filter1d((m.sum(0)[:, k] * s.ax[1][:, None]).sum(0) / a[k], 3))
        near = s.part[tuple(ndimage.distance_transform_edt(s.D0 > 0, return_distances=False, return_indices=True))]; s.own = near.astype(np.int8); s.now = 0; s.way = np.zeros((3,) + s.n, np.int8); s.way[2] = 127

    def add(s, fn, k=.02, idx=None, m=.06):
        b, P = s.box(fn.lo, fn.hi, m); d = fn(P).reshape(s.F[b].shape); t = (d < s.F[b]) & (d < .04); s.own[b] = np.where(t, s.now, s.own[b])
        if isinstance(fn, Muscle):
            j = fn.t.query(P[t.ravel()], workers=4)[1]
            for i in range(3): s.way[i][b][t] = np.round(127 * fn.d[j, i]).astype(np.int8)          # which way the flesh runs here
        s.F[b] = smin(s.F[b], d, k)

    def at(s, i, z, a):
        """point on limb i at height z; a in degrees: 0 outside, 90 front, 180 inside, -90 back"""
        c = np.array([np.interp(z, s.mid[i][0], s.mid[i][1]), np.interp(z, s.mid[i][0], s.mid[i][2]), z]); a = np.radians(a); side = -1 if i in (1, 3) else 1; d = np.array([side * np.cos(a), -np.sin(a), 0]); r = np.linspace(.03, .32, 120); f = s.here(c + r[:, None] * d); k = np.flatnonzero(f > 0); return c + (r[k[0]] if len(k) else .12) * d

    def lie(s, rows, sink=.35, k=.014, fib=0, deep=.004, seed=0, flat=2.0, limb=None, tight=False, ends=.75, grow=1.):
        """lays a muscle on the form. rows: x, y, z, half width, half thickness; on a limb: height, angle, half width, half thickness"""
        r = np.array(rows, float)
        if limb: r = np.c_[np.array([s.at(limb, *q[:2]) for q in r]), r[:, 2:]]
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:, :3], axis=0), axis=1))]; u = np.linspace(0, t[-1], max(9, int(t[-1] / .03))); r = np.stack([PchipInterpolator(t, r[:, i])(u) for i in range(5)], 1); r[:, 3:] *= grow; v = np.abs(np.linspace(-1, 1, len(r))) ** 3; deepness = (sink + (ends - sink) * v) * r[:, 4]; p = r[:, :3].copy()
        for _ in range(8): p -= np.clip(s.here(p) + deepness, -.02, .02)[:, None] * normal(s, p)
        p = ndimage.gaussian_filter1d(p, .8, axis=0, mode='nearest'); n = ndimage.gaussian_filter1d(normal(s, p, .024), 1.5, axis=0, mode='nearest'); m = Muscle(p, n, r[:, 3], r[:, 4], fib, deep, seed, flat); s.add(m, k)
        if tight: s.tight.append(np.c_[p, np.minimum(r[:, 3], r[:, 4])])
        return m

    def knob(s, c, r, k=.018, limb=None, sink=.4, yaw=0, tilt=0):
        """a bone end under the hide"""
        p = s.at(limb, *c) if limb else np.array(c, float); r = np.array(r, float); q = p[None].copy()
        for _ in range(8): q -= np.clip(s.here(q) + sink * r.min(), -.02, .02)[:, None] * normal(s, q)
        s.add(Ell(q[0], r, yaw, tilt), k); s.tight.append(np.r_[q[0], r.min() * .9][None].repeat(2, 0) + np.array([[0, 0, -.004, 0], [0, 0, .004, 0]])); return q[0]


# ------------------------------------------------------------------------------------------------ the groups
def trunk(s):
    s.now = 0
    L = s.lie
    # loin, flanks and belly carry weight: no pinched waist, no shelf above the hips, no step behind the small of the back
    L([(-.070, .240, 1.660, .060, .050), (-.075, .245, 1.560, .075, .075), (-.080, .250, 1.450, .080, .085), (-.085, .290, 1.330, .070, .055), (-.080, .320, 1.220, .040, .030)], .30, .030, 3, .005, 1); L([(.070, .240, 1.640, .058, .050), (.070, .245, 1.540, .072, .072), (.072, .245, 1.440, .076, .080), (.078, .280, 1.320, .066, .052), (.072, .310, 1.210, .038, .028)], .30, .030, 3, .005, 2)          # long muscles of the back
    for q, i in (([(-.240, .150, 1.680, .080, .045), (-.230, .110, 1.560, .115, .076), (-.215, .070, 1.440, .125, .092), (-.255, .040, 1.330, .095, .056), (-.275, .010, 1.230, .050, .028)], 3), ([(.220, .140, 1.660, .076, .042), (.205, .100, 1.540, .110, .074), (.190, .060, 1.430, .120, .094), (.210, .030, 1.320, .092, .058), (.230, .000, 1.220, .048, .028)], 4)): L(q, .30, .030, 0, .004, i)
    L([(-.010, -.190, 1.660, .100, .050), (-.012, -.165, 1.540, .165, .095), (-.020, -.150, 1.410, .190, .125), (-.022, -.140, 1.290, .165, .110), (-.012, -.120, 1.170, .100, .055)], .32, .045)


def chest(s):
    s.now = 0
    L = s.lie
    # ribs: broad and low, a cage under flesh, not a row of grooves
    from pm5_explore import rib
    for sd, z0, z1, r, a1 in ((-1, 1.700, 1.560, .026, -40), (-1, 1.625, 1.485, .027, -34), (-1, 1.550, 1.425, .025, -22), (1, 1.770, 1.660, .025, -72), (1, 1.695, 1.575, .027, -62), (1, 1.620, 1.500, .027, -46), (1, 1.545, 1.430, .024, -28)):
        q = rib(s, sd, z0, z1, r, a0=48, a1=a1); s.add(X.Cord(X.rest(q, s.here, .30, .9)), .020)
    L([(.000, -.215, 1.860, .034, .024), (.004, -.235, 1.760, .040, .030), (.006, -.235, 1.660, .040, .032), (.004, -.215, 1.580, .026, .022)], .35, .020)          # breastbone
    L([(-.020, -.225, 1.600, .030, .018), (-.100, -.210, 1.545, .044, .026), (-.180, -.170, 1.485, .046, .028), (-.250, -.090, 1.440, .032, .020)], .40, .028, 0, .004, 9); L([(.040, -.225, 1.590, .028, .016), (.110, -.200, 1.570, .036, .022), (.180, -.145, 1.545, .034, .020), (.235, -.080, 1.530, .022, .014)], .40, .026, 0, .004, 10)          # arch of the ribs
    # breast muscles: flat fans that narrow into the arm. Its left one has wasted away below, where ribs show
    L([(-.030, -.235, 1.665, .045, .028), (-.140, -.235, 1.655, .066, .044), (-.265, -.175, 1.700, .070, .052), (-.375, -.080, 1.760, .054, .046), (-.455, -.030, 1.770, .030, .026)], .30, .022, 2, .004, 11); L([(-.030, -.235, 1.790, .055, .030), (-.150, -.225, 1.795, .075, .048), (-.280, -.160, 1.830, .075, .056), (-.400, -.070, 1.860, .055, .046), (-.475, -.020, 1.840, .030, .026)], .32, .020, 2, .004, 12)
    L([(.045, -.230, 1.800, .046, .026), (.140, -.210, 1.810, .068, .042), (.240, -.145, 1.835, .066, .050), (.335, -.075, 1.855, .050, .042), (.405, -.040, 1.830, .028, .024)], .32, .020, 2, .005, 14); L([(.050, -.225, 1.690, .024, .016), (.140, -.205, 1.700, .036, .024), (.235, -.145, 1.735, .038, .030), (.325, -.080, 1.780, .028, .024)], .30, .014, 0, .004, 16)
    for q, i in (([(-.310, -.080, 1.620, .018, .014), (-.250, -.150, 1.575, .030, .022), (-.190, -.200, 1.560, .018, .012)], 17), ([(-.325, -.050, 1.550, .018, .014), (-.270, -.130, 1.500, .030, .022), (-.205, -.180, 1.480, .018, .012)], 18), ([(-.330, -.020, 1.480, .018, .014), (-.290, -.100, 1.425, .028, .020), (-.225, -.155, 1.400, .016, .011)], 19)): L(q, .20, .012, 0, .004, i)          # fingers of muscle between the ribs of its right flank
    s.cut(Ell((.205, -.235, 1.735), (.090, .070, .060), 25), .040)
    # collar bones, sunk into the flesh above and below
    s.bone([(-.040, -.225, 1.850, .022), (-.140, -.195, 1.915, .027), (-.260, -.125, 1.985, .027), (-.370, -.050, 2.035, .030), (-.440, .030, 2.060, .032)], .20, .018); s.bone([(.050, -.225, 1.840, .022), (.140, -.190, 1.895, .026), (.240, -.120, 1.950, .026), (.330, -.045, 1.995, .029), (.390, .030, 2.010, .030)], .20, .018)
    # belly wall: one heavy slack mass, no columns. Sheets come down from the ribs aslant; the hide has slipped and lies in a few uneven folds
    L([(-.300, .060, 1.600, .040, .022), (-.310, -.030, 1.500, .066, .034), (-.270, -.130, 1.390, .078, .038), (-.180, -.210, 1.280, .066, .032), (-.080, -.215, 1.190, .036, .020)], .30, .020, 3, .004, 23); L([(.285, .050, 1.590, .040, .022), (.290, -.030, 1.480, .062, .034), (.245, -.130, 1.370, .070, .036), (.160, -.200, 1.280, .058, .030), (.070, -.205, 1.200, .032, .018)], .30, .020, 3, .004, 24)
    L([(-.300, .150, 1.580, .046, .026), (-.330, .080, 1.470, .068, .034), (-.335, .000, 1.360, .064, .036), (-.305, -.070, 1.270, .036, .022)], .30, .022, 0, .004, 25); L([(.280, .140, 1.560, .044, .026), (.300, .070, 1.460, .066, .034), (.300, -.005, 1.350, .062, .036), (.275, -.060, 1.260, .034, .022)], .30, .022, 0, .004, 26)
    for q, i in (([(-.310, -.060, 1.480, .030, .018), (-.225, -.190, 1.425, .054, .036), (-.100, -.255, 1.360, .062, .042), (.040, -.255, 1.300, .054, .038), (.160, -.200, 1.255, .032, .022)], 27), ([(-.315, -.050, 1.350, .030, .018), (-.240, -.180, 1.295, .056, .038), (-.130, -.235, 1.225, .066, .046), (-.010, -.225, 1.175, .056, .038), (.090, -.180, 1.140, .032, .020)], 28), ([(.280, -.080, 1.420, .026, .016), (.205, -.180, 1.400, .044, .028), (.110, -.235, 1.420, .042, .026), (.040, -.250, 1.450, .024, .014)], 29)): L(q, .30, .016, 0, .004, i)
    s.groove([(.020, -.235, 1.570, .008), (.000, -.250, 1.490, .013), (-.030, -.255, 1.410, .010)], .022, .30)
    for q, i, n in (([(-.030, -.215, 1.260, .030, .020), (-.080, -.185, 1.150, .046, .036), (-.130, -.130, 1.030, .050, .040), (-.150, -.110, .910, .032, .024)], 31, 3), ([(.050, -.205, 1.240, .028, .020), (.080, -.170, 1.130, .042, .034), (.125, -.110, 1.010, .044, .036), (.150, -.090, .900, .028, .022)], 32, 2), ([(-.300, -.080, 1.260, .026, .020), (-.235, -.150, 1.160, .044, .034), (-.180, -.150, 1.040, .040, .032), (-.165, -.130, .930, .024, .018)], 34, 2)): L(q, .30, .018, n, .005, i)
    s.lie([(-.060, -.235, 1.330, .080, .030), (-.030, -.215, 1.210, .100, .036), (.005, -.160, 1.110, .115, .036), (.015, -.070, 1.050, .110, .030)], .62, .040, 0, .004, 33, ends=.95)          # the belly wall runs on between the thighs, without an edge


def back(s):
    s.now = 0
    L = s.lie
    # broad back muscle: from the loin round the flank into the arm
    L([(-.050, .320, 1.370, .030, .018), (-.140, .330, 1.460, .070, .036), (-.245, .275, 1.580, .100, .052), (-.330, .180, 1.700, .088, .055), (-.390, .110, 1.780, .058, .042), (-.430, .070, 1.830, .030, .024)], .28, .016, 4, .005, 31); L([(.050, .310, 1.360, .030, .018), (.130, .315, 1.440, .066, .034), (.225, .255, 1.560, .094, .050), (.300, .160, 1.680, .082, .053), (.345, .090, 1.760, .054, .040), (.380, .050, 1.810, .028, .022)], .28, .016, 4, .005, 32)
    # shoulder blade and what lies on it
    L([(-.150, .335, 1.760, .040, .024), (-.250, .315, 1.800, .070, .046), (-.360, .260, 1.850, .062, .050), (-.450, .200, 1.890, .036, .030)], .28, .013, 3, .005, 33); L([(.140, .325, 1.740, .040, .024), (.230, .295, 1.775, .066, .044), (.320, .235, 1.820, .058, .046), (.400, .170, 1.860, .034, .028)], .28, .013, 3, .005, 34)
    L([(-.190, .345, 1.660, .030, .022), (-.290, .295, 1.700, .046, .042), (-.380, .220, 1.760, .042, .042), (-.440, .150, 1.800, .026, .026)], .28, .012, 2, .004, 35); L([(.175, .330, 1.640, .028, .022), (.265, .270, 1.680, .042, .040), (.340, .190, 1.735, .038, .038), (.390, .120, 1.775, .024, .024)], .28, .012, 2, .004, 36)
    # hood muscle: thick ramps from the neck to the shoulders, a sheet down the back
    L([(-.060, .180, 2.110, .060, .036), (-.170, .160, 2.090, .075, .056), (-.290, .110, 2.075, .072, .056), (-.400, .080, 2.065, .050, .036)], .30, .020, 3, .005, 37); L([(.060, .175, 2.095, .058, .034), (.155, .150, 2.070, .070, .052), (.255, .105, 2.045, .066, .050), (.350, .070, 2.025, .046, .032)], .30, .020, 3, .005, 38)
    L([(-.030, .325, 1.880, .050, .024), (-.150, .310, 1.925, .066, .038), (-.280, .245, 1.980, .056, .040), (-.400, .160, 2.030, .034, .026)], .30, .013, 3, .005, 39); L([(.030, .320, 1.860, .048, .024), (.140, .300, 1.900, .062, .036), (.255, .230, 1.945, .052, .038), (.355, .145, 1.990, .032, .026)], .30, .013, 3, .005, 40)
    L([(-.020, .330, 1.590, .022, .014), (-.060, .345, 1.700, .044, .026), (-.120, .340, 1.810, .050, .030), (-.210, .300, 1.900, .034, .024)], .30, .012, 2, .004, 41); L([(.022, .325, 1.620, .022, .014), (.060, .335, 1.710, .042, .024), (.115, .325, 1.800, .046, .028), (.195, .285, 1.875, .032, .022)], .30, .012, 2, .004, 42)
    L([(-.100, .300, 2.010, .050, .030), (-.230, .240, 2.045, .085, .058), (-.370, .150, 2.075, .080, .060), (-.480, .080, 2.050, .048, .040)], .30, .024, 3, .005, 43)          # its right shoulder has thickened towards the neck
    s.bone([(-.130, .345, 1.895, .018), (-.250, .290, 1.960, .024), (-.370, .200, 2.025, .028), (-.455, .110, 2.055, .032)], .15, .018); s.bone([(.125, .335, 1.870, .018), (.225, .275, 1.925, .023), (.320, .185, 1.980, .026), (.400, .095, 2.005, .030)], .15, .018)          # spine of the shoulder blade
    s.groove([(.000, .345, 1.920, .010), (.004, .370, 1.760, .016), (.002, .345, 1.600, .018), (-.004, .325, 1.460, .018), (-.004, .335, 1.340, .012)], .024, .20); s.bone(spine(s, [(.0, .235, 2.05), (.006, .335, 1.92), (.010, .355, 1.77), (.006, .335, 1.62), (-.006, .315, 1.47), (-.004, .325, 1.34)], .034), .20, .016, ends=.7)


def pelvis(s):
    s.now = 0
    L = s.lie
    # hip bones: a sloping crest, no shelf. Its right one stands higher
    s.bone([(-.285, -.090, 1.270, .026), (-.335, -.010, 1.325, .032), (-.345, .090, 1.355, .032), (-.290, .210, 1.360, .030), (-.190, .300, 1.330, .024), (-.090, .335, 1.270, .018)], .55, .030); s.bone([(.250, -.080, 1.235, .025), (.290, -.005, 1.285, .030), (.300, .090, 1.315, .030), (.255, .200, 1.325, .028), (.170, .285, 1.300, .023), (.080, .325, 1.250, .017)], .55, .030)
    # weight of the seat: slanting slabs from the sacrum over the hip into the outside of the thigh, never a ball
    for i, sd, dz, g in ((3, -1, 0, 1.), (4, 1, -.025, .95)):
        m = lambda rows: [(x * sd if sd < 0 else x * .90, y - (0 if sd < 0 else .012), z + dz, w, h) for x, y, z, w, h in rows]
        L(m([(.300, .140, 1.330, .050, .026), (.345, .100, 1.230, .078, .046), (.365, .070, 1.130, .068, .044), (.360, .060, 1.050, .036, .026)]), .28, .015, 3, .005, 50 + i, grow=g)          # upper hip muscle
        L(m([(.080, .330, 1.270, .034, .020), (.170, .340, 1.190, .070, .044), (.265, .300, 1.080, .088, .062), (.325, .210, .960, .070, .056), (.345, .120, .850, .042, .034), (.350, .060, .760, .022, .018)]), .28, .022, 3, .005, 52 + i, grow=g)
        L(m([(.050, .330, 1.160, .028, .020), (.125, .330, 1.080, .056, .048), (.205, .300, .980, .066, .058), (.270, .230, .880, .052, .046), (.310, .150, .790, .030, .026)]), .30, .028, 2, .005, 54 + i, grow=g)
        L(m([(.030, .290, 1.120, .040, .030), (.100, .270, 1.040, .062, .052), (.140, .230, .940, .058, .050), (.160, .190, .840, .036, .030)]), .35, .032, 0, .005, 56 + i, grow=g)
    L([(-.006, .330, 1.360, .050, .026), (-.010, .355, 1.260, .078, .046), (-.012, .350, 1.160, .080, .048), (-.010, .315, 1.075, .070, .036), (-.008, .270, 1.010, .050, .020)], .30, .030, 0, .004, 58)
    for q, i in (([(-.030, .370, 1.240, .024, .016), (-.110, .355, 1.140, .040, .032), (-.170, .315, 1.020, .042, .036), (-.190, .260, .890, .028, .022)], 59), ([(.020, .365, 1.190, .022, .015), (.090, .340, 1.090, .036, .030), (.150, .295, .970, .038, .032), (.175, .240, .850, .024, .020)], 60)): L(q, .20, .016, 2, .005, i)
    L([(-.290, -.080, 1.260, .022, .016), (-.200, -.150, 1.170, .026, .020), (-.090, -.140, 1.080, .020, .016)], .60, .024); L([(.250, -.075, 1.230, .022, .016), (.170, -.140, 1.150, .025, .019), (.080, -.135, 1.075, .019, .015)], .60, .024)          # groin


def leg(s, i, g=1., dz=0., turn=0.):
    """i: 3 its right, 4 its left"""
    s.now = i; L = lambda rows, *a, **k: s.lie([(z + dz, q + turn, w, h) for z, q, w, h in rows], *a, limb=i, grow=k.pop('grow', g), **k); n = 60 + 20 * (i - 3)
    L([(1.060, 178, .050, .026), (.940, 176, .075, .046), (.830, 178, .062, .038), (.730, 180, .036, .022)], .32, .020, 2, .005, n)                                                       # inside of the thigh
    L([(1.040, -62, .046, .036), (.930, -58, .066, .060), (.820, -52, .062, .058), (.720, -40, .040, .038), (.620, -24, .024, .020), (.560, -14, .016, .014)], .28, .015, 2, .006, n + 1)       # back of the thigh, two cords to either side of the knee
    L([(1.040, -108, .046, .036), (.920, -114, .066, .060), (.810, -124, .060, .056), (.710, -140, .038, .036), (.610, -154, .023, .020), (.550, -164, .016, .014)], .28, .015, 2, .006, n + 2)
    L([(1.130, 4, .046, .026), (1.010, 14, .078, .054), (.900, 24, .082, .062), (.800, 36, .064, .050), (.725, 56, .034, .026)], .28, .015, 3, .006, n + 3)                               # outside
    L([(1.020, 134, .040, .024), (.910, 134, .062, .044), (.810, 128, .068, .058), (.730, 118, .046, .040), (.675, 108, .024, .020)], .28, .014, 2, .006, n + 4)                                # inside, heavy just above the knee
    L([(1.210, 72, .032, .020), (1.090, 80, .054, .042), (.970, 84, .064, .056), (.860, 86, .058, .050), (.770, 88, .038, .032), (.715, 90, .026, .020)], .28, .013, 2, .006, n + 5)          # front
    L([(1.230, 48, .020, .014), (1.100, 88, .024, .016), (.960, 122, .024, .016), (.820, 156, .022, .015), (.700, 172, .018, .014)], .25, .010, 0, .004, n + 6)                              # strap across the thigh
    # knee: cap, its tendon, the ends of the bones and the dents between them
    s.knob((.680 + dz, 90 + turn), (.054, .034, .060), .014, i, .30); L([(.640, 90, .026, .018), (.580, 88, .024, .018), (.520, 87, .022, .016)], .20, .012, tight=True); s.knob((.660 + dz, 14 + turn), (.036, .062, .056), .022, i, .55); s.knob((.655 + dz, 166 + turn), (.036, .062, .056), .022, i, .55)
    for a in (52, 128): p = s.at(i, .640 + dz, a + turn); s.cut(Ell(p + .014 * normal(s, p[None])[0], (.030, .030, .038)), .022)
    z = s.ax[2][None, None]; m = np.isin(s.own, (i,)); s.F += .014 * step(z, .11, .24) * (1 - step(z, .30, .43)) * ndimage.gaussian_filter(m.astype(np.float32), 4)          # the shin narrows to an ankle and the foot becomes a foot
    # calf: two unequal bellies high up, running out into one tendon; shin bone in front
    L([(.740, -108, .022, .014), (.670, -112, .044, .034), (.580, -118, .076, .074), (.480, -116, .084, .080), (.375, -106, .054, .046), (.270, -95, .026, .022)], .32, .022, 2, .005, n + 7); L([(.750, -70, .022, .014), (.685, -66, .042, .034), (.600, -58, .072, .072), (.510, -60, .076, .072), (.410, -72, .050, .044), (.310, -84, .026, .022)], .32, .022, 2, .005, n + 8)
    L([(.330, -90, .030, .022), (.240, -90, .026, .024), (.150, -90, .034, .026)], .20, .016, tight=True)
    L([(.590, 40, .032, .022), (.490, 46, .054, .046), (.380, 56, .042, .034), (.280, 72, .024, .020)], .30, .013, 2, .005, n + 9); L([(.600, 2, .030, .020), (.490, -4, .056, .046), (.370, -14, .042, .032), (.260, -24, .022, .018)], .30, .013, 2, .005, n + 10)
    s.bone([(*s.at(i, z + dz, a + turn), r) for z, a, r in ((.560, 92, .022), (.460, 98, .024), (.350, 100, .023), (.250, 96, .020))], .25, .016)
    s.knob((.215, 8 + turn), (.030, .040, .044), .020, i, .45); s.knob((.240, 176 + turn), (.030, .040, .044), .020, i, .45)
    for a, b in ((74, 48), (88, 80), (104, 112)): s.bone([(*s.at(i, .270, a), .016), (*s.at(i, .190, (a + b) / 2), .020), (*s.at(i, .110, b), .022), (*s.at(i, .050, b), .018)], .25, .018)          # tendons that spread over the foot


def arm(s, i, g=1., dz=0., turn=0., inner=1.):
    """i: 1 its right, 2 its left; inner: thickness of the inside of the forearm, which passes close to the hip"""
    s.now = i; L = lambda rows, *a, **k: s.lie([(z + dz, q + turn, w, h) for z, q, w, h in rows], *a, limb=i, grow=k.pop('grow', g), **k); n = 120 + 20 * (i - 1)
    L([(1.850, -122, .038, .028), (1.740, -118, .058, .050), (1.620, -110, .056, .050), (1.510, -98, .036, .030), (1.430, -92, .022, .018)], .26, .014, 2, .006, n)                       # back of the arm
    L([(1.800, -58, .034, .026), (1.700, -50, .056, .050), (1.590, -56, .054, .046), (1.490, -76, .032, .026)], .26, .013, 2, .006, n + 1)
    L([(1.830, 100, .030, .022), (1.730, 92, .052, .046), (1.620, 86, .058, .056), (1.520, 84, .046, .042), (1.420, 88, .026, .022)], .26, .013, 2, .006, n + 2)                           # front
    L([(1.660, 32, .034, .024), (1.560, 36, .044, .036), (1.450, 44, .032, .024)], .30, .012, 0, .005, n + 3)
    # shoulder: three heads that close over the joint and meet halfway down the arm
    L([(2.010, -70, .040, .026), (1.930, -58, .066, .050), (1.830, -40, .058, .050), (1.730, -18, .034, .030), (1.670, -4, .022, .018)], .26, .014, 3, .006, n + 4); L([(2.010, 72, .040, .026), (1.930, 60, .064, .050), (1.830, 44, .056, .050), (1.730, 24, .034, .030), (1.660, 14, .022, .018)], .26, .014, 3, .006, n + 5); L([(2.030, 0, .050, .030), (1.950, 2, .076, .056), (1.850, 4, .072, .060), (1.750, 6, .044, .040), (1.660, 8, .024, .020)], .26, .013, 4, .006, n + 6)
    # elbow and forearm: bone behind and outside, a thick belly that starts above the joint and narrows to the wrist
    s.knob((1.420 + dz, -88 + turn), (.036, .040, .050), .016, i, .30); L([(1.600, 16, .028, .020), (1.490, 12, .052, .044), (1.370, 20, .062, .054), (1.240, 40, .048, .038), (1.110, 60, .026, .020)], .28, .014, 3, .006, n + 7); L([(1.440, -30, .034, .026), (1.330, -26, .056, .046), (1.200, -20, .044, .034), (1.070, -6, .024, .020)], .28, .013, 3, .006, n + 8); L([(1.450, 142, .036, .026), (1.340, 136, .058, .050), (1.220, 122, .050, .040), (1.090, 106, .026, .022)], .30, .014, 3, .006, n + 9)
    L([(1.440, -150, .034, .024 * inner), (1.320, -150, .054, .040 * inner), (1.200, -146, .044, .032 * inner), (1.080, -140, .024, .018)], .32, .014, 2, .005, n + 10); s.bone([(*s.at(i, z + dz, a + turn), r) for z, a, r in ((1.400, -84, .022), (1.300, -82, .023), (1.190, -80, .021), (1.070, -76, .017))], .20, .015)


def anatomy():
    s = Body(); trunk(s); rough(s, a=.006, b=.004)
    leg(s, 3, 1.06); leg(s, 4, 1.0, -.020, 6); pelvis(s)
    s.lie([(-.190, .235, .980, .030, .020), (-.215, .205, .880, .044, .030), (-.245, .180, .780, .036, .024), (-.265, .160, .710, .022, .016)], .30, .030, 0, .004, 61)          # flesh in the hollow behind its right thigh
    chest(s); back(s); arm(s, 1, 1.10, 0, 0, .50); arm(s, 2, .96, .015, -6, .75); s.now = 0
    for c, q in (((-.312, .120, 1.735), (.060, .150, .105)), ((-.300, .040, 1.640), (.034, .085, .060)), ((.288, .020, 1.710), (.045, .115, .070))): s.add(Ell(np.array(c), np.array(q), 0, 0), .024)          # flesh that closes the armpits
    z = s.ax[2][None, None]; s.F = np.minimum(s.F, s.D0 + .012 + .020 * step(z, .12, .22) * (1 - step(z, .34, .42)))          # nowhere more than 12 mm under the original's surface; round the ankles up to 32 mm
    # no pit or slit deeper than 9 mm below what a ball of 18 mm radius would touch: they read as holes, not as muscle
    free = 1 - np.clip(s.guard * 1.5, 0, 1); r = .018; c = r - ndimage.distance_transform_edt(s.F < r) * S.STEP + .5 * S.STEP; c = ndimage.gaussian_filter(c.astype(np.float32), 1.0); f = np.minimum(s.F, c + .009); s.F = (s.F + free * (np.where(np.abs(s.F) < .05, smin(f, s.F, .004), s.F) - s.F)).astype(s.F.dtype); return s


def pose(x, v, f, h, own):
    """the original's stance (see pm5_explore_base.pose), but new flesh on the flank follows the trunk and new flesh on the arm the arm, however close they lie"""
    p = X.posed(); a = np.load(X.W + '/q_dread.npz'); q, part = a['v'], a['part']; hand = (a['claw'] > .02) | (part == 6); high = q[:, 2] > 1.64; e, j = p['t'].query(x, k=4, workers=4); far = e[:, 0] > .0045
    for ids, ok in (((1,), high | (part == 1) | (hand & (q[:, 0] < 0))), ((2,), high | (part == 2) | (hand & (q[:, 0] > 0))), ((0, 3, 4), high | (~np.isin(part, (1, 2)) & ~hand))):
        k = np.flatnonzero(far & np.isin(own, ids)); i = np.flatnonzero(ok); g, m = cKDTree(q[i]).query(x[k], k=4, workers=4); e[k], j[k] = g, i[m]
    w = 1 / (e + 1e-6) ** 2; w[e[:, 0] < 2e-6] = (1, 0, 0, 0); w /= w.sum(1)[:, None]; mix = lambda q: (q[j].astype(np.float32) * w.reshape(w.shape + (1,) * (q.ndim - 1)).astype(np.float32)).sum(1); K = np.concatenate([mix(p['w']), mix(p['g']), mix(p['lift'])[:, None]], 1).astype(np.float32); k = np.flatnonzero(far); A = X.B.laplace(f, len(x))[k]
    for _ in range(int(260 * (.0035 / h) ** 2)): K[k] = .1 * K[k] + .9 * (A @ K)
    n = p['w'].shape[1]; W_ = K[:, :n] / K[:, :n].sum(1)[:, None]; q = v + K[:, n:n + 3]; o = np.zeros_like(q)
    for i in range(n): o += W_[:, i, None] * (q @ p['M'][i][:3, :3].T + p['M'][i][:3, 3])
    o[:, 2] += K[:, -1]; return o


# ------------------------------------------------------------------------------------------------ the hide
# the approved hide's own openings that stay (middle, reach); elsewhere it is whole
OPEN = [((-.140, -.210, 1.830), (.150, .14, .095)), ((.050, .320, 1.445), (.150, .15, .105)), ((-.090, -.230, 1.450), (.190, .13, .085)), ((.250, -.090, .860), (.130, .13, .180)), ((-.330, -.070, .500), (.110, .11, .140)), ((.270, -.050, .430), (.140, .13, .180)), ((-.255, .210, .930), (.105, .13, .190)), ((-.370, .120, .420), (.130, .13, .180)), ((-.620, .080, 1.300), (.140, .16, .140)), ((.510, -.170, 1.290), (.120, .15, .130)), ((.440, .070, 1.700), (.100, .13, .110))]
# and where it has split besides: a line over the body and the half width of the split. They follow the flesh below, are ragged and all differ
TORN = [([(-.090, -.230, 1.880), (-.180, -.220, 1.830), (-.250, -.170, 1.800)], .017), ([(.060, .360, 1.580), (.020, .350, 1.500), (-.050, .335, 1.420)], .021), ([(-.130, .330, 1.500), (-.180, .300, 1.400)], .013), ([(-.260, -.080, 1.560), (-.200, -.170, 1.510), (-.110, -.220, 1.470)], .032),
        ([(-.300, .210, 1.290), (-.350, .120, 1.180), (-.350, .020, 1.040)], .021), ([(-.220, .240, 1.000), (-.260, .235, .890), (-.290, .210, .780)], .020), ([(.190, -.100, .990), (.250, -.090, .880), (.290, -.070, .770)], .019), ([(.230, -.050, .560), (.270, -.050, .450), (.270, -.060, .330)], .026),
        ([(-.620, .120, 1.400), (-.660, .060, 1.290), (-.660, -.020, 1.170)], .023), ([(.500, -.200, 1.380), (.540, -.230, 1.270), (.540, -.300, 1.160)], .020), ([(.410, .120, 1.820), (.450, .080, 1.720), (.460, .040, 1.620)], .017), ([(-.340, .170, .540), (-.380, .130, .430), (-.380, .080, .320)], .024)]
SPLIT = {}


def splits():
    """the lines of TORN, set down on the finished form"""
    c, w = [], []
    for r, q in TORN:
        r = np.array(r, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]; u = np.linspace(0, t[-1], 60); p = np.stack([PchipInterpolator(t, r[:, i])(u) for i in range(3)], 1)
        for _ in range(12): p -= np.clip(S.look(p), -.02, .02)[:, None] * S.grad(p)
        c.append(p); w.append(q * np.sqrt(np.clip(np.sin(np.pi * np.linspace(.02, .98, 60)), 0, 1)))
    SPLIT.update(t=cKDTree(np.concatenate(c)), w=np.concatenate(w))


def flaky(P):
    """0 where the hide is drawn tight, 1 where it has dried, split and lifted as on the head: the neck and the crown of the shoulders, then drifts over the back, the forearms and the outside of the legs"""
    q = noise(P, .30, 3, 51) + .45 * noise(P, .11, 1, 52); neck = 1 - step(np.linalg.norm((P - (0, .06, 2.14)) / (1.25, 1, 1), axis=1), .16, .44); wrist = np.exp(-((P[:, 2] - 1.07) / .10) ** 2) * step(np.abs(P[:, 0]), .40, .50)
    return np.clip(np.maximum.reduce([neck, wrist, step(q + .35 * step(P[:, 1], .05, .28) * step(P[:, 2], 1.3, 1.7), -.02, .50) * (.55 + .45 * step(P[:, 2], .95, 1.25))]), 0, 1)


def torn(P, n, part, m):
    e, j = SPLIT['t'].query(P, workers=1, distance_upper_bound=.09); w = np.full(len(P), -.05); k = np.flatnonzero(np.isfinite(e)); q = P[k]; w[k] = SPLIT['w'][j[k]] * 1.25 * (1 + .9 * noise(q, .055, 2, 77) + .5 * noise(q, .021, 1, 78)) - e[k] + .006 * noise(q, .012, 3, 79)
    keep = np.zeros(len(P)); v = .30 * noise(P, .075, 2, 81) + .16 * noise(P, .028, 3, 82)
    for c, r in OPEN: keep = np.maximum(keep, 1 - np.linalg.norm((P - c) / np.array(r), axis=1) + v)
    foot = np.maximum(step(keep, .0, .30), 1 - step(P[:, 2], .16, .30)); return np.where(part == 5, m, np.maximum(np.minimum(np.maximum(m, .024 - .070 * foot), np.where(P[:, 2] < .23, 9, -1.6 * w)), -.03))


def dress(make, taut=(.92, .58), lumps=(.22, .52)):
    """a thin hide drawn tight over the anatomy: the body gives it its shape. In the tears lies the muscle, a finger's breadth deeper"""
    from multiprocessing import Pool
    import pm5_mass_base as M, pm5_polish as Q
    B, D = X.B, X.D; G = B.G; t0 = time.time(); D.prepare(); D0, soft0 = S._G['D'], S._G['soft']; s = make(); F_, part = s.done(); S._G.update(D=F_, part=part, soft=ndimage.gaussian_filter(F_, 3.0), D0=D0, soft0=soft0, guard=s.guard, ux=s.U[0], uy=s.U[1], uz=s.U[2]); print('form ready', f'{time.time() - t0:.0f} s', flush=True)
    hide, lu, plain = B.hide, B.lumps, D.combine; G['sinews'] = []; splits()

    def combine(P):
        F, m, e, sink, deep = plain(P); d = S.look(P); p = S.look(P, 'part', 0); free = (1 - np.clip(S.look(P, 'guard') * 1.5, 0, 1)) * (p != 5); k = np.flatnonzero((np.abs(d) < .09) & (free > .01))
        if len(k):
            q, u = P[k], m[k]; whole = step(u, -.002, .006); n = d[k] + .0125 * (1 - whole) - .0034 * np.exp(-((u - .010) / .007) ** 2) * step(noise(q, .045, 4, 80), -.35, .45) + .0016 * noise(q, .030, 1) + .0010 * noise(q, .011, 2); w = free[k] * step(q[:, 2], .05, .22) * np.where(whole > .5, taut[0] + (taut[1] - taut[0]) * flaky(q), .96); F = F.copy(); F[k] += w * (n - F[k])
        return F, m, e, sink, deep
    B.hide = lambda P, n, part: torn(P, n, part, hide(X.origin(P), n, part)); D.combine = combine; B.lumps = lambda P, n, part: (lumps[0] + (lumps[1] - lumps[0]) * flaky(P)) * lu(X.origin(P), n, part)
    with Pool(4) as p: M.fewer(p, 700)
    on = (np.abs(F_) < Q.BAND).astype(np.float32); m = ndimage.gaussian_filter(np.clip(G["M"], -.030, .030) * on, 1.2, truncate=3) / np.maximum(ndimage.gaussian_filter(on, 1.2, truncate=3), 1e-3); k = np.argwhere((np.abs(m) < .028) & (on > 0) & (part != 5) & (s.guard < .05)); P = S.LO + S.STEP * k; m[tuple(k.T)] += .0110 * noise(P * (1, 1, .55), .044, 1, 91) + .0085 * noise(P * (1, 1, .7), .021, 2, 92)          # ragged edges
    l, n = ndimage.label((np.abs(F_) < .010) & (m < 0) & (part != 5)); size = np.bincount(l.ravel(), minlength=n + 1); size[0] = 10 ** 9; bad = ndimage.binary_dilation(size[l] < 300, iterations=4) & (np.abs(F_) < Q.BAND) & (part != 5); m = np.where(bad, np.maximum(m, .014), m); print('pin-holes closed', int((size < 300).sum()), 'tears', int((size[1:] >= 300).sum()), flush=True)
    G['M'] = np.where(on > 0, m, G['M']).astype(np.float32); S._G['M'] = G['M']; return s, [], F_


def kept(): s = anatomy(); np.savez(MORE, own=s.own, way=s.way, F=s.F.astype(np.float16)); return s
def cell(x, n): return tuple(np.clip(np.round((x - S.LO) / S.STEP).astype(int), 0, np.array(n) - 1).T)


MORE = X.W + '/x_anatomy_more.npz'
if __name__ == '__main__':
    k = X.W + '/%s_x_anatomy.npz'
    if sys.argv[1] == 'sculpt': X.dress = dress; X.sculpt(kept, k % 'q', float(sys.argv[2]))
    if sys.argv[1] == 'finish': own = np.load(MORE)['own']; X.pose = lambda x, v, f, h: pose(x, v, f, h, own[cell(x, own.shape)]); X.finish(k % 'q', k % 'sk', k % 's')

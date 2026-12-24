"""Purple Monster V5: the body under the hide, laid out from the measurements of the concept drawing.

World: metres, Z up, the creature faces -Y, its left side is +X.
A limb is a stack of cross-sections: how far it reaches to the left and right (front view) and to the back and front (side view) at each height.
"""
import glob, hashlib, os
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

X = lambda p: (p - 540) * .0014545              # places read off the enlarged front view
Z = lambda p: (1695 - p) * .0014545
STEP, LO, HI = .006, np.array([-.84, -.74, -.06]), np.array([.80, .50, 2.52])


def smin(a, b, k): return np.minimum(a, b) - np.clip(k - np.abs(a - b), 0, None) ** 2 / (4 * k)
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Stack:
    """rows (z, x left, x right, y back, y front); n > 2 makes the section squarer; `cap`: length over which the ends close"""
    def __init__(s, rows, n=2.25, cap=(.05, .05), fit=None):
        r = np.array(sorted(rows), float); z = r[:, 0]; fit = fit or (lambda q: q); zz = fit(z); s.z0, s.z1 = zz[0], zz[-1]; s.n, s.cap = n, cap
        f = lambda v: PchipInterpolator(zz, v); s.f = [f((r[:, 1] + r[:, 2]) / 2), f((r[:, 2] - r[:, 1]) / 2), f((r[:, 3] + r[:, 4]) / 2), f((r[:, 3] - r[:, 4]) / 2)]; s.g = [q.derivative() for q in s.f]

    def __call__(s, P):
        z = np.clip(P[:, 2], s.z0, s.z1); cx, rx, cy, ry = (q(z) for q in s.f); a, b, c, d = (np.clip(q(z), -.9, .9) for q in s.g); n = s.n
        over = P[:, 2] - z; w = np.sqrt(np.clip(1 - np.where(over > 0, over / s.cap[1], -over / s.cap[0]) ** 2, .0025, 1)); rx, ry = rx * w, ry * w
        u, v = (P[:, 0] - cx) / rx, (P[:, 1] - cy) / ry; e = np.abs(u) ** n + np.abs(v) ** n + 1e-9; q = e ** (1 / n); k = q / e
        gu, gv = k * np.abs(u) ** (n - 1) * np.sign(u), k * np.abs(v) ** (n - 1) * np.sign(v); gz = -gu * (a + u * b) / rx - gv * (c + v * d) / ry
        g2 = (gu / rx) ** 2 + (gv / ry) ** 2; dd = (q - 1) / np.sqrt(g2 + np.where(np.abs(over) > 1e-9, 0, np.minimum(gz ** 2, .7 * g2)) + 1e-6); return np.where(np.abs(over) > 1e-9, np.maximum(dd, np.abs(over) - np.where(over > 0, s.cap[1], s.cap[0])), dd)


class Tube:
    """tapering tube through points (x, y, z, radius)"""
    def __init__(s, rows, m=7):
        r = np.array(rows, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:, :3], axis=0), axis=1))]; s.q = PchipInterpolator(t, r)(np.linspace(0, t[-1], (len(r) - 1) * m + 1)); s.lo = (s.q[:, :3] - s.q[:, 3:]).min(0); s.hi = (s.q[:, :3] + s.q[:, 3:]).max(0)

    def __call__(s, P):
        d = np.full(len(P), 9.); A, r = s.q[:, :3], s.q[:, 3]
        for i in range(len(A) - 1):
            ab = A[i + 1] - A[i]; q = P - A[i]; t = np.clip(q @ ab / (ab @ ab + 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(q - t[:, None] * ab, axis=1) - (r[i] + (r[i + 1] - r[i]) * t))
        return d


# ------------------------------------------------------------------------------------------------ trunk, arms, legs, skull
TRUNK = [(2.14, -.12, .13, .06, -.10), (2.08, -.19, .18, .14, -.13), (2.02, -.27, .245, .21, -.15), (1.95, -.31, .29, .285, -.18), (1.85, -.31, .28, .32, -.21), (1.73, -.285, .262, .33, -.225), (1.63, -.275, .245, .31, -.215), (1.55, -.24, .21, .27, -.18),
         (1.47, -.205, .175, .24, -.145), (1.39, -.215, .165, .285, -.135), (1.30, -.26, .195, .325, -.130), (1.21, -.25, .20, .335, -.12), (1.13, -.20, .16, .30, -.10), (1.05, -.09, .08, .20, -.04)]
f = lambda y, l, r, b, a: (Z(y), X(l), X(r), b, a)
ARM_R = [f(312, 215, 350, .20, -.02), f(335, 180, 352, .25, -.04), f(400, 153, 332, .27, -.07), f(470, 143, 314, .27, -.05), f(540, 138, 302, .26, .01), f(600, 133, 288, .27, .03), f(660, 98, 280, .30, .03), f(720, 48, 262, .32, .02), f(800, 40, 250, .32, -.02),
         f(860, 40, 240, .29, -.07), f(920, 44, 214, .21, -.11), f(980, 44, 190, .15, -.16), f(1040, 42, 166, .04, -.215), f(1095, 38, 150, -.06, -.290), f(1150, 38, 142, -.14, -.345)]
ARM_L = [f(300, 712, 785, .17, -.02), f(330, 695, 815, .22, -.06), f(400, 733, 868, .23, -.10), f(470, 718, 880, .20, -.12), f(540, 742, 890, .16, -.11), f(600, 778, 902, .10, -.13), f(660, 798, 922, .06, -.17), f(720, 798, 940, .02, -.22), f(780, 778, 957, -.03, -.28),
         f(840, 800, 975, -.08, -.34), f(900, 822, 977, -.16, -.385), f(960, 846, 980, -.23, -.43), f(1020, 884, 987, -.31, -.49), f(1070, 905, 990, -.37, -.53), f(1115, 938, 993, -.41, -.55)]
LEG_R = [f(740, 340, 470, .27, -.04), f(760, 330, 480, .31, -.06), f(830, 312, 490, .325, -.09), f(900, 304, 500, .275, -.105), f(960, 306, 498, .20, -.12), f(1020, 311, 490, .165, -.14), f(1080, 312, 480, .165, -.16), f(1130, 290, 478, .17, -.185), f(1190, 256, 472, .185, -.19), f(1250, 238, 450, .18, -.18),
         f(1310, 224, 422, .15, -.165), f(1370, 198, 408, .13, -.15), f(1430, 173, 396, .135, -.14), f(1490, 149, 392, .145, -.15), f(1550, 137, 388, .15, -.20), f(1610, 112, 390, .155, -.285), f(1660, 108, 395, .16, -.345), f(1697, 112, 394, .15, -.36)]
LEG_L = [f(740, 600, 680, .24, -.03), f(760, 590, 690, .27, -.05), f(830, 590, 722, .28, -.06), f(900, 579, 764, .25, -.08), f(960, 598, 783, .21, -.09), f(1020, 610, 790, .18, -.09), f(1080, 624, 780, .18, -.09), f(1140, 603, 785, .20, -.09), f(1200, 592, 815, .22, -.09), f(1260, 590, 820, .22, -.08),
         f(1320, 595, 807, .20, -.07), f(1380, 597, 816, .19, -.06), f(1430, 613, 825, .20, -.055), f(1480, 640, 842, .22, -.06), f(1540, 640, 878, .31, -.08), f(1600, 612, 926, .36, -.12), f(1640, 609, 934, .37, -.15), f(1664, 612, 932, .36, -.16)]
DOWN = lambda z: z - .045 * np.clip(1 - z / .9, 0, 1)      # in the drawing the left foot stands farther back and therefore higher
SKULL = [f(48, 520, 590, -.21, -.28), f(60, 495, 612, -.175, -.318), f(90, 452, 634, -.08, -.364), f(130, 431, 655, -.035, -.386), f(170, 416, 671, .0, -.392), f(210, 422, 668, .0, -.394), f(240, 440, 655, -.03, -.388), f(272, 474, 642, -.09, -.376), f(300, 488, 626, -.16, -.364)]
YOKE = [(-.06, .08, 2.075, .07), (-.22, .09, 2.045, .068), (-.37, .10, 1.985, .072)], [(.08, .08, 2.06, .07), (.22, .09, 2.015, .068), (.32, .08, 1.965, .072)]
NAPE = [(0, .13, 1.98, .130), (0, .01, 2.085, .128), (.0, -.11, 2.15, .130)]

# ------------------------------------------------------------------------------------------------ hands: three heavy digits each, in the outline of the drawing
p = lambda x, y, d, w: (X(x), d, Z(y), w * .0014545 / 2)
DIGITS = [[p(118, 1075, -.235, 62), p(112, 1130, -.275, 56), p(113, 1190, -.315, 47), p(132, 1236, -.345, 36), p(160, 1257, -.360, 24), p(198, 1266, -.370, 5)],          # right hand: middle, outer, inner
          [p(56, 1090, -.190, 36), p(54, 1165, -.215, 36), p(68, 1212, -.230, 34), p(94, 1256, -.245, 29), p(132, 1287, -.258, 21), p(186, 1309, -.265, 5)],
          [p(140, 1050, -.225, 46), p(182, 1062, -.290, 42), p(210, 1092, -.345, 35), p(225, 1130, -.380, 27), p(233, 1184, -.400, 5)],
          [p(966, 1075, -.460, 50), p(980, 1130, -.525, 42), p(972, 1185, -.575, 36), p(950, 1235, -.605, 26), p(902, 1286, -.625, 5)],                                    # left hand: outer, middle, inner
          [p(958, 1115, -.480, 36), p(940, 1165, -.520, 33), p(913, 1193, -.540, 25), p(852, 1218, -.550, 5)],
          [p(905, 1042, -.430, 44), p(874, 1072, -.480, 38), p(854, 1112, -.515, 29), p(852, 1135, -.520, 22), p(862, 1162, -.525, 5)]]

# ------------------------------------------------------------------------------------------------ face: sockets, jaw, teeth and strands
SOCKETS = [((X(568), Z(159)), (.0335, .0430), 0), ((X(512), Z(210)), (.0300, .0370), -36), ((X(625), Z(208)), (.0325, .0400), 28)]      # place, half width and height, direction it looks to (degrees)
q = lambda x, y, d, w: (X(x), d, Z(y), w * .0014545 / 2)
CHIN = [[q(471, 266, -.255, 23), q(472, 310, -.232, 20), q(482, 350, -.240, 15), q(504, 384, -.268, 12), q(540, 405, -.290, 14), q(582, 412, -.292, 9)],      # the lower jaw: a narrow V that hangs on dried strands
        [q(634, 256, -.290, 20), q(622, 318, -.280, 10), q(608, 372, -.286, 8), q(582, 412, -.292, 9)]]
THREADS = [[q(645, 262, -.250, 13), q(628, 330, -.235, 9), q(613, 392, -.250, 12)], [q(482, 276, -.300, 13), q(477, 330, -.262, 8), q(484, 384, -.258, 13)], [q(619, 270, -.315, 11), q(604, 345, -.290, 7), q(590, 392, -.285, 11)]]
#          from, to (drawing), depth, width
UPPER = [(511, 272, 508, 318, -.338, 20), (554, 276, 552, 314, -.364, 21), (588, 276, 586, 324, -.360, 23), (616, 270, 612, 317, -.332, 15)]
LOWER = [(516, 392, 510, 334, -.282, 22), (547, 404, 553, 356, -.296, 16), (584, 408, 588, 360, -.292, 12)]
def teeth(): return [[Tube([q(a, b, d, w), q(.45 * a + .55 * c, .45 * b + .55 * e, d - .004, w * .72), q(c, e, d + .004, 3)]) for a, b, c, e, d, w in T] for T in (UPPER, LOWER)]


#        shreds of hide on the hunch, shoulders, elbows and knees, as the side and back views show them: seen from the (f)ront, (b)ack or its right (s)ide; from, to, width, how far the tip stands off
SHREDS = [('f', -.35, 2.04, -.49, 1.75, .160, .024), ('f', .35, 1.99, .42, 1.71, .145, .024), ('b', .13, 2.13, .33, 2.00, .085, .040), ('b', .20, 2.05, .47, 1.86, .090, .050), ('b', .30, 1.95, .53, 1.74, .070, .035), ('b', -.20, 2.12, -.40, 1.99, .080, .035), ('b', -.26, 2.04, -.52, 1.86, .090, .050), ('b', -.36, 1.92, -.585, 1.70, .070, .040),
          ('b', -.10, 1.97, -.17, 1.83, .150, .026), ('b', .13, 1.93, .18, 1.79, .140, .028), ('b', .0, 1.80, -.05, 1.67, .160, .024), ('b', .19, 1.73, .20, 1.60, .100, .026), ('b', -.20, 1.72, -.21, 1.59, .110, .026),
          ('b', -.62, 1.44, -.67, 1.24, .080, .040), ('b', -.55, 1.30, -.60, 1.08, .080, .035), ('b', .47, 1.46, .53, 1.27, .070, .035), ('b', .50, 1.28, .56, 1.08, .065, .030), ('b', -.24, .80, -.27, .58, .110, .045), ('b', .24, .80, .27, .57, .110, .045), ('b', .20, 1.28, .26, 1.08, .090, .030), ('b', -.36, .40, -.40, .22, .090, .035), ('b', .32, .40, .35, .20, .090, .035),
          ('s', .10, 1.98, .15, 1.79, .100, .030), ('s', .20, 1.84, .24, 1.66, .080, .030), ('s', .10, 1.70, .12, 1.52, .090, .025), ('s', .06, 1.40, -.01, 1.20, .090, .028), ('s', -.02, .80, -.05, .60, .110, .035), ('s', .02, .40, .0, .20, .100, .030)]


def limbs():
    a = Stack(TRUNK, 2.3, (.06, .03)); R = [Stack(ARM_R, 2.2, (.02, .035)), Stack(ARM_L, 2.2, (.02, .035)), Stack(LEG_R, 2.35, (.02, .05)), Stack(LEG_L, 2.35, (.02, .05), DOWN)]; return a, R


_G = {}
def grid():
    if not _G:
        k = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:10]; c = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work', f'grid_{k}.npz')
        if os.path.exists(c): _G.update(np.load(c).items())
        else: _make(); [os.remove(q) for q in glob.glob(c.replace(k, '*'))]; np.savez(c, **_G)
    return _G


def _make():
    """distance to the outside of the body on a coarse grid; `part`: 0 trunk, 1 right arm, 2 left arm, 3 right leg, 4 left leg, 5 head, 6 hands"""
    if not _G:
        n = np.ceil((HI - LO) / STEP).astype(int); q = np.stack(np.meshgrid(*[LO[i] + STEP * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); t, R = limbs(); D = np.full(len(q), .2); T = np.full(len(q), .2); part = np.zeros(len(q), np.int8)
        def put(fn, lo, hi, k, idx):
            i = np.flatnonzero(((q > np.array(lo) - .07) & (q < np.array(hi) + .07)).all(1)); d = np.full(len(q), .2); d[i] = np.minimum(fn(q[i]), .2); part[d < T] = idx; T[:] = np.minimum(T, d); D[:] = smin(D, d, k)
        put(t, (-.33, -.25, .97), (.32, .36, 2.18), .001, 0); put(Tube(NAPE), (-.2, -.25, 1.8), (.2, .38, 2.35), .07, 0)
        for y in YOKE: h = Tube(y); put(h, h.lo, h.hi, .04, 0)
        for s, rows, k, i in ((R[0], ARM_R, .05, 1), (R[1], ARM_L, .05, 2), (R[2], LEG_R, .09, 3), (R[3], LEG_L, .09, 4)):
            r = np.array(rows); put(s, (r[:, 1].min(), r[:, 4].min(), r[:, 0].min() - .08), (r[:, 2].max(), r[:, 3].max(), r[:, 0].max() + .05), k, i)
        put(Stack(SKULL, 2.15, (.018, .012)), (-.19, -.40, 1.99), (.20, .01, 2.42), .035, 5)
        for g in DIGITS: h = Tube(g); put(h, h.lo, h.hi, .018, 6)
        _G.update(D=D.reshape(n).astype(np.float32), part=part.reshape(n))
        _G['soft'] = ndimage.gaussian_filter(_G['D'], 3.0)


def look(P, key='D', o=1): return ndimage.map_coordinates(grid()[key], ((P - LO) / STEP).T, order=o, mode='nearest')


def grad(P, key='soft', e=.008):
    g = np.stack([look(P + d, key) - look(P - d, key) for d in np.eye(3) * e], 1); return g / (np.linalg.norm(g, axis=1)[:, None] + 1e-9)


if __name__ == '__main__':                       # outline of the body against the traced patches
    import sys
    from PIL import Image
    D = grid()['D']; tr = np.load('../model/work/trace.npz'); ims = []
    for v, ax, sg in (('front', 1, 1), ('back', 1, -1), ('side', 0, -1)):
        M = tr[v]; g0 = dict(front=-.80, back=-.80, side=-.70)[v]; A, B = np.meshgrid(g0 + .002 * np.arange(M.shape[0]), -.02 + .002 * np.arange(M.shape[1]), indexing='ij'); m = D.min(ax); k = 0 if ax == 1 else 1
        s = ndimage.map_coordinates(m, [(A - LO[k]) / STEP, (B - LO[2]) / STEP], order=1) < 0; o = np.zeros(M.shape + (3,), np.uint8); o[..., 0] = (M > 0) * 210; o[..., 1] = s * 110; o[..., 2] = (M > 0) * 210; o[(M > 0) & ~s] = (255, 40, 40); o = o.transpose(1, 0, 2)[::-1]; ims.append(Image.fromarray(o[:, ::sg]))
        print(v, 'patches outside the body', round(float(((M > 0) & ~s).sum() / (M > 0).sum()), 3))
    S = Image.new('RGB', (sum(i.width for i in ims), ims[0].height)); x = 0
    for i in ims: S.paste(i, (x, 0)); x += i.width
    S.save(sys.argv[1])

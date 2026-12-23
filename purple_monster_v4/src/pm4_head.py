"""Purple Monster V4: the head.

Most of it is jaw. A low skull without a neck grows straight out of the hunch. Its crown is broken open like an empty shell, high on its right and low on its left, and the
hollow inside is bare. Three blind sockets of three sizes; a jaw wider than the skull that hangs open; a mouth that has torn up through one cheek.
Head frame: the face looks along -Y, its left is +X, Z up; metres.
"""
import numpy as np
from pm4_sdf import *

HO = np.array([.012, -.262, 2.118]); HR = rot(x=13)                 # the face looks slightly down
def H(p): return HR @ np.array(p, float) + HO
def HL(P): return (P - HO) @ HR


def _fr(n):
    x = np.cross(n, (0, 0, 1)); x /= np.linalg.norm(x); return np.stack([x, n, np.cross(x, n)], 1)


# the broken rim: angle round the skull in degrees (0 = front, 90 = its left) and height; steep on one side of a splinter, sloping on the other
RIM = [(-180, .165), (-166, .188), (-150, .182), (-141, .222), (-122, .238), (-106, .228), (-97, .262), (-80, .268), (-66, .256), (-55, .262), (-46, .228), (-33, .236), (-22, .196), (-8, .206), (8, .188), (17, .150), (31, .160), (46, .142), (58, .104), (74, .118), (92, .096), (110, .076), (130, .092), (150, .080), (166, .118), (180, .165)]
CRACKS = [[(-.105, -.115, .185, .013), (-.082, -.150, .145, .010), (-.046, -.165, .128, .008), (-.018, -.172, .104, .006)], [(.115, -.095, .145, .010), (.128, -.105, .095, .007), (.118, -.125, .060, .004)], [(-.200, .035, .175, .012), (-.206, .025, .120, .008), (-.196, .050, .070, .004)]]
AXIS = (-.005, .070)
HOLLOW = Ell(H((-.004, .078, .235)), (.142, .134, .185), HR @ rot(y=8))


class Broken:
    """everything above the broken rim"""
    def __init__(s, rim): s.a, s.z = np.array(rim, float).T; c = H((*AXIS, .20)); s.lo, s.hi = c - (.36, .36, .26), c + (.36, .36, .40)
    def __call__(s, P):
        q = HL(P); x, y = q[:, 0] - AXIS[0], q[:, 1] - AXIS[1]; r = np.hypot(x, y); return (np.maximum(np.interp(np.degrees(np.arctan2(x, -y)), s.a, s.z), .055 + 0 * r) - q[:, 2]).astype(np.float32) * .62


class Kit:
    """strokes in the head frame"""
    def __init__(k, c): k.c = c
    def _p(k, o, f, s): k.c._do(o, f, s, False)
    def ell(k, p, r, s=.03, x=0, y=0, z=0, cut=False): k._p('-' if cut else '+', Ell(H(p), r, HR @ rot(x, y, z)), s)
    def tube(k, rows, s=.03, n=8, cut=False, squash=None): k._p('-' if cut else '+', Tube([(*H(q[:3]), q[3]) for q in rows], n, squash=(HR @ np.array(squash[0], float), squash[1]) if squash else None), s)
    def mus(k, a, b, r, out=(0, 0, 0), s=.03, peak=.45): k._p('+', muscle(H(a), H(b), r, HR @ np.array(out, float), peak), s)
    def chunk(k, pts, s=.03, r=.03, cut=False): k._p('-' if cut else '+', Chunk([H(p) for p in pts], r), s)



class Mouth:
    """two curves the teeth grow from: half widths, how far forward, heights, how much the corners rise"""
    def __init__(m, wu, wl, yu, yl, zu, zl, up=0, low=.05, A=1.22, skew=0, hang=0): m.__dict__.update(hang=hang, wu=wu, wl=wl, yu=yu, yl=yl, zu=zu, zl=zl, up=up, low=low, A=A, skew=skew)
    def line(m, t, upper):
        a = t * m.A; s, c = np.sin(a) / np.sin(m.A), (np.cos(a) - np.cos(m.A)) / (1 - np.cos(m.A))
        return np.array([m.wu * s, m.yu[0] + (m.yu[1] - m.yu[0]) * c, m.zu + m.up * c + .008 * np.sin(4 * t) + m.skew * t]) if upper else np.array([m.wl * s, m.yl[0] + (m.yl[1] - m.yl[0]) * c, m.zl - m.low * c + .007 * np.sin(5 * t) + (m.skew + m.hang) * t])

    def teeth(m, U, L):
        o = []
        for up, rows in ((1, U), (0, L)):
            for t, l, r, side, lean, broken in rows:
                p = m.line(t, up); q = m.line(t + .02, up) - m.line(t - .02, up); q /= np.linalg.norm(q); e = np.array([q[1], -q[0], 0]); e /= np.linalg.norm(e); e = e if e @ (p - (0, .06, p[2])) > 0 else -e
                d = np.array([0, 0, -1 if up else 1]) + q * side + e * lean; d /= np.linalg.norm(d); p = p - d * .020 - e * .002; b = -e * .14 * l; n = l + .020
                o.append(('upper' if up else 'lower', Tube([(*H(p), r * .96), (*H(p + d * n * .35 + b * .2), r), (*H(p + d * n * .70 + b * .6), r * (.70 if not broken else .92)), (*H(p + d * n + b * 1.4), r * (.14 if not broken else .60))], 6, squash=(HR @ e, .78))))
        return o


def row(n, lo, hi, r, seed, w=.94, broken=(), lean=.12):
    """an irregular row of heavy teeth"""
    g = np.random.default_rng(seed); t = np.linspace(-w, w, n) + g.uniform(-.25, .25, n) * w / n; l = g.uniform(lo, hi, n); return [(a, b, r * g.uniform(.80, 1.15) * (.75 + .25 * (b - lo) / (hi - lo + 1e-9)), g.uniform(-.2, .2), lean * g.uniform(.3, 1.6), int(i in broken)) for i, (a, b) in enumerate(zip(t, l))]


def seat(k, x, z, back=0.0):
    """the point of the face at (x, z) of the head frame, seen from the front, and the way the surface looks there"""
    y = np.linspace(-.40, .10, 260); P = np.array([H((x, q, z)) for q in y], np.float32); d = k.c.at(P); i = np.argmax(d < 0); p = np.array((x, y[i] + back, z)); e = .012
    g = np.array([float(k.c.at(np.array([H(p + e * u)], np.float32))[0] - k.c.at(np.array([H(p - e * u)], np.float32))[0]) for u in np.eye(3)]); return p, g / (np.linalg.norm(g) + 1e-9)


PITS = []                                                            # (shape of the hole, its place, which way it looks)


def pit(k, x, z, w, l, tilt, holes, deep=.095, fwd=.6, fold=.016):
    """a torn socket cut into the face at (x, z). `holes` are rough polygons (in half widths and half heights) that narrow towards the back; a heavy fold of hide hangs over the top"""
    p, g = seat(k, x, z); n = g * (1 - fwd) + np.array((0, -1, 0)) * fwd; n /= np.linalg.norm(n); F = _fr(n) @ rot(y=tilt); at = lambda a, b, o: H(p + n * o + F @ np.array([a, 0, b]))
    if fold:
        arc = np.linspace(-.10, np.pi + .10, 9); k._p('+', Tube([(*at(w * 1.16 * np.cos(q), l * 1.16 * np.sin(q), -.004), fold * (.7 + .6 * np.sin(q))) for q in arc], 4), .036)
    for poly in holes: f = Chunk([at(a * w * f, b * l * f, o) for a, b in poly for f, o in ((1.12, .05), (.92, -.012), (.76, -deep))], .010); k._p('-', f, .009); PITS.append((f, p, n))
    return (tuple(p), tuple(n), w * .80, l * .80, tilt)


def head(k):
    """most of this head is jaw. A low skull without a neck grows straight out of the hunch; its crown is broken open like an empty shell, high on its right, low on its left. The jaw is wider
    than the skull, hangs open, and the mouth has torn up through one cheek"""
    PITS.clear(); k.ell((0, .170, -.030), (.215, .150, .150), .06); k.ell((0, .010, -.010), (.185, .165, .095), .05)
    k.ell((-.022, .060, .120), (.176, .172, .235), .05); k.ell((.085, .020, .040), (.110, .150, .085), .05, y=14)                                                         # the shell
    k.ell((-.140, .070, .150), (.060, .125, .160), .04, y=6); k.ell((-.172, .080, .060), (.066, .110, .130), .05, y=10)
    k.chunk([(-.165, -.080, .098), (-.070, -.178, .125), (.030, -.172, .105), (.100, -.150, .080), (.180, -.070, .060), (-.170, -.060, .030), (-.050, -.150, .035), (.080, -.140, .030), (.180, -.050, .010), (-.10, .02, .14), (.12, .02, .08)], .035, .030)      # a shelf of a brow, crooked
    k.c._do('-', HOLLOW, .016, False); k.c._do('-', Broken(RIM), .008, False)                                                                                              # hollow, and broken off in broad splinters
    for q in CRACKS: k.tube(q, .006, 5, cut=True)
    m = Mouth(.152, .205, (.015, -.160), (.025, -.245), -.112, -.150, .034, .135, 1.30, hang=-.022); k.ell((0, -.040, -.062), (.168, .138, .050), .035)
    J = np.linspace(-1, 1, 15); M = [m.line(q, 0) for q in J]
    for sx in (1, -1):
        k.ell((sx * .180, .075, -.010), (.066, .090, .085), .040, x=-15); k.ell((sx * .208, .040, -.105), (.050, .072, .090), .035, x=-18); k.ell((sx * .205, .025, -.190), (.040, .070, .054), .035, x=-28)            # the muscle that shuts it, and the angle of the jaw
        k.tube([(sx * .185, .000, -.045, .020), (sx * .165, -.070, -.040, .030), (sx * .120, -.128, -.052, .026)], .030)                                                     # cheekbone
    k.tube([(*(p + (0, .014, -.024)), .021 + .006 * abs(q)) for p, q in zip(M, J)], .022, 5); k.tube([(*(p * (.985, .97, 1) + (0, .024, -.066 - .012 * np.cos(q * 5))), .031) for p, q in zip(M, J)], .030, 5); k.tube([(*(p * (.92, .90, 1) + (0, .045, -.104 + .02 * abs(q))), .027) for p, q in zip(M[2:-2], J[2:-2])], .034, 5)
    k.chunk([(-.100, -.255, -.305), (.085, -.260, -.298), (-.115, -.185, -.392), (.120, -.185, -.420), (-.055, -.262, -.384), (.078, -.266, -.398), (-.09, -.10, -.36), (.09, -.10, -.36)], .035, .035)          # square, heavy chin
    k.mus((0, .10, -.14), (0, -.170, -.345), .085, (0, .02, -.02), .035)
    for sx in (1, -1): k.ell((sx * .140, .115, -.150), (.075, .062, .115), .04, x=-12)                                                                                    # flesh closes the back of the mouth
    k.ell((0, -.090, -.185), (.158, .140, .092), .020, cut=True); k.tube([(0, -.10, -.185, .078), (0, .07, -.13, .052)], .012, 6, cut=True)
    k.tube([(-.130, -.150, -.130, .036), (-.165, -.105, -.080, .026), (-.176, -.075, -.030, .013), (-.172, -.070, .000, .005)], .014, 6, cut=True)                            # torn cheek
    big = pit(k, -.088, .044, .070, .062, 8, ([(-.95, .30), (-.45, .86), (.35, .72), (.92, .22), (.70, -.35), (-.10, -.62), (-.80, -.40)], [(-.55, -.20), (.45, -.25), (.30, -.92), (-.05, -1.25), (-.38, -.85)]), fold=.019)
    mid = pit(k, .096, .012, .050, .036, -18, ([(-.95, -.15), (-.40, .75), (.55, .85), (1.0, .10), (.45, -.70), (-.45, -.75)], [(.30, .10), (1.0, .0), (1.25, -.85), (.75, -.95)]), fold=.018)
    top = pit(k, .026, .100, .037, .046, -24, ([(-.95, .10), (-.35, .95), (.40, .80), (.95, .05), (.45, -.80), (-.50, -.75)], [(-.1, .3), (.5, .3), (.75, 1.45), (.35, 1.35)]), fold=.012)
    U = [(-.88, .046, .0140, .1, .0, 0), (-.68, .030, .0130, .1, .1, 0), (-.48, .084, .0180, -.05, .05, 0), (-.27, .028, .0150, .1, .1, 1), (-.07, .062, .0165, -.12, .12, 0), (.13, .034, .0140, .12, .1, 0), (.36, .112, .0200, .06, .05, 0), (.60, .044, .0150, -.15, .1, 1), (.84, .058, .0145, -.05, .0, 0)]
    L = [(-.88, .058, .0165, .16, .05, 0), (-.67, .112, .0210, .05, .04, 0), (-.46, .038, .0170, -.14, .1, 1), (-.27, .078, .0190, .12, .1, 0), (-.08, .042, .0165, -.10, .14, 0), (.12, .092, .0195, -.08, .08, 0), (.33, .036, .0165, .18, .1, 0), (.53, .126, .0215, -.06, .02, 0), (.74, .048, .0175, .1, .1, 1), (.90, .070, .0165, -.12, .05, 0)]
    return m, [top, big, mid], U, L

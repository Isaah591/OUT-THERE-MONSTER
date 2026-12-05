"""Green Stalker V3 - the head: skull, separate mandible, cheek fibres, teeth, pupils.

Built to the V3 concept sheet (its head-detail panel and the head in the front, three-quarter and
side views are the authority; measurements in docs/MODEL_PLAN.md).  A skull, not a helmet:

* a long, wide cranium (about 0.40 m across the temples), as wide as the face at the sockets and
  rounding in to a lumpy top about 0.2 m above their centres, with a full, low occiput coming down over the
  neck at the back; its bark-like plating lies in lobed, overlapping rows (holly or oak-leaf edges,
  like the body's) and is eaten through by ragged holes - on the forehead, the temples, the crown
  and the back;
* two deep sockets about 8 cm across either side of a bony bridge, squarish (a little wider under
  the brow than at the cheek) with ragged rims, their outer corners lower than their inner ones (as
  on the concept: a still, watching look rather than an angry one); each is ringed by bone - a heavy
  brow ridge over it, a cheekbone under it - stained dark for a few centimetres round the opening
  (no clean, lit frame), and is a dark tunnel narrowing inward to a small red pupil far back inside;
* no nose;
* under the sockets the face draws in to the upper jaw - the cheekbones run diagonally from under
  the sockets' outer halves down to the corners of the teeth - a rounded U carrying a curtain of long,
  irregular, aged teeth - the central ones the longest, shortening toward the corners;
* a long lower jaw, a narrower U of peg-like teeth (the front ones the longest), dropped open into a
  very tall mouth;
* no cheeks: the sides of the mouth are set in under the cheekbones, bridged by stretched fibres
  and patches of plating, and a curtain of the same tissue closes the throat.

The expression is neutral (no scowl: the brows droop a little at their outer corners; level gum
lines): it is not screaming, it is watching.

Head frame (before the head is pitched into the body's pose): origin at the cranium's centre,
+x = the creature's left, -y = front, +z = up.  gs3_body.head_to_world widens it a little to the
concept's skull (x times HEAD_SX = 1.05) as it places it.  The mandible is modelled closed (teeth
interleaved) and turned open about the hinge to the bind pose (JAW_OPEN degrees).

    build(h, detail) -> dict of meshes (V, F, attributes) in the head frame
"""
import math
import numpy as np
from scipy.spatial import cKDTree
import gs3_sdf as S
import gs3_crust as C

HINGE = np.array([0.0, 0.080, -0.150])     # jaw hinge; axis along x
JAW_OPEN = 36.0                             # bind pose, degrees (closed = 0)
SOCK = dict(x=0.071, z=-0.010, hx=0.034, hz=0.033, r=0.014, face=-0.242, depth=0.112, taper=0.20, tilt=4.0, slant=-9.0, flare=0.14)
FACE_Z = 0.002                              # the height at which the face plane is SOCK["face"] (its pivot)
FACE_TILT = 22.0                            # the face leans back (degrees from upright): forehead back, upper jaw forward
TAN_FT = math.tan(math.radians(FACE_TILT))
PUPIL_R = 0.0042
BALL = dict(c=(0.0, 0.150, -0.116), r=0.066)          # the skull-base knuckle (neck pivot), half inside
GUM_UP_Z, GUM_LO_Z = -0.072, -0.196                    # gum lines at the front (lower: mouth closed)
SLOPE = -0.06
POSE_PITCH = 4.0                                       # the head's pitch in the body's pose (degrees)
DOWN_H = np.array([0.0, -math.sin(math.radians(POSE_PITCH)), -math.cos(math.radians(POSE_PITCH))])   # world down, head frame
CRAN = dict(c=(0.0, 0.012, -0.026), r=(0.205, 0.245, 0.184), p=2.5)     # the cranium's mass: a broad, squarish dome, widest at the sockets


# ----------------------------------------------------------------------------- dental arches

class Arch:
    """A dental arch: a rounded rectangle open at the back (front edge at y = yf, sides at x = +-A,
    corner radius rc, back ends at y = yb), at height z.  Arc length s runs from the right back end
    (x = -A) across the front to the left back end."""

    def __init__(self, A, yf, yb, rc, z, slope=SLOPE, droop=0.0):
        self.A, self.yf, self.yb, self.rc, self.z, self.slope, self.droop = A, yf, yb, rc, z, slope, droop
        pts = [(-A, y) for y in np.linspace(yb, yf + rc, 80, endpoint=False)]
        pts += [(-A + rc + rc * math.cos(a), yf + rc + rc * math.sin(a)) for a in np.linspace(math.pi, 1.5 * math.pi, 50, endpoint=False)]
        pts += [(x, yf) for x in np.linspace(-A + rc, A - rc, 80, endpoint=False)]
        pts += [(A - rc + rc * math.cos(a), yf + rc + rc * math.sin(a)) for a in np.linspace(1.5 * math.pi, 2 * math.pi, 50, endpoint=False)]
        pts += [(A, y) for y in np.linspace(yf + rc, yb, 80)]
        self.P = np.array(pts)
        seg = np.linalg.norm(np.diff(self.P, axis=0), axis=1)
        self.s = np.concatenate([[0.0], np.cumsum(seg)])
        self.L = float(self.s[-1])
        P3 = np.concatenate([self.P, (z + slope * (self.P[:, 1] - yf) + droop * (self.P[:, 0] / A) ** 2)[:, None]], 1)
        self.tree = cKDTree(P3)

    def zoff(self, s):
        s = np.asarray(s, float)
        return 0.004 * S.vnoise(np.stack([s * 18.0, s * 0 + self.A * 100, s * 0], -1).reshape(-1, 3), 77).reshape(s.shape)

    def at(self, s):
        x = np.interp(s, self.s, self.P[:, 0])
        y = np.interp(s, self.s, self.P[:, 1])
        e = 0.002
        x2 = np.interp(s + e, self.s, self.P[:, 0]) - np.interp(s - e, self.s, self.P[:, 0])
        y2 = np.interp(s + e, self.s, self.P[:, 1]) - np.interp(s - e, self.s, self.P[:, 1])
        t = np.array([x2, y2, 0.0])
        t /= np.linalg.norm(t)
        n = np.array([t[1], -t[0], 0.0])                     # outward
        return np.array([x, y, self.zat(y, x) + float(self.zoff(s))]), n, t

    def zat(self, y, x=0.0):
        return self.z + self.slope * (np.asarray(y, float) - self.yf) + self.droop * (np.asarray(x, float) / self.A) ** 2

    def inside(self, x, y, inset=0.0):
        far = self.yb + 1.0
        yc, hy = (self.yf + far) / 2, (far - self.yf) / 2
        return S.rrect2(x, y - yc, self.A - inset, hy - inset, max(self.rc - inset, 0.004))

    def ridge(self, P, r0, seed, collars=None):
        """A gum ridge along the arch: irregular thickness, swelling round the tooth roots."""
        d, i = self.tree.query(P, workers=4)
        s = self.s[np.clip(i, 0, len(self.s) - 1)]
        dz = self.zoff(s)
        q = self.P[np.clip(i, 0, len(self.s) - 1)]
        d = np.sqrt((P[:, 0] - q[:, 0]) ** 2 + (P[:, 1] - q[:, 1]) ** 2 + (P[:, 2] - self.zat(q[:, 1], q[:, 0]) - dz) ** 2)
        r = r0 * (1.0 + 0.30 * S.vnoise(np.stack([s * 55.0, s * 0 + seed, P[:, 2] * 30.0], 1), seed))
        if collars is not None and len(collars):
            cd, _ = cKDTree(np.asarray(collars)).query(P, workers=4)
            r = r + 0.0018 * np.exp(-(cd / 0.010) ** 2)
        return d - r


UPA = Arch(A=0.078, yf=-0.258, yb=0.060, rc=0.068, z=GUM_UP_Z, droop=-0.006)   # the upper jaw: a rounded U under the sockets
LOA = Arch(A=0.054, yf=-0.244, yb=0.060, rc=0.046, z=GUM_LO_Z, droop=-0.006)   # the lower jaw: a narrower U


# ----------------------------------------------------------------------------- helpers

def superellipsoid(P, c, r, p=2.8):
    q = np.abs(P - np.asarray(c, float)) / np.asarray(r, float)
    k = np.maximum((q ** p).sum(1) ** (1.0 / p), 1e-9)
    return np.linalg.norm(P - np.asarray(c, float), axis=1) * (1.0 - 1.0 / k)


def bar(P, a, b, h0, h1, r, through):
    """A tapered bar of rounded-rectangle section from a to b.  h0, h1 = half-sizes (across, through)
    at a and at b; `through` = the direction of the section's thin axis."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = b - a
    L = float(np.linalg.norm(ax))
    ax = ax / L
    s2 = np.asarray(through, float)
    s2 = s2 - (s2 @ ax) * ax
    s2 = s2 / np.linalg.norm(s2)
    s1 = np.cross(ax, s2)
    d = P - a
    t = d @ ax
    tc = np.clip(t / L, 0.0, 1.0)
    hx = h0[0] + (h1[0] - h0[0]) * tc
    hy = h0[1] + (h1[1] - h0[1]) * tc
    rr = np.minimum(r, 0.95 * np.minimum(hx, hy))
    d2 = S.rrect2(d @ s1, d @ s2, hx, hy, rr)
    return S.smax(d2, np.maximum(-t, t - L), r)


def on_surface(fn, p, iters=8, eps=1e-4):
    """Project a point onto fn's zero level (Newton steps); returns the point and the outward normal."""
    p = np.asarray(p, float)[None, :].copy()
    for _ in range(iters):
        g = np.array([(fn(p + e) - fn(p - e))[0] for e in np.eye(3) * eps]) / (2 * eps)
        f = fn(p)[0]
        p = p - f * g / max(g @ g, 1e-12)
    g = np.array([(fn(p + e) - fn(p - e))[0] for e in np.eye(3) * eps])
    return p[0], g / np.linalg.norm(g)


def decay(P, F, seed, amp=1.0):
    """Weathered bark-like plating (gs3_crust.decay_bark at the head's smaller scale)."""
    return C.decay_bark(P, F, seed, amp=amp, size=0.80)


# ----------------------------------------------------------------------------- skull

def socket_cavity(P):
    """The eye sockets: squarish, deep tunnels looking a little down, narrowing inward; eroded rims;
    pointed tongues of plating hanging from the upper rims."""
    return sockets(P)[0]


def sockets(P):
    """(distance to the socket tunnels, distance to their outline across the tunnel - negative
    inside it, at any depth)."""
    tilt = math.tan(math.radians(SOCK["tilt"]))
    out = across = None
    for sx in (-1, 1):
        u0 = P[:, 0] - sx * SOCK["x"]
        w = P[:, 1] - face_y(P[:, 2])                    # depth behind the leaning face: no ledge at the bottom
        v0 = P[:, 2] - (SOCK["z"] - np.clip(w, 0, None) * tilt)
        a = sx * math.radians(SOCK["slant"])              # the outer corners lower, as on the concept: watching, not angry
        u = u0 * math.cos(a) + v0 * math.sin(a)
        v = -u0 * math.sin(a) + v0 * math.cos(a)
        t = np.clip(w / SOCK["depth"], 0, 1)
        sh = 1 - SOCK["taper"] * t ** 1.2
        hz = SOCK["hz"] * sh
        u = u / (1.0 + SOCK["flare"] * np.clip(v / hz, -1.0, 1.0))      # wider under the brow than at the cheek
        d2 = S.rrect2(u, v, SOCK["hx"] * sh, hz, SOCK["r"] * sh)
        d2 = d2 + 0.0100 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 8.0, 2, seed=61 + sx)           # an irregular outline
        d2 = d2 + 0.0040 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 20.0, 2, seed=63 + sx)          # eroded rim
        stripe = S.fbm(np.stack([u * 60.0, v * 4.0, w * 3.0 + sx * 3.1], 1), 1.0, 2, seed=71 + sx)
        upper = S.sstep(0.15, 0.85, v / hz)
        d2 = d2 + 0.010 * upper * S.sstep(0.05, 0.45, stripe)                                   # hanging tongues
        d = S.smax(d2, w - SOCK["depth"], 0.024)
        out = d if out is None else np.minimum(out, d)
        across = d2 if across is None else np.minimum(across, d2)
    return out, across


def mouth_cavity(P):
    """Inside the upper jaw: the palate, vaulting up behind the teeth, and the throat."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    inside = np.maximum(UPA.inside(x, y, 0.016), (UPA.yf + 0.050) - y)   # solid bone above the front teeth
    palate = UPA.zat(y) + 0.008 + 0.056 * S.sstep(-0.12, 0.02, y)
    cav = np.maximum(np.maximum(inside, z - palate), y - 0.115)       # closed behind the throat curtain
    throat = S.ellipsoid(P, (0.0, 0.050, -0.100), (0.070, 0.085, 0.048))
    return np.minimum(cav, throat)


def face_y(z):
    """The face's front at height z: it leans back FACE_TILT degrees, so the forehead is set back, the
    upper jaw juts forward and the face looks a little upward into the light."""
    return SOCK["face"] + (np.asarray(z, float) - FACE_Z) * TAN_FT


def brow_arc_points(sx, n=11):
    """Points along the ridge over one socket (following its slanted rim) and the ridge's radius at each."""
    a = sx * math.radians(SOCK["slant"])
    out = []
    for phi in np.radians(np.linspace(8.0, 172.0, n)):
        u, v = (SOCK["hx"] * (1.0 + SOCK["flare"]) + 0.010) * math.cos(phi), (SOCK["hz"] + 0.010) * math.sin(phi)
        u0, v0 = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
        z = SOCK["z"] + v0
        out.append((np.array([sx * SOCK["x"] + u0, float(face_y(z)) + 0.001, z]), 0.011 + 0.010 * math.sin(phi)))   # heavy over the top: it shades the opening
    return out


def brow_arcs(P):
    D = None
    for sx in (-1, 1):
        pts = brow_arc_points(sx)
        for (a, ra), (b, rb) in zip(pts[:-1], pts[1:]):
            d = S.capsule(P, a, b, 0.5 * (ra + rb))
            D = d if D is None else S.smin(D, d, 0.008)
    return D


def brow_edge(x):
    """The height of the brow plate's edge across the face: the arcs over the two sockets."""
    x = np.asarray(x, float)
    e = np.full(x.shape, -1.0)
    t = math.tan(math.radians(SOCK["slant"]))
    for sx in (-1, 1):
        du = x - sx * SOCK["x"]
        q = np.clip(1.0 - (du / (SOCK["hx"] + 0.020)) ** 2, 0.0, 1.0)
        e = np.maximum(e, SOCK["z"] + (SOCK["hz"] + 0.010) * np.sqrt(q) + sx * du * t)
    return e


def skull_form(P):
    """The skull's mass before anything is carved out of it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    # the cranium: a broad dome, widest at the sockets, a little narrower at the back
    taper = 1.0 - 0.07 * S.sstep(0.00, 0.20, y)
    D = superellipsoid(np.stack([x / taper, y, z], 1), CRAN["c"], CRAN["r"], CRAN["p"]) * taper
    # a lumpy, uneven crown: swellings and knots of different sizes, none of them mirrored
    for c, r in (((0.060, -0.040, 0.104), (0.070, 0.080, 0.034)), ((-0.070, 0.040, 0.106), (0.070, 0.085, 0.032)),
                 ((0.010, 0.140, 0.078), (0.080, 0.070, 0.032)), ((-0.112, -0.150, 0.098), (0.062, 0.052, 0.030)),
                 ((0.004, -0.110, 0.146), (0.034, 0.090, 0.020)), ((-0.186, -0.020, 0.024), (0.030, 0.060, 0.040)),
                 ((0.150, 0.090, 0.040), (0.040, 0.080, 0.050))):
        D = S.smin(D, S.ellipsoid(P, c, r), 0.030)
    # the occiput: the back of the skull full and low, coming down over the top of the neck
    D = S.smin(D, S.ellipsoid(P, (0.0, 0.150, -0.060), (0.170, 0.136, 0.124)), 0.045)
    D = D + 0.008 * S.fbm(P, 3.2, 2, seed=5)
    # the skull base: broad and low behind the mouth, down to the neck (no waist under the cranium)
    D = S.smin(D, S.rbox(P, (0.0, 0.120, -0.090), (0.150, 0.120, 0.060), 0.055), 0.040)
    # the face block: holds the sockets and, under them, the upper jaw; above the sockets' middle its
    # sides lean in, running up into the dome as temples (no brim round the cranium)
    fb = S.rbox(P, (0.0, -0.165, -0.040), (0.180, 0.105, 0.052), 0.045)
    fb = S.smax(fb, (np.abs(x) - (0.182 - 0.85 * np.maximum(z + 0.045, 0.0))) * 0.76, 0.020)
    D = S.smin(D, fb, 0.050)
    # brow ridges: one arc over each socket (not a bar across the face)
    D = S.smin(D, brow_arcs(P), 0.018)
    # the bridge between the sockets: a bony ridge down the middle of the face into the upper jaw
    # (thick enough that the weathering cannot eat through it)
    D = S.smin(D, S.capsule(P, (0.0, float(face_y(0.012)) + 0.004, 0.012), (0.0, float(face_y(-0.066)) + 0.004, -0.066), 0.026), 0.016)
    # the face leans back: an inclined front
    D = S.smax(D, (face_y(z) - y) * math.cos(math.radians(FACE_TILT)), 0.030)
    # the cheekbones: under the sockets the face's sides run diagonally in toward the upper jaw - a
    # skull's taper, not a brim under a dome (the face's front half only)
    hwv = 0.196 - 1.25 * np.clip(-0.004 - z, 0.0, None)
    frontish = S.sstep(-0.01, -0.10, y)
    D = S.smax(D, (np.abs(x) - hwv) * 0.78 * frontish - 0.20 * (1.0 - frontish), 0.020)
    # under the sockets the face draws in to the upper jaw: in front the snout's sides and rounded
    # corners follow the dental arch; behind, the cheekbones stay wide
    lower = S.sstep(-0.030, -0.075, z) * S.sstep(-0.04, -0.12, y)
    snout = UPA.inside(x, y, -0.032)
    D = S.smax(D, snout - 0.12 * (1.0 - lower), 0.016)
    # the cheekbones: from the corner of the upper teeth a bony bar runs up and out under each socket's
    # outer half (the face's diagonal taper seen from the front), then back to the temple as an arch -
    # the socket is ringed by bone all round, and the corners of the mouth sit in under the bars
    for sx in (-1, 1):
        D = S.smin(D, S.capsule(P, (sx * 0.094, -0.226, -0.068), (sx * 0.156, -0.152, -0.026), 0.015), 0.020)
        D = S.smin(D, S.capsule(P, (sx * 0.156, -0.152, -0.026), (sx * 0.188, -0.062, -0.030), 0.014), 0.020)
    # underside: the gum line in front; behind the mouth the skull base, stepping down past the jaw
    # hinge toward the neck
    bot = UPA.zat(np.minimum(y, 0.04)) + 0.004 - 0.050 * S.sstep(0.02, 0.10, y) - 0.035 * S.sstep(0.12, 0.22, y)
    # the cheekbones: beyond the sockets' outer rims the face's lower edge curves up toward the temples
    # (no shelf under the cranium); the skull base behind stays low
    bot = bot + 0.062 * S.sstep(0.100, 0.212, np.abs(x)) * S.sstep(0.05, -0.05, y)
    bot = bot + 0.075 * S.sstep(0.150, 0.205, np.abs(x)) * S.sstep(-0.02, 0.08, y) * S.sstep(0.27, 0.13, y)    # the flanks over the hinge (the back comes down to the neck)
    D = S.smax(D, bot - z, 0.012)
    return D


def skull_shape(P):
    """The skull's structure without surface detail: the form with the sockets and the mouth carved
    (also the reference for the terrace-wall shading)."""
    D = skull_form(P)
    D = S.smax(D, -socket_cavity(P), 0.010)
    D = S.smax(D, -mouth_cavity(P), 0.010)
    return D


# the brow: a plate whose lobed edge hangs over the sockets (the front only; it fades out at the
# temples); the rest of the cranium is covered in irregular, overlapping bark plates
HEAD_R = 0.215
HEAD_LOOP = 2 * math.pi * HEAD_R
BROW = dict(z=0.058, amp=0.018, width=0.036, step=0.009, seed=1)


def head_plates(P, F):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    th = np.arctan2(x, -y)
    w = th * HEAD_R
    edge = brow_edge(x) + 0.004 * S.fbm(P, 6.0, 2, seed=901)
    edge = edge - C.leaf(w, BROW["amp"], BROW["width"], seed=911, loop=HEAD_LOOP)
    dz = z - edge
    on = S.sstep(-0.0012, 0.0012, dz) * S.sstep(0.80, 0.50, np.abs(th))
    thick = BROW["step"] * (1.0 - S.sstep(0.0, 0.085, dz)) + 0.0028 * np.exp(-(np.maximum(dz, 0.0) / 0.006) ** 2)
    F = F - on * thick
    F = F + C.plates(P, scale=9.0, depth=0.017, seed=921, warp=0.024, tilt=0.06, rim=0.0028)
    return F + C.plates(P, scale=21.0, depth=0.005, seed=931, warp=0.010, tilt=0.03, rim=0.0012)


# ragged holes eaten into the skull: (a point near the surface, the outward direction - None = the
# surface normal there - the outline's long axis, half-sizes along and across it, seed)
CAVITY_SPECS = [
    ((-0.098, -0.140, 0.128), None, (1.0, 0.0, 0.3), 0.064, 0.046, 1),     # forehead, creature's right: the big one
    ((0.120, -0.110, 0.095), None, (0.3, 0.0, 1.0), 0.046, 0.040, 2),      # forehead, creature's left, over the socket
    ((0.010, -0.165, 0.118), None, (1.0, 0.0, 0.0), 0.030, 0.024, 3),      # the middle of the forehead
    ((-0.188, -0.050, 0.020), None, (0.0, 1.0, 0.15), 0.056, 0.042, 4),    # right temple, behind the socket
    ((0.188, -0.040, 0.010), None, (0.0, 1.0, -0.10), 0.052, 0.040, 5),    # left temple
    ((0.140, 0.040, 0.110), None, (0.0, 1.0, 0.4), 0.056, 0.040, 6),       # left side of the crown
    ((-0.060, 0.070, 0.165), None, (1.0, 0.5, 0.0), 0.048, 0.034, 7),      # the crown
    ((0.050, 0.220, 0.060), None, (0.0, 0.4, 1.0), 0.050, 0.038, 8),      # the back
    ((-0.160, 0.110, 0.050), None, (0.0, 1.0, 0.2), 0.048, 0.036, 9),      # right side, behind
]
CAV_DEPTHS = (0.010, 0.032, 0.085)
CAV_TAUS = (0.0, 0.007, 0.016)


def surface_along(fn, p, n, reach=0.15, steps=120):
    """Where a ray from outside (p + reach * n) toward p and beyond first meets fn's surface."""
    p, n = np.asarray(p, float), np.asarray(n, float) / np.linalg.norm(n)
    ts = np.linspace(reach, -reach, steps)
    f = fn(p[None, :] + ts[:, None] * n[None, :])
    i = int(np.argmax(f < 0))
    t0, t1 = ts[i - 1], ts[i]
    for _ in range(30):
        tm = 0.5 * (t0 + t1)
        if fn((p + tm * n)[None, :])[0] < 0:
            t1 = tm
        else:
            t0 = tm
    return p + t0 * n


def _cavity_tears():
    out = []
    for c, n, u, a, b, sd in CAVITY_SPECS:
        if n is None:
            p, n = on_surface(skull_form, c)
        else:
            n = np.asarray(n, float) / np.linalg.norm(n)
            p = surface_along(skull_form, c, n)
        out.append(C.Tear(p, n, u, a, b, jag=0.007, shards=0.012, seed=sd, reach=0.11, down=DOWN_H, wobble=0.32, p=2.4))
    return out


CAVITIES = _cavity_tears()


def carve_cavities(P, F):
    """Terraced pockets: each layer of plating opens a little less than the one above it."""
    out = F
    for k, (dep, tau) in enumerate(zip(CAV_DEPTHS, CAV_TAUS)):
        T = C.tear_union(CAVITIES, P, k)
        out = np.maximum(out, np.minimum(T - tau, F + dep))
    return out


def ball_field(P):
    """The skull-base knuckle: a ball wrapped in fibrous ropes."""
    c = np.asarray(BALL["c"])
    d = np.linalg.norm(P - c, axis=1)
    rel = (P - c) / np.maximum(d, 1e-9)[:, None]
    lon = np.arctan2(rel[:, 0], rel[:, 1])
    lat = np.arcsin(np.clip(rel[:, 2], -1, 1))
    depth = BALL["r"] + 0.006 - d
    cd = C.ropes(depth, lon * BALL["r"], lat * BALL["r"], r=0.0090, spacing=0.022, axis_depth=0.0090, seed=41)
    return np.minimum(d - (BALL["r"] - 0.010), cd)


def skull_field(P, detail=1.0, parts=False):
    F0 = skull_shape(P)
    F = head_plates(P, F0)
    if detail > 0:
        F = decay(P, F, 11, detail)
    # gentler under the sockets, where the bone between the sockets and the mouth is thin: the
    # weathering roughens the floor but cannot eat through it
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    thin = S.sstep(-0.022, -0.048, z) * S.sstep(-0.10, -0.15, y) * S.sstep(0.018, 0.040, x) * S.sstep(0.170, 0.135, x)
    thin = thin * S.sstep(0.004, 0.016, y - face_y(z))     # inside the sockets only: the rims stay ragged
    F = F0 + (1.0 - 0.7 * thin) * (F - F0)
    Fc = carve_cavities(P, F)
    D = Fc
    gum = UPA.ridge(P - np.array([0, 0, 0.004]), 0.0060, 3, UPPER_ROOTS)
    D = S.smin(D, gum, 0.004)
    ball = ball_field(P)
    D = np.minimum(D, ball)
    if parts:
        return dict(D=D, F=F, Fc=Fc, gum=gum, ball=ball)
    return D


def skull_tags(P, N):
    c = skull_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.08)                     # below the surface before the holes were cut
    # inside the sockets - within their outline (the weathering moves the walls about), set back from
    # the face round them and short of the back wall: in shadow, so only the pupil shows
    sd, across = sockets(P)
    w = P[:, 1] - face_y(P[:, 2])
    insock = (across < 0.008) & (sd < 0.030) & (w > 0.010)
    mat[insock] = C.DARK
    # the bone round each opening is stained dark, unevenly, for 1-3 cm out - the darkness bleeds into
    # the bone as on the concept, so the opening has no clean lit frame (less so up under the brow)
    reach = 0.020 + 0.022 * S.fbm(P, 24.0, 3, seed=83)
    soot = np.clip(1.0 - (across - 0.008) / np.maximum(reach, 0.004), 0.0, 1.0) * (across >= 0.008)
    soot = soot * S.sstep(-0.012, 0.000, w) * S.sstep(0.060, 0.030, sd) * (1.0 - 0.6 * S.sstep(0.3, 1.1, (P[:, 2] - SOCK["z"]) / SOCK["hz"]))
    depth = np.maximum(depth, 0.026 * soot ** 1.3)
    inmouth = (mouth_cavity(P) < 0.004) & (P[:, 2] > UPA.zat(P[:, 1]) + 0.002) & (UPA.inside(P[:, 0], P[:, 1], 0.010) < 0)
    mat[inmouth] = C.DARK
    mat[(depth > 0.026) & (c["Fc"] > c["F"] + 0.002)] = C.DARK          # deep in the holes
    mat[(c["gum"] < 0.002) & (c["gum"] <= c["D"] + 0.002)] = C.GUM
    mat[c["ball"] < 0.002] = C.TENDON
    wall = C.wall_factor(skull_shape, P, N)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


# ----------------------------------------------------------------------------- mandible (closed)

def mandible_shape(P):
    """A long U: a deep bar under the teeth, a heavy chin, one broad ramus each side up to the
    condyle under the hinge, a floor between."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    rad = LOA.inside(x, y, 0.0)
    front = S.sstep(-0.10, -0.200, y)
    zl = LOA.zat(np.minimum(y, 0.03))
    hz = 0.028 + 0.012 * front                        # the bar: 80 mm deep at the chin, 56 at the back
    zc = zl - hz
    bulge = 0.003 * S.sstep(zl - 0.012, zl - 0.045, z)
    body = S.rrect2(rad - 0.002 - bulge * 0.5, z - zc, 0.018 + 0.006 * front + bulge, hz, 0.012)
    body = S.smax(body, y - 0.070, 0.020)
    D = S.smin(body, S.ellipsoid(P, (0.0, LOA.yf + 0.002, GUM_LO_Z - 0.068), (0.050, 0.024, 0.028)), 0.018)    # chin
    z_back = float(LOA.zat(0.050))
    for sx in (-1, 1):
        a = (sx * (LOA.A + 0.010), 0.040, z_back - 0.030)
        b = (sx * (LOA.A + 0.030), HINGE[1] - 0.004, HINGE[2] - 0.014)
        D = S.smin(D, bar(P, a, b, (0.026, 0.0095), (0.016, 0.0080), 0.006, (1, 0, 0)), 0.016)
        cond = S.cylinder(P, (sx * (LOA.A + 0.014), HINGE[1], HINGE[2]), (sx * (LOA.A + 0.050), HINGE[1], HINGE[2]), 0.016, 0.006)
        D = S.smin(D, cond, 0.010)
    inside = LOA.inside(x, y, 0.006)
    floor = np.maximum(inside, np.maximum(z - (zl - 0.036), (zl - 0.066) - z))
    floor = np.maximum(floor, y - 0.080)
    return S.smin(D, floor, 0.012)


def mandible_field(P, detail=1.0, parts=False):
    F = mandible_shape(P)
    if detail > 0:
        F = decay(P, F, 23, 0.85 * detail)
    D = F
    gum = LOA.ridge(P + np.array([0, 0, 0.003]), 0.0058, 5, LOWER_ROOTS)
    D = S.smin(D, gum, 0.004)
    if parts:
        return dict(D=D, F=F, gum=gum)
    return D


def mandible_tags(P, N):
    c = mandible_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.05)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    zl = LOA.zat(np.minimum(y, 0.03))
    infloor = (LOA.inside(x, y, 0.004) < 0.0) & (z > zl - 0.042) & (z < zl - 0.008)
    mat[infloor] = C.DARK
    mat[(c["gum"] < 0.002) & (c["gum"] <= c["D"] + 0.002)] = C.GUM
    wall = C.wall_factor(mandible_shape, P, N)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


# ----------------------------------------------------------------------------- teeth

def tooth_specs(arch, which, seed):
    """Long, pointed, aged teeth in a curtain: the central upper ones the longest, shorter toward the
    corners and much shorter along the sides; the lower ones peg-like, the front ones the longest.
    Irregular spacing, lean and twist; some snapped, one lost."""
    rng = np.random.default_rng(seed)
    n, (u0, u1) = (18, (0.195, 0.805)) if which == "upper" else (13, (0.235, 0.765))   # the front, the corners and the front of each side
    u = (np.arange(n) + 0.5) / n
    u = u + rng.uniform(-0.26, 0.26, n) / n
    u = np.clip(u, 0.0, 1.0)
    s = (u0 + u * (u1 - u0)) * arch.L
    out = []
    for i, si in enumerate(s):
        p, nrm, tg = arch.at(si)
        fx = min(abs(p[0]) / arch.A, 1.0)
        side = p[1] > arch.yf + arch.rc * 1.05
        if which == "upper":
            if side:
                L, r0 = rng.uniform(0.045, 0.068), rng.uniform(0.0058, 0.0068)
            else:
                L, r0 = rng.uniform(0.094, 0.134) * (1.0 - 0.40 * fx ** 1.4), rng.uniform(0.0076, 0.0092)
        else:
            if side:
                L, r0 = rng.uniform(0.040, 0.058), rng.uniform(0.0058, 0.0068)
            else:
                L, r0 = rng.uniform(0.090, 0.116) * (1.0 - 0.20 * fx ** 1.5), rng.uniform(0.0076, 0.0092)
        r0 *= 1.15
        broken = rng.uniform(0.45, 0.8) if rng.random() < 0.12 else 0.0
        p = p + nrm * rng.uniform(-0.004, 0.004)
        out.append(dict(p=p, out=nrm, tang=tg, L=L, r0=r0, lean=0.04 + rng.normal(0, 0.06),
                        tilt=rng.normal(0, 0.07), curve=rng.uniform(0.010, 0.020), broken=broken, seed=seed * 100 + i))
    if which == "upper":
        out.pop(14)                                 # a lost tooth (the creature's left, toward the back)
    else:
        out[3]["broken"] = 0.38                     # a snapped stub
    return out


UPPER = tooth_specs(UPA, "upper", 3)
LOWER = tooth_specs(LOA, "lower", 4)
UPPER_ROOTS = [t["p"] for t in UPPER]
LOWER_ROOTS = [t["p"] for t in LOWER]


def tooth_mesh(spec, down, rings=34, segs=16, sink=0.006):
    """One tooth as a ring tube, from `sink` inside the gum to a sharp point (or a jagged break):
    thin, tapering most of its length, a little flattened, curving back into the mouth."""
    rng = np.random.default_rng(spec["seed"])
    base, out, tang = spec["p"], spec["out"], spec["tang"]
    L, r0, broken = spec["L"], spec["r0"], spec["broken"]
    d = down + spec["lean"] * out + spec["tilt"] * tang
    d = d / np.linalg.norm(d)
    side = np.cross(d, out)
    side /= np.linalg.norm(side)
    o2 = np.cross(side, d)
    Ltot = L + sink
    tb = 1.0 if not broken else (sink + broken * L) / Ltot
    ts = np.linspace(0.0, tb, rings)
    th = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    ex, ey = rng.uniform(1.0, 1.15), rng.uniform(0.78, 0.92)
    twist = rng.uniform(-0.5, 0.5)
    taper = rng.uniform(0.80, 0.90)
    chips = [(rng.uniform(0.4, 0.9), rng.uniform(0, 2 * np.pi), rng.uniform(0.05, 0.12), rng.uniform(0.15, 0.35))
             for _ in range(rng.integers(1, 4))]
    crack = (rng.uniform(0, 2 * np.pi), rng.uniform(-0.8, 0.8), rng.uniform(0.3, 0.8)) if rng.random() < 0.6 else None
    pits = [(rng.uniform(0.15, 0.6), rng.uniform(0, 2 * np.pi)) for _ in range(rng.integers(0, 3))]
    uu = np.maximum(0.0, (ts * Ltot - sink) / L)
    A, U = np.meshgrid(th, uu)
    nz = S.vnoise(np.stack([np.cos(A).ravel() * 3, np.sin(A).ravel() * 3, U.ravel() * 6 + spec["seed"] % 97], 1), spec["seed"] % 997).reshape(A.shape)
    st = S.vnoise(np.stack([np.cos(A).ravel() * 5, np.sin(A).ravel() * 5, U.ravel() * 14 + spec["seed"] % 89], 1), spec["seed"] % 991 + 9).reshape(A.shape)
    V, tt, stain, crk = [], [], [], []
    for i, t in enumerate(ts):
        u = uu[i]
        c = base + d * (t * Ltot - sink) + o2 * (-spec["curve"] * u * u)
        prof = 1.0 - taper * u ** 1.25
        if not broken and u > 0.94:
            prof *= math.sqrt(max(0.0, 1 - ((u - 0.94) / 0.06) ** 2)) ** 0.6
        for j, a in enumerate(th):
            aa = a + twist * u
            r = r0 * prof * (1 + 0.07 * nz[i, j])
            for (cu, ca, cw, cdp) in chips:
                da = math.atan2(math.sin(a - ca), math.cos(a - ca))
                r *= 1 - cdp * math.exp(-((u - cu) / cw) ** 2 - (da / 0.6) ** 2)
            k = 0.0
            if crack is not None:
                ca, cs, cl = crack
                da = math.atan2(math.sin(a - (ca + cs * u)), math.cos(a - (ca + cs * u)))
                k = math.exp(-(da / 0.08) ** 2) * (0.02 < u < cl)
                r *= 1 - 0.06 * k
            sp = 0.0
            for (pu, pa) in pits:
                da = math.atan2(math.sin(a - pa), math.cos(a - pa))
                sp = max(sp, math.exp(-((u - pu) / 0.05) ** 2 - (da / 0.35) ** 2))
            r *= 1 - 0.05 * sp
            off = side * (math.cos(aa) * ex) + o2 * (math.sin(aa) * ey)
            V.append(c + off * r)
            tt.append(u)
            stain.append(min(1.0, 0.45 * (0.5 + 0.5 * st[i, j]) + 0.9 * sp))
            crk.append(k)
    V = np.array(V)
    F = []
    for i in range(rings - 1):
        for j in range(segs):
            a = i * segs + j
            b = i * segs + (j + 1) % segs
            F.append((a, b, b + segs))
            F.append((a, b + segs, a + segs))
    c0 = len(V)
    V = np.vstack([V, base - d * sink])
    tt.append(0.0); stain.append(0.0); crk.append(0.0)
    for j in range(segs):
        F.append((c0, (j + 1) % segs, j))
    top = (rings - 1) * segs
    ring = V[top:top + segs]
    tip = ring.mean(0) + d * (r0 * 0.05 if not broken else 0.0)
    if broken:
        tip = tip + d * rng.uniform(-0.002, 0.003) + side * rng.uniform(-0.002, 0.002)
    c1 = len(V)
    V = np.vstack([V, tip])
    tt.append(1.0); stain.append(0.5 if broken else 0.0); crk.append(0.0)
    for j in range(segs):
        F.append((c1, top + j, top + (j + 1) % segs))
    F = np.array(F)
    # wind outward whatever the handedness of the tooth's frame (single-sided renderers such as
    # Roblox would otherwise show the inside): a closed mesh wound outward has a positive volume
    q = V - V.mean(0)
    if np.einsum("ij,ij->i", q[F[:, 0]], np.cross(q[F[:, 1]], q[F[:, 2]])).sum() < 0:
        F = F[:, ::-1].copy()
    return V, F, dict(tt=np.array(tt), stain=np.array(stain), crack=np.array(crk))


def teeth(which, rings=34, segs=16):
    spec, sgn = (UPPER, -1.0) if which == "upper" else (LOWER, 1.0)
    Vs, Fs, At = [], [], {"tt": [], "stain": [], "crack": []}
    n = 0
    for sp in spec:
        V, F, a = tooth_mesh(sp, np.array([0.0, 0.0, sgn]), rings, segs)
        Vs.append(V)
        Fs.append(F + n)
        n += len(V)
        for k in At:
            At[k].append(a[k])
    return np.vstack(Vs), np.vstack(Fs), {k: np.concatenate(v) for k, v in At.items()}


# ----------------------------------------------------------------------------- cheek sinews

def jaw_rotation(deg=JAW_OPEN):
    return S.rot_x(math.radians(deg))


def to_open(V, deg=JAW_OPEN):
    R = jaw_rotation(deg)
    return (np.asarray(V) - HINGE) @ R.T + HINGE


def cheek_quad(sx, deg=JAW_OPEN):
    """The corners of one cheek wall (head frame, jaw open): top front, top back (along the upper
    jaw's side), bottom front, bottom back (along the opened mandible's side).  The wall flares out
    toward the back a little, set in under the cheekbones."""
    yt0, yt1, yb0, yb1 = -0.204, 0.094, -0.206, 0.080
    TF = np.array([sx * (UPA.A + 0.004), yt0, float(UPA.zat(yt0)) + 0.012])
    TB = np.array([sx * (UPA.A + 0.036), yt1, float(UPA.zat(yt1)) + 0.012])
    BF, BB = to_open(np.array([[sx * (LOA.A + 0.010), yb0, float(LOA.zat(yb0)) - 0.016],
                               [sx * (LOA.A + 0.036), yb1, float(LOA.zat(yb1)) - 0.016]]), deg)
    return TF, TB, BF, BB


def inv_bilinear(p, a, b, c, d):
    """(u, v) of 2D points p in the quad a-b-c-d (a = (0,0), b = (1,0), c = (1,1), d = (0,1))."""
    def cr(m, n):
        return m[..., 0] * n[..., 1] - m[..., 1] * n[..., 0]
    e, f, g, h = b - a, d - a, a - b + c - d, p - a
    k2 = cr(g, f)
    k1 = cr(e, f) + cr(h, g)
    k0 = cr(h, e)
    if abs(k2) < 1e-9:
        v = -k0 / k1
    else:
        w = np.sqrt(np.maximum(k1 * k1 - 4.0 * k0 * k2, 0.0))
        v1 = (-k1 - w) * (0.5 / k2)
        v2 = (-k1 + w) * (0.5 / k2)
        v = np.where(np.abs(v1 - 0.5) < np.abs(v2 - 0.5), v1, v2)
    u = (h[:, 0] - f[0] * v) / np.where(np.abs(e[0] + g[0] * v) < 1e-9, 1e-9, e[0] + g[0] * v)
    return u, v


def cheek_field(P, deg=JAW_OPEN, parts=False):
    """Each open cheek is a wall of tissue between the upper jaw and the mandible: twisted fibrous
    ropes in two layers, stretched top to bottom, over a thin dark membrane torn through in places;
    the wall's front edge is ragged.  A curtain of the same tissue closes the throat behind."""
    D = np.full(len(P), 1.0)
    M = np.full(len(P), 1.0)
    PL = np.full(len(P), 1.0)
    for sx in (-1, 1):
        TF, TB, BF, BB = cheek_quad(sx, deg)
        m = sx * P[:, 0] > 0.030
        if not m.any():
            continue
        Q = P[m]
        u, v = inv_bilinear(Q[:, 1:3], TF[1:], TB[1:], BB[1:], BF[1:])
        uc, vc = np.clip(u, 0, 1), np.clip(v, 0, 1)
        xw = (1 - uc) * (1 - vc) * TF[0] + uc * (1 - vc) * TB[0] + uc * vc * BB[0] + (1 - uc) * vc * BF[0]
        depth = sx * (xw - Q[:, 0])
        W = float(np.linalg.norm(TB - TF))
        Lv = float(np.linalg.norm(BF - TF))
        # wavy, unevenly spaced strands with bare stretches between them, over a dark membrane with a
        # few tears: not a grille
        wv = u * W + 0.011 * S.fbm(np.stack([v * 3.0, u * 2.0, np.full(len(u), sx * 0.7)], 1), 1.0, 2, seed=33 + sx)
        ropes = C.ropes(depth, wv, v * Lv, r=0.0044, spacing=0.0270, axis_depth=0.0060, seed=31 + sx, strands=3, pitch=0.060)
        gaps = S.fbm(np.stack([u * 4.5, v * 1.6, np.full(len(u), sx * 1.9)], 1), 1.0, 2, seed=34 + sx)
        ropes = np.maximum(ropes, (gaps - 0.10) * 0.05)
        memb = np.abs(depth - 0.0160) - 0.0032
        holes = S.fbm(np.stack([u * 5.0, v * 3.0, np.full(len(u), sx * 1.3)], 1), 1.0, 2, seed=35 + sx)
        memb = np.maximum(memb, (holes - 0.30) * 0.04)
        front = 0.012 * S.fbm(np.stack([v * 6.0, np.full(len(v), sx * 2.1), u * 0], 1), 1.0, 2, seed=37 + sx)
        bound = np.maximum(np.maximum(-((u - 0.20) * W) + 0.004 + 2.5 * front, (u - 1.0) * W),
                           np.maximum(-(v + 0.06) * Lv, (v - 1.06) * Lv))
        r_ = np.maximum(ropes, bound)
        mb = np.maximum(memb, bound)
        # the cheek's outer skin: a plate like the skull's, its front edge ragged (the corner of the
        # mouth), torn through in places so the fibres show
        bulge = 0.011 * np.sin(np.pi * np.clip((u - 0.13) / 0.87, 0, 1)) * np.sin(np.pi * np.clip(v, 0, 1)) ** 0.7
        relief = 0.0045 * S.fbm(Q, 16.0, 2, seed=40 + sx) + C.plates(Q, 11.0, 0.0050, seed=941 + sx, warp=0.016, tilt=0.03, rim=0.0012)
        plate = np.abs(depth + 0.0065 + bulge + relief) - 0.0045
        lip = 0.40 + 0.08 * S.fbm(np.stack([v * 5.0, np.full(len(v), sx * 3.3), np.zeros(len(v))], 1), 1.0, 2, seed=38 + sx)
        win = S.fbm(np.stack([u * 3.6, v * 2.4, np.full(len(u), sx * 2.7)], 1), 1.0, 2, seed=36 + sx)
        win = win + 0.35 * S.fbm(np.stack([u * 10.0, v * 7.0, np.full(len(u), sx * 4.1)], 1), 1.0, 2, seed=37 + sx)
        pb = np.maximum(np.maximum(-((u - lip) * W), (u - 1.0) * W), np.maximum(-(v + 0.05) * Lv, (v - 1.05) * Lv))
        pb = np.maximum(pb, (win - 0.12) * 0.05)
        pl = np.maximum(plate, pb)
        D[m] = np.minimum(D[m], np.minimum(np.minimum(r_, mb), pl))
        M[m] = np.minimum(M[m], mb)
        PL[m] = np.minimum(PL[m], pl)
    # the throat curtain: across the back of the mouth, from the skull base down to the opened jaw
    TFl, TBl, BFl, BBl = cheek_quad(1, deg)
    yb_top, zb_top = TBl[1] + 0.010, TBl[2] + 0.010
    yb_bot, zb_bot = BBl[1] + 0.010, BBl[2] - 0.010
    ax = np.array([yb_bot - yb_top, zb_bot - zb_top])
    Lc = float(np.linalg.norm(ax))
    ax = ax / Lc
    nrm = np.array([ax[1], -ax[0]])                       # pointing toward the front (into the mouth)
    if nrm[0] > 0:
        nrm = -nrm
    rel = np.stack([P[:, 1] - yb_top, P[:, 2] - zb_top], 1)
    along = rel @ ax
    depth = rel @ (-nrm)                                  # metres behind the curtain's face
    half = UPA.A + 0.004 - (UPA.A - LOA.A) * np.clip(along / Lc, 0, 1)
    rp = C.ropes(depth + 0.004, P[:, 0], along, r=0.0058, spacing=0.0150, axis_depth=0.0060, seed=39, strands=3, pitch=0.070)
    mt = np.abs(depth - 0.016) - 0.0035
    bound = np.maximum(np.abs(P[:, 0]) - half, np.maximum(-along - 0.010, along - Lc - 0.010))
    D = np.minimum(D, np.maximum(np.minimum(rp, mt), bound))
    M = np.minimum(M, np.maximum(mt, bound))
    if parts:
        return dict(D=D, cords=D, membrane=M, plate=PL)
    return D


def cheek_tags(P):
    c = cheek_field(P, parts=True)
    mat = np.full(len(P), C.TENDON, np.int32)
    mat[c["membrane"] < c["D"] + 2e-4] = C.GUM
    pl = c["plate"] < c["D"] + 2e-4
    mat[pl] = C.CRUST
    depth = np.where(pl, 0.012, 0.0)
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=np.zeros(len(P), np.float32))


# ----------------------------------------------------------------------------- pupils

def pupil_centres():
    w = SOCK["depth"] - 0.022
    z = SOCK["z"] - w * math.tan(math.radians(SOCK["tilt"])) - 0.002
    y = float(face_y(z)) + w
    return [np.array([sx * SOCK["x"], y, z]) for sx in (1, -1)]   # left, right


def sphere_mesh(c, r, nu=24, nv=16):
    V = [np.asarray(c) + [0, 0, r], np.asarray(c) - [0, 0, r]]
    for i in range(1, nv):
        th = math.pi * i / nv
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            V.append(np.asarray(c) + r * np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)]))
    V = np.array(V)
    F = []
    for j in range(nu):
        F.append((0, 2 + j, 2 + (j + 1) % nu))
    for i in range(nv - 2):
        for j in range(nu):
            a = 2 + i * nu + j
            b = 2 + i * nu + (j + 1) % nu
            F.append((a, a + nu, b + nu))
            F.append((a, b + nu, b))
    last = 2 + (nv - 2) * nu
    for j in range(nu):
        F.append((1, last + (j + 1) % nu, last + j))
    return V, np.array(F)


# ----------------------------------------------------------------------------- assembly

SKULL_BOX = ((-0.250, -0.290, -0.200), (0.250, 0.330, 0.240))
MANDIBLE_BOX = ((-0.140, -0.290, -0.300), (0.140, 0.165, -0.090))
CHEEK_BOX = ((-0.180, -0.225, -0.440), (0.180, 0.120, -0.040))


def build(h=0.0015, detail=1.0, teeth_rings=34, teeth_segs=16, verbose=True, only=None):
    out = {}
    want = (lambda k: only is None or k in only)
    if want("skull"):
        V, F = S.mesh_field(lambda P: skull_field(P, detail), *SKULL_BOX, h, verbose=verbose)
        V, F = S.clean(V, F)
        out["skull"] = (V, F, skull_tags(V, S.vertex_normals(V, F)))
    if want("mandible"):
        V, F = S.mesh_field(lambda P: mandible_field(P, detail), *MANDIBLE_BOX, h, verbose=verbose)
        V, F = S.clean(V, F)
        tags = mandible_tags(V, S.vertex_normals(V, F))
        out["mandible"] = (to_open(V), F, tags)
    if want("cheeks"):
        V, F = S.mesh_field(cheek_field, *CHEEK_BOX, h, verbose=verbose)
        V, F = S.clean(V, F)
        out["cheeks"] = (V, F, cheek_tags(V))
    if want("teeth_upper"):
        V, F, a = teeth("upper", teeth_rings, teeth_segs)
        out["teeth_upper"] = (V, F, dict(a, mat=np.full(len(V), C.TOOTH, np.float32)))
    if want("teeth_lower"):
        V, F, a = teeth("lower", teeth_rings, teeth_segs)
        out["teeth_lower"] = (to_open(V), F, dict(a, mat=np.full(len(V), C.TOOTH, np.float32)))
    if not want("pupils"):
        return out
    Vs, Fs = [], []
    for c in pupil_centres():
        V, F = sphere_mesh(c, PUPIL_R)
        Fs.append(F + sum(len(v) for v in Vs))
        Vs.append(V)
    V = np.vstack(Vs)
    out["pupils"] = (V, np.vstack(Fs), dict(mat=np.full(len(V), C.EYE, np.float32)))
    return out

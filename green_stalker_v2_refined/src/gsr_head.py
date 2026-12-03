"""Green Stalker v2 refinement - the head: skull, separate mandible, cheek fibres, teeth, pupils.

Reworked toward the approved concept (its head-detail panel is the authority; the comparison
renders are in renders/).  The first reconstruction's head read as a smooth, rounded helmet with a mouth
attached.  This one is a decayed skull of pitted organic plating:

* the sockets sit straight on the upper jaw - a thin bar of bone under each, then the teeth;
* a heavy, straight brow, broken at the outer corners, where two ragged cavities run up and out of
  the sockets into the forehead (higher on the creature's right), so each eye hole opens up into
  the skull;
* a lumpy, high cranium, wider at the brow than at the top, eaten into by more cavities (both
  sides, the crown, the back); its surface is hammered with shallow dishes, pitted, chipped and
  flaking in layers;
* a wide maw straight under the sockets: long, thin, irregular teeth hanging in a curtain from the
  upper jaw, longest at the corners; a lower jaw of long teeth, the front ones the longest;
* no cheeks: the sides of the mouth are open, bridged by stretched fibres;
* cheekbones running back as bars over the open cheeks to the jaw hinge.

The expression stays neutral (a straight brow, level gum lines): it watches.

Head frame (level, before the head is pitched into the body's pose): origin at the cranium's centre,
+x = the creature's left, -y = front, +z = up.  The mandible is modelled closed (teeth interleaved)
and turned open about the hinge to the bind pose (JAW_OPEN degrees).

    build(h, detail) -> dict of meshes (V, F, attributes) in the head frame
"""
import math
import numpy as np
from scipy.spatial import cKDTree
import gsr_sdf as S
import gsr_crust as C

HINGE = np.array([0.0, 0.060, -0.072])     # jaw hinge; axis along x
JAW_OPEN = 28.0                             # bind pose, degrees (closed = 0)
SOCK = dict(x=0.084, z=-0.010, hx=0.057, hz=0.054, r=0.018, face=-0.206, depth=0.100, taper=0.42, tilt=6.0)
PUPIL_R = 0.0050
BALL = dict(c=(0.0, 0.128, -0.094), r=0.062)          # the skull-base knuckle (neck pivot), mostly inside
GUM_UP_Z, GUM_LO_Z = -0.082, -0.182                    # gum lines at the front (lower: mouth closed)
SLOPE = -0.08
POSE_PITCH = 14.0                                      # the head's pitch in the body's pose (degrees)
DOWN_H = np.array([0.0, -math.sin(math.radians(POSE_PITCH)), -math.cos(math.radians(POSE_PITCH))])   # world down, head frame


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


UPA = Arch(A=0.090, yf=-0.222, yb=0.000, rc=0.046, z=GUM_UP_Z, droop=-0.008)   # narrow: a tall maw, not a wide grin
LOA = Arch(A=0.077, yf=-0.205, yb=0.000, rc=0.040, z=GUM_LO_Z, droop=-0.008)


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
    """Decayed plating over bone (applied to a form F): broad, fairly flat plates meeting in low
    crisp steps, dense pores, pits, chips flaked out, thin layers worn away (gsr_crust.decay_plates
    at the head's smaller scale)."""
    return C.decay_bone(P, F, seed, amp=amp, size=0.72)


def decay_dishes(P, F, seed, amp=1.0):
    """The earlier recipe (hammered dishes) - kept for comparison."""
    F = F + amp * C.lumps(P, seed=seed, amp=0.75)
    F = F + amp * C.scallops(P, scale=26.0, depth=0.0062, seed=seed + 1, sharp=0.8)
    F = F + amp * C.scallops(P, scale=62.0, depth=0.0022, seed=seed + 2, sharp=0.8)
    F = S.smax(F, -C.pits(P, F, scale=30.0, seed=seed + 3, share=0.55, r0=0.0035, r1=0.0090, cap=0.0080), 0.0012)
    F = S.smax(F, -C.pits(P, F, scale=64.0, seed=seed + 6, share=0.35, r0=0.0018, r1=0.0034, cap=0.0040), 0.0006)
    F = S.smax(F, -C.bites(P, F, scale=7.0, seed=seed + 4, share=0.42, r0=0.020, r1=0.040, cap=0.012), 0.002)
    return C.erosion(P, F, layers=3, step=0.0032 * amp, scale=7.0, seed=seed + 5)


# ----------------------------------------------------------------------------- skull

def socket_cavity(P):
    """The eye sockets: deep, squarish tunnels looking a little up, narrowing inward; eroded rims,
    pointed tongues of plating hanging from the upper rims."""
    tilt = math.tan(math.radians(SOCK["tilt"]))
    out = None
    for sx in (-1, 1):
        u = P[:, 0] - sx * SOCK["x"]
        w = P[:, 1] - SOCK["face"]
        v = P[:, 2] - (SOCK["z"] - np.clip(w, 0, None) * tilt)
        t = np.clip(w / SOCK["depth"], 0, 1)
        sh = 1 - SOCK["taper"] * t ** 1.2
        hz = SOCK["hz"] * sh
        d2 = S.rrect2(u, v, SOCK["hx"] * sh, hz, SOCK["r"] * sh)
        d2 = d2 + 0.0065 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 14.0, 2, seed=61 + sx)          # eroded rim
        stripe = S.fbm(np.stack([u * 60.0, v * 4.0, w * 3.0 + sx * 3.1], 1), 1.0, 2, seed=71 + sx)
        upper = S.sstep(0.15, 0.85, v / hz)
        d2 = d2 + 0.013 * upper * S.sstep(0.05, 0.45, stripe)                                   # hanging tongues
        d = S.smax(d2, w - SOCK["depth"], 0.022)
        out = d if out is None else np.minimum(out, d)
    return out


def mouth_cavity(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    inside = UPA.inside(x, y, 0.016)
    palate = UPA.zat(y) + 0.016 + 0.055 * S.sstep(-0.10, 0.03, y)       # low under the sockets, vaulting behind
    cav = np.maximum(inside, z - palate)
    throat = S.ellipsoid(P, (0.0, 0.040, -0.088), (0.074, 0.074, 0.050))
    return np.minimum(cav, throat)


def nasal_cavity(P):
    """A narrow, dark slit low between the sockets."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    w = y - (SOCK["face"] - 0.010)
    hx = 0.011 - 0.007 * S.sstep(-0.050, -0.010, z)
    d2 = S.rrect2(x + 0.002, z + 0.036, hx, 0.024, 0.005) + 0.0025 * S.fbm(P, 30.0, 2, seed=9)
    return S.smax(d2, w - 0.040, 0.010)


def skull_form(P):
    """The skull's mass before anything is carved out of it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    # cranium: long, high, widest at the brow, narrowing to a lumpy top
    # front outline measured from the concept's head detail: as wide as the face up to about 10 cm
    # above the pupils, then rounding over to the top about 20 cm above them
    # widest at the brow and the outer rims of the sockets, rounding and narrowing to the top
    taper = 1.0 - 0.11 * S.sstep(0.0, 0.17, z)
    vault = superellipsoid(np.stack([x / taper, y, z], 1), (0, 0.062, 0.020), (0.200, 0.256, 0.160), 2.3) * taper
    for sx in (-1, 1):
        vault = S.smin(vault, S.ellipsoid(P, (sx * 0.100, -0.138, 0.070), (0.066, 0.058, 0.050)), 0.040)   # frontal bosses
        vault = S.smin(vault, S.ellipsoid(P, (sx * 0.118, 0.080, 0.072), (0.070, 0.095, 0.055)), 0.045)    # parietal bosses
    for c, r in (((0.060, -0.020, 0.148), (0.046, 0.060, 0.030)), ((-0.072, 0.070, 0.140), (0.050, 0.060, 0.030)),
                 ((0.030, 0.140, 0.128), (0.060, 0.050, 0.030)), ((-0.040, -0.090, 0.136), (0.044, 0.044, 0.028))):
        vault = S.smin(vault, S.ellipsoid(P, c, r), 0.030)                                               # lumps on the crown
    vault = S.smin(vault, S.ellipsoid(P, (0.0, -0.140, 0.112), (0.150, 0.075, 0.072)), 0.050)            # a high, upright forehead
    vault = vault + 0.012 * S.fbm(P, 3.0, 2, seed=5)                                                     # lumpy outline
    face = S.rbox(P, (0, -0.112, -0.024), (0.172, 0.100, 0.072), 0.040)
    D = S.smin(vault, face, 0.055)
    # the forehead leans back above the brow
    D = S.smax(D, S.plane(P, (0, -0.214, 0.020), (0, -1.0, 0.12)), 0.035)
    # under the sockets the face narrows to the upper jaw (the cheekbones are added after)
    w = 0.204 - 0.030 * S.sstep(-0.030, -0.080, z)
    D = S.smax(D, ax - w, 0.015)
    # underside: the gum line in front, the skull base lower behind the mouth
    bot = UPA.zat(np.minimum(y, 0.02)) + 0.004 - 0.025 * S.sstep(0.05, 0.17, y)
    D = S.smax(D, bot - z, 0.010)
    # temples: hollows behind the sockets, above the cheekbones
    for sx in (-1, 1):
        D = S.smax(D, -S.ellipsoid(P, (sx * 0.232, -0.040, -0.040), (0.040, 0.075, 0.050)), 0.030)
    # a heavy, straight brow ledge over the sockets (no scowl)
    brow = np.minimum(S.capsule(P, (-0.150, -0.200, 0.044), (-0.040, -0.214, 0.050), 0.019),
                      S.capsule(P, (-0.040, -0.214, 0.050), (0.040, -0.214, 0.050), 0.019))
    brow = np.minimum(brow, S.capsule(P, (0.040, -0.214, 0.050), (0.150, -0.200, 0.044), 0.019))
    D = S.smin(D, brow + 0.004 * S.fbm(P, 20.0, 2, seed=3), 0.020)
    # cheekbones: from under the outer corner of each socket back to the hinge, bars over the open cheeks
    for sx in (-1, 1):
        a = (sx * 0.120, -0.204, -0.068)
        b = (sx * 0.158, -0.150, -0.066)
        c = (sx * 0.164, -0.050, -0.072)
        d = (sx * 0.138, 0.040, -0.084)
        D = S.smin(D, S.capsule(P, a, b, 0.017), 0.024)
        D = S.smin(D, S.capsule(P, b, c, 0.014), 0.022)
        D = S.smin(D, S.capsule(P, c, d, 0.012), 0.020)
    return D


def skull_shape(P):
    """The skull's structure without surface detail: the form with the sockets, nasal slit and mouth
    carved (also the reference for the terrace-wall shading)."""
    D = skull_form(P)
    D = S.smax(D, -socket_cavity(P), 0.010)
    D = S.smax(D, -nasal_cavity(P), 0.005)
    D = S.smax(D, -mouth_cavity(P), 0.010)
    return D


# ragged cavities eaten into the skull: (a point near the surface, the outward direction - None = the
# surface normal there - the outline's long axis, half-sizes along and across it, seed)
CAVITY_SPECS = [
    ((-0.118, -0.215, 0.080), (-0.30, -0.92, 0.26), (0.35, 0.0, 1.0), 0.064, 0.040, 1),   # forehead, creature's right: up and out of the socket
    ((0.122, -0.215, 0.050), (0.35, -0.92, 0.16), (0.25, 0.0, 1.0), 0.066, 0.038, 2),     # forehead, creature's left: lower, out of the socket's corner
    ((-0.186, -0.005, 0.060), None, (0.0, 1.0, 0.35), 0.066, 0.048, 3),                   # right side of the cranium
    ((0.186, 0.055, 0.040), None, (0.0, 1.0, -0.25), 0.072, 0.050, 4),                    # left side
    ((0.050, 0.085, 0.200), None, (1.0, 0.45, 0.0), 0.046, 0.032, 5),                     # the crown
    ((-0.090, 0.250, 0.055), None, (0.0, 0.35, 1.0), 0.044, 0.034, 6),                    # the back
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
        out.append(C.Tear(p, n, u, a, b, jag=0.007, shards=0.012, seed=sd, reach=0.11, down=DOWN_H, wobble=0.32, p=2.6))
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
    F = skull_shape(P)
    if detail > 0:
        F = decay(P, F, 11, detail)
    Fc = carve_cavities(P, F)
    D = Fc
    gum = UPA.ridge(P - np.array([0, 0, 0.004]), 0.0058, 3, UPPER_ROOTS)
    D = S.smin(D, gum, 0.004)
    ball = ball_field(P)
    D = np.minimum(D, ball)
    if parts:
        return dict(D=D, F=F, Fc=Fc, gum=gum, ball=ball)
    return D


def skull_tags(P, N):
    c = skull_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.08)                     # below the surface before the cavities were cut
    insock = (socket_cavity(P) < 0.004) & (P[:, 1] - SOCK["face"] > 0.026)
    mat[insock] = C.DARK
    mat[(nasal_cavity(P) < 0.004) & (P[:, 1] - SOCK["face"] > 0.012)] = C.DARK
    inmouth = (mouth_cavity(P) < 0.004) & (P[:, 2] > UPA.zat(P[:, 1]) + 0.002) & (UPA.inside(P[:, 0], P[:, 1], 0.010) < 0)
    mat[inmouth] = C.DARK
    mat[(depth > 0.040) & (c["Fc"] > c["F"] + 0.002)] = C.DARK          # the bottoms of the cavities
    mat[(c["gum"] < 0.002) & (c["gum"] <= c["D"] + 0.002)] = C.GUM
    mat[c["ball"] < 0.002] = C.TENDON
    wall = C.wall_factor(skull_shape, P, N)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


# ----------------------------------------------------------------------------- mandible (closed)

def mandible_shape(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    rad = LOA.inside(x, y, 0.0)
    front = S.sstep(-0.10, -0.185, y)
    zl = LOA.zat(np.minimum(y, 0.03))
    hz = 0.019 + 0.005 * front                        # the bar: 48 mm deep at the chin, 38 at the back
    zc = zl - hz
    bulge = 0.003 * S.sstep(zl - 0.012, zl - 0.045, z)
    body = S.rrect2(rad - 0.002 - bulge * 0.5, z - zc, 0.015 + 0.003 * front + bulge, hz, 0.012)
    body = S.smax(body, y - 0.030, 0.020)
    D = S.smin(body, S.ellipsoid(P, (0.0, LOA.yf - 0.002, GUM_LO_Z - 0.044), (0.040, 0.016, 0.016)), 0.014)    # chin
    z_back = float(LOA.zat(0.012))
    for sx in (-1, 1):
        # one broad ramus from the back of the bar up to the condyle under the hinge
        a = (sx * (LOA.A + 0.008), 0.010, z_back - 0.026)
        b = (sx * (LOA.A + 0.022), HINGE[1] - 0.004, HINGE[2] - 0.014)
        D = S.smin(D, bar(P, a, b, (0.024, 0.0085), (0.015, 0.0075), 0.006, (1, 0, 0)), 0.014)
        cond = S.cylinder(P, (sx * (LOA.A + 0.010), HINGE[1], HINGE[2]), (sx * (LOA.A + 0.044), HINGE[1], HINGE[2]), 0.015, 0.006)
        D = S.smin(D, cond, 0.010)
    inside = LOA.inside(x, y, 0.006)
    floor = np.maximum(inside, np.maximum(z - (zl - 0.032), (zl - 0.052) - z))
    floor = np.maximum(floor, y - 0.050)
    return S.smin(D, floor, 0.012)


def mandible_field(P, detail=1.0, parts=False):
    F = mandible_shape(P)
    if detail > 0:
        F = decay(P, F, 23, 0.85 * detail)
    D = F
    gum = LOA.ridge(P + np.array([0, 0, 0.003]), 0.0056, 5, LOWER_ROOTS)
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
    infloor = (LOA.inside(x, y, 0.004) < 0.0) & (z > zl - 0.040) & (z < zl - 0.008)
    mat[infloor] = C.DARK
    mat[(c["gum"] < 0.002) & (c["gum"] <= c["D"] + 0.002)] = C.GUM
    wall = C.wall_factor(mandible_shape, P, N)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


# ----------------------------------------------------------------------------- teeth

def tooth_specs(arch, which, seed):
    """Long, thin, pointed teeth: longest at the front corners, shorter toward the back; irregular
    spacing, lean and twist; some snapped, one lost."""
    rng = np.random.default_rng(seed)
    n = 19 if which == "upper" else 15
    u = (np.arange(n) + 0.5) / n
    u = u + rng.uniform(-0.28, 0.28, n) / n
    u = 0.5 + (u - 0.5) * (0.84 + 0.30 * np.abs(u - 0.5) * 2)
    u = np.clip(u, 0.0, 1.0)
    s = 0.03 * arch.L + u * 0.94 * arch.L
    out = []
    for i, si in enumerate(s):
        p, nrm, tg = arch.at(si)
        front = abs(p[0]) < arch.A - arch.rc * 0.6 and p[1] < arch.yf + arch.rc * 0.6
        side = p[1] > arch.yf + arch.rc * 1.05
        if which == "upper":
            L = rng.uniform(0.080, 0.110) if front else (rng.uniform(0.050, 0.075) if side else rng.uniform(0.112, 0.132))
            r0 = rng.uniform(0.0068, 0.0082) if front else (rng.uniform(0.0058, 0.0068) if side else rng.uniform(0.0078, 0.0090))
        else:
            L = rng.uniform(0.076, 0.098) if front else (rng.uniform(0.042, 0.060) if side else rng.uniform(0.070, 0.088))
            r0 = rng.uniform(0.0072, 0.0090) if front else (rng.uniform(0.0055, 0.0066) if side else rng.uniform(0.0068, 0.0080))
        r0 *= 1.15
        broken = rng.uniform(0.45, 0.8) if rng.random() < 0.14 else 0.0
        p = p + nrm * rng.uniform(-0.005, 0.005)
        out.append(dict(p=p, out=nrm, tang=tg, L=L, r0=r0, lean=0.05 + rng.normal(0, 0.07),
                        tilt=rng.normal(0, 0.08), curve=rng.uniform(0.010, 0.022), broken=broken, seed=seed * 100 + i))
    if which == "upper":
        out.pop(15)                                 # a lost tooth (the creature's left, toward the back)
    else:
        out[4]["broken"] = 0.36                     # a snapped stub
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
    return V, np.array(F), dict(tt=np.array(tt), stain=np.array(stain), crack=np.array(crk))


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
    jaw's side), bottom front, bottom back (along the opened mandible's side)."""
    yt0, yt1, yb0, yb1 = -0.150, 0.004, -0.160, 0.000
    TF = np.array([sx * (UPA.A + 0.004), yt0, float(UPA.zat(yt0)) + 0.012])
    TB = np.array([sx * (UPA.A + 0.004), yt1, float(UPA.zat(yt1)) + 0.012])
    BF, BB = to_open(np.array([[sx * (LOA.A + 0.004), yb0, float(LOA.zat(yb0)) - 0.016],
                               [sx * (LOA.A + 0.004), yb1, float(LOA.zat(yb1)) - 0.016]]), deg)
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
    the wall's front edge is ragged."""
    D = np.full(len(P), 1.0)
    M = np.full(len(P), 1.0)
    for sx in (-1, 1):
        TF, TB, BF, BB = cheek_quad(sx, deg)
        m = sx * P[:, 0] > 0.050
        if not m.any():
            continue
        Q = P[m]
        u, v = inv_bilinear(Q[:, 1:3], TF[1:], TB[1:], BB[1:], BF[1:])
        xw = TF[0] + (BF[0] - TF[0]) * v
        depth = sx * (xw - Q[:, 0])
        W = float(np.linalg.norm(TB - TF))
        Lv = float(np.linalg.norm(BF - TF))
        ropes = C.ropes(depth, u * W, v * Lv, r=0.0052, spacing=0.0135, axis_depth=0.0058, seed=31 + sx, strands=3, pitch=0.060)
        memb = np.abs(depth - 0.0175) - 0.0030
        holes = S.fbm(np.stack([u * 5.0, v * 3.0, np.full(len(u), sx * 1.3)], 1), 1.0, 2, seed=35 + sx)
        memb = np.maximum(memb, (holes - 0.18) * 0.04)
        front = 0.012 * S.fbm(np.stack([v * 6.0, np.full(len(v), sx * 2.1), u * 0], 1), 1.0, 2, seed=37 + sx)
        bound = np.maximum(np.maximum(-(u * W) + 0.004 + front, (u - 1.0) * W),
                           np.maximum(-(v + 0.06) * Lv, (v - 1.06) * Lv))
        r_ = np.maximum(ropes, bound)
        mb = np.maximum(memb, bound)
        D[m] = np.minimum(D[m], np.minimum(r_, mb))
        M[m] = np.minimum(M[m], mb)
    if parts:
        return dict(D=D, cords=D, membrane=M)
    return D


def cheek_tags(P):
    c = cheek_field(P, parts=True)
    mat = np.full(len(P), C.TENDON, np.int32)
    mat[c["membrane"] < c["D"] + 2e-4] = C.GUM
    return dict(mat=mat.astype(np.float32), depth=np.zeros(len(P), np.float32), wall=np.zeros(len(P), np.float32))


# ----------------------------------------------------------------------------- pupils

def pupil_centres():
    w = SOCK["depth"] - 0.021
    y = SOCK["face"] + w
    z = SOCK["z"] - w * math.tan(math.radians(SOCK["tilt"])) - 0.002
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

SKULL_BOX = ((-0.250, -0.280, -0.200), (0.250, 0.320, 0.250))
MANDIBLE_BOX = ((-0.175, -0.255, -0.290), (0.175, 0.100, -0.040))
CHEEK_BOX = ((-0.175, -0.175, -0.330), (0.175, 0.085, -0.050))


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
    if only is not None:
        return out
    V, F, a = teeth("upper", teeth_rings, teeth_segs)
    out["teeth_upper"] = (V, F, dict(a, mat=np.full(len(V), C.TOOTH, np.float32)))
    V, F, a = teeth("lower", teeth_rings, teeth_segs)
    out["teeth_lower"] = (to_open(V), F, dict(a, mat=np.full(len(V), C.TOOTH, np.float32)))
    Vs, Fs = [], []
    for c in pupil_centres():
        V, F = sphere_mesh(c, PUPIL_R)
        Fs.append(F + sum(len(v) for v in Vs))
        Vs.append(V)
    V = np.vstack(Vs)
    out["pupils"] = (V, np.vstack(Fs), dict(mat=np.full(len(V), C.EYE, np.float32)))
    return out

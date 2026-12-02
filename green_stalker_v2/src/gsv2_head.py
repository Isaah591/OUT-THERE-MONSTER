"""Green Stalker v2 - the head: skull, separate mandible, cheek tendons, individual teeth, pupils.

Head frame (level, before the head is pitched into the body's pose): origin at the cranium's centre,
+x = the creature's left, -y = front, +z = up.  The mandible is modelled closed (teeth interleaved)
and turned open about the hinge to the bind pose (JAW_OPEN degrees).

Proportions follow the concept's head close-up: cranium 0.40 wide and 0.30 tall to the upper gum;
the sockets big, deep and a little taller than wide, set low (the forehead takes the top half); a
short upper jaw; long peg teeth; a long lower jaw; vertical tendons closing the sides of the mouth.

    build(h, detail, game=False) -> dict of meshes (V, F, attributes) in the head frame
"""
import math
import numpy as np
from scipy.spatial import cKDTree
import gsv2_sdf as S
import gsv2_crust as C

HINGE = np.array([0.0, 0.050, -0.128])     # jaw hinge; axis along x
JAW_OPEN = 25.0                             # bind pose, degrees (closed = 0)
SOCK = dict(x=0.086, z=-0.050, hx=0.043, hz=0.050, r=0.022, face=-0.212, depth=0.078, taper=0.36)
PUPIL_R = 0.0048
BALL = dict(c=(0.0, 0.105, -0.140), r=0.078)          # the head's knuckle (skull base pivot), mostly inside the skull
GUM_UP_Z, GUM_LO_Z = -0.135, -0.226                    # gum lines at the front (lower: mouth closed)
SLOPE = -0.25                                          # the gum lines drop toward the back, so they are level
                                                       # once the head is pitched down into the body's pose
LAYERS = (0.0055, 0.011)                               # crust layer depths at tears
TAU = (0.0, 0.0045, 0.009)                             # each deeper layer's opening is this much smaller
BASE = 0.040                                           # core base depth under the form
T_SKULL = 0.017
CORD = dict(r=0.0075, spacing=0.019, axis_depth=T_SKULL + 0.0075)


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
        """The gum line wanders up and down a little along the arch."""
        s = np.asarray(s, float)
        return 0.0045 * S.vnoise(np.stack([s * 18.0, s * 0 + self.A * 100, s * 0], -1).reshape(-1, 3), 77).reshape(s.shape)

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
        """Gum-line height at (x, y): level once pitched, the corners drooping a little (no grin)."""
        return self.z + self.slope * (np.asarray(y, float) - self.yf) + self.droop * (np.asarray(x, float) / self.A) ** 2

    def inside(self, x, y, inset=0.0):
        far = self.yb + 1.0
        yc, hy = (self.yf + far) / 2, (far - self.yf) / 2
        return S.rrect2(x, y - yc, self.A - inset, hy - inset, max(self.rc - inset, 0.004))

    def ridge(self, P, r0, seed, collars=None):
        """A gum ridge along the arch: irregular thickness, swelling round the tooth roots."""
        d, i = self.tree.query(P - np.array([0, 0, 0.0]), workers=4)
        s = self.s[np.clip(i, 0, len(self.s) - 1)]
        dz = self.zoff(s)
        q = self.P[np.clip(i, 0, len(self.s) - 1)]
        d = np.sqrt((P[:, 0] - q[:, 0]) ** 2 + (P[:, 1] - q[:, 1]) ** 2 + (P[:, 2] - self.zat(q[:, 1], q[:, 0]) - dz) ** 2)
        r = r0 * (1.0 + 0.28 * S.vnoise(np.stack([s * 55.0, s * 0 + seed, P[:, 2] * 30.0], 1), seed))
        if collars is not None and len(collars):
            cd, _ = cKDTree(np.asarray(collars)).query(P, workers=4)
            r = r + 0.0022 * np.exp(-(cd / 0.012) ** 2)
        return d - r


UPA = Arch(A=0.101, yf=-0.191, yb=-0.035, rc=0.072, z=GUM_UP_Z, droop=-0.016)
LOA = Arch(A=0.086, yf=-0.176, yb=-0.035, rc=0.062, z=GUM_LO_Z, droop=-0.016)


# ----------------------------------------------------------------------------- skull

def superellipsoid(P, c, r, p=2.8):
    q = np.abs(P - np.asarray(c, float)) / np.asarray(r, float)
    k = np.maximum((q ** p).sum(1) ** (1.0 / p), 1e-9)
    return np.linalg.norm(P - np.asarray(c, float), axis=1) * (1.0 - 1.0 / k)


def socket_cavity(P):
    out = None
    for sx in (-1, 1):
        u = P[:, 0] - sx * SOCK["x"]
        v = P[:, 2] - SOCK["z"]
        w = P[:, 1] - SOCK["face"]
        t = np.clip(w / SOCK["depth"], 0, 1)
        sh = 1 - SOCK["taper"] * t ** 1.2
        d2 = S.rrect2(u, v, SOCK["hx"] * sh, SOCK["hz"] * sh, SOCK["r"] * sh)
        d2 = d2 + 0.0035 * S.fbm(P * np.array([1.0, 0.3, 1.0]), 22.0, 2, seed=61 + sx)
        d = S.smax(d2, w - SOCK["depth"], 0.020)
        out = d if out is None else np.minimum(out, d)
    return out


def mouth_cavity(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    inside = UPA.inside(x, y, 0.016)
    palate = UPA.zat(y) + 0.034 + 0.040 * S.sstep(-0.08, 0.08, y)
    cav = np.maximum(inside, z - palate)
    throat = S.ellipsoid(P, (0.0, 0.030, -0.135), (0.078, 0.075, 0.060))
    return np.minimum(cav, throat)


def nasal_cavity(P):
    """A small dark nasal opening between the lower halves of the sockets."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    w = y - (SOCK["face"] + 0.004)
    hx = 0.017 - 0.010 * S.sstep(-0.115, -0.070, z)          # narrower toward the top (an inverted heart)
    d2 = S.rrect2(x, z + 0.093, hx, 0.024, 0.008)
    return S.smax(d2, w - 0.045, 0.012)


def skull_shape(P):
    """The skull's structure without surface detail (also the reference for the torn-wall shading)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    vault = superellipsoid(P, (0, 0.022, 0.030), (0.199, 0.214, 0.150), 2.3)
    face = S.rbox(P, (0, -0.122, -0.070), (0.176, 0.090, 0.078), 0.050)
    D = S.smin(vault, face, 0.065)
    # forehead: leans back above the sockets
    D = S.smax(D, S.plane(P, (0, -0.208, -0.004), (0, -1.0, 0.26)), 0.045)
    # the lower face narrows to the upper jaw
    w = 0.190 - 0.60 * np.clip(-0.075 - z, 0, None)
    D = S.smax(D, ax - w, 0.024)
    # underside: the gum line in front, lower toward the skull base
    bot = UPA.zat(np.minimum(y, 0.02)) + 0.004 - 0.035 * S.sstep(0.05, 0.17, y)
    D = S.smax(D, bot - z, 0.010)
    # temples: long hollows above the cheekbone arches (the vault bulges above them, no brim)
    for sx in (-1, 1):
        D = S.smax(D, -S.ellipsoid(P, (sx * 0.214, -0.050, -0.052), (0.042, 0.105, 0.070)), 0.040)
    # a faint straight brow over the sockets, cheekbones running back as arches
    D = S.smin(D, S.capsule(P, (-0.122, -0.197, 0.003), (0.122, -0.197, 0.003), 0.010), 0.024)
    for sx in (-1, 1):
        D = S.smin(D, S.capsule(P, (sx * 0.116, -0.200, -0.110), (sx * 0.178, -0.122, -0.104), 0.018), 0.026)
        D = S.smin(D, S.capsule(P, (sx * 0.178, -0.122, -0.104), (sx * 0.166, 0.005, -0.112), 0.012), 0.026)
    # occipital ridge
    D = S.smin(D, S.capsule(P, (-0.120, 0.222, -0.040), (0.120, 0.222, -0.040), 0.016), 0.032)
    D = S.smax(D, -socket_cavity(P), 0.013)
    D = S.smax(D, -nasal_cavity(P), 0.006)
    D = S.smax(D, -mouth_cavity(P), 0.010)
    return D


def surface_detail(P, seed=0, amp=1.0):
    """Undulation, lumps, scooped dents, chips and cracks (positive = into the surface)."""
    out = amp * 0.0050 * S.fbm(P, 5.0, 3, seed=seed)
    out += amp * 0.0022 * S.fbm(P, 19.0, 3, seed=seed + 7)
    F1, F2, cid = S.cells(P, 21.0, seed=seed + 1)
    out += amp * 0.0030 * np.clip(1 - (F1 / 0.020) ** 2, 0, 1) * (0.25 + 0.75 * cid)
    out += amp * 0.0035 * (cid > 0.80) * np.clip(1 - (F1 / 0.027) ** 2, 0, 1) ** 0.5
    r = S.ridged(P, 9.0, 2, seed=seed + 2)
    out += amp * 0.0030 * S.sstep(0.950, 0.990, r)
    out += amp * C.plates(P, scale=12.5, seed=seed + 3)
    return out


def skull_tears():
    return [
        C.Tear((0.095, 0.035, 0.168), (0.35, 0.05, 1.0), (0.0, 1.0, 0.0), 0.056, 0.028, seed=1),
        C.Tear((-0.200, 0.095, 0.010), (-1.0, 0.20, 0.05), (0.0, 0.35, 1.0), 0.046, 0.022, seed=2),
        C.Tear((0.065, 0.208, 0.060), (0.25, 1.0, 0.25), (1.0, 0.0, 0.25), 0.040, 0.019, seed=3),
    ]


def ball_field(P):
    """The skull-base knuckle: a ball wrapped in tendon cords."""
    c = np.asarray(BALL["c"])
    d = np.linalg.norm(P - c, axis=1)
    rel = (P - c) / np.maximum(d, 1e-9)[:, None]
    lon = np.arctan2(rel[:, 0], rel[:, 1])
    lat = np.arcsin(np.clip(rel[:, 2], -1, 1))
    depth = BALL["r"] + 0.006 - d
    cd = C.cords(depth, lon * BALL["r"], lat * BALL["r"], r=0.0085, spacing=0.020, axis_depth=0.0085, seed=41)
    return np.minimum(d - (BALL["r"] - 0.010), cd)


def _tear_cords(F, P, tears, Tk0):
    core = F + BASE
    near = Tk0 > -0.03
    if near.any():
        Pn = P[near]
        best, best_T = None, None
        for t in tears:
            du, dv, dn = t.coords(Pn)
            Tt = t.field(Pn, 0)
            cd = C.cords(-F[near], dv, du, seed=t.seed * 5, **CORD)
            if best is None:
                best, best_T = cd, Tt
            else:
                best = np.where(Tt > best_T, cd, best)
                best_T = np.maximum(best_T, Tt)
        core[near] = np.minimum(core[near], best)
    return core


def skull_field(P, detail=1.0, parts=False):
    F = skull_shape(P)
    if detail > 0:
        F = F + detail * surface_detail(P, seed=11)
        F = C.erosion(P, F, layers=3, step=0.0036 * detail, scale=6.5, seed=12)
    tears = skull_tears()
    Tk = [C.tear_union(tears, P, k) - TAU[k] for k in range(3)]
    core = _tear_cords(F, P, tears, Tk[0])
    D, crust = C.combine(F, Tk, [LAYERS[0], LAYERS[1], BASE], core)
    gum = UPA.ridge(P - np.array([0, 0, 0.003]), 0.0095, 3, UPPER_ROOTS)
    D = S.smin(D, gum, 0.005)
    ball = ball_field(P)
    D = np.minimum(D, ball)
    if parts:
        return dict(D=D, F=F, crust=crust, core=core, gum=gum, ball=ball)
    return D


def skull_tags(P, N):
    c = skull_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.05)
    mat[c["core"] < c["crust"] - 2e-4] = C.TENDON
    insock = (socket_cavity(P) < 0.004) & (P[:, 1] - SOCK["face"] > 0.020)
    mat[insock] = C.DARK
    mat[(nasal_cavity(P) < 0.004) & (P[:, 1] - SOCK["face"] > 0.012)] = C.DARK
    inmouth = (mouth_cavity(P) < 0.004) & (P[:, 2] > UPA.zat(P[:, 1]) + 0.002) & (UPA.inside(P[:, 0], P[:, 1], 0.010) < 0)
    mat[inmouth] = C.DARK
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
    front = S.sstep(-0.10, -0.170, y)
    zl = LOA.zat(np.minimum(y, 0.03))
    zc = zl - 0.046 - 0.012 * front
    hz = 0.046 + 0.012 * front
    # thicker toward the bottom edge (the jaw flares), a chin boss at the front
    bulge = 0.006 * S.sstep(zl - 0.02, zl - 0.08, z)
    body = S.rrect2(rad - 0.004 - 0.005 * front - bulge * 0.5, z - zc, 0.024 + 0.004 * front + bulge, hz, 0.018)
    body = S.smax(body, y - 0.028, 0.02)
    D = S.smin(body, S.ellipsoid(P, (0.0, LOA.yf - 0.008, GUM_LO_Z - 0.090), (0.050, 0.020, 0.024)), 0.020)
    for sx in (-1, 1):
        r1 = S.capsule(P, (sx * 0.110, 0.004, float(LOA.zat(0.004)) - 0.072), (sx * 0.128, HINGE[1] - 0.006, HINGE[2] - 0.012), 0.021)
        r2 = S.capsule(P, (sx * 0.110, 0.028, float(LOA.zat(0.028)) - 0.076), (sx * 0.128, HINGE[1] + 0.010, HINGE[2] - 0.020), 0.019)
        D = S.smin(D, np.minimum(r1, r2), 0.018)
        cond = S.cylinder(P, (sx * 0.110, HINGE[1], HINGE[2]), (sx * 0.152, HINGE[1], HINGE[2]), 0.020, 0.006)
        D = S.smin(D, cond, 0.010)
    inside = LOA.inside(x, y, 0.006)
    floor = np.maximum(inside, np.maximum(z - (zl - 0.050), (zl - 0.082) - z))
    floor = np.maximum(floor, y - 0.055)
    return S.smin(D, floor, 0.012)


def mandible_tears():
    return [C.Tear((0.124, -0.075, float(LOA.zat(-0.075)) - 0.042), (1.0, -0.30, 0.0), (0.0, 1.0, 0.25), 0.034, 0.015, seed=7)]


def mandible_field(P, detail=1.0, parts=False):
    F = mandible_shape(P)
    if detail > 0:
        F = F + detail * surface_detail(P, seed=23, amp=0.85)
        F = C.erosion(P, F, layers=3, step=0.0032 * detail, scale=7.5, seed=24)
    tears = mandible_tears()
    Tk = [C.tear_union(tears, P, k) - TAU[k] for k in range(3)]
    core = _tear_cords(F, P, tears, Tk[0])
    D, crust = C.combine(F, Tk, [LAYERS[0], LAYERS[1], BASE], core)
    gum = LOA.ridge(P + np.array([0, 0, 0.002]), 0.0090, 5, LOWER_ROOTS)
    D = S.smin(D, gum, 0.005)
    if parts:
        return dict(D=D, F=F, crust=crust, core=core, gum=gum)
    return D


def mandible_tags(P, N):
    c = mandible_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.05)
    mat[c["core"] < c["crust"] - 2e-4] = C.TENDON
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    zl = LOA.zat(np.minimum(y, 0.03))
    infloor = (LOA.inside(x, y, 0.004) < 0.0) & (z > zl - 0.058) & (z < zl - 0.010)
    mat[infloor] = C.DARK
    mat[(c["gum"] < 0.002) & (c["gum"] <= c["D"] + 0.002)] = C.GUM
    wall = C.wall_factor(mandible_shape, P, N)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


# ----------------------------------------------------------------------------- teeth

def tooth_specs(arch, which, seed):
    """Positions and shapes along an arch: long front teeth, the longest at the corners, shorter
    toward the back; irregular spacing, lean and twist; one lost, some broken."""
    rng = np.random.default_rng(seed)
    n = 18 if which == "upper" else 15
    u = (np.arange(n) + 0.5) / n
    u = u + rng.uniform(-0.25, 0.25, n) / n
    u = 0.5 + (u - 0.5) * (0.80 + 0.35 * np.abs(u - 0.5) * 2)      # crowd the front, spread the back
    u = np.clip(u, 0.0, 1.0)
    s = 0.03 * arch.L + u * 0.94 * arch.L
    out = []
    for i, si in enumerate(s):
        p, nrm, tg = arch.at(si)
        front = abs(p[0]) < arch.A - arch.rc * 0.6 and p[1] < arch.yf + arch.rc * 0.6
        side = p[1] > arch.yf + arch.rc * 1.05
        if which == "upper":
            L = rng.uniform(0.088, 0.108) if front else (rng.uniform(0.052, 0.068) if side else rng.uniform(0.104, 0.122))
            r0 = rng.uniform(0.0100, 0.0118) if front else (rng.uniform(0.0088, 0.0100) if side else rng.uniform(0.0112, 0.0126))
        else:
            L = rng.uniform(0.070, 0.086) if front else (rng.uniform(0.044, 0.058) if side else rng.uniform(0.084, 0.098))
            r0 = rng.uniform(0.0096, 0.0112) if front else (rng.uniform(0.0084, 0.0096) if side else rng.uniform(0.0106, 0.0120))
        broken = 0.0
        if rng.random() < 0.16:
            broken = rng.uniform(0.45, 0.8)
        p = p + nrm * rng.uniform(-0.006, 0.006)                       # staggered rows
        out.append(dict(p=p, out=nrm, tang=tg, L=L, r0=r0, lean=0.06 + rng.normal(0, 0.07),
                        tilt=rng.normal(0, 0.07), curve=rng.uniform(0.008, 0.018), broken=broken, seed=seed * 100 + i))
    if which == "upper":
        out.pop(13)                                 # a lost tooth (the creature's left, toward the back)
    else:
        out[3]["broken"] = 0.38                     # a snapped stub
    return out


UPPER = tooth_specs(UPA, "upper", 3)
LOWER = tooth_specs(LOA, "lower", 4)
UPPER_ROOTS = [t["p"] for t in UPPER]
LOWER_ROOTS = [t["p"] for t in LOWER]


def tooth_mesh(spec, down, rings=34, segs=18, sink=0.006):
    """One tooth as a ring tube, from `sink` inside the gum to a blunt, rounded tip (or a jagged
    break).  Thick to the middle, then tapering; flattened front to back; curving back into the mouth."""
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
    ex, ey = rng.uniform(1.0, 1.15), rng.uniform(0.74, 0.88)
    twist = rng.uniform(-0.5, 0.5)
    taper = rng.uniform(0.38, 0.55)
    chips = [(rng.uniform(0.5, 0.95), rng.uniform(0, 2 * np.pi), rng.uniform(0.05, 0.12), rng.uniform(0.18, 0.40))
             for _ in range(rng.integers(1, 4))]
    crack = (rng.uniform(0, 2 * np.pi), rng.uniform(-0.8, 0.8), rng.uniform(0.3, 0.8)) if rng.random() < 0.65 else None
    pits = [(rng.uniform(0.15, 0.7), rng.uniform(0, 2 * np.pi)) for _ in range(rng.integers(0, 3))]
    uu = np.maximum(0.0, (ts * Ltot - sink) / L)
    A, U = np.meshgrid(th, uu)
    nz = S.vnoise(np.stack([np.cos(A).ravel() * 3, np.sin(A).ravel() * 3, U.ravel() * 6 + spec["seed"] % 97], 1), spec["seed"] % 997).reshape(A.shape)
    st = S.vnoise(np.stack([np.cos(A).ravel() * 5, np.sin(A).ravel() * 5, U.ravel() * 14 + spec["seed"] % 89], 1), spec["seed"] % 991 + 9).reshape(A.shape)
    V, tt, stain, crk = [], [], [], []
    for i, t in enumerate(ts):
        u = uu[i]
        c = base + d * (t * Ltot - sink) + o2 * (-spec["curve"] * u * u)
        prof = 1.0 - taper * u ** 1.6
        if not broken and u > 0.80:
            prof *= math.sqrt(max(0.0, 1 - ((u - 0.80) / 0.20) ** 2)) ** 0.8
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
    tip = ring.mean(0) + d * (0.0 if broken else r0 * 0.12)
    if broken:
        tip = tip + d * rng.uniform(-0.002, 0.003) + side * rng.uniform(-0.002, 0.002)
    c1 = len(V)
    V = np.vstack([V, tip])
    tt.append(1.0); stain.append(0.5 if broken else 0.0); crk.append(0.0)
    for j in range(segs):
        F.append((c1, top + j, top + (j + 1) % segs))
    return V, np.array(F), dict(tt=np.array(tt), stain=np.array(stain), crack=np.array(crk))


def teeth(which, rings=34, segs=18):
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


# ----------------------------------------------------------------------------- cheek tendons

def jaw_rotation(deg=JAW_OPEN):
    return S.rot_x(math.radians(deg))


def to_open(V, deg=JAW_OPEN):
    R = jaw_rotation(deg)
    return (np.asarray(V) - HINGE) @ R.T + HINGE


CHEEK_N = 9


def cheek_anchors(deg=JAW_OPEN):
    """Top (on the skull, under the cheekbone arch) and bottom (on the mandible) ends of each cheek
    cord, per side: (sx, i, top, bottom)."""
    out = []
    for sx in (-1, 1):
        for i in range(CHEEK_N):
            yt = -0.112 + 0.0085 * i
            yb = -0.150 + 0.0150 * i + 0.010 * ((i % 3) - 1)
            top = np.array([sx * (0.134 + 0.006 * (i % 2)), yt, float(UPA.zat(yt)) + 0.022 - 0.003 * (i % 3)])
            bot = to_open(np.array([[sx * (0.104 + 0.006 * ((i + 1) % 2)), yb, float(LOA.zat(yb)) - 0.028 - 0.006 * (i % 2)]]), deg)[0]
            out.append((sx, i, top, bot))
    return out


def cheek_field(P, deg=JAW_OPEN, parts=False):
    D = np.full(len(P), 1.0)
    mem = np.full(len(P), 1.0)
    for sx, i, top, bot in cheek_anchors(deg):
        mid = (top + bot) / 2 + np.array([sx * (0.004 + 0.005 * (i % 3)), 0.012 * ((i % 3) - 1), 0.0])
        n = 14
        prev = top
        r = 0.0028 + 0.0034 * ((i * 7 + (sx > 0) * 3) % 5) / 4
        for k in range(1, n + 1):
            t = k / n
            q = (1 - t) ** 2 * top + 2 * (1 - t) * t * mid + t * t * bot
            tt, dist = S.capsule_t(P, prev, q)
            along = np.linalg.norm(q - prev) * tt + np.linalg.norm(bot - top) * (k - 1) / n
            ang = np.arctan2(P[:, 2] - (prev[2] + (q - prev)[2] * tt), P[:, 1] - (prev[1] + (q - prev)[1] * tt))
            st = np.sin(4.0 * ang + along * (2 * np.pi / 0.04))
            D = np.minimum(D, dist - r * (1 + 0.12 * st) * (1.0 + 0.30 * math.sin(math.pi * t)))
            prev = q
    # a dark membrane behind the cords on each side
    for sx in (-1, 1):
        a = [c for c in cheek_anchors(deg) if c[0] == sx]
        t0, t1, b0 = a[0][2], a[-1][2], a[0][3]
        e1 = t1 - t0
        e1 /= np.linalg.norm(e1)
        o = (t0 + a[-1][3]) / 2 - np.array([sx * 0.010, 0, 0]) + e1 * 0.022      # reaches back to the jaw hinge
        e2 = b0 - t0
        e2 -= (e2 @ e1) * e1
        e2 /= np.linalg.norm(e2)
        nrm = np.cross(e1, e2)
        q = P - o
        u, v, w = q @ e1, q @ e2, q @ nrm
        hu = np.linalg.norm(t1 - t0) / 2 + 0.030
        hv = np.linalg.norm((a[0][3] + a[-1][3]) / 2 - (t0 + t1) / 2) / 2 + 0.012
        slab = np.maximum(np.abs(w) - 0.004, S.rrect2(u, v, hu, hv, 0.01))
        mem = np.minimum(mem, slab)
    out = S.smin(D, mem, 0.006)
    if parts:
        return dict(D=out, cords=D, mem=mem)
    return out


def cheek_tags(P):
    c = cheek_field(P, parts=True)
    mat = np.where(c["cords"] <= c["mem"] + 0.001, C.TENDON, C.DARK).astype(np.float32)
    return dict(mat=mat, depth=np.zeros(len(P), np.float32), wall=np.zeros(len(P), np.float32))


# ----------------------------------------------------------------------------- pupils

def pupil_centres():
    y = SOCK["face"] + SOCK["depth"] - 0.019
    return [np.array([sx * SOCK["x"], y, SOCK["z"] - 0.003]) for sx in (1, -1)]   # left, right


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

SKULL_BOX = ((-0.235, -0.240, -0.285), (0.235, 0.245, 0.195))
MANDIBLE_BOX = ((-0.185, -0.235, -0.440), (0.185, 0.100, -0.085))
CHEEK_BOX = ((-0.190, -0.200, -0.440), (0.190, 0.110, -0.080))


def build(h=0.0015, detail=1.0, teeth_rings=34, teeth_segs=18, verbose=True, only=None):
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

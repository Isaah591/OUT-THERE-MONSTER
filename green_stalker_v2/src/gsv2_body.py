"""Green Stalker v2 - the body: skeleton (bind pose), torso, neck, shoulder blocks, arms, mitten hands,
legs, plinth feet.  Every piece is a field over world points (bind pose); limbs compute their own
local coordinates (x outward, y forward, s along the bone), so the left and right sides share one
set of proportions and differ only in their damage (tears, seeds).

Joints: overlapping plating.  The top of each child piece is a dome about its pivot - a sphere at the
shoulders, wrists, hips, ankles and neck base, a cylinder on the hinge axis at the elbows and knees -
and sits inside a cuff at the end of the parent piece (the shoulder blocks, the hip blocks, the
torso's collar and the flared ends of the upper arms, forearms, thighs and shins).  The dome keeps
its outline as the joint turns, so no gap opens; the cuff's lip marks the joint.
"""
import math
import numpy as np
import gsv2_sdf as S
import gsv2_crust as C

X, Y, Z = np.eye(3)

# ----------------------------------------------------------------------------- skeleton (world, bind pose)

HEAD_PITCH = 14.0                       # degrees, face turned down (rotation about +x)
HEAD_T = np.array([0.0, -0.310, 2.140])  # where the head frame's origin goes


def head_to_world(V):
    R = S.rot_x(math.radians(HEAD_PITCH))
    return np.asarray(V, float) @ R.T + HEAD_T


def _m(p, side):
    return np.array([p[0] * side, p[1], p[2]], float)


J = {
    "Root": (0.0, 0.0, 0.0),
    "Pelvis": (0.0, 0.025, 1.150), "Spine": (0.0, 0.025, 1.320), "Chest": (0.0, 0.012, 1.520),
    "Neck": (0.0, -0.085, 1.860),
    "Shoulder": (0.130, 0.030, 1.815), "UpperArm": (0.480, 0.035, 1.805), "LowerArm": (0.590, 0.030, 1.370),
    "Hand": (0.618, -0.040, 0.960), "HandEnd": (0.628, -0.062, 0.690),
    "UpperLeg": (0.205, 0.030, 1.100), "LowerLeg": (0.215, 0.000, 0.672), "Foot": (0.215, 0.030, 0.300),
    "FootEnd": (0.215, -0.240, 0.110),
}


def joint(name, side=1):
    return _m(J[name], side)


# ----------------------------------------------------------------------------- limb segments

class LimbTear:
    """An opening on a limb, placed by s (along the bone), theta (degrees round it: 0 outward,
    90 front, 180 inward, -90 back), half-length a and half-width b (metres along the surface)."""

    def __init__(self, s, theta, a, b, jag=0.014, points=0.016, seed=0):
        self.s, self.th, self.a, self.b, self.jag, self.points, self.seed = s, math.radians(theta), a, b, jag, points, seed

    def field(self, s, th, R, layer, Pl):
        dth = np.arctan2(np.sin(th - self.th), np.cos(th - self.th))
        du = s - self.s
        dv = dth * R
        T = (1.0 - np.sqrt((du / self.a) ** 2 + (dv / self.b) ** 2)) * min(self.a, self.b)
        sd = self.seed * 31 + layer * 7
        m = (np.abs(du) < self.a + 0.09) & (np.abs(dv) < self.b + 0.09)
        out = np.full(len(s), -1.0)
        if m.any():
            Q = np.stack([du[m] * 6.0, dv[m] * 22.0, Pl[m, 0] * 3.0], 1)
            t = T[m] + self.jag * S.fbm(Q, 1.0, 3, seed=sd) / 0.3
            Q2 = np.stack([du[m] * 2.5, dv[m] * 22.0, Pl[m, 1] * 3.0], 1)
            t += self.points * (2.0 * S.sstep(-0.22, 0.22, S.fbm(Q2, 1.0, 2, seed=sd + 3)) - 1.0)
            out[m] = t
        return out


class Limb:
    """A limb segment between joints a and b (world).  sec_top / sec_bot = (hx, hy) half-sizes,
    rad = corner radii; bend = (outward, forward) bow at mid-length.

    dome = ("ball", R) or ("hinge", R): the top of the piece is rounded about its pivot a (a sphere,
    or a cylinder on the hinge axis), so it keeps its outline as the joint turns; it sits inside the
    parent's cuff.  cuff = (flare, start, end): the bottom end widens by `flare` from s = start and
    ends at s = end (past the next pivot), covering the child's dome like a sleeve."""

    def __init__(self, name, side, a, b, sec_top, sec_bot, rad, dome, cuff, bend=(0.0, 0.0), cap=0.03,
                 tears=(), twist=4.0, seed=0, t=0.026, extra=None, s0=None):
        self.name, self.side = name, side
        self.a = np.asarray(a, float)
        self.b = np.asarray(b, float)
        ax = self.b - self.a
        self.L = float(np.linalg.norm(ax))
        self.ax = ax / self.L
        o = side * X - (side * X @ self.ax) * self.ax
        self.out = o / np.linalg.norm(o)
        f = -Y - (-Y @ self.ax) * self.ax - (-Y @ self.out) * self.out
        self.front = f / np.linalg.norm(f)
        self.sec_top, self.sec_bot, self.rad = np.asarray(sec_top, float), np.asarray(sec_bot, float), rad
        self.dome, self.cuff, self.bend, self.cap = dome, cuff, bend, cap
        self.tears, self.twist, self.seed, self.t, self.extra = list(tears), twist, seed, t, extra
        hx, hy = self.sec_top
        r0 = rad[0]
        self.R = math.hypot(hx - r0, hy - r0) + r0 if dome and dome[0] == "ball" else (hy if dome else 0.0)
        if dome and len(dome) > 1 and dome[1]:
            self.R = dome[1]
        self.s0 = -self.R if dome else (s0 if s0 is not None else 0.0)
        self.s1 = cuff[2] if cuff else self.L

    def local(self, P):
        d = P - self.a
        return d @ self.out, d @ self.front, d @ self.ax

    def section(self, s):
        tt = np.clip(s / self.L, 0, 1)
        hx = S.lerp(self.sec_top[0], self.sec_bot[0], tt)
        hy = S.lerp(self.sec_top[1], self.sec_bot[1], tt)
        r = S.lerp(self.rad[0], self.rad[1], tt)
        if self.cuff:
            fl, st, en = self.cuff
            g = S.sstep(st, st + 0.035, s)
            hx = hx + fl * g
            hy = hy + fl * g
            r = r + 0.4 * fl * g
        return hx, hy, r

    def form(self, P, detail=1.0):
        x, y, s = self.local(P)
        hx, hy, r = self.section(s)
        tt = np.clip(s / self.L, 0, 1)
        bow = 4 * tt * (1 - tt)
        F = S.rrect2(x - self.bend[0] * bow, y - self.bend[1] * bow, hx, hy, r)
        F = S.smax(F, s - self.s1, self.cap)
        if self.dome:
            rr = np.linalg.norm(P - self.a, axis=1) if self.dome[0] == "ball" else np.hypot(y, s)
            F = S.smax(F, np.minimum(-s, rr - self.R), 0.012)
        else:
            F = S.smax(F, self.s0 - s, self.cap)
        if self.extra is not None:
            F = self.extra(self, P, F, x, y, s)
        if detail > 0:
            F = F + detail * body_detail(P, self.seed)
            F = S.smax(F, -C.bites(P, F, 7.0, self.seed + 77, share=0.45, r0=0.030, r1=0.060), 0.006)
            F = C.erosion(P, F, layers=3, step=0.0040 * detail, scale=5.5, seed=self.seed + 5)
        return F

    def field(self, P, detail=1.0, parts=False):
        F = self.form(P, detail)
        x, y, s = self.local(P)
        th = np.arctan2(y, x)
        Rm = float(np.mean(np.concatenate([self.sec_top, self.sec_bot])))
        Pl = np.stack([x, y, s], 1)
        Tk = []
        for k in range(3):
            T = np.full(len(P), -1.0)
            for tr in self.tears:
                T = np.maximum(T, tr.field(s, th, Rm, k, Pl))
            Tk.append(T - C_TAU[k])
        core = F + C_BASE
        near = Tk[0] > -0.03
        if near.any():
            w = (th[near] + self.twist * s[near]) * Rm
            cd = C.cords(-F[near], w, s[near], r=0.0135, spacing=0.034, axis_depth=self.t + 0.0145, seed=self.seed + 7)
            core[near] = np.minimum(core[near], cd)
        D, crust = C.combine(F, Tk, [self.t * 0.33, self.t * 0.66, C_BASE], core)
        if parts:
            return dict(D=D, F=F, crust=crust, core=core, kn=np.full(len(P), 1.0))
        return D

    def shape(self, P):
        return self.form(P, 0.0)

    def bbox(self, pad=0.06):
        mx = max(np.max(self.sec_top), np.max(self.sec_bot)) + (self.cuff[0] if self.cuff else 0) + abs(self.bend[0]) + abs(self.bend[1]) + pad
        p0 = self.a + self.ax * self.s0
        p1 = self.a + self.ax * self.s1
        lo = np.minimum(p0, p1) - mx
        hi = np.maximum(p0, p1) + mx
        if self.dome:
            lo = np.minimum(lo, self.a - self.R - 0.02)
            hi = np.maximum(hi, self.a + self.R + 0.02)
        return lo, hi


C_TAU = (0.0, 0.006, 0.012)
C_BASE = 0.062


def body_detail(P, seed=0, amp=1.0):
    """Undulation, lumps, dents, chips, cracks and cracked plating (positive = into the surface)."""
    out = amp * 0.0110 * S.fbm(P, 1.9, 2, seed=seed + 11)
    out += amp * 0.0060 * S.fbm(P, 3.5, 3, seed=seed)
    out += amp * 0.0025 * S.fbm(P, 15.0, 3, seed=seed + 7)
    r = S.ridged(P, 6.0, 2, seed=seed + 2)
    out += amp * 0.0035 * S.sstep(0.955, 0.990, r)
    out += amp * C.plates(P, scale=7.0, seed=seed + 3, crack_w=0.0036, crack_d=0.0055, rim=0.0008,
                          missing=0.12, missing_d=0.0060, tilt=0.0016)
    return out


# ----------------------------------------------------------------------------- extras (hands)

def hand_extra(limb, P, F, x, y, s):
    """Mitten hand: fused digits (two shallow creases running over the end of the hand), a stubby
    thumb on the front-inner side."""
    for cx in (-0.020,):
        crease = np.maximum(np.maximum(np.abs(x - cx) - 0.0045, (limb.L - 0.085) - s), -y)
        F = S.smax(F, -np.maximum(crease, -(F + 0.010)), 0.004)
    thumb = S.rbox(np.stack([x + 0.075, y - 0.078, s - 0.095], 1), (0, 0, 0), (0.030, 0.026, 0.050), 0.022)
    return S.smin(F, thumb, 0.034)


# ----------------------------------------------------------------------------- pieces

def arm_pieces(side):
    sd = 0 if side > 0 else 50
    sh = joint("UpperArm", side)
    el = joint("LowerArm", side)
    wr = joint("Hand", side)
    he = joint("HandEnd", side)
    if side > 0:
        ua_t = [LimbTear(0.21, 25, 0.155, 0.085, seed=1), LimbTear(0.36, -70, 0.065, 0.040, seed=2)]
        fa_t = [LimbTear(0.20, 55, 0.135, 0.075, seed=3), LimbTear(0.31, 165, 0.060, 0.036, seed=4)]
        h_t = [LimbTear(0.10, -95, 0.050, 0.032, seed=5)]
    else:
        ua_t = [LimbTear(0.24, 45, 0.165, 0.078, seed=51), LimbTear(0.12, -120, 0.070, 0.040, seed=52)]
        fa_t = [LimbTear(0.17, 15, 0.125, 0.080, seed=53), LimbTear(0.29, 115, 0.065, 0.040, seed=54)]
        h_t = [LimbTear(0.09, -60, 0.045, 0.030, seed=55)]
    ua = Limb("UpperArm", side, sh, el, (0.150, 0.156), (0.141, 0.148), (0.050, 0.045), ("ball", 0.180),
              (0.011, 0.384, 0.486), bend=(0.014, -0.006), tears=ua_t, seed=sd + 100)
    fa = Limb("LowerArm", side, el, wr, (0.142, 0.149), (0.132, 0.140), (0.045, 0.040), ("hinge", None),
              (0.011, 0.355, 0.452), bend=(0.008, 0.012), tears=fa_t, seed=sd + 110)
    hd = Limb("Hand", side, wr, he, (0.128, 0.134), (0.150, 0.155), (0.040, 0.050), ("ball", None),
              None, bend=(-0.010, 0.012), cap=0.05, tears=h_t, seed=sd + 120, extra=hand_extra)
    hd.s1 = hd.L
    return [ua, fa, hd]


def leg_pieces(side):
    sd = 0 if side > 0 else 50
    hp = joint("UpperLeg", side)
    kn = joint("LowerLeg", side)
    an = joint("Foot", side)
    if side > 0:
        th_t = [LimbTear(0.22, 95, 0.150, 0.085, seed=11), LimbTear(0.12, 5, 0.070, 0.040, seed=12)]
        sh_t = [LimbTear(0.17, 75, 0.115, 0.070, seed=13)]
    else:
        th_t = [LimbTear(0.25, 80, 0.160, 0.080, seed=61), LimbTear(0.33, -150, 0.075, 0.040, seed=62)]
        sh_t = [LimbTear(0.19, 100, 0.105, 0.072, seed=63), LimbTear(0.10, -25, 0.050, 0.032, seed=64)]
    th = Limb("UpperLeg", side, hp, kn, (0.158, 0.162), (0.152, 0.158), (0.052, 0.048), ("ball", 0.170),
              (0.011, 0.368, 0.465), bend=(0.006, -0.010), tears=th_t, seed=sd + 200)
    sn = Limb("LowerLeg", side, kn, an, (0.152, 0.158), (0.142, 0.150), (0.048, 0.042), ("hinge", None),
              (0.011, 0.335, 0.410), bend=(0.004, 0.008), tears=sh_t, seed=sd + 210)
    return [th, sn]


class Piece:
    """A piece defined directly in world space: form(P), tears(P, layer), cords(P, F), knuckle(P)."""

    def __init__(self, name, side, lo, hi, form, tears=None, cords=None, knuckle=None, seed=0, t=0.028):
        self.name, self.side = name, side
        self.lo, self.hi = np.asarray(lo, float), np.asarray(hi, float)
        self._form, self._tears, self._cords, self._kn = form, tears, cords, knuckle
        self.seed, self.t = seed, t

    def form(self, P, detail=1.0):
        F = self._form(P)
        if detail > 0:
            F = F + detail * body_detail(P, self.seed)
            F = S.smax(F, -C.bites(P, F, 6.5, self.seed + 77, share=0.45, r0=0.030, r1=0.065), 0.006)
            F = C.erosion(P, F, layers=3, step=0.0040 * detail, scale=5.0, seed=self.seed + 5)
        return F

    def shape(self, P):
        return self._form(P)

    def field(self, P, detail=1.0, parts=False):
        F = self.form(P, detail)
        Tk = []
        for k in range(3):
            T = self._tears(P, k) if self._tears else np.full(len(P), -1.0)
            Tk.append(T - C_TAU[k])
        core = F + C_BASE
        near = Tk[0] > -0.03
        if near.any() and self._cords is not None:
            core[near] = np.minimum(core[near], self._cords(P[near], F[near], self.t))
        D, crust = C.combine(F, Tk, [self.t * 0.33, self.t * 0.66, C_BASE], core)
        kn = self._kn(P) if self._kn else np.full(len(P), 1.0)
        D = np.minimum(D, kn)
        if parts:
            return dict(D=D, F=F, crust=crust, core=core, kn=kn)
        return D

    def bbox(self):
        return self.lo, self.hi


def ball(P, c, R, seed, axis=Z):
    """A knuckle ball wrapped in cords (meridians round `axis`)."""
    c = np.asarray(c, float)
    d = np.linalg.norm(P - c, axis=1)
    rel = (P - c) / np.maximum(d, 1e-9)[:, None]
    a2 = np.cross(axis, X if abs(axis @ X) < 0.9 else Y)
    a2 /= np.linalg.norm(a2)
    a3 = np.cross(axis, a2)
    lon = np.arctan2(rel @ a2, rel @ a3)
    lat = np.arcsin(np.clip(rel @ axis, -1, 1))
    cd = C.cords(R + 0.006 - d, lon * R, lat * R, r=0.010, spacing=0.024, axis_depth=0.010, seed=seed)
    return np.minimum(d - (R - 0.012), cd)


# torso profile: z, centre y, half-width, half-depth, corner radius
TORSO = np.array([
    [1.050, 0.032, 0.300, 0.186, 0.090],
    [1.120, 0.032, 0.312, 0.196, 0.085],
    [1.250, 0.028, 0.300, 0.196, 0.080],
    [1.400, 0.018, 0.320, 0.210, 0.080],
    [1.550, 0.004, 0.346, 0.225, 0.080],
    [1.680, -0.012, 0.362, 0.235, 0.080],
    [1.800, -0.026, 0.360, 0.228, 0.085],
    [1.890, -0.036, 0.336, 0.206, 0.090],
    [1.970, -0.040, 0.282, 0.180, 0.100],
])


def torso_form(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    cy = np.interp(z, TORSO[:, 0], TORSO[:, 1])
    hx = np.interp(z, TORSO[:, 0], TORSO[:, 2])
    hy = np.interp(z, TORSO[:, 0], TORSO[:, 3])
    r = np.interp(z, TORSO[:, 0], TORSO[:, 4])
    F = S.rrect2(x, y - cy, hx, hy, r)
    # the roof slopes down from the neck to the shoulders; flat bottom between the hips
    top = 1.985 - 0.20 * np.maximum(np.abs(x) - 0.14, 0)
    F = S.smax(F, z - top, 0.06)
    F = S.smax(F, 1.040 - z, 0.04)
    # a flat, near-vertical back slab; the chest pushes forward
    F = S.smax(F, y - (0.215 + 0.01 * S.sstep(1.0, 1.5, z)), 0.03)
    # hip blocks over the thighs' balls
    for sx in (-1, 1):
        F = S.smin(F, S.rbox(P, (sx * 0.205, 0.030, 1.135), (0.182, 0.192, 0.100), 0.07), 0.09)
    return F


def torso_v(P):
    """The large V-shaped opening on the chest (a downward-pointing triangle with a tongue of crust
    hanging into it from the sternum), and the flank openings.  Returns a tear field (metres)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ztop, zbot, wtop = 1.705, 1.130, 0.245
    w = wtop * np.clip((z - zbot) / (ztop - zbot), 0, 1.2)
    T = np.minimum(ztop - z, w - np.abs(x - 0.012))
    T = np.minimum(T, 0.08)
    tongue = 0.020 - np.hypot((x - 0.040) / 1.0, np.maximum(z - 1.56, 0) * 0.32) - np.maximum(1.56 - z, 0) * 0.25
    T = np.minimum(T, -tongue)
    front = y < -0.06
    return np.where(front, T, -1.0)


def torso_tears(P, layer):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    T = torso_v(P)
    m = T > -0.06
    if m.any():
        Q = P[m]
        sd = 300 + layer * 7
        T[m] += 0.022 * S.fbm(np.stack([Q[:, 0] * 8.0, Q[:, 2] * 5.0, Q[:, 1] * 5.0], 1), 1.0, 3, seed=sd) / 0.3
        T[m] += 0.018 * (2.0 * S.sstep(-0.22, 0.22, S.fbm(np.stack([Q[:, 0] * 13.0, Q[:, 2] * 1.8, Q[:, 1] * 3.0], 1), 1.0, 2, seed=sd + 3)) - 1.0)
    tears = [
        C.Tear((0.335, 0.020, 1.520), (1, 0, 0), (0, 0, 1), 0.170, 0.075, jag=0.022, points=0.030, seed=301),
        C.Tear((-0.338, -0.040, 1.420), (-1, 0, 0), (0, 0.15, 1), 0.150, 0.068, jag=0.022, points=0.030, seed=302),
        C.Tear((-0.120, 0.232, 1.630), (0, 1, 0), (0.25, 0, 1), 0.120, 0.060, jag=0.020, points=0.026, seed=303),
        C.Tear((0.150, 0.230, 1.330), (0, 1, 0), (-0.2, 0, 1), 0.090, 0.048, jag=0.018, points=0.022, seed=304),
        C.Tear((0.310, -0.090, 1.070), (0.6, -0.8, 0), (0, 0, 1), 0.060, 0.035, jag=0.014, points=0.018, seed=305),
        C.Tear((-0.180, -0.208, 1.290), (0, -1, 0), (0.3, 0, 1), 0.075, 0.040, jag=0.014, points=0.016, seed=306),
        C.Tear((0.165, -0.200, 1.150), (0, -1, 0), (-0.4, 0, 1), 0.060, 0.034, jag=0.012, points=0.014, seed=307),
    ]
    return np.maximum(T, C.tear_union(tears, P, layer))


def torso_cords(P, F, t):
    """Front: two families slanting down to the centre (a V); elsewhere vertical, round the body."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    depth = -F
    # a fan of cords converging on a point below the V's tip
    ax_, az_ = 0.012, 1.05
    rr = np.hypot(x - ax_, z - az_)
    phi = np.arctan2(x - ax_, z - az_)
    cf = C.cords(depth, phi * 0.30, rr, r=0.0140, spacing=0.034, axis_depth=t + 0.0150, seed=401)
    cy = np.interp(z, TORSO[:, 0], TORSO[:, 1])
    th = np.arctan2(y - cy, x)
    cs = C.cords(depth, th * 0.27, z, r=0.0135, spacing=0.034, axis_depth=t + 0.0145, seed=402)
    return np.where(y < -0.10, cf, cs)


def neck_axis():
    a = joint("Neck")
    import gsv2_head as H
    b = head_to_world(np.array([H.BALL["c"]]))[0]
    return a, b


def neck_form(P):
    a, b = neck_axis()
    ax = (b - a) / np.linalg.norm(b - a)
    d = P - a
    s = d @ ax
    q = d - s[:, None] * ax[None]
    yv = np.cross(ax, X)
    x = q @ X
    y = q @ yv
    L = np.linalg.norm(b - a)
    t = np.clip(s / L, 0, 1)
    F = S.rrect2(x, y, 0.152 - 0.020 * t, 0.132 - 0.016 * t, 0.07)
    F = S.smax(F, s - (L - 0.005), 0.045)                       # ends under the skull; the skull-base knuckle shows above it
    # the base is a dome about the neck pivot, turning inside the torso's collar
    rr = np.linalg.norm(P - a, axis=1)
    F = S.smax(F, np.minimum(-s, rr - 0.205), 0.012)
    return F


def neck_tears(P, layer):
    a, b = neck_axis()
    tears = [
        C.Tear(a + (b - a) * 0.55 + np.array([0.150, 0.0, 0.0]), (1, 0, 0), (b - a), 0.060, 0.030, seed=501),
        C.Tear(a + (b - a) * 0.45 + np.array([-0.148, 0.01, 0.0]), (-1, 0, 0), (b - a), 0.065, 0.028, seed=502),
        C.Tear(a + (b - a) * 0.50 + np.array([0.0, -0.125, 0.0]), (0, -1, 0.3), (b - a), 0.055, 0.045, seed=503),
    ]
    return C.tear_union(tears, P, layer)


def neck_cords(P, F, t):
    a, b = neck_axis()
    ax = (b - a) / np.linalg.norm(b - a)
    d = P - a
    s = d @ ax
    q = d - s[:, None] * ax[None]
    th = np.arctan2(q @ np.cross(ax, X), q @ X)
    return C.cords(-F, (th + 3.0 * s) * 0.14, s, r=0.010, spacing=0.025, axis_depth=t + 0.010, seed=503)


def shoulder_form_fn(side):
    def f(P):
        c = np.array([0.490 * side, 0.022, 1.830])
        q = P - c
        # tilt the block down outward a little
        a = math.radians(10.0) * side
        ca, sa = math.cos(a), math.sin(a)
        qx = ca * q[:, 0] + sa * q[:, 2]
        qz = -sa * q[:, 0] + ca * q[:, 2]
        Q = np.stack([qx, q[:, 1], qz], 1)
        F = S.rbox(Q, (0, 0, 0), (0.182, 0.215, 0.170), 0.065)
        return F
    return f


def shoulder_tears_fn(side):
    def f(P, layer):
        if side > 0:
            tears = [C.Tear((0.47, -0.205, 1.82), (0, -1, 0.1), (1, 0, 0.3), 0.070, 0.035, seed=601),
                     C.Tear((0.62, 0.06, 1.78), (1, 0, 0), (0, 0.3, 1), 0.050, 0.030, seed=602)]
        else:
            tears = [C.Tear((-0.50, 0.10, 1.975), (0, 0.2, 1), (1, 0, 0), 0.060, 0.032, seed=651),
                     C.Tear((-0.42, -0.205, 1.78), (0, -1, 0), (0.3, 0, 1), 0.045, 0.028, seed=652)]
        return C.tear_union(tears, P, layer)
    return f


def generic_cords(seed):
    def f(P, F, t):
        return C.cords(-F, P[:, 0] * 0.8 + P[:, 1] * 0.6, P[:, 2], r=0.010, spacing=0.026, axis_depth=t + 0.010, seed=seed)
    return f


def foot_form_fn(side):
    def f(P):
        c = joint("Foot", side)
        cx, cy = c[0], -0.035
        base = S.rbox(P, (cx, cy, 0.075), (0.194, 0.252, 0.075), 0.030)
        shelf = S.rbox(P, (cx, cy + 0.012, 0.188), (0.172, 0.214, 0.058), 0.035)
        F = S.smin(base, shelf, 0.012)
        # the ankle: a short column rising into the shin's cuff, its top a dome about the ankle pivot
        an = joint("Foot", side)
        col = S.rrect2(P[:, 0] - an[0], P[:, 1] - an[1], 0.138, 0.145, 0.042)
        col = S.smax(col, np.minimum(-(an[2] - P[:, 2]), np.linalg.norm(P - an, axis=1) - 0.185), 0.012)
        col = S.smax(col, 0.20 - P[:, 2], 0.01)
        return S.smin(F, col, 0.020)
    return f


def foot_tears_fn(side):
    def f(P, layer):
        c = joint("Foot", side)
        if side > 0:
            tears = [C.Tear((c[0] + 0.182, -0.06, 0.090), (1, 0, 0), (0, 1, 0), 0.060, 0.030, seed=701)]
        else:
            tears = [C.Tear((c[0] - 0.05, -0.277, 0.080), (0, -1, 0), (1, 0, 0), 0.050, 0.028, seed=751)]
        return C.tear_union(tears, P, layer)
    return f


def pieces(which=None):
    """All body pieces (world, bind pose), with the bone each one follows."""
    out = []
    out.append(("Torso", "Chest", Piece("Torso", 0, (-0.45, -0.33, 0.92), (0.45, 0.31, 2.04), torso_form,
                                         torso_tears, torso_cords, None, seed=800, t=0.030)))
    na, nb = neck_axis()
    out.append(("Neck", "Neck", Piece("Neck", 0, (-0.25, -0.36, 1.62), (0.25, 0.16, 2.16), neck_form, neck_tears,
                                       neck_cords, None, seed=810, t=0.026)))
    for side, nm in ((1, "Left"), (-1, "Right")):
        sd = 0 if side > 0 else 50
        lo = np.array([0.24 * side, -0.28, 1.58])
        hi = np.array([0.74 * side, 0.31, 2.07])
        out.append((nm + "Shoulder", nm + "Shoulder",
                    Piece(nm + "Shoulder", side, np.minimum(lo, hi), np.maximum(lo, hi), shoulder_form_fn(side),
                          shoulder_tears_fn(side), generic_cords(820 + sd), None, seed=820 + sd, t=0.028)))
        for lb in arm_pieces(side):
            out.append((nm + lb.name, nm + lb.name, lb))
        for lb in leg_pieces(side):
            out.append((nm + lb.name, nm + lb.name, lb))
        c = joint("Foot", side)
        lo = np.array([c[0] - 0.25, -0.34, -0.015])
        hi = np.array([c[0] + 0.25, 0.27, 0.42])
        out.append((nm + "Foot", nm + "Foot",
                    Piece(nm + "Foot", side, lo, hi + np.array([0, 0, 0.12]), foot_form_fn(side), foot_tears_fn(side),
                          generic_cords(830 + sd), None, seed=830 + sd, t=0.026)))
    if which:
        out = [o for o in out if o[0] in which]
    return out


def tags(piece, P, N):
    c = piece.field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.06)
    mat[c["core"] < c["crust"] - 2e-4] = C.TENDON
    mat[c["kn"] < 0.002] = C.TENDON
    wall = C.wall_factor(piece.shape, P, N)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


def build_piece(piece, h=0.0025, detail=1.0, verbose=True):
    lo, hi = piece.bbox()
    V, F = S.mesh_field(lambda P: piece.field(P, detail), lo, hi, h, verbose=verbose)
    V, F = S.clean(V, F)
    return V, F, tags(piece, V, S.vertex_normals(V, F))

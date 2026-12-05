"""Green Stalker V3 - the body: torso (with the neck), two arms, two legs with flared feet.

Built to the V3 concept sheet (reference/green_stalker_v3_concept_sheet.webp; measurements and the
plan in docs/MODEL_PLAN.md):

* proportions: 2.35 m to the crown; broad, rounded, balanced shoulders (1.17 m across); two arms of
  the same length and thickness hanging away from the body in a gentle outward line from shoulder
  to stump, bowed, the forearms heavier, ending in blunt, fingerless stumps cut flat at mid-thigh;
  strong legs that widen toward the ground into heavy, flared feet; a narrower waist; the head
  thrust forward and down on a short, thick neck, hunched between the shoulders;
* plating: the whole body is shingled with rows of thick, weathered, bark-like plates whose lower
  edges are lobed and serrated like holly or oak leaves, each row overlapping the one below; under
  the rows' edges the plating is broken open in almond-shaped windows, with larger openings on the
  chest (a heart-shaped V), the flanks, the back and every limb, all showing dark burgundy fibrous
  ropes;
* surface: pitted, cracked, eroded bark with raised rims along the plates' edges (the materials add
  the moss, staining and colour).

Every piece is a signed-distance field over world points in the bind pose (+x = the creature's left,
-y = front, +z = up, metres).
"""
import math
import numpy as np
import gs3_sdf as S
import gs3_crust as C
import gs3_head as H

X, Y, Z = np.eye(3)

# ----------------------------------------------------------------------------- skeleton (world, bind pose)

HEAD_PITCH = H.POSE_PITCH                # degrees, face turned down (rotation about +x)
HEAD_T = np.array([0.0, -0.330, 2.170])  # where the head frame's origin goes (the cranium's centre)
HEAD_SX = 1.05                           # the head frame's x is widened to the concept's skull here (0.41 m at the temples)


def head_to_world(V):
    R = S.rot_x(math.radians(HEAD_PITCH))
    return (np.asarray(V, float) * np.array([HEAD_SX, 1.0, 1.0])) @ R.T + HEAD_T


def _m(p, side):
    return np.array([p[0] * side, p[1], p[2]], float)


# measured from the concept's front, side and rear views (2.35 m tall); arms and legs mirror exactly
J = {
    "Root": (0.0, 0.0, 0.0),
    "Pelvis": (0.0, 0.025, 1.130), "Spine": (0.0, 0.025, 1.330), "Chest": (0.0, 0.010, 1.560),
    "Neck": (0.0, -0.080, 1.890),
    "Shoulder": (0.130, 0.040, 1.820), "UpperArm": (0.420, 0.060, 1.770), "LowerArm": (0.530, 0.015, 1.320),
    "Hand": (0.566, -0.080, 0.975), "HandEnd": (0.588, -0.150, 0.700),
    "UpperLeg": (0.170, 0.030, 1.080), "LowerLeg": (0.235, 0.012, 0.620), "Foot": (0.270, 0.040, 0.200),
    "FootEnd": (0.275, -0.240, 0.050),
}


def joint(name, side=1):
    return _m(J[name], side)


TEAR_GAIN = 5.0                 # opening fields are steepened: near-vertical, torn walls
C_TAU = (0.0, 0.020, 0.045)     # each deeper layer of plating opens a little less (gained units)
C_BASE = 0.066                  # the core's depth under the plating's outer surface (limbs)
T_BASE = 0.078                  # (torso: thicker plating, deeper openings)


class Row:
    """One row of leaf plates round a piece.  Its lobed lower edge hangs from base(P, th) (a height
    per point; th = the angle round the piece): `amp` = the longest lobes, `width` = lobe width.  The
    plate stands `step` proud at its edge, thinning to nothing `rise` above it (so each row overlaps
    the one below, like shingles), with a raised rim along the edge; it covers about `cover` of the
    way round, in patches.  Under the edge the plating is broken open in almond windows: random ones
    (win = (cell length, share of cells, heights, half-widths)) and placed ones (big = [(angle in
    degrees, half-width, height), ...])."""

    def __init__(self, base, seed, amp=0.080, width=0.068, step=0.021, rise=0.15, cover=1.0, rim=0.0045,
                 win=(0.15, 0.70, (0.06, 0.17), (0.024, 0.050)), big=(), sharp=(2.0, 3.3)):
        self.base, self.seed, self.amp, self.width, self.step, self.rise = base, seed, amp, width, step, rise
        self.cover, self.rim, self.win, self.big, self.sharp = cover, rim, win, big, sharp

    def apply(self, F, P, th, w, R, loop):
        """Returns (F with the row's plates, the window field under its edge).  R = metres per radian
        of th (to place the big windows), loop = the edge's length round the piece."""
        z = P[:, 2]
        edge = self.base(P, th) - C.leaf(w, self.amp, self.width, seed=self.seed, sharp=self.sharp, minor=0.36, short=0.22, loop=loop)
        dz = z - edge
        if self.cover < 0.999:
            mask = S.sstep(-0.05, 0.05, S.fbm(P, 2.4, 2, seed=self.seed + 1) - S.lerp(0.25, -0.25, self.cover))
        else:
            mask = 1.0
        on = S.sstep(-0.0015, 0.0015, dz)
        thick = self.step * (1.0 - S.sstep(0.0, self.rise, dz)) + self.rim * np.exp(-(np.maximum(dz, 0.0) / 0.010) ** 2)
        F = F - mask * on * thick
        below = -dz
        T = np.full(len(P), -1.0)
        if self.win is not None:
            per, dens, hh, hw = self.win
            T = C.windows(below, w, P, seed=self.seed + 2, period=per, density=dens, h=hh, hw=hw, loop=loop)
        if self.big:
            specs = [(math.radians(a) * R, hw, hh) for a, hw, hh in self.big]
            T = np.maximum(T, C.window_list(below, w, P, specs, seed=self.seed + 3, loop=loop))
        if self.cover < 0.999:
            T = np.minimum(T, (mask - 0.5) * 0.10)
        return F, T


def body_decay(P, F, seed, amp=1.0):
    """Irregular, overlapping bark plates, a finer layer of small scale-plates over them (the concept's
    leafy, scaly bark), then the weathering (cracks, pores, pits, chips, flaking)."""
    F = F + amp * C.plates(P, scale=7.0, depth=0.012, seed=seed + 61, warp=0.028, tilt=0.05, rim=0.0026)
    F = F + amp * C.plates(P, scale=17.0, depth=0.0045, seed=seed + 67, warp=0.012, tilt=0.030, rim=0.0016)
    return C.decay_bark(P, F, seed, amp=amp, size=1.0)


def wave(z0, a=0.030, f=1.0, ph=0.0, n=0.016, seed=0):
    """A row's edge height round a piece: z0, a slow wave round it and a little noise."""
    return lambda P, th: z0 + a * np.sin(f * th + ph) + n * S.fbm(P, 4.0, 2, seed=seed)


# ----------------------------------------------------------------------------- limb columns

class Seg:
    """One part of a limb column, joint a to joint b: a rounded-rectangle section, half-sizes h0 at a
    and h1 at b (x outward, y forward), corner radii r = (at a, at b); it bows by bow = (outward,
    forward) at mid-length, its axis and section wander slowly (wander metres), and it runs ext =
    (above a, below b) past its joints so neighbouring parts overlap and merge (cap = how round the
    ends are; a small cap leaves a flat, cut end - the stumps)."""

    def __init__(self, a, b, side, h0, h1, r, bow=(0.0, 0.0), ext=(0.07, 0.07), cap=0.040, wander=0.010, seed=0, shift=(0.0, 0.0)):
        self.a, self.b = np.asarray(a, float), np.asarray(b, float)
        ax = self.b - self.a
        self.L = float(np.linalg.norm(ax))
        self.ax = ax / self.L
        o = side * X - (side * X @ self.ax) * self.ax
        self.out = o / np.linalg.norm(o)
        f = -Y - (-Y @ self.ax) * self.ax - (-Y @ self.out) * self.out
        self.front = f / np.linalg.norm(f)
        self.h0, self.h1, self.r = np.asarray(h0, float), np.asarray(h1, float), r
        self.bow, self.ext, self.cap, self.wander, self.seed, self.shift = bow, ext, cap, wander, seed, shift

    def local(self, P):
        d = P - self.a
        return d @ self.out, d @ self.front, d @ self.ax

    def section(self, s):
        tt = np.clip(s / self.L, 0, 1)
        hx = S.lerp(self.h0[0], self.h1[0], tt)
        hy = S.lerp(self.h0[1], self.h1[1], tt)
        r = S.lerp(self.r[0], self.r[1], tt)
        q = np.stack([s * 3.2, np.full(len(s), self.seed * 0.731), np.zeros(len(s))], 1)
        bw = 4 * tt * (1 - tt)
        cx = self.bow[0] * bw + self.wander * S.fbm(q, 1.0, 2, seed=self.seed) + S.lerp(self.shift[0], self.shift[1], tt)
        cy = self.bow[1] * bw + self.wander * S.fbm(q, 1.0, 2, seed=self.seed + 1)
        k = 1.0 + 0.06 * S.fbm(q * 1.6, 1.0, 2, seed=self.seed + 2)
        return cx, cy, hx * k, hy * k, r

    def form(self, P):
        x, y, s = self.local(P)
        cx, cy, hx, hy, r = self.section(s)
        F = S.rrect2(x - cx, y - cy, hx, hy, r)
        return S.smax(F, np.maximum(-self.ext[0] - s, s - (self.L + self.ext[1])), self.cap)


class Chain:
    """A limb as one continuous column: its parts merged smoothly, its top rounded about the first
    pivot (a dome of radius dome_R: the shoulder, or the hip's ball under the torso), an optional
    extra form blended on (the foot, blend radius extra_k); rows of leaf plates and big tears."""

    def __init__(self, name, side, segs, dome_R, seed, t=0.030, extra=None, extra_k=0.030, twist=2.0):
        self.name, self.side, self.segs, self.dome_R = name, side, segs, dome_R
        self.seed, self.t, self.extra, self.extra_k, self.twist = seed, t, extra, extra_k, twist
        self.s0 = np.concatenate([[0.0], np.cumsum([sg.L for sg in segs])])[:-1]
        self.Rm = float(np.mean([np.mean(np.concatenate([sg.h0, sg.h1])) for sg in segs])) * 1.10
        self.tears, self.rows = [], []

    def shape(self, P):
        F = None
        for sg in self.segs:
            f = sg.form(P)
            F = f if F is None else S.smin(F, f, 0.060)
        if self.dome_R:
            a = self.segs[0].a
            s = (P - a) @ self.segs[0].ax
            rr = np.linalg.norm(P - a, axis=1)
            F = S.smax(F, np.minimum(-s, rr - self.dome_R), 0.030)
        if self.extra is not None:
            F = S.smin(F, self.extra(P), self.extra_k)
        return F

    def local(self, P):
        """Coordinates on the nearest part: x outward, y forward, s along the whole chain."""
        best = np.full(len(P), 1e9)
        x = np.zeros(len(P)); y = np.zeros(len(P)); s = np.zeros(len(P))
        for i, sg in enumerate(self.segs):
            t, d = S.capsule_t(P, sg.a, sg.b)
            m = d < best
            xi, yi, si = sg.local(P[m])
            x[m], y[m], s[m] = xi, yi, si + self.s0[i]
            best = np.minimum(best, d)
        return x, y, s

    def field(self, P, detail=1.0, parts=False):
        F0 = self.shape(P)
        F = body_decay(P, F0, self.seed, detail) if detail > 0 else F0
        x, y, s = self.local(P)
        th = np.arctan2(y, x)
        w = th * self.Rm
        loop = 2 * math.pi * self.Rm
        T = np.full(len(P), -1.0)
        for row in self.rows:
            F, Tr = row.apply(F, P, th, w, self.Rm, loop)
            T = np.maximum(T, Tr)
        Tk = [TEAR_GAIN * np.maximum(C.tear_union(self.tears, P, k), T) - C_TAU[k] for k in range(3)]
        core = F + C_BASE
        near = Tk[0] > -0.06
        if near.any():
            wr = (th[near] + self.twist * s[near]) * self.Rm
            cd = C.ropes(-F0[near], wr, s[near], r=0.0130, spacing=0.031, axis_depth=self.t + 0.0140,
                         seed=self.seed + 7, strands=3, pitch=0.13)
            core[near] = np.minimum(core[near], cd)
        D, crust = C.combine(F, Tk, [self.t * 0.33, self.t * 0.66, C_BASE], core)
        if parts:
            return dict(D=D, F=F, F0=F0, crust=crust, core=core)
        return D

    def bbox(self, pad=0.10):
        pts = []
        for sg in self.segs:
            pts += [sg.a - sg.ax * sg.ext[0], sg.b + sg.ax * sg.ext[1]]
        pts = np.array(pts)
        mx = max(max(sg.h0.max(), sg.h1.max()) for sg in self.segs) + pad
        lo, hi = pts.min(0) - mx, pts.max(0) + mx
        if self.dome_R:
            a = self.segs[0].a
            lo = np.minimum(lo, a - self.dome_R - 0.04)
            hi = np.maximum(hi, a + self.dome_R + 0.04)
        if self.extra is not None:
            lo = np.minimum(lo, self.extra_lo)
            hi = np.maximum(hi, self.extra_hi)
        return lo, hi


def limb_tear(chain, i, s, theta, a, b, seed, jag=0.010, shards=0.016):
    """A big opening on part i of a chain: s along that part (metres from its upper joint), theta
    round it (degrees: 0 outward, 90 front, 180 inward, -90 back), half-length a along it, half-width b."""
    sg = chain.segs[i]
    th = math.radians(theta)
    d = sg.out * math.cos(th) + sg.front * math.sin(th)
    c = sg.a + sg.ax * s
    ts = np.linspace(0.45, 0.0, 450)
    f = chain.shape(c[None, :] + ts[:, None] * d[None, :])
    j = int(np.argmax(f < 0))
    p = c + ts[max(j - 1, 0)] * d
    n = H.on_surface(chain.shape, p)[1]
    return C.Tear(p, n, sg.ax, a, b, jag=jag, shards=shards, seed=seed, reach=0.11, wobble=0.22, p=1.7)


def arm(side):
    sd = 0 if side > 0 else 50
    sh, el, wr, he = joint("UpperArm", side), joint("LowerArm", side), joint("Hand", side), joint("HandEnd", side)
    segs = [Seg(sh, el, side, (0.128, 0.158), (0.146, 0.169), (0.078, 0.078), bow=(0.012, -0.010), ext=(0.22, 0.08), seed=sd + 101),
            Seg(el, wr, side, (0.150, 0.171), (0.143, 0.172), (0.075, 0.074), bow=(0.010, 0.012), ext=(0.08, 0.07), seed=sd + 111),
            Seg(wr, he, side, (0.146, 0.172), (0.168, 0.163), (0.066, 0.064), bow=(-0.004, 0.008), ext=(0.06, 0.0), cap=0.014, seed=sd + 121)]   # the stump flares a little sideways
    ch = Chain(("Left" if side > 0 else "Right") + "Arm", side, segs, 0.190, seed=sd + 100)
    rows = [(1.830, 0.104), (1.610, 0.118), (1.390, 0.112), (1.170, 0.116), (0.960, 0.096)]
    big = {0: [(70 + 25 * side, 0.062, 0.26)], 1: [(100, 0.082, 0.36), (-60, 0.056, 0.22)], 2: [(170, 0.058, 0.24), (40, 0.060, 0.24)],
           3: [(80, 0.078, 0.32), (200, 0.052, 0.22)], 4: [(-20 - 30 * side, 0.058, 0.22)]}
    for k, (z0, amp) in enumerate(rows):
        ch.rows.append(Row(wave(z0, 0.052, 1.0 + 0.2 * k, sd + 1.7 * k, n=0.032, seed=sd + 131 + k), seed=sd + 140 + 10 * k, amp=amp,
                           width=0.086 + 0.010 * (k % 3), step=0.017, rise=0.220, cover=0.88,
                           win=(0.17, 0.88, (0.12, 0.26), (0.045, 0.078)), big=big.get(k, ())))
    return ch


def foot_form_fn(side):
    an = joint("Foot", side)

    def f(P):
        cx, cy = an[0] + side * 0.005, 0.010
        base = S.rbox(P, (cx, cy, 0.085), (0.168, 0.262, 0.085), 0.060)
        # a heavy, flared pad: the plinth spreads a little at the ground
        spread = S.rbox(P, (cx, cy + 0.004, 0.030), (0.178, 0.270, 0.030), 0.024)
        return S.smin(base, spread, 0.030) + 0.008 * S.fbm(P, 4.0, 2, seed=91 + side)
    return f


def leg(side):
    sd = 0 if side > 0 else 50
    hp, kn, an = joint("UpperLeg", side), joint("LowerLeg", side), joint("Foot", side)
    segs = [Seg(hp, kn, side, (0.130, 0.178), (0.140, 0.194), (0.075, 0.078), bow=(0.006, -0.010), ext=(0.16, 0.08), seed=sd + 201),
            Seg(kn, an, side, (0.140, 0.196), (0.160, 0.210), (0.075, 0.080), bow=(0.004, 0.010), ext=(0.08, 0.06), seed=sd + 211)]
    ch = Chain(("Left" if side > 0 else "Right") + "Leg", side, segs, 0.170, seed=sd + 200, extra=foot_form_fn(side), extra_k=0.11)
    ch.extra_lo = np.array([an[0] + side * 0.005 - 0.24, -0.33, -0.02])
    ch.extra_hi = np.array([an[0] + side * 0.005 + 0.24, 0.34, 0.30])
    rows = [(0.990, 0.110), (0.770, 0.118), (0.550, 0.112), (0.350, 0.100), (0.240, 0.070)]
    big = {0: [(95, 0.068, 0.26)], 1: [(70, 0.080, 0.32), (-100, 0.058, 0.22)], 2: [(160, 0.056, 0.22), (40, 0.066, 0.24)],
           3: [(100, 0.056, 0.16)]}
    for k, (z0, amp) in enumerate(rows):
        last = k == len(rows) - 1
        ch.rows.append(Row(wave(z0, 0.045, 1.0 + 0.25 * k, sd + 2.1 * k, n=0.030, seed=sd + 231 + k), seed=sd + 240 + 10 * k, amp=amp,
                           width=0.088 + 0.010 * (k % 2), step=0.017, rise=0.22 if not last else 0.10, cover=0.88 if not last else 1.0,
                           win=(0.17, 0.86, (0.11, 0.24), (0.040, 0.072)) if not last else (0.16, 0.35, (0.03, 0.07), (0.020, 0.034)),
                           big=big.get(k, ())))
    return ch


# ----------------------------------------------------------------------------- torso and neck

# torso profile: z, centre y, half-width, half-depth, corner radius (measured from the concept)
TORSO = np.array([
    [1.040, 0.035, 0.245, 0.190, 0.100],
    [1.120, 0.038, 0.258, 0.205, 0.100],
    [1.220, 0.040, 0.250, 0.212, 0.100],
    [1.330, 0.040, 0.236, 0.215, 0.100],
    [1.420, 0.040, 0.224, 0.245, 0.100],
    [1.520, 0.030, 0.250, 0.262, 0.100],
    [1.630, 0.020, 0.282, 0.272, 0.100],
    [1.740, 0.016, 0.305, 0.268, 0.105],
    [1.840, 0.012, 0.325, 0.245, 0.110],
    [1.920, 0.016, 0.318, 0.218, 0.110],
    [1.995, 0.030, 0.240, 0.168, 0.100],
])


def trunk_form(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    cy = np.interp(z, TORSO[:, 0], TORSO[:, 1])
    hx = np.interp(z, TORSO[:, 0], TORSO[:, 2])
    hy = np.interp(z, TORSO[:, 0], TORSO[:, 3])
    r = np.interp(z, TORSO[:, 0], TORSO[:, 4])
    q = np.stack([z * 3.0, np.full(len(z), 0.37), np.zeros(len(z))], 1)
    hx = hx * (1.0 + 0.03 * S.fbm(q, 1.0, 2, seed=801))
    F = S.rrect2(x - 0.008 * S.fbm(q, 1.0, 2, seed=802), y - cy, hx, hy, r)
    # the roof: a rounded hump behind the neck sloping down to the shoulders; the hips' underside
    top = 1.950 + 0.112 * S.sstep(0.34, 0.10, np.abs(x)) * S.sstep(0.22, 0.04, y) + 0.022 * S.sstep(0.0, 0.16, y) - 0.04 * S.sstep(0.0, -0.20, y)
    F = S.smax(F, z - top, 0.07)
    F = S.smax(F, 1.035 - z, 0.04)
    # hips: round masses over the thighs' balls
    for sx in (-1, 1):
        F = S.smin(F, S.ellipsoid(P, (sx * 0.135, 0.040, 1.150), (0.150, 0.200, 0.125)), 0.06)
    return F


def torso_w(P):
    """Metres round the torso from the front centre (+ toward the creature's left)."""
    cy = np.interp(P[:, 2], TORSO[:, 0], TORSO[:, 1])
    return np.arctan2(P[:, 0], -(P[:, 1] - cy)) * TORSO_R


TORSO_R = 0.30
TORSO_LOOP = 2 * math.pi * TORSO_R


def neck_axis():
    a = np.array([0.0, -0.040, 1.830])
    b = head_to_world(np.array([H.BALL["c"]]))[0] + np.array([0.0, 0.040, 0.010])
    return a, b


def neck_form(P):
    """The neck: short and thick, leaning well forward from the top of the chest into the back of
    the skull."""
    a, b = neck_axis()
    L = float(np.linalg.norm(b - a))
    ax = (b - a) / L
    d = P - a
    s = d @ ax
    q = d - s[:, None] * ax[None]
    yv = np.cross(ax, X)
    t = np.clip(s / L, 0, 1)
    F = S.rrect2(q @ X, q @ yv, 0.155 - 0.005 * t, 0.120 - 0.025 * t, 0.060)     # a column into the skull base
    return S.smax(F, np.maximum(s - (L - 0.010), -0.20 - s), 0.040)


def torso_shape(P):
    return S.smin(trunk_form(P), neck_form(P), 0.080)


def v_field(P):
    """The chest opening: heart-shaped, the plates of the upper chest hanging over its top in a
    broad M of lobes (a long tongue at the sternum), its sides curving in to a point above the
    crotch.  Positive inside (metres)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    out = np.full(len(P), -1.0)
    m = (y < -0.04) & (z > 1.10) & (z < 1.80) & (np.abs(x) < 0.36)
    if not m.any():
        return out
    x, z, Q = x[m], z[m], P[m]
    xr = x - 0.010
    tip_z, cor_x, cor_z = 1.215, 0.228, 1.660
    # sides: from the corners curving in (convex, heart-like) to the tip
    t = np.clip((cor_z - z) / (cor_z - tip_z), 0.0, 1.0)
    half = cor_x * (1.0 - t ** 1.45) ** 0.85 * (1.0 + 0.10 * np.sin(2.6 * t + 0.4))
    sides = half - np.abs(xr + 0.012 * t * np.sign(xr))
    sides = sides - C.leaf(z * 1.15 + 2.0 * (xr > 0), 0.034, 0.050, seed=341, sharp=(1.8, 2.9), minor=0.35) * S.sstep(0.0, 0.15, t)
    # top: the M - each half an arc sagging toward the middle, lobed; the sternum tongue
    u = np.clip(np.abs(xr) / cor_x, 0, 1)
    ztop = cor_z - 0.050 * (1.0 - u) ** 1.5 + 0.012 * np.sin(5.0 * u)
    ztop = ztop - C.leaf(xr + 0.40, 0.055, 0.058, seed=331, sharp=(1.7, 2.5), minor=0.40)
    tongue = 0.135 * np.clip(1.0 - np.abs(xr) / 0.040, 0, 1) ** 1.6
    T = np.minimum(np.minimum(ztop - tongue - z, sides), z - (tip_z - 0.02))
    T = np.minimum(T, 0.09)
    T += 0.014 * S.fbm(np.stack([x * 6.0, z * 5.0, Q[:, 1] * 3.0], 1), 1.0, 2, seed=311)
    out[m] = T
    return out


# placed openings on the torso: (centre, outward normal, long axis, half-length, half-width, seed)
TORSO_TEAR_SPECS = [
    ((0.300, 0.020, 1.420), (1, 0, 0), (0, 0.10, 1), 0.150, 0.050, 301),       # flanks
    ((-0.300, -0.030, 1.300), (-1, 0, 0), (0, -0.10, 1), 0.130, 0.046, 302),
    ((-0.130, 0.215, 1.640), (0, 1, 0), (0.15, 0, 1), 0.110, 0.046, 303),      # shoulder blades
    ((0.140, 0.215, 1.660), (0, 1, 0), (-0.15, 0, 1), 0.105, 0.044, 304),
    ((0.010, 0.208, 1.420), (0, 1, 0), (0.05, 0, 1), 0.120, 0.050, 305),       # middle of the back
    ((-0.200, -0.180, 1.330), (-0.3, -1, 0), (0.1, 0, 1), 0.085, 0.036, 306),  # belly, beside the V
    ((0.215, -0.175, 1.360), (0.3, -1, 0), (-0.1, 0, 1), 0.090, 0.036, 307),
]
TORSO_TEARS = None


def torso_tears(P, layer):
    global TORSO_TEARS
    if TORSO_TEARS is None:
        TORSO_TEARS = []
        for c, n, u, a, b, sd in TORSO_TEAR_SPECS:
            p, nn = H.on_surface(torso_shape, c)
            TORSO_TEARS.append(C.Tear(p, nn, u, a, b, jag=0.010, shards=0.016, seed=sd, reach=0.11, wobble=0.22, p=1.7))
        a, b = neck_axis()
        ax = b - a
        TORSO_TEARS += [
            C.Tear(a + ax * 0.55 + np.array([0.135, 0.0, 0.0]), (1, 0, 0), ax, 0.075, 0.032, jag=0.010, shards=0.012, seed=501),
            C.Tear(a + ax * 0.45 + np.array([-0.135, 0.01, 0.0]), (-1, 0, 0), ax, 0.080, 0.030, jag=0.010, shards=0.012, seed=502),
        ]
    return np.maximum(v_field(P), C.tear_union(TORSO_TEARS, P, layer))


def torso_ropes(P, F, t):
    """In the V: a fan of ropes converging on a point below its tip; on the neck: ropes up into the
    skull; elsewhere: vertical, round the body."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    depth = -F
    ax_, az_ = 0.010, 1.08
    rr = np.hypot(x - ax_, z - az_)
    phi = np.arctan2(x - ax_, z - az_)
    cf = C.ropes(depth, phi * 0.30, rr, r=0.0140, spacing=0.033, axis_depth=t + 0.0150, seed=401, pitch=0.13)
    cy = np.interp(z, TORSO[:, 0], TORSO[:, 1])
    th = np.arctan2(y - cy, x)
    cs = C.ropes(depth, th * 0.27, z, r=0.0130, spacing=0.031, axis_depth=t + 0.0140, seed=402, pitch=0.13)
    out = np.where((y < -0.08) & (z < 1.72) & (np.abs(x) < 0.30), cf, cs)
    a, b = neck_axis()
    nax = (b - a) / np.linalg.norm(b - a)
    d = P - a
    s = d @ nax
    q = d - s[:, None] * nax[None]
    thn = np.arctan2(q @ np.cross(nax, X), q @ X)
    cn = C.ropes(depth, (thn + 2.0 * s) * 0.13, s, r=0.0110, spacing=0.026, axis_depth=t + 0.011, seed=503, pitch=0.11)
    return np.where(z > 1.88 + 0.30 * np.maximum(-y - 0.05, 0), cn, out)


def _torso_rows():
    rows = []
    # (front height, back height, lobe length, seed): the waist's edge hangs over the thighs
    spec = [(1.900, 1.915, 0.100, 10), (1.710, 1.750, 0.112, 20), (1.520, 1.570, 0.110, 30), (1.335, 1.395, 0.108, 40),
            (1.150, 1.215, 0.104, 60)]
    big = {1: [(150, 0.056, 0.20), (-120, 0.048, 0.18)], 2: [(-150, 0.058, 0.22), (175, 0.050, 0.18), (95, 0.046, 0.16)],
           3: [(120, 0.050, 0.18), (-95, 0.046, 0.16)]}
    for k, (zf, zb, amp, sd) in enumerate(spec):
        def base(P, th, zf=zf, zb=zb, sd=sd):
            back = 0.5 - 0.5 * np.cos(th)                     # 0 at the front centre, 1 at the back
            return S.lerp(zf, zb, back) + 0.034 * np.sin(2.0 * th + sd) + 0.026 * S.fbm(P, 4.0, 2, seed=850 + sd)
        rows.append(Row(base, seed=860 + sd, amp=amp, width=0.088, step=0.019, rise=0.21, cover=0.90,
                        win=(0.16, 0.84, (0.11, 0.24), (0.040, 0.071)), big=big.get(k, ())))
    return rows


TORSO_ROWS = _torso_rows()


class Torso:
    name, side, seed, t = "Torso", 0, 800, 0.040

    def shape(self, P):
        return torso_shape(P)

    def field(self, P, detail=1.0, parts=False):
        core0 = torso_shape(P)
        F = body_decay(P, core0, self.seed, detail) if detail > 0 else core0
        cy = np.interp(P[:, 2], TORSO[:, 0], TORSO[:, 1])
        th = np.arctan2(P[:, 0], -(P[:, 1] - cy))
        w = th * TORSO_R
        T = np.full(len(P), -1.0)
        front = (P[:, 1] < -0.10) & (np.abs(P[:, 0]) < 0.26) & (P[:, 2] > 1.17) & (P[:, 2] < 1.69)
        for row in TORSO_ROWS:
            F, Tr = row.apply(F, P, th, w, TORSO_R, TORSO_LOOP)
            T = np.maximum(T, np.where(front, -1.0, Tr))          # the V takes the front of the chest
        Tk = [TEAR_GAIN * np.maximum(torso_tears(P, k), T) - C_TAU[k] for k in range(3)]
        core = F + T_BASE
        near = Tk[0] > -0.06
        if near.any():
            core[near] = np.minimum(core[near], torso_ropes(P[near], core0[near], self.t))
        D, crust = C.combine(F, Tk, [self.t * 0.33, self.t * 0.66, T_BASE], core)
        if parts:
            return dict(D=D, F=F, F0=core0, crust=crust, core=core)
        return D

    def bbox(self):
        a, b = neck_axis()
        return np.array([-0.50, -0.40, 0.92]), np.array([0.50, 0.32, max(2.10, b[2] + 0.12)])


# ----------------------------------------------------------------------------- assembly

def pieces(which=None):
    """All body pieces (world, bind pose): (name, the bone it follows, piece)."""
    out = [("Torso", "Chest", Torso())]
    for side, nm in ((1, "Left"), (-1, "Right")):
        out.append((nm + "Arm", nm + "UpperArm", arm(side)))
        out.append((nm + "Leg", nm + "UpperLeg", leg(side)))
    if which:
        out = [o for o in out if o[0] in which]
    return out


def tags(piece, P, N):
    c = piece.field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.06)
    mat[c["core"] < c["crust"] - 2e-4] = C.TENDON
    wall = C.wall_factor(piece.shape, P, N)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


def build_piece(piece, h=0.0025, detail=1.0, verbose=True):
    lo, hi = piece.bbox()
    V, F = S.mesh_field(lambda P: piece.field(P, detail), lo, hi, h, verbose=verbose)
    V, F = S.clean(V, F)
    return V, F, tags(piece, V, S.vertex_normals(V, F))

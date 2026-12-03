"""Green Stalker v2 refinement - the body: torso (with the neck), two continuous arms, two continuous
legs with plinth feet.

What changed from the first reconstruction, whose body read as a stone golem in segmented armour:

* no separate shoulder blocks: the shoulder is simply the top of the arm's column - no wider than
  the arm, flat-topped like the concept's - and the torso's yoke runs level into it from the neck.
  A thick outer layer of plating covers the yoke and the upper chest and back, and another the top
  of each arm; both end in ragged edges torn into long hanging shards (over the top of the V, the
  back and the outside of each upper arm), so the neck, shoulders and upper torso read as one mass
  under one torn hide;
* no cuffs or stacked segments: each arm is one column from the shoulder to the end of the blunt,
  fingerless hand, each leg one column from the hip into its plinth foot.  The columns bow a little,
  taper, and their sections wander, so they read as grown rather than built;
* the chest opening is a large, lopsided V; the chest plate's torn lip hangs into it in pointed
  shards, the fibres inside converging downward; under the torn lips of the shoulder plates and of
  the waist (whose shards hang over the thighs) the plating beneath is torn away in patches, so the
  shards hang in front of dark fibres; more openings on the flanks, the back, the neck and every
  limb, with steep torn walls stepping down through the layers of plating to bundles of fibres;
* the plating is decayed organic matter - broad, fairly flat plates meeting in low crisp steps,
  dense pores, pits, chips flaked out, thin layers worn away - not tiles of cracked stone or clay.

The skeleton J - and with it the proportions, the arm lengths (equal on both sides) and the rig -
is v2's.  Every piece is a signed-distance field over world points in the bind pose (+x = the
creature's left, -y = front, +z = up, metres).
"""
import math
import numpy as np
import gsr_sdf as S
import gsr_crust as C
import gsr_head as H

X, Y, Z = np.eye(3)

# ----------------------------------------------------------------------------- skeleton (world, bind pose)

HEAD_PITCH = H.POSE_PITCH               # degrees, face turned down (rotation about +x)
HEAD_T = np.array([0.0, -0.295, 2.130])  # where the head frame's origin goes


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


TEAR_GAIN = 5.0                 # tear fields are steepened: openings with near-vertical, torn walls
C_TAU = (0.0, 0.020, 0.045)     # each deeper layer of plating opens a little less (gained units)
C_BASE = 0.066                  # the core's depth under the plating's outer surface (limbs)
T_BASE = 0.078                  # (torso: thicker plating, deeper openings)


def plate(F, P, edge, step=0.012):
    """A thick outer layer of plating over everything above a ragged edge (heights per point): the
    surface there stands `step` proud, ending in a torn lip."""
    return F - step * S.sstep(-0.0022, 0.0022, P[:, 2] - edge)


class Sheet:
    """A torn sheet of plating lying over the surface like a shingle: thickest at its torn lower edge
    (step metres proud), thinning to nothing `rise` metres above it, present only in patches (about
    `cover` of the way round); its edge hangs from height base(P, th) in pointed shards (amp, scale),
    and under the edge the plating beneath is torn open in patches, so the shards hang in front of
    dark fibres."""

    def __init__(self, base, amp=0.10, scale=7.0, seed=0, rise=0.16, cover=0.6, step=0.020, lip_cover=0.42, lip=(0.030, 0.090)):
        self.base, self.amp, self.scale, self.seed = base, amp, scale, seed
        self.rise, self.cover, self.step, self.lip_cover, self.lip = rise, cover, step, lip_cover, lip

    def apply(self, F, P, th, w):
        """Returns (F with the sheet, the opening field under its lip)."""
        z = P[:, 2]
        edge = self.base(P, th) - C.shards(w, self.amp, scale=self.scale, seed=self.seed, fine=0.12)
        mask = S.sstep(-0.05, 0.05, S.fbm(P, 2.6, 2, seed=self.seed + 1) - S.lerp(0.25, -0.25, self.cover))
        dz = z - edge
        thick = self.step * mask * S.sstep(-0.0022, 0.0022, dz) * (1.0 - S.sstep(0.0, self.rise, dz))
        T = C.lip_tear(-dz, w, P, self.lip[0], self.lip[1], seed=self.seed + 2, cover=self.lip_cover)
        T = np.minimum(T, (mask - 0.5) * 0.10)
        return F - thick, T


def body_decay(P, F, seed, amp=1.0):
    return C.decay_plates(P, F, seed, amp=amp, size=1.0, grain=Z)


# ----------------------------------------------------------------------------- limb columns

class Seg:
    """One part of a limb column, joint a to joint b: a rounded-rectangle section, half-sizes h0 at a
    and h1 at b (x outward, y forward), corner radii r = (at a, at b); it bows by bow = (outward,
    forward) at mid-length, its axis and section wander slowly (wander metres), and it runs ext =
    (above a, below b) past its joints so neighbouring parts overlap and merge; shift = (at a, at b)
    moves the section outward off the bone (the flared forearms and hands, the splayed shins)."""

    def __init__(self, a, b, side, h0, h1, r, bow=(0.0, 0.0), ext=(0.07, 0.07), cap=0.040, wander=0.012, seed=0, shift=(0.0, 0.0)):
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
        k = 1.0 + 0.09 * S.fbm(q * 1.6, 1.0, 2, seed=self.seed + 2)
        return cx, cy, hx * k, hy * k, r

    def form(self, P):
        x, y, s = self.local(P)
        cx, cy, hx, hy, r = self.section(s)
        F = S.rrect2(x - cx, y - cy, hx, hy, r)
        return S.smax(F, np.maximum(-self.ext[0] - s, s - (self.L + self.ext[1])), self.cap)


def limb_tear(chain, i, s, theta, a, b, seed, jag=0.012, shards=0.020):
    """An opening on part i of a chain: s along that part (metres from its upper joint), theta round
    it (degrees: 0 outward, 90 front, 180 inward, -90 back), half-length a along it, half-width b."""
    sg = chain.segs[i]
    th = math.radians(theta)
    d = sg.out * math.cos(th) + sg.front * math.sin(th)
    c = sg.a + sg.ax * s
    # march in from outside along -d to the column's surface
    ts = np.linspace(0.40, 0.0, 400)
    f = chain.shape(c[None, :] + ts[:, None] * d[None, :])
    j = int(np.argmax(f < 0))
    p = c + ts[max(j - 1, 0)] * d
    n = H.on_surface(chain.shape, p)[1]
    return C.Tear(p, n, sg.ax, a, b, jag=jag, shards=shards, seed=seed, reach=0.11, wobble=0.30, p=2.2)


class Chain:
    """A limb as one continuous column: its parts merged smoothly; the top either flat (the arm: its
    top is the shoulder) or rounded about the first pivot (the leg: a ball joint under the torso's hip
    block); an optional extra form (the foot)."""

    def __init__(self, name, side, segs, dome_R, seed, t=0.030, extra=None, twist=3.0):
        self.name, self.side, self.segs, self.dome_R = name, side, segs, dome_R
        self.seed, self.t, self.extra, self.twist = seed, t, extra, twist
        self.s0 = np.concatenate([[0.0], np.cumsum([sg.L for sg in segs])])[:-1]
        self.Rm = float(np.mean([np.mean(np.concatenate([sg.h0, sg.h1])) for sg in segs]))
        self.tears, self.plate_edge, self.top, self.lips, self.sheets = [], None, None, [], []

    def shape(self, P):
        F = None
        for sg in self.segs:
            f = sg.form(P)
            F = f if F is None else S.smin(F, f, 0.055)
        if self.dome_R:
            a = self.segs[0].a
            s = (P - a) @ self.segs[0].ax
            rr = np.linalg.norm(P - a, axis=1)
            F = S.smax(F, np.minimum(-s, rr - self.dome_R), 0.020)
        if self.top is not None:
            F = S.smax(F, P[:, 2] - self.top(P), 0.045)
        if self.extra is not None:
            F = S.smin(F, self.extra(P), 0.030)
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
        lipT = np.full(len(P), -1.0)
        if self.plate_edge is not None:
            edge = self.plate_edge(P, th, w)
            F = plate(F, P, edge, 0.024)
            lipT = C.lip_tear(edge - P[:, 2], w, P, 0.030, 0.10, seed=self.seed + 41, cover=0.50)
        for lip in self.lips:                       # openings under someone else's torn lip (the waist's)
            lipT = np.maximum(lipT, lip(P, w))
        for sh in self.sheets:
            F, T = sh.apply(F, P, th, w)
            lipT = np.maximum(lipT, T)
        Tk = [TEAR_GAIN * np.maximum(C.tear_union(self.tears, P, k), lipT) - C_TAU[k] for k in range(3)]
        core = F + C_BASE
        near = Tk[0] > -0.06
        if near.any():
            w = (th[near] + self.twist * s[near]) * self.Rm
            cd = C.ropes(-F0[near], w, s[near], r=0.0135, spacing=0.034, axis_depth=self.t + 0.0145, seed=self.seed + 7)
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
            lo = np.minimum(lo, a - self.dome_R - 0.03)
            hi = np.maximum(hi, a + self.dome_R + 0.03)
        if self.extra is not None:
            lo = np.minimum(lo, self.extra_lo)
            hi = np.maximum(hi, self.extra_hi)
        return lo, hi


def arm(side):
    sd = 0 if side > 0 else 50
    sh, el, wr, he = joint("UpperArm", side), joint("LowerArm", side), joint("Hand", side), joint("HandEnd", side)
    segs = [Seg(sh, el, side, (0.152, 0.158), (0.143, 0.150), (0.060, 0.048), bow=(0.016, -0.008), ext=(0.26, 0.08), cap=0.040, seed=sd + 101),
            Seg(el, wr, side, (0.145, 0.150), (0.160, 0.146), (0.046, 0.042), bow=(0.008, 0.014), ext=(0.08, 0.07), seed=sd + 111, shift=(0.0, 0.032)),
            Seg(wr, he, side, (0.162, 0.146), (0.184, 0.166), (0.044, 0.052), bow=(-0.006, 0.012), ext=(0.06, 0.035), cap=0.050, seed=sd + 121, shift=(0.032, 0.052))]
    ch = Chain(("Left" if side > 0 else "Right") + "Arm", side, segs, None, seed=sd + 100)
    # the shoulder: the column's top, cut level (sloping a little down to the outside), not a dome
    ch.top = lambda P: 1.905 - 0.035 * np.clip((np.abs(P[:, 0]) - 0.42) / 0.22, 0, 1) + 0.006 * S.fbm(P, 6.0, 2, seed=sd + 133)
    if side > 0:
        ch.tears = [limb_tear(ch, 0, 0.25, 30, 0.215, 0.110, 1), limb_tear(ch, 0, 0.40, -75, 0.090, 0.056, 2),
                    limb_tear(ch, 1, 0.21, 60, 0.200, 0.104, 3), limb_tear(ch, 1, 0.33, 160, 0.085, 0.052, 4),
                    limb_tear(ch, 1, 0.06, -20, 0.045, 0.030, 6), limb_tear(ch, 2, 0.12, -95, 0.065, 0.042, 5),
                    limb_tear(ch, 0, 0.12, 120, 0.070, 0.045, 7), limb_tear(ch, 2, 0.14, 40, 0.060, 0.040, 8)]
    else:
        ch.tears = [limb_tear(ch, 0, 0.27, 45, 0.225, 0.106, 51), limb_tear(ch, 0, 0.14, -120, 0.095, 0.056, 52),
                    limb_tear(ch, 1, 0.18, 20, 0.185, 0.108, 53), limb_tear(ch, 1, 0.30, 115, 0.088, 0.055, 54),
                    limb_tear(ch, 1, 0.36, -35, 0.042, 0.028, 56), limb_tear(ch, 2, 0.10, -60, 0.060, 0.040, 55),
                    limb_tear(ch, 0, 0.36, 150, 0.065, 0.042, 57), limb_tear(ch, 2, 0.15, 75, 0.058, 0.038, 58)]

    def shoulder_edge(P, th, w):
        """The shoulder plate's torn lip: lowest down the outside of the arm, higher at the front and back,
        highest on the inside where the torso's yoke meets the arm; long pointed shards hang from it."""
        base = 1.860 - 0.045 * np.cos(th) + 0.020 * S.fbm(P, 5.0, 2, seed=sd + 131)
        return base - C.shards(w, 0.160, scale=7.0, seed=sd + 132, fine=0.15)
    ch.plate_edge = shoulder_edge
    ch.sheets = [Sheet(lambda P, th: 1.570 + 0.040 * np.sin(1.3 * th + sd) + 0.02 * S.fbm(P, 4.0, 2, seed=sd + 141),
                       amp=0.15, scale=6.5, seed=sd + 142, rise=0.22, cover=0.62),
                 Sheet(lambda P, th: 1.200 + 0.045 * np.sin(1.1 * th + 2.0 + sd) + 0.02 * S.fbm(P, 4.0, 2, seed=sd + 151),
                       amp=0.15, scale=7.0, seed=sd + 152, rise=0.22, cover=0.58),
                 Sheet(lambda P, th: 0.905 + 0.035 * np.sin(1.4 * th + 4.0 + sd) + 0.02 * S.fbm(P, 4.0, 2, seed=sd + 161),
                       amp=0.12, scale=7.5, seed=sd + 162, rise=0.18, cover=0.50, lip_cover=0.35)]
    return ch


def foot_form_fn(side):
    an = joint("Foot", side)

    def f(P):
        cx, cy = an[0] + side * 0.066, -0.040
        base = S.rbox(P, (cx, cy, 0.075), (0.178, 0.268, 0.075), 0.030)
        shelf = S.rbox(P, (cx - side * 0.010, cy + 0.012, 0.188), (0.160, 0.232, 0.058), 0.035)
        F = S.smin(base, shelf, 0.012)
        # chunky, uneven edges: the plinth is a lump of the same plating, not a cut block
        return F + 0.010 * S.fbm(P, 4.0, 2, seed=91 + side)
    return f


def leg(side):
    sd = 0 if side > 0 else 50
    hp, kn, an = joint("UpperLeg", side), joint("LowerLeg", side), joint("Foot", side)
    segs = [Seg(hp, kn, side, (0.128, 0.160), (0.142, 0.160), (0.050, 0.046), bow=(0.006, -0.012), ext=(0.18, 0.08), seed=sd + 201, shift=(-0.012, 0.004)),
            Seg(kn, an, side, (0.143, 0.160), (0.156, 0.160), (0.046, 0.042), bow=(0.004, 0.010), ext=(0.08, 0.10), seed=sd + 211, shift=(0.004, 0.044))]
    ch = Chain(("Left" if side > 0 else "Right") + "Leg", side, segs, 0.172, seed=sd + 200, extra=foot_form_fn(side))
    ch.extra_lo = np.array([an[0] + side * 0.066 - 0.22, -0.34, -0.02])
    ch.extra_hi = np.array([an[0] + side * 0.066 + 0.22, 0.27, 0.30])
    ch.lips = [lambda P, w: C.lip_tear(waist_edge(P) - P[:, 2], w, P, 0.030, 0.10, seed=sd + 241, cover=0.55)]
    ch.sheets = [Sheet(lambda P, th: 0.840 + 0.040 * np.sin(1.2 * th + sd) + 0.02 * S.fbm(P, 4.0, 2, seed=sd + 251),
                       amp=0.15, scale=6.5, seed=sd + 252, rise=0.22, cover=0.60),
                 Sheet(lambda P, th: 0.500 + 0.035 * np.sin(1.3 * th + 2.5 + sd) + 0.02 * S.fbm(P, 4.0, 2, seed=sd + 261),
                       amp=0.14, scale=7.0, seed=sd + 262, rise=0.20, cover=0.55)]
    if side > 0:
        ch.tears = [limb_tear(ch, 0, 0.22, 95, 0.200, 0.106, 11), limb_tear(ch, 0, 0.12, 5, 0.090, 0.055, 12),
                    limb_tear(ch, 1, 0.17, 75, 0.165, 0.090, 13), limb_tear(ch, 1, 0.24, -160, 0.075, 0.045, 14),
                    limb_tear(ch, 0, 0.36, -60, 0.045, 0.030, 15)]
    else:
        ch.tears = [limb_tear(ch, 0, 0.25, 80, 0.210, 0.104, 61), limb_tear(ch, 0, 0.33, -150, 0.095, 0.055, 62),
                    limb_tear(ch, 1, 0.19, 100, 0.155, 0.095, 63), limb_tear(ch, 1, 0.10, -25, 0.070, 0.044, 64),
                    limb_tear(ch, 1, 0.30, 20, 0.042, 0.028, 65)]
    return ch


# ----------------------------------------------------------------------------- torso and neck

# torso profile: z, centre y, half-width, half-depth, corner radius (v2's)
TORSO = np.array([
    [1.050, 0.032, 0.300, 0.186, 0.090],
    [1.120, 0.032, 0.312, 0.196, 0.085],
    [1.250, 0.028, 0.300, 0.196, 0.080],
    [1.400, 0.018, 0.302, 0.210, 0.080],
    [1.550, 0.004, 0.312, 0.225, 0.080],
    [1.680, -0.012, 0.338, 0.235, 0.080],
    [1.800, -0.026, 0.356, 0.228, 0.085],
    [1.890, -0.030, 0.336, 0.186, 0.090],
    [1.970, -0.022, 0.282, 0.150, 0.100],
])


def trunk_form(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    cy = np.interp(z, TORSO[:, 0], TORSO[:, 1])
    hx = np.interp(z, TORSO[:, 0], TORSO[:, 2])
    hy = np.interp(z, TORSO[:, 0], TORSO[:, 3])
    r = np.interp(z, TORSO[:, 0], TORSO[:, 4])
    # the outline wanders a little: grown, not cut
    q = np.stack([z * 3.0, np.full(len(z), 0.37), np.zeros(len(z))], 1)
    hx = hx * (1.0 + 0.04 * S.fbm(q, 1.0, 2, seed=801))
    F = S.rrect2(x - 0.010 * S.fbm(q, 1.0, 2, seed=802), y - cy, hx, hy, r)
    # the roof slopes down from the neck to the shoulders; flat bottom between the hips
    top = 1.985 - 0.20 * np.maximum(np.abs(x) - 0.14, 0)
    F = S.smax(F, z - top, 0.06)
    F = S.smax(F, 1.040 - z, 0.04)
    # a flat, near-vertical back slab; the chest pushes forward; its top edge bevelled back under the jaw
    F = S.smax(F, y - (0.215 + 0.01 * S.sstep(1.0, 1.5, z)), 0.03)
    F = S.smax(F, S.plane(P, (0, -0.140, 1.955), (0, -0.70, 0.71)), 0.05)
    # hip blocks over the thighs' balls; the plating's lower edge is torn into shards hanging over the thighs
    for sx in (-1, 1):
        F = S.smin(F, S.rbox(P, (sx * 0.165, 0.030, 1.160), (0.150, 0.190, 0.120), 0.07), 0.07)
    F = S.smax(F, waist_edge(P) - z, 0.004)
    return F


def torso_w(P):
    """Metres round the torso from the front centre (+ toward the creature's left)."""
    cy = np.interp(P[:, 2], TORSO[:, 0], TORSO[:, 1])
    return np.arctan2(P[:, 0], -(P[:, 1] - cy)) * 0.30


def waist_edge(P):
    """The torn lower edge of the torso's plating: lowest at the front and back centre (over the crotch),
    higher over the outside of the hips; long pointed shards hang from it over the thighs."""
    ax = np.abs(P[:, 0])
    base = 1.070 + 0.050 * S.sstep(0.10, 0.30, ax) + 0.012 * S.fbm(P, 6.0, 2, seed=812)
    return base - C.shards(torso_w(P), 0.150, scale=6.5, seed=813, fine=0.15)


def neck_axis():
    a = np.array([0.0, -0.030, 1.840])
    b = head_to_world(np.array([H.BALL["c"]]))[0] + np.array([0.0, 0.030, -0.020])
    return a, b


def neck_form(P):
    """The neck: a thick column leaning forward from the shoulders into the back of the skull."""
    a, b = neck_axis()
    L = float(np.linalg.norm(b - a))
    ax = (b - a) / L
    d = P - a
    s = d @ ax
    q = d - s[:, None] * ax[None]
    yv = np.cross(ax, X)
    t = np.clip(s / L, 0, 1)
    F = S.rrect2(q @ X, q @ yv, 0.152 - 0.034 * t, 0.112 - 0.037 * t, 0.055)
    return S.smax(F, np.maximum(s - (L - 0.010), -0.20 - s), 0.040)


def torso_shape_core(P):
    return S.smin(trunk_form(P), neck_form(P), 0.070)


def torso_plate_edge(P):
    """The torn lip of the thick outer plating over the yoke, the upper chest and the upper back:
    on the chest it frames the top of the V (lower toward the sides), its shards hanging into it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    chest = S.sstep(-0.04, -0.15, y)
    back = S.sstep(0.04, 0.15, y)
    side = 1.0 - np.maximum(chest, back)
    base = chest * (1.735 - 0.050 * np.clip(ax / 0.30, 0, 1)) + back * 1.745 + side * 1.805
    base = base + 0.020 * S.fbm(P * np.array([1.0, 1.0, 0.3]), 4.5, 2, seed=851)
    return base - C.shards(torso_w(P), 0.150, scale=6.0, seed=852, fine=0.15)


def torso_shape(P):
    return torso_shape_core(P)


def v_field(P):
    """The large chest opening: a lopsided V - its left edge steeper than its right, its tip off
    centre, a tongue of plating hanging into it from the sternum - with a wandering, ragged outline
    and long pointed tongues hanging from its upper edge.  Positive inside (metres)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    tip = np.array([0.030, 1.175])
    pl, pr = np.array([0.275, 1.700]), np.array([-0.295, 1.675])
    out = np.full(len(P), -1.0)
    m = (y < -0.05) & (z > 1.05) & (z < 1.82) & (np.abs(x) < 0.40)
    if not m.any():
        return out
    x, z, Q = x[m], z[m], P[m]

    def inside(p0, p1, sgn):
        d = p1 - p0
        n = np.array([-d[1], d[0]]) * sgn
        n /= np.linalg.norm(n)
        return (x - p0[0]) * n[0] + (z - p0[1]) * n[1]
    dl = inside(tip, pl, 1.0)
    dr = inside(tip, pr, -1.0)
    ztop = np.interp(x, [pr[0], pl[0]], [pr[1], pl[1]])
    T = np.minimum(np.minimum(ztop - z, dl), dr)
    T = np.minimum(T, 0.09)
    # the sternum tongue: a thin, crooked point of plating hanging into the V
    tc = 0.045 + 0.018 * np.clip((1.68 - z) / 0.14, 0, 1)
    tongue = 0.020 * np.clip((z - 1.54) / 0.14, 0, 1) - np.abs(x - tc)
    T = np.minimum(T, np.maximum(-tongue, 1.54 - z))
    # wandering outline, ragged edge, hanging shards on the upper edge
    T += 0.024 * S.fbm(np.stack([x * 5.0, z * 4.0, Q[:, 1] * 3.0], 1), 1.0, 2, seed=311)
    T += 0.010 * S.fbm(np.stack([x * 16.0, z * 13.0, Q[:, 1] * 6.0], 1), 1.0, 3, seed=312) / 0.3
    upper = S.sstep(-0.06, 0.02, z - ztop + 0.06)
    stripe = S.fbm(np.stack([x * 30.0, z * 2.5, Q[:, 1] * 3.0], 1), 1.0, 2, seed=313)
    T -= 0.040 * upper * S.sstep(0.10, 0.50, stripe) * S.sstep(0.04, 0.12, np.abs(x - 0.03))
    out[m] = T
    return out


TORSO_TEARS = None


def torso_tears(P, layer):
    global TORSO_TEARS
    if TORSO_TEARS is None:
        TORSO_TEARS = [
            # flanks
            C.Tear((0.338, 0.030, 1.500), (1, 0, 0), (0, 0.10, 1), 0.185, 0.080, jag=0.016, shards=0.024, seed=301),
            C.Tear((-0.330, -0.050, 1.400), (-1, 0, 0), (0, 0.20, 1), 0.160, 0.074, jag=0.016, shards=0.024, seed=302),
            # back
            C.Tear((-0.120, 0.226, 1.610), (0, 1, 0), (0.30, 0, 1), 0.140, 0.068, jag=0.016, shards=0.022, seed=303),
            C.Tear((0.160, 0.226, 1.320), (0, 1, 0), (-0.25, 0, 1), 0.110, 0.056, jag=0.014, shards=0.020, seed=304),
            C.Tear((0.040, 0.226, 1.840), (0, 1, 0.3), (1, 0, 0.2), 0.090, 0.040, jag=0.012, shards=0.016, seed=308),
            # hips, lower front
            C.Tear((0.300, -0.110, 1.090), (0.6, -0.8, 0), (0, 0, 1), 0.070, 0.040, jag=0.012, shards=0.016, seed=305),
            C.Tear((-0.210, -0.200, 1.270), (0, -1, 0), (0.3, 0, 1), 0.085, 0.044, jag=0.012, shards=0.016, seed=306),
        ]
        a, b = neck_axis()
        ax = b - a
        TORSO_TEARS += [
            C.Tear(a + ax * 0.50 + np.array([0.150, 0.0, 0.0]), (1, 0, 0), ax, 0.080, 0.036, jag=0.010, shards=0.014, seed=501),
            C.Tear(a + ax * 0.40 + np.array([-0.150, 0.01, 0.0]), (-1, 0, 0), ax, 0.085, 0.034, jag=0.010, shards=0.014, seed=502),
            C.Tear(a + ax * 0.55 + np.array([0.0, -0.130, 0.0]), (0, -1, 0.3), ax, 0.075, 0.055, jag=0.010, shards=0.014, seed=503),
        ]
    T = v_field(P)
    return np.maximum(T, C.tear_union(TORSO_TEARS, P, layer))


def torso_ropes(P, F, t):
    """In the V: a fan of ropes converging on a point below its tip; on the neck: ropes up into the
    skull; elsewhere: vertical, round the body."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    depth = -F
    ax_, az_ = 0.030, 1.03
    rr = np.hypot(x - ax_, z - az_)
    phi = np.arctan2(x - ax_, z - az_)
    cf = C.ropes(depth, phi * 0.30, rr, r=0.0145, spacing=0.036, axis_depth=t + 0.0155, seed=401)
    cy = np.interp(z, TORSO[:, 0], TORSO[:, 1])
    th = np.arctan2(y - cy, x)
    cs = C.ropes(depth, th * 0.27, z, r=0.0135, spacing=0.034, axis_depth=t + 0.0145, seed=402)
    out = np.where((y < -0.10) & (z < 1.80), cf, cs)
    a, b = neck_axis()
    nax = (b - a) / np.linalg.norm(b - a)
    d = P - a
    s = d @ nax
    q = d - s[:, None] * nax[None]
    thn = np.arctan2(q @ np.cross(nax, X), q @ X)
    cn = C.ropes(depth, (thn + 2.5 * s) * 0.13, s, r=0.0110, spacing=0.026, axis_depth=t + 0.011, seed=503)
    return np.where(z > 1.86 + 0.25 * np.maximum(-y - 0.05, 0), cn, out)


BELLY = Sheet(lambda P, th: 1.400 + 0.050 * np.sin(1.2 * th + 1.0) + 0.02 * S.fbm(P, 4.0, 2, seed=871),
              amp=0.16, scale=6.0, seed=872, rise=0.24, cover=0.66, step=0.022, lip_cover=0.45)


class Torso:
    name, side, seed, t = "Torso", 0, 800, 0.040

    def shape(self, P):
        return torso_shape(P)

    def field(self, P, detail=1.0, parts=False):
        core0 = torso_shape_core(P)
        F = body_decay(P, core0, self.seed, detail) if detail > 0 else core0
        edge = torso_plate_edge(P)
        F = plate(F, P, edge, 0.026)
        lip = C.lip_tear(edge - P[:, 2], torso_w(P), P, 0.030, 0.10, seed=861, cover=0.50)
        lip = np.where(P[:, 1] < -0.12, -1.0, lip)              # the front has the V instead
        th = np.arctan2(P[:, 0], -(P[:, 1] - np.interp(P[:, 2], TORSO[:, 0], TORSO[:, 1])))
        F, T2 = BELLY.apply(F, P, th, torso_w(P))
        lip = np.maximum(lip, T2)
        Tk = [TEAR_GAIN * np.maximum(torso_tears(P, k), lip) - C_TAU[k] for k in range(3)]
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
        return np.array([-0.56, -0.38, 0.88]), np.array([0.56, 0.31, max(2.06, b[2] + 0.10)])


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

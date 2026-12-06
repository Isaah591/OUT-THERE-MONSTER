"""Green Stalker V5 - the head: V4's, with the eye sockets, the brow and the bone round them rebuilt.

V5 is an eyes-only pass on V4.  V4's eyes read as two large round holes with red lights in them -
goggles.  Here the sockets are cut as cavities worn into the eroded skull rather than holes punched
in it:

* the sockets: cut after the bone's erosion, into the worn surface, so their rims are the broken bone
  itself; an irregular, slightly asymmetric outline (no circle), broken points of bone leaning into
  the opening along the top and outer edges, cracks running out from the rim, an undercut just
  inside it, and a deep narrowing tunnel whose walls darken with depth until the inside is lost;
* the brow: two broken, layered slabs of bone over each socket, level - no angry slant, no frown -
  overhanging the opening and thinning out towards its outer end, plus rough relief round the
  sockets and an uneven fade of the muzzle's guard, so no straight ledge runs between the eyes;
* the eyes: a matte black eyeball far down the tunnel and a very small, dim red pupil on it
  (GS5_pupil, gs5_materials), visible from the front and the three-quarter view, not a lamp.

Everything else - the skull's proportions, the jaw, hinge, teeth, gums, mouth and body - is V4's
(gs5_build carries those objects over from V4's file unchanged).  On the skull itself V5's changes
stay round the eyes: they fade out between 6 and 10 cm behind the face (face_zone), and deeper in the
head V4's own socket tunnels are kept as V4 cut them, with V4's easing of the wear along them
(v4_tunnel_cut, v4_keep_deep) - V4's reached on along the sockets' lines through the head, to the
temples' holes and the back of the skull, and without them those would change.  V4's notes follow.

A dedicated head pass on the V3 model, built to the concept sheet's head-detail panel and the head in
its front, three-quarter and side views (outline measured on the sheet: about 0.40 m wide at the
sockets, 0.52 m from the face to the back of the skull, the crown at 2.35 m).  The anatomy is
rebuilt rather than exaggerated:

* the braincase: an egg-shaped dome, wide over the ears and narrower at the forehead, highest a
  little behind the middle and full at the back, where it comes down over the top of the neck (no
  brim, no rim: a skull, not a helmet); its outer plating eroded in layers and broken through in
  ragged holes - a big one in each temple, behind the socket, as the concept's side view shows;
* the brow: a heavy, uneven ridge over each socket, swelling out of the forehead and overhanging the
  opening, its outer end turning down into the socket's outer rim; a bony bridge between the sockets;
* the sockets: deep, narrowing tunnels with ragged rims, dark far inside, where a dark eyeball
  carries a tiny red pupil;
* the cheekbones: a mass under each socket's outer half, the zygomatic arch running back from it to
  its root above the jaw hinge, a hollowed temple above the arch;
* the upper jaw: the face draws in under the cheekbones to a forward-set muzzle; under it the jaw's
  bone, a U-shaped ridge along the dental arch, comes down into the upper gum and holds a wide,
  rounded U of teeth, a vaulted palate behind them; plating hangs over the teeth's roots in shards;
* gums: a thick fleshy band along each jaw over the bone's edge - the bone runs into it, so gum and
  teeth are held by the jaw, not hung under it - standing proud of the roots, wrapped round each
  tooth in a swollen sleeve, drawn back in places (separate pieces);
* the lower jaw: a heavy U-shaped mandible - deep, squarish chin, plated outer faces whose ragged top
  edge rises round the teeth's roots, its top running up into the lower gum, a gonial angle and a
  broad ramus each side rising to the condyle at the hinge; a dark floor and a tongue inside it;
* teeth: irregular and aged on both jaws - the upper front ones the longest, long canines at the
  corners, shorter along the sides; some leaning, some cracked or snapped, one lost; stained brown
  up from the gum and in streaks, some darker than others;
* the sides of the mouth: walls of stretched fibre and plating between the jaws, and a curtain of the
  same tissue across the throat; they are skinned from the head (top) to the jaw (bottom).

The mouth is modelled closed - the neutral, resting position: the jaws together, the upper teeth
hanging outside the lower ones and the lower teeth rising behind them, so the teeth interlock and
nothing gapes.  The jaw opens about the hinge (JAW_POSES: neutral, partly open, fully open).

Head frame: origin at the cranium's centre, +x = the creature's left, -y = front, +z = up; placed in
the body by gs3_body.head_to_world (as in V3: x widened by HEAD_SX, pitched POSE_PITCH degrees, moved
to HEAD_T), so the head sits on the unchanged neck.

    build(h, detail, only) -> {piece: (V, F, attributes)} in the head frame, neutral pose
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
V3SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), "green_stalker_v3", "src")
if V3SRC not in sys.path:
    sys.path.insert(0, V3SRC)
import numpy as np
from scipy.spatial import cKDTree
import gs3_sdf as S
import gs3_crust as C
import gs3_head as H3                       # V3 helpers: the dental arch, the tooth generator, spheres

POSE_PITCH = H3.POSE_PITCH                   # the head's pitch in the body's pose (V3's), degrees
DOWN_H = H3.DOWN_H

# ----------------------------------------------------------------------------- measurements
VAULT = dict(c=(0.0, 0.030, -0.014), r=(0.204, 0.218, 0.178), p=2.25, pitch=12.0)   # the braincase: an egg, tipped forward
FACE = dict(y0=-0.256, z0=0.0, tilt=23.0, curve=2.4)   # the face's front: leans back a little, curves back at the sides
TAN_FT = math.tan(math.radians(FACE["tilt"]))
# V5: the sockets rebuilt (V4's were near-round openings with a smooth rolled rim and a brow arching
# round each, which read as goggles): irregular cavities whose rims are broken into bone points along
# the top and outer side, opening out behind the rim so the inside falls away into darkness, under a
# level brow (calm, watching: no frown, no surprise)
SOCK = dict(x=0.079, z=-0.019, hx=0.043, hz=0.039, p=2.3, depth=0.125, taper=0.40, conv=0.10,
            tilt=6.0, under=0.12)
# the two sides are not quite alike (an old, damaged skull): size, height, outline and the bone points
# differ a little (+1 = the creature's left)
SIDE = {1: dict(k=1.03, dz=-0.002, seed=3), -1: dict(k=0.98, dz=0.001, seed=8)}
EYE = dict(depth=0.096, r=0.014)             # the eyeball: its centre this far behind the face (V5: smaller, matte black)
PUPIL_R = 0.0017                             # V5: a tiny red point (V4: 3 mm)
HINGE = np.array([0.0, 0.045, -0.120])       # the jaw hinge; axis along x
CONDYLE_X = 0.118
GUM_UP_Z, GUM_LO_Z = -0.086, -0.200          # gum lines at the front, the mouth closed
UPA = H3.Arch(A=0.098, yf=-0.272, yb=0.010, rc=0.074, z=GUM_UP_Z, slope=-0.03, droop=-0.006)   # upper teeth
LOA = H3.Arch(A=0.076, yf=-0.244, yb=0.010, rc=0.060, z=GUM_LO_Z, slope=0.08, droop=-0.004)    # lower teeth
JAW_POSES = {"Neutral": 0.0, "PartlyOpen": 18.0, "FullyOpen": 40.0}    # degrees about the hinge
CHEEK_BUILD = JAW_POSES["PartlyOpen"]        # the cheek walls are modelled here and skinned


def arch_inside(arch, x, y, inset):
    """Like Arch.inside, but the inset may vary point by point."""
    far = arch.yb + 1.0
    yc, hy = (arch.yf + far) / 2, (far - arch.yf) / 2
    inset = np.asarray(inset, float)
    return S.rrect2(x, y - yc, arch.A - inset, hy - inset, np.maximum(arch.rc - inset, 0.004))


_TREES2 = {}


def arch_s(arch, x, y):
    """Arc length along the arch of the arch point nearest each (x, y)."""
    t = _TREES2.get(id(arch))
    if t is None:
        t = _TREES2[id(arch)] = cKDTree(arch.P)
    i = t.query(np.stack([x, y], 1), workers=4)[1]
    return arch.s[np.clip(i, 0, len(arch.s) - 1)]


def face_y(z, x=0.0):
    """The face's front at height z, across at x: it leans back and curves back toward the sides."""
    return FACE["y0"] + (np.asarray(z, float) - FACE["z0"]) * TAN_FT + FACE["curve"] * np.asarray(x, float) ** 2


def jaw_rotation(deg):
    return S.rot_x(math.radians(deg))


def to_open(V, deg):
    """Jaw-frame points (modelled closed) turned `deg` degrees open about the hinge."""
    R = jaw_rotation(deg)
    return (np.asarray(V, float) - HINGE) @ R.T + HINGE


def to_closed(V, deg):
    R = jaw_rotation(deg)
    return (np.asarray(V, float) - HINGE) @ R + HINGE


def _blend_ab(w, deg):
    """A linear blend of the head (weight 1 - w) and the jaw turned `deg` (weight w) acts in the y-z
    plane as a scaled rotation [[a, -b], [b, a]] about the hinge (x is untouched)."""
    t = math.radians(deg)
    w = np.asarray(w, float)
    return (1.0 - w) + w * math.cos(t), w * math.sin(t)


def blend_open(V, w, deg):
    """Points skinned to the head (1 - w) and the jaw (w), the jaw turned `deg` degrees open."""
    a, b = _blend_ab(w, deg)
    Q = np.asarray(V, float) - HINGE
    out = Q.copy()
    out[:, 1] = a * Q[:, 1] - b * Q[:, 2]
    out[:, 2] = b * Q[:, 1] + a * Q[:, 2]
    return out + HINGE


def blend_unopen(V, w, deg):
    """The inverse of blend_open: points posed with the jaw `deg` open back to the rest pose."""
    a, b = _blend_ab(w, deg)
    Q = np.asarray(V, float) - HINGE
    k = 1.0 / (a * a + b * b)
    out = Q.copy()
    out[:, 1] = k * (a * Q[:, 1] + b * Q[:, 2])
    out[:, 2] = k * (-b * Q[:, 1] + a * Q[:, 2])
    return out + HINGE


# ----------------------------------------------------------------------------- the cranium

_VR = S.rot_x(math.radians(VAULT["pitch"]))


def vault(P):
    """The braincase: an egg, narrower at the forehead than over the ears, tipped forward so the
    forehead slopes down to the brow and the crown and the back stand high."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    Q = (P - np.asarray(VAULT["c"])) @ _VR
    k = 1.0 - 0.10 * S.sstep(0.0, -0.21, Q[:, 1])
    D = H3.superellipsoid(np.stack([Q[:, 0] / k, Q[:, 1], Q[:, 2]], 1), (0.0, 0.0, 0.0), VAULT["r"], VAULT["p"]) * np.minimum(k, 1.0)
    return D - 0.010 * np.exp(-((y - 0.06) / 0.12) ** 2 - (x / 0.12) ** 2) * S.sstep(0.06, 0.16, z)


TEMPLE = dict(c=(0.240, -0.104, -0.012), r=(0.070, 0.088, 0.064))


def temple_hollows(P):
    """The temples: hollowed behind the sockets, above the zygomatic arches."""
    D = None
    for sx in (-1, 1):
        c = TEMPLE["c"]
        d = S.ellipsoid(P, (sx * c[0], c[1], c[2]), TEMPLE["r"])
        D = d if D is None else np.minimum(D, d)
    return D


# V5.  Bone points left standing on each opening's rim where it broke away, mostly along the top and
# the outer side, so the opening is ragged and partly hidden rather than a clean hole: (angle - 0 =
# outward, 90 = up, 180 = toward the bridge -, half-widths before and after it (degrees; unequal, so
# the points lean), how far in (share of the radius), how far in from the worn surface they reach
# (m)).  The points are as thick as the rim at the edge and thin out going in, so behind them the
# cavity opens wider than the opening.
POINTS = {
    1: [(2, 10, 16, 0.18, 0.018), (30, 7, 9, 0.30, 0.014), (47, 5, 5, 0.12, 0.010), (78, 12, 6, 0.34, 0.016),
        (101, 9, 14, 0.16, 0.014), (136, 11, 8, 0.26, 0.013), (-30, 14, 9, 0.14, 0.015), (-78, 10, 8, 0.10, 0.012), (-150, 20, 20, 0.06, 0.012)],
    -1: [(-6, 12, 10, 0.15, 0.016), (22, 8, 6, 0.27, 0.013), (52, 14, 10, 0.20, 0.017), (84, 6, 9, 0.36, 0.015),
         (98, 4, 4, 0.14, 0.010), (128, 10, 13, 0.18, 0.015), (158, 8, 8, 0.20, 0.012), (-36, 10, 13, 0.12, 0.014),
         (-84, 9, 12, 0.09, 0.012), (-120, 18, 18, 0.05, 0.012)],
}
# ... and cracks running out from the opening into the bone round it (the dark reaches out between
# the points): (angle, half-width (degrees), how far out (share of the radius))
CRACKS = {
    1: [(16, 4, 0.30), (64, 5, 0.22), (118, 4, 0.26), (-14, 4, 0.14), (-48, 6, 0.18), (-97, 5, 0.16), (-120, 7, 0.10)],
    -1: [(10, 4, 0.26), (38, 4, 0.16), (70, 5, 0.28), (113, 4, 0.20), (-17, 4, 0.12), (-58, 6, 0.16), (-104, 5, 0.15)],
}


def _periodic(th, seed, ks):
    """Smooth noise of the angle round the opening (periodic, so the outline closes), about [-1, 1]."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(th)
    tot = 0.0
    for k in ks:
        a = rng.uniform(0.6, 1.0) / k ** 0.7
        out = out + a * np.cos(k * th + rng.uniform(0.0, 2.0 * math.pi))
        tot += a * a
    return out / math.sqrt(2.0 * tot)


def _peak(th, at, hw0, hw1, power):
    """A pointed bump in the angle th (radians) at `at` degrees, hw0 / hw1 degrees wide before / after."""
    dt = (th - math.radians(at) + math.pi) % (2.0 * math.pi) - math.pi
    hw = np.where(dt < 0.0, math.radians(hw0), math.radians(hw1))
    return np.clip(1.0 - np.abs(dt) / hw, 0.0, 1.0) ** power


# V5: the brow over each socket, in layers of bone like worn shelves of rock: (inner and outer end
# (m out from the middle), bottom and top (m above the opening's top), how far it stands out of the
# face's front (m), seed).  The lowest overhangs the opening - its broken lower edge is the opening's
# top - and each layer above is set further back, into the forehead; between the sockets the upper
# layers run on across the bridge.  Level: calm and watching, neither drawn down toward the bridge in
# a frown nor arched in surprise (V4 ran a ridge round the top of each opening, which with the round
# openings read as goggles).
BROW_LAYERS = [(0.024, 0.138, -0.008, 0.017, 0.011, 1), (0.004, 0.122, 0.012, 0.036, 0.0055, 2)]


def brow_layers(P):
    w = (P[:, 1] - face_y(P[:, 2], P[:, 0])) * math.cos(math.radians(FACE["tilt"]))     # behind the face's front
    zt = SOCK["z"] + SOCK["hz"]
    m = (np.abs(P[:, 0]) < 0.17) & (P[:, 2] > zt - 0.035) & (P[:, 2] < zt + 0.075) & (w > -0.035) & (w < 0.065)
    out = np.full(len(P), 0.1)
    if m.any():
        out[m] = _brow_layers(P[m], w[m])
    return out


def _brow_layers(P, w):
    x, z = P[:, 0], P[:, 2]
    D = None
    for sx in (-1, 1):
        sd = SIDE[sx]
        zt = SOCK["z"] + sd["dz"] + SOCK["hz"] * sd["k"]          # the opening's top
        u = sx * x
        for x0, x1, z0, z1, front, seed in BROW_LAYERS:
            sk = 7 * seed + (5 if sx > 0 else 0)
            q = np.stack([u * 34.0, np.full(len(P), 1.3 * seed + sx), z * 4.0], 1)
            lo = zt + z0 + 0.0060 * S.fbm(q, 1.0, 2, seed=140 + sk)              # a broken lower edge
            hi = zt + z1 + 0.0080 * S.fbm(q * 0.6, 1.0, 2, seed=141 + sk)        # a worn upper edge
            ends = np.maximum(x0 - u, u - x1) + 0.008 * S.fbm(np.stack([z * 40.0, w * 20.0, np.full(len(P), 2.0 * seed)], 1), 1.0, 2, seed=142 + sk)
            # how far it stands out wanders along it and dies away toward the outer end
            out = front * (0.75 + 0.40 * S.fbm(np.stack([u * 14.0, np.full(len(P), 3.1 * seed - sx), np.zeros(len(P))], 1), 1.0, 2, seed=144 + sk))
            out = out * S.sstep(x1 + 0.004, x1 - 0.034, u)
            fr = -out + 0.0025 * S.fbm(P, 22.0, 2, seed=143 + sk)                # an uneven front
            d = S.smax(S.smax(S.smax(lo - z, z - hi, 0.006), ends, 0.005), np.maximum(fr - w, w - 0.045), 0.003)
            D = d if D is None else S.smin(D, d, 0.003)
    return D


FACE_ZONE = (0.060, 0.100)    # V5's changes round the eyes fade out between these depths behind the face (m)


def face_zone(P):
    """1 at the face, down to FACE_ZONE[0] behind it, fading to 0 at FACE_ZONE[1]: V5's changes to the
    bone round the eyes stop there, so deeper in the head - and out at the back of the skull, where the
    sockets' lines come out - the skull is V4's."""
    return S.sstep(FACE_ZONE[1], FACE_ZONE[0], P[:, 1] - face_y(P[:, 2], P[:, 0]))


def rim_zone(P):
    """V5: (0..1 within about 2.5 cm of each socket's opening, 0..1 below its middle) - where the bone
    round the openings is given more relief and is worn as deep as elsewhere.  Only at the face
    (face_zone), not on along the sockets' line through the head."""
    near = np.zeros(len(P))
    low = np.zeros(len(P))
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    fz = face_zone(P)
    for sx in (-1, 1):
        sd = SIDE[sx]
        un = (P[:, 0] - sx * SOCK["x"]) / (SOCK["hx"] * sd["k"])
        vn = (P[:, 2] - SOCK["z"] - sd["dz"]) / (SOCK["hz"] * sd["k"])
        n = S.sstep(1.75, 1.20, np.hypot(un, vn)) * S.sstep(-0.060, -0.030, w) * fz
        near = np.maximum(near, n)
        low = np.maximum(low, n * S.sstep(0.0, -0.45, vn))
    return near, low


# V4's socket tunnels (gs4_head.sockets, with V4's measurements), kept for one thing only.  V4 eased the
# wear along its tunnels (gs4_head.skull_field's `keep`), and that easing ran on past the sockets'
# ends, along their lines through the head and out at the back of the skull.  Deep in the head V5
# keeps it exactly as V4 had it (skull_field), so there the skull is V4's; at the face V5's sockets
# replace it.
SOCK_V4 = dict(x=0.079, z=-0.018, hx=0.045, hz=0.046, r=0.028, depth=0.125, taper=0.42, conv=0.10,
               tilt=6.0, slant=-6.0, flare=0.06)


def v4_tunnels(P, w):
    """gs4_head.sockets' first two values, unchanged: (the distance to V4's tunnels, the distance
    across their outline)."""
    tilt = math.tan(math.radians(SOCK_V4["tilt"]))
    out = across = None
    for sx in (-1, 1):
        wc = np.clip(w, 0, None)
        u0 = P[:, 0] - sx * (SOCK_V4["x"] - SOCK_V4["conv"] * wc)
        v0 = P[:, 2] - (SOCK_V4["z"] - wc * tilt)
        a = sx * math.radians(SOCK_V4["slant"])
        u = u0 * math.cos(a) + v0 * math.sin(a)
        v = -u0 * math.sin(a) + v0 * math.cos(a)
        t = np.clip(w / SOCK_V4["depth"], 0, 1)
        sh = 1 - SOCK_V4["taper"] * t ** 1.1
        hz = SOCK_V4["hz"] * sh
        u = u / (1.0 + SOCK_V4["flare"] * np.clip(v / hz, -1.0, 1.0))
        d2 = S.rrect2(u, v, SOCK_V4["hx"] * sh, hz, SOCK_V4["r"] * sh)
        d2 = d2 + 0.0090 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 8.0, 2, seed=61 + sx)
        d2 = d2 + 0.0035 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 20.0, 2, seed=63 + sx)
        stripe = S.fbm(np.stack([u * 60.0, v * 4.0, w * 3.0 + sx * 3.1], 1), 1.0, 2, seed=71 + sx)
        upper = S.sstep(0.15, 0.85, v / hz)
        d2 = d2 + 0.008 * upper * S.sstep(0.05, 0.45, stripe)
        d = S.smax(d2, w - SOCK_V4["depth"], 0.024)
        out = d if out is None else np.minimum(out, d)
        across = d2 if across is None else np.minimum(across, d2)
    return out, across


V4_CUT_ZONE = (0.100, 0.115)  # V4's tunnels' cut is kept from here (behind the eyeballs) inwards (m)


def v4_tunnel_cut(P, D):
    """D with V4's tunnels cut into it (as gs4_head.skull_shape did) where it is deeper in the head
    than the back of the eyeballs (V4_CUT_ZONE), D itself in front of that.  V4's cut reached on
    past its tunnels' ends: the bone along their lines, deep in the head, was held to their
    distance, and the holes eaten into the skull (carve_holes) go down to a fixed depth in it - so
    without the cut the temples' holes would end differently inside.  With it, the skull is V4's
    there."""
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    tw = S.sstep(V4_CUT_ZONE[0], V4_CUT_ZONE[1], w)
    # the cut can only change D where D < 0.010 - (the depth past the tunnels' ends)
    m = (tw > 0.0) & (D < 0.010 - (w - SOCK_V4["depth"]))
    if not m.any():
        return D
    out = D.copy()
    sd = v4_tunnels(P[m], w[m])[0]
    out[m] = D[m] + tw[m] * (S.smax(D[m], -sd, 0.010) - D[m])
    return out


def v4_keep_deep(P):
    """V4's wear guard along its socket tunnels (gs4_head.skull_field's `keep`, unchanged), where it
    is deeper in the head than face_zone reaches (0 at the face)."""
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    deep = 1.0 - face_zone(P)
    out = np.zeros(len(P))
    tilt = math.tan(math.radians(SOCK_V4["tilt"]))
    wc = np.clip(w, 0, None)
    near = np.zeros(len(P), bool)
    for sx in (-1, 1):      # only near the tunnels' lines (keep is 0 more than about 9 cm from them)
        near |= (np.abs(P[:, 0] - sx * (SOCK_V4["x"] - SOCK_V4["conv"] * wc)) < 0.13) & (np.abs(P[:, 2] - (SOCK_V4["z"] - wc * tilt)) < 0.13)
    m = (deep > 0.0) & near
    if m.any():
        Q, wq = P[m], w[m]
        below = S.sstep(-0.5, -1.0, (Q[:, 2] - SOCK_V4["z"]) / SOCK_V4["hz"])
        keep = S.sstep(0.030, 0.006, v4_tunnels(Q, wq)[1]) * S.sstep(-0.004, 0.010, wq) * (1.0 - 0.6 * below)
        out[m] = keep * deep[m]
    return out


def zygomatic(P):
    """Cheekbones and zygomatic arches: a mass under each socket's outer half, standing forward of
    the face's sides; the arch runs back from it, flat and deep, to its root above the hinge."""
    D = None
    for sx in (-1, 1):
        body = S.ellipsoid(P, (sx * 0.126, -0.200, -0.050), (0.038, 0.034, 0.023))
        a1 = H3.bar(P, (sx * 0.140, -0.186, -0.046), (sx * 0.166, -0.112, -0.060), (0.015, 0.010), (0.013, 0.009), 0.006, (sx, 0, 0))
        a2 = H3.bar(P, (sx * 0.166, -0.112, -0.064), (sx * 0.160, 0.012, -0.082), (0.013, 0.009), (0.017, 0.012), 0.006, (sx, 0, 0))
        d = S.smin(S.smin(body, a1, 0.016), a2, 0.012)
        D = d if D is None else np.minimum(D, d)
    return D


def sockets(P, wl=None, parts=False):
    """(distance to the socket cavities, distance to their outline across the cavity - negative inside
    it, at any depth, the depth behind the face).

    V5: each cavity is irregular - a rounded opening, flatter along the top under the level brow, its
    outline wandering, broken into bone points along the top and the outer side and cracked out
    between them (POINTS, CRACKS); the points thin out going in, and behind the rim the cavity opens
    wider than the opening (so its walls are out of sight, in the brow's shadow), then narrows and
    converges going deep.  The two sides differ a little (SIDE).

    wl: how far each point is below the worn surface the sockets are cut into (skull_field passes it;
    without it the face's front stands in).  The rim's points, its cracks and the widening behind it go
    by it, so the points are the worn outer bone itself, broken off; the cavity's depth, taper and axis
    go by the depth behind the face.  parts=True also returns the outline without the points and
    cracks (`base`) and, per point, how far it is inside a bone point (`spike`, 0..1)."""
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    m = (np.abs(P[:, 0]) < 0.20) & (P[:, 2] > -0.13) & (P[:, 2] < 0.10) & (w > -0.06) & (w < 0.16)
    res = dict(sd=np.full(len(P), 0.2), across=np.full(len(P), 0.2), w=w, base=np.full(len(P), 0.2), spike=np.zeros(len(P)))
    if m.any():
        r = _sockets(P[m], w[m], None if wl is None else np.asarray(wl)[m], parts)
        for k, v in r.items():
            res[k][m] = v
    if parts:
        return res
    return res["sd"], res["across"], w


def _sockets(P, w, wl, parts):
    tilt = math.tan(math.radians(SOCK["tilt"]))
    out = across = base = spike = None
    wc = np.clip(w, 0, None)
    wl = wc if wl is None else np.clip(wl, 0, None)
    t = np.clip(w / SOCK["depth"], 0, 1)
    sh = (1.0 - SOCK["taper"] * t ** 1.1) * (1.0 + SOCK["under"] * S.sstep(0.003, 0.022, wl))
    rough = 0.0045 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 9.0, 2, seed=61) + 0.0020 * S.fbm(P, 24.0, 2, seed=63)
    for sx in (-1, 1):
        sd = SIDE[sx]
        uo = sx * (P[:, 0] - sx * (SOCK["x"] - SOCK["conv"] * wc))              # + = outward
        v = P[:, 2] - (SOCK["z"] + sd["dz"] - wc * tilt)
        hx = SOCK["hx"] * sd["k"] * sh
        hz = SOCK["hz"] * sd["k"] * sh
        un, vn = uo / hx, v / hz
        p = 2.0 + 0.4 * S.sstep(-0.3, 0.6, vn)                                   # rounder below, flatter on top
        rho = (np.abs(un) ** p + np.abs(vn) ** p) ** (1.0 / p)
        th = np.arctan2(vn, un)
        rm = np.hypot(hx * np.cos(th), hz * np.sin(th))
        wobble = 0.080 * _periodic(th, 11 + sd["seed"], (2, 3, 4, 5)) + 0.035 * _periodic(th, 12 + sd["seed"], (6, 7, 9, 11))
        pts = np.zeros_like(th)
        for at, hw0, hw1, hgt, reach in POINTS[sx]:                             # each point thins out going in
            pts = pts + hgt * _peak(th, at, hw0, hw1, 1.25) * S.sstep(reach, reach - 0.010, wl)
        cracks = np.zeros_like(th)
        for at, hw, hgt in CRACKS[sx]:
            cracks = cracks + hgt * _peak(th, at, hw, hw, 1.6)
        cracks = cracks * S.sstep(0.030, 0.012, wl)
        d0 = (rho - 1.0 - wobble) * rm + rough
        d2 = d0 + (pts - cracks) * rm
        # streaks hanging down the roof inside
        stripe = S.fbm(np.stack([uo * 60.0, v * 4.0, w * 3.0 + sx * 3.1], 1), 1.0, 2, seed=71 + sx)
        d2 = d2 + 0.006 * S.sstep(0.15, 0.85, vn) * S.sstep(0.05, 0.45, stripe) * S.sstep(0.010, 0.024, wl)
        d = S.smax(d2, w - SOCK["depth"], 0.024)
        out = d if out is None else np.minimum(out, d)
        across = d2 if across is None else np.minimum(across, d2)
        if parts:
            sp = S.sstep(0.004, -0.004, d0) * S.sstep(-0.003, 0.003, d2)       # inside the opening's outline, outside the cavity
            base = d0 if base is None else np.minimum(base, d0)
            spike = sp if spike is None else np.maximum(spike, sp)
    r = dict(sd=out, across=across)
    if parts:
        r.update(base=base, spike=spike)
    return r


def mouth_cavity(P):
    """Inside the upper jaw: the palate, vaulting up behind the teeth, closed behind."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    inside = np.maximum(UPA.inside(x, y, 0.014), (UPA.yf + 0.034) - y)     # solid bone behind the front teeth
    palate = UPA.zat(y) + 0.006 + 0.040 * S.sstep(-0.20, -0.08, y) - 0.012 * S.sstep(-0.04, 0.03, y)
    return np.maximum(np.maximum(inside, z - palate), y - 0.030)


def upper_lip(P):
    """Plating hanging over the upper teeth's roots: a sheet just outside the dental arch, from the
    muzzle down past the gum to a torn edge of shards (torn back to the gum in places)."""
    out = np.full(len(P), 1.0)
    m = (P[:, 2] > GUM_UP_Z - 0.060) & (P[:, 2] < GUM_UP_Z + 0.050) & (P[:, 1] < 0.010)
    if not m.any():
        return out
    x, y, z = P[m, 0], P[m, 1], P[m, 2]
    zg = UPA.zat(np.minimum(y, 0.0), x)
    s = arch_s(UPA, x, y)
    shell = np.abs(arch_inside(UPA, x, y, -0.0175) + 0.0015 * S.fbm(P[m], 30.0, 2, seed=405)) - 0.0028
    hang = C.shards(s, 0.040, scale=24.0, seed=401, short=0.30, fine=0.25)
    patch = S.fbm(np.stack([s * 7.0, np.full(len(s), 4.1), np.zeros(len(s))], 1), 1.0, 2, seed=403)
    hang = hang * (0.55 + 0.45 * S.sstep(-0.35, 0.05, patch))        # ragged everywhere, longer in places
    edge = zg + 0.004 - hang + 0.004 * S.vnoise(np.stack([s * 40.0, np.full(len(s), 1.7), np.zeros(len(s))], 1), 409)
    top = zg + 0.024 + 0.014 * S.fbm(np.stack([s * 9.0, np.full(len(s), 6.7), np.zeros(len(s))], 1), 1.0, 2, seed=407)
    d = np.maximum(np.maximum(shell, edge - z), z - top)
    out[m] = np.maximum(d, y - 0.000)
    return out


def brow_frame(P):
    """The bone framing each socket from above and outside: a shelf out to the face's front over the
    socket (it roofs it, so the opening's top edge is the brow, overhanging, not the sloping forehead
    further back) and the outer rim, a bar from the brow's outer end down to the cheekbone.
    V5: both lumpy and uneven - the shelf swells and dips, the outer bar is broken into lengths of
    different thickness - so nothing frames the opening in a clean line."""
    D = None
    for sx in (-1, 1):
        shelf = S.ellipsoid(P, (sx * 0.084, -0.205, 0.040), (0.062, 0.050, 0.032))
        shelf = shelf + 0.0040 * S.fbm(P, 16.0, 2, seed=101 + sx)
        bar = None
        for (za, zb, ra, rb, dy) in ((0.032, -0.004, 0.016, 0.019, 0.013), (-0.002, -0.036, 0.013, 0.016, 0.016),
                                     (-0.030, -0.066, 0.017, 0.014, 0.012)):
            xa, xb = 0.136 + 0.004 * (za + 0.064) / 0.094, 0.136 + 0.004 * (zb + 0.064) / 0.094
            a = (sx * xa, float(face_y(za, xa)) + dy, za)
            b = (sx * xb, float(face_y(zb, xb)) + dy, zb)
            d = S.capsule(P, a, b, 0.5 * (ra + rb))
            bar = d if bar is None else S.smin(bar, d, 0.006)
        bar = bar + 0.0030 * S.fbm(P, 26.0, 2, seed=103 + sx)
        d = S.smin(shelf, bar, 0.016)
        D = d if D is None else np.minimum(D, d)
    return D


def maxilla(P):
    """The upper jaw's bone along the dental arch: a U-shaped ridge from the face down into the gum,
    thick enough to hold the upper teeth's roots (its front 15 mm outside their line at the gum,
    leaning out as it rises into the face; 16 mm inside it), ending behind the last teeth, clear of
    the jaw's coronoid process.  The gum covers its lower edge.  (In front, skull_form trims it back
    to the face's line, so it runs up into the face rather than standing out under the sockets; the
    untrimmed volume is also where skull_field keeps the erosion shallow.)"""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    u = UPA.inside(x, y, 0.0)
    v = z - UPA.zat(np.minimum(y, 0.0), x)
    outer = 0.0150 + 0.12 * np.clip(v, 0.0, 0.05)
    edge = -0.007 + 0.004 * S.fbm(P, 40.0, 2, seed=417)          # its lower edge, ragged, inside the gum
    d = np.maximum(np.maximum(u - outer, -0.016 - u), np.maximum(edge - v, v - 0.055))
    return S.smax(d, y + 0.022, 0.010)


def skull_form(P):
    """The skull's mass before anything is carved out of it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    D = vault(P)
    # the occiput: the back of the skull full and low, coming down over the top of the neck
    D = S.smin(D, S.ellipsoid(P, (0.0, 0.118, -0.064), (0.160, 0.130, 0.122)), 0.045)
    # the skull base: broad behind the mouth, down to the neck
    D = S.smin(D, S.rbox(P, (0.0, 0.105, -0.115), (0.132, 0.100, 0.060), 0.050), 0.040)
    # the temples, hollowed behind the sockets
    D = S.smax(D, -temple_hollows(P), 0.030)
    # the face: a rounded mass under the forehead holding the sockets and, under them, the upper jaw;
    # its sides curve back into the temples
    kz = 1.0 - 0.24 * S.sstep(-0.030, -0.100, z)
    fm = H3.superellipsoid(np.stack([x / kz, y, z], 1), (0.0, -0.180, -0.046), (0.152, 0.102, 0.064), 2.4) * kz
    D = S.smin(D, fm, 0.045)
    # the forehead sweeps up from the brow into the dome
    D = S.smin(D, S.ellipsoid(P, (0.0, -0.142, 0.050), (0.150, 0.076, 0.060)), 0.040)
    # the brow shelves: bone out to the face's front over each socket (it roofs the socket, so the
    # opening's top edge is the brow, overhanging, not the sloping forehead further back)
    D = S.smin(D, brow_frame(P), 0.024)
    # the bridge between the sockets, down into the upper jaw
    D = S.smin(D, S.capsule(P, (0.0, float(face_y(0.030)) + 0.004, 0.030), (0.0, float(face_y(-0.066)) + 0.002, -0.066), 0.024), 0.016)
    # the face's front: leaning back, curving back toward the sides
    D = S.smax(D, (face_y(z, x) - y - 0.002) * math.cos(math.radians(FACE["tilt"])), 0.030)
    # V5: the brow, in layers standing out of it over the sockets
    D = S.smin(D, brow_layers(P), 0.004)
    # under the cheekbones the face draws in to the upper jaw: the muzzle follows the dental arch
    lower = S.sstep(-0.036, -0.074, z) * S.sstep(-0.02, -0.10, y)
    margin = 0.020 + 0.050 * S.sstep(-0.084, -0.040, z)
    snout = arch_inside(UPA, x, y, -margin)
    D = S.smax(D, snout * 0.9 - 0.20 * (1.0 - lower), 0.014)
    # the alveolar bone round the upper teeth (the gum covers its edge)
    alv = S.smax(UPA.inside(x, y, -0.017), np.maximum(UPA.zat(y) - 0.002 - z, z - (UPA.zat(y) + 0.040)), 0.010)
    D = S.smin(D, S.smax(alv, y - 0.020, 0.010), 0.014)
    # underside: the gum line in front; behind the upper teeth the skull base, stepping down past the
    # hinge toward the neck; outside the jaw the face's lower edge runs up under the cheekbones
    bot = UPA.zat(np.minimum(y, 0.0)) + 0.002 - 0.040 * S.sstep(0.03, 0.12, y) - 0.035 * S.sstep(0.12, 0.22, y)
    bot = bot + 0.038 * S.sstep(0.100, 0.155, np.abs(x)) * S.sstep(0.06, -0.04, y)
    D = S.smax(D, bot - z, 0.010)
    # the upper jaw's bone, down into the gum all along the arch (so the gum and the teeth are held
    # by bone, not hung under it)
    D = S.smin(D, maxilla(P), 0.012)
    # below the sockets nothing stands out in front of the face's front, which leans back: the jaw's
    # bone runs up into the face instead of making a shelf under the sockets
    ahead = (face_y(z, x) - y) * math.cos(math.radians(FACE["tilt"]))
    # (V5: the limit's top wanders up and down along the face instead of running straight across
    # under the sockets, which made a level ledge between the openings' lower edges)
    zl = 0.012 * S.fbm(np.stack([x * 22.0, np.full(len(P), 5.3), np.zeros(len(P))], 1), 1.0, 2, seed=423)
    lim = 0.004 + 0.003 * S.fbm(P, 30.0, 2, seed=421) + 0.5 * S.sstep(-0.040 + zl, -0.020 + zl, z)
    D = S.smax(D, ahead - lim, 0.008)
    # the plating hanging over the teeth's roots
    D = S.smin(D, upper_lip(P), 0.009)
    # the cheekbones and the arches stand out under the face's edge
    return S.smin(D, zygomatic(P), 0.014)


def skull_shape(P):
    """The skull's smooth form with the mouth cut out.  V5: the sockets are not cut here - skull_field
    cuts them into the worn surface, after the plating and the decay, with tight edges (V4 cut them
    here and rolled the bone round each opening down into it, a smooth rim that read as a frame)."""
    D = v4_tunnel_cut(P, skull_form(P))          # (deep in the head only: there the skull is V4's)
    return S.smax(D, -mouth_cavity(P), 0.008)


# ragged holes eaten into the skull: (a point near the surface, the outline's long axis, half-sizes,
# seed, depth scale)
CAVITY_SPECS = [
    ((-0.174, -0.080, 0.050), (0.0, 1.0, 0.15), 0.058, 0.042, 9, 1.15),     # right temple, behind the socket
    ((0.176, -0.076, 0.044), (0.0, 1.0, 0.05), 0.054, 0.040, 10, 1.15),     # left temple
    ((-0.094, -0.126, 0.128), (1.0, 0.0, 0.4), 0.054, 0.036, 1, 1.0),       # forehead, creature's right
    ((0.125, -0.100, 0.095), (0.3, 0.0, 1.0), 0.046, 0.036, 2, 1.0),        # forehead, creature's left
    ((0.012, 0.000, 0.192), (1.0, 0.2, 0.0), 0.030, 0.024, 3, 0.8),         # the crown
    ((-0.152, 0.040, 0.118), (0.0, 1.0, 0.5), 0.046, 0.032, 4, 1.0),        # right side of the crown
    ((0.160, 0.090, 0.090), (0.0, 1.0, 0.4), 0.042, 0.032, 5, 1.0),         # left side, behind
    ((-0.040, 0.205, 0.100), (1.0, 0.0, 0.3), 0.044, 0.032, 6, 1.0),        # the back, high
    ((0.070, 0.238, -0.010), (0.0, 0.3, 1.0), 0.040, 0.030, 7, 0.9),        # the back, low
]
CAV_DEPTHS = (0.010, 0.030, 0.080)
CAV_TAUS = (0.0, 0.007, 0.016)
_CAVITIES = None


def cavities():
    global _CAVITIES
    if _CAVITIES is None:
        out = []
        for c, u, a, b, sd, dk in CAVITY_SPECS:
            p, n = H3.on_surface(skull_form, c)
            t = C.Tear(p, n, u, a, b, jag=0.007, shards=0.012, seed=sd, reach=0.11 * dk, down=DOWN_H, wobble=0.32, p=2.4)
            t.depth_scale = dk
            out.append(t)
        _CAVITIES = out
    return _CAVITIES


def carve_holes(P, F, tears, depths, taus):
    """Each tear eats down into F in terraces: level k goes depths[k] (times the tear's scale) deep."""
    out = F
    for k, (dep, tau) in enumerate(zip(depths, taus)):
        T = None
        for t in tears:
            f = t.field(P, k) - tau
            f = np.minimum(f, F + dep * t.depth_scale)
            T = f if T is None else np.maximum(T, f)
        out = np.maximum(out, T)
    return out


def carve_cavities(P, F):
    return carve_holes(P, F, cavities(), CAV_DEPTHS, CAV_TAUS)


def strata(P, F):
    """Layered, eroded plating: the outer bone in sheets a few millimetres thick whose edges are worn
    back unevenly, so the surface steps down in irregular terraces (strongest on the vault)."""
    n = S.fbm(P, 4.5, 3, seed=207) + 0.35 * S.fbm(P, 11.0, 2, seed=208)
    lv = (F + 0.016 * n) / 0.0065
    frac = lv - np.floor(lv)
    step = 0.0024 * S.sstep(0.55, 0.95, frac)
    return F + step * (0.5 + 0.5 * S.sstep(-0.10, 0.06, P[:, 2]))


def skull_field(P, detail=1.0, parts=False):
    F0 = skull_shape(P)
    # V5: round the sockets the bone is gnarled - lumps and hollows a few centimetres across under the
    # plating - rather than smooth
    near, low = rim_zone(P)
    g = near > 0.0
    if g.any():
        Q = P[g]
        F0 = F0.copy()
        F0[g] += near[g] * (0.0060 * S.fbm(Q, 12.0, 3, seed=131) + 0.0030 * S.ridged(Q, 26.0, 2, seed=132) ** 2
                            + 0.0016 * S.fbm(Q, 45.0, 2, seed=133))
    F = F0 + C.plates(P, scale=7.0, depth=0.016, seed=921, warp=0.026, tilt=0.07, rim=0.0030) * S.sstep(-0.11, -0.06, P[:, 2])
    F = F + C.plates(P, scale=17.0, depth=0.005, seed=931, warp=0.012, tilt=0.03, rim=0.0014)
    if detail > 0:
        F = strata(P, F)
        F = C.decay_bark(P, F, 11, amp=detail, size=0.80)
    # gentler on the upper jaw's bone (deeper, the plating would cut it off flat or eat it away from
    # the gum) and on the bone just above the gum: there the plating is made shallower, so it stays
    # plated and pitted.  V5: not on the sockets' lower rims, which are worn as deep as the rest (V4
    # kept them shallow, which left a smooth ledge under each opening; the sockets are now cut after
    # the wear, so it cannot open them into the mouth)
    # ... and the guard fades out going up the face, unevenly, rather than stopping at the bone's level
    # top edge, which left a straight ledge across the face between the sockets' lower halves
    # (at the face only: deeper, along the upper jaw's sides, the guard is V4's)
    zn = 0.010 * S.fbm(np.stack([P[:, 0] * 18.0, np.full(len(P), 7.7), np.zeros(len(P))], 1), 1.0, 2, seed=425)
    zfade = 1.0 - face_zone(P) * (1.0 - S.sstep(-0.024 + zn, -0.058 + zn, P[:, 2]))
    gm = S.sstep(0.006, -0.004, maxilla(P)) * zfade * (1.0 - 0.85 * low)
    gg = gum_guard(UPA, P, -1.0)
    # V5: on the brows and the sockets' outer rims the plating is made shallower too (V4 cut it off
    # at 8 mm there, which left the brow's surface smooth wherever a plate went deeper)
    guard = np.maximum(S.sstep(0.006, -0.008, brow_frame(P)), S.sstep(0.004, -0.004, brow_layers(P)))
    # ... and deep in the head, along the lines of V4's sockets, V4's own easing (v4_keep_deep)
    keep = v4_keep_deep(P)
    F = F0 + (1.0 - 0.6 * keep) * (1.0 - 0.45 * guard) * (1.0 - 0.55 * gm) * (1.0 - 0.45 * gg) * (F - F0)
    # ... and, at most, the brows and the sockets' outer rims are eaten about 1.4 cm deep (deeper
    # plates would cut the brow loose), V4's eased bone 8 mm, the upper jaw's bone 6 mm and the bone
    # just above the gum 3 mm
    F = np.minimum(F, F0 + 0.014 + 0.034 * (1.0 - guard))
    F = np.minimum(F, F0 + 0.008 + 0.040 * (1.0 - keep))
    F = np.minimum(F, F0 + 0.006 + 0.050 * (1.0 - gm))
    F = np.minimum(F, F0 + 0.003 + 0.060 * (1.0 - gg))
    # V5: the sockets, cut into the worn surface with tight edges, so each rim is the worn outer bone
    # broken off - its points, layers and pits included
    sd = sockets(P, wl=-F)[0]
    Fs = S.smax(F, -sd, 0.003)
    Fc = carve_cavities(P, Fs)
    ball = H3.ball_field(P)
    D = np.minimum(Fc, ball)
    if parts:
        return dict(D=D, F=F, F0=F0, Fs=Fs, Fc=Fc, ball=ball)
    return D


def skull_tags(P, N):
    c = skull_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.08)
    # the sockets' walls (cut below the worn surface): darkening from the rim going in, black from
    # about 1.5 cm below the surface, sooner on the floor, so the opening's lower edge is not a lit
    # shelf under the eye (V5; V4 darkened from 4 mm behind the face and went black at 3 cm)
    wl = np.clip(-c["F"], 0, None)
    sd, across, w = sockets(P, wl=wl)
    low = S.sstep(-0.3, -0.9, (P[:, 2] - SOCK["z"]) / SOCK["hz"])
    wall_in = (sd < 0.004) & (c["Fs"] > c["F"] + 0.0005)
    depth = np.where(wall_in, np.maximum(depth, 0.004 + 0.026 * S.sstep(0.0, 0.016 - 0.006 * low, wl)), depth)
    mat[wall_in & (wl > 0.014 - 0.005 * low)] = C.DARK
    # the bone round each opening is stained dark, unevenly, for 1-3 cm out (no clean, lit frame)
    reach = 0.020 + 0.022 * S.fbm(P, 24.0, 3, seed=83)
    soot = np.clip(1.0 - (across - 0.006) / np.maximum(reach, 0.004), 0.0, 1.0) * (across >= 0.006)
    soot = soot * S.sstep(-0.012, 0.000, w) * S.sstep(0.060, 0.030, sd) * (1.0 - 0.5 * S.sstep(0.3, 1.1, (P[:, 2] - SOCK["z"]) / SOCK["hz"]))
    depth = np.maximum(depth, 0.026 * soot ** 1.3)
    # deep in the head, where V4's tunnels are kept (v4_tunnel_cut), V4's own marks for them: their
    # walls dark, the bone near them stained - exactly as gs4_head.skull_tags made them
    d4 = w >= V4_CUT_ZONE[0]
    if d4.any():
        Q, wq = P[d4], w[d4]
        sd4, ac4 = v4_tunnels(Q, wq)
        low4 = S.sstep(-0.3, -0.9, (Q[:, 2] - SOCK_V4["z"]) / SOCK_V4["hz"])
        win4 = (ac4 < 0.006) & (sd4 < 0.030) & (wq > 0.004 * (1.0 - low4))
        dq = np.where(win4, np.maximum(depth[d4], 0.003 + 0.026 * S.sstep(0.004 * (1.0 - low4), 0.030 - 0.014 * low4, wq)), depth[d4])
        soot4 = np.clip(1.0 - (ac4 - 0.006) / np.maximum(reach[d4], 0.004), 0.0, 1.0) * (ac4 >= 0.006)
        soot4 = soot4 * S.sstep(-0.012, 0.000, wq) * S.sstep(0.060, 0.030, sd4) * (1.0 - 0.5 * S.sstep(0.3, 1.1, (Q[:, 2] - SOCK_V4["z"]) / SOCK_V4["hz"]))
        depth[d4] = np.maximum(dq, 0.026 * soot4 ** 1.3)
        mq = mat[d4]
        mq[win4 & (wq > 0.030 - 0.012 * low4)] = C.DARK
        mat[d4] = mq
    inmouth = (mouth_cavity(P) < 0.004) & (P[:, 2] > UPA.zat(P[:, 1]) + 0.003) & (UPA.inside(P[:, 0], P[:, 1], 0.008) < 0)
    mat[inmouth] = C.DARK
    mat[(depth > 0.026) & (c["Fc"] > c["F"] + 0.002)] = C.DARK            # deep in the holes
    # the temples: the plating worn through to the dark fibre under it, deep in the hollows
    for sx in (-1, 1):
        cc = TEMPLE["c"]
        q = (P - np.array([sx * cc[0], cc[1], cc[2]])) / np.array(TEMPLE["r"])
        hollow = (np.einsum("ij,ij->i", q, q) < 1.15) & (sx * P[:, 0] > 0.130) & (depth > 0.004) & (mat == C.CRUST)
        mat[hollow & (depth > 0.010)] = C.TENDON
    mat[(c["ball"] < 0.002) & (c["ball"] < c["Fc"])] = C.TENDON
    wall = C.wall_factor(skull_shape, P, N)
    wall[wall_in] = 0.0                     # V5: the sockets' cut walls are not pale torn edges
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


# ----------------------------------------------------------------------------- gums

def gum_guard(arch, P, sg):
    """1 in the bone along a jaw's edge, from the gum line to about 2 cm into the bone (0 elsewhere):
    where the plating and the decay may roughen the bone only a little.  sg: -1 upper jaw, +1 lower."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    u = arch.inside(x, y, 0.0)
    into = -sg * (z - arch.zat(np.minimum(y, 0.0), x))           # how far into the bone from the gum line
    return S.sstep(0.022, 0.010, into) * S.sstep(0.032, 0.016, u) * S.sstep(-0.034, -0.018, u) * S.sstep(0.0, -0.02, y)


def _round_cone(P, a, b, ra, rb):
    """Distance (approximate) to a cone with rounded ends, radius ra at a and rb at b."""
    ab = b - a
    t = np.clip(((P - a) @ ab) / float(ab @ ab), 0.0, 1.0)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1) - (ra + (rb - ra) * t)


def gum_band(arch, P, specs, sg, seed):
    """A gum: a fleshy band along the jaw's edge, over the bone's lip (it runs about 6 mm into the
    bone), its outer face standing a little proud of the teeth's roots and of the bone, its margin
    about 13 mm toward the teeth's tips; wrapped round each root in a swollen sleeve that creeps down
    the tooth; thicker and thinner along its length, drawn back in places (some roots stand bare),
    lumpy.  It runs round from just behind the last tooth on one side to the other.
    sg: -1 the upper gum (the teeth point down), +1 the lower."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    u = arch.inside(x, y, 0.0)                                      # + outside the roots' line, in plan
    i = np.clip(arch.tree.query(P, workers=4)[1], 0, len(arch.s) - 1)
    s = arch.s[i]
    zq = arch.zat(arch.P[i, 1], arch.P[i, 0]) + arch.zoff(s)       # the roots' line, as the teeth stand
    w = sg * (z - zq)                                               # + toward the teeth's tips
    nz = lambda f, k: S.vnoise(np.stack([s * f, s * 0 + seed + k, s * 0], 1), seed + k)
    recede = S.sstep(0.2, 0.7, nz(11.0, 1))                         # stretches where it has drawn back
    au = 0.0100 * (1.0 + 0.12 * nz(37.0, 2))                        # (its front 2 mm inside the bone's)
    aw = 0.0100 * (1.0 + 0.15 * nz(23.0, 3)) - 0.0030 * recede
    u0, w0, k = 0.003, 0.002 - 0.0018 * recede, 2.6
    e = (np.abs(u - u0) / au) ** k + (np.abs(w - w0) / aw) ** k
    d = (e ** (1.0 / k) - 1.0) * np.minimum(au, aw)
    rng = np.random.default_rng(seed)
    for sp in specs:                                                # the swollen sleeves round the roots
        dd = np.array([0.0, 0.0, sg]) + sp["lean"] * sp["out"] + sp["tilt"] * sp["tang"]
        dd = dd / np.linalg.norm(dd)
        creep = rng.uniform(0.016, 0.028) * (0.5 if rng.random() < 0.2 else 1.0)    # how far down the tooth
        ra, rb = 1.20 * sp["r0"] + 0.0032, 0.95 * sp["r0"] + 0.0012
        # swollen most at the gum's margin, where the tooth comes out (not up by the bone)
        sl = _round_cone(P, sp["p"] + 0.006 * dd, sp["p"] + max(creep - rb, 0.008) * dd, ra, rb)
        d = S.smin(d, sl, 0.004)
    d = d + 0.0018 * S.fbm(P, 55.0, 3, seed=seed + 9)              # lumpy, fleshy, folded
    return S.smax(d, y + 0.028, 0.008)                              # it ends just behind the last teeth


def gum_upper_field(P):
    return gum_band(UPA, P, UPPER, -1.0, 3)


def gum_lower_field(P):
    return gum_band(LOA, P, LOWER, 1.0, 5)


def gum_tags(P):
    return dict(mat=np.full(len(P), C.GUM, np.float32))


# ----------------------------------------------------------------------------- mandible (closed)

def lower_lip(P):
    """Plating rising round the lower teeth's roots: a sheet on the mandible's outer face, from well
    below the gum up past it to a torn edge whose shards point up (torn back to the gum in places)."""
    out = np.full(len(P), 1.0)
    m = (P[:, 2] > GUM_LO_Z - 0.070) & (P[:, 2] < GUM_LO_Z + 0.060) & (P[:, 1] < 0.020)
    if not m.any():
        return out
    x, y, z = P[m, 0], P[m, 1], P[m, 2]
    zg = LOA.zat(np.minimum(y, 0.0), x)
    s = arch_s(LOA, x, y)
    shell = np.abs(arch_inside(LOA, x, y, -0.0215) + 0.0015 * S.fbm(P[m], 30.0, 2, seed=415)) - 0.0030
    rise = C.shards(s + 0.05, 0.030, scale=24.0, seed=411, short=0.35, fine=0.25)
    patch = S.fbm(np.stack([s * 7.0, np.full(len(s), 2.3), np.zeros(len(s))], 1), 1.0, 2, seed=413)
    rise = rise * (0.55 + 0.45 * S.sstep(-0.35, 0.05, patch))        # ragged everywhere, taller in places
    edge = zg - 0.003 + rise - 0.004 * S.vnoise(np.stack([s * 40.0, np.full(len(s), 2.9), np.zeros(len(s))], 1), 417)
    d = np.maximum(np.maximum(shell, z - edge), (zg - 0.052) - z)
    out[m] = np.maximum(d, y - 0.012)
    return out


# shallow eroded pits in the mandible's outer face (it is 2-3 cm thick, so they never go through)
MAND_CAVITY_SPECS = [
    ((-0.040, -0.262, -0.262), (1.0, 0.0, 0.5), 0.030, 0.020, 21, 1.0),     # the chin, creature's right
    ((0.090, -0.150, -0.246), (0.0, 1.0, 0.25), 0.036, 0.018, 22, 1.0),     # the left side
    ((-0.094, -0.100, -0.236), (0.0, 1.0, -0.2), 0.030, 0.016, 23, 0.9),    # the right side, further back
]
MAND_DEPTHS = (0.004, 0.009, 0.015)
MAND_TAUS = (0.0, 0.006, 0.012)
_MCAV = None


def mandible_cavities():
    global _MCAV
    if _MCAV is None:
        out = []
        for c, u, a, b, sd, dk in MAND_CAVITY_SPECS:
            p, n = H3.on_surface(mandible_shape, c)
            t = C.Tear(p, n, u, a, b, jag=0.006, shards=0.009, seed=sd, reach=0.05 * dk, down=DOWN_H, wobble=0.32, p=2.4)
            t.depth_scale = dk
            out.append(t)
        _MCAV = out
    return _MCAV


def mandible_shape(P):
    """A heavy U: a bar under the teeth (78 mm deep at the chin, 58 at the back), its outer face
    swelling under the gum and flattened, a squarish chin with a ridge along its lower edge, the
    gonial angle and a broad ramus each side rising to the condyle at the hinge, a coronoid blade in
    front of it; a floor across the inside."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    rad = LOA.inside(x, y, 0.0)
    front = S.sstep(-0.10, -0.21, y)
    zl = LOA.zat(np.minimum(y, 0.0), x)
    Hh = 0.058 + 0.020 * front
    bulge = 0.008 * S.sstep(zl - 0.008, zl - 0.030, z) * S.sstep(zl - Hh - 0.004, zl - Hh + 0.026, z)
    th = 0.016 + 0.004 * front
    top = 0.007 + 0.004 * S.fbm(P, 40.0, 2, seed=419)  # its top runs up into the gum, ragged
    Hb = Hh + 0.002 + top
    body = S.rrect2(rad - (-0.003 + 0.5 * bulge), z - (zl + top - 0.5 * Hb), th + 0.5 * bulge, 0.5 * Hb, 0.008)
    body = S.smax(body, y - 0.030, 0.020)
    zf = float(LOA.zat(LOA.yf))
    chin = S.rbox(P, (0.0, LOA.yf + 0.002, zf - 0.060), (0.038, 0.022, 0.024), 0.016)
    D = S.smin(body, chin, 0.018)
    D = S.smin(D, S.capsule(P, (-0.034, LOA.yf + 0.006, zf - 0.078), (0.034, LOA.yf + 0.006, zf - 0.078), 0.011), 0.012)
    zb = float(LOA.zat(0.0))
    for sx in (-1, 1):
        ang = (sx * (LOA.A + 0.016), 0.016, zb - 0.044)                                     # the gonial angle
        D = S.smin(D, S.ellipsoid(P, ang, (0.018, 0.028, 0.024)), 0.016)
        D = S.smin(D, H3.bar(P, ang, (sx * (CONDYLE_X - 0.004), HINGE[1] - 0.004, HINGE[2] - 0.012),
                             (0.034, 0.0135), (0.022, 0.0115), 0.006, (1, 0, 0)), 0.016)       # the ramus
        D = S.smin(D, H3.bar(P, (sx * (LOA.A + 0.022), 0.010, zb - 0.006), (sx * 0.110, -0.008, HINGE[2] + 0.024),
                             (0.016, 0.007), (0.007, 0.005), 0.004, (1, 0, 0)), 0.010)         # the coronoid
        cond = S.cylinder(P, (sx * (CONDYLE_X - 0.018), HINGE[1], HINGE[2]), (sx * (CONDYLE_X + 0.016), HINGE[1], HINGE[2]), 0.015, 0.006)
        D = S.smin(D, cond, 0.010)
        neck = S.capsule(P, (sx * (CONDYLE_X - 0.006), HINGE[1] - 0.012, HINGE[2] - 0.034), (sx * CONDYLE_X, HINGE[1], HINGE[2]), 0.011)
        D = S.smin(D, neck, 0.010)                                                            # the condyle's neck
    inside = LOA.inside(x, y, 0.008)
    floor = np.maximum(inside, np.abs(z - (zl - 0.042)) - 0.005)
    floor = np.maximum(floor, y - 0.026)
    D = S.smin(D, floor, 0.010)
    return S.smin(D, lower_lip(P), 0.006)


def mandible_field(P, detail=1.0, parts=False):
    F0 = mandible_shape(P)
    F = F0 + C.plates(P, scale=10.0, depth=0.011, seed=951, warp=0.020, tilt=0.05, rim=0.0022)
    F = F + C.plates(P, scale=22.0, depth=0.004, seed=953, warp=0.010, tilt=0.03, rim=0.0012)
    if detail > 0:
        F = strata(P, F)
        F = C.decay_bark(P, F, 23, amp=0.85 * detail, size=0.80)
    # the ramus and the condyle (behind the cheek walls) roughened only lightly: they carry the hinge;
    # the bone under the gum plated shallowly and eaten at most 3 mm, so it stays joined to the gum
    gg = gum_guard(LOA, P, 1.0)
    F = F0 + (1.0 - 0.6 * S.sstep(-0.040, 0.000, P[:, 1]) - 0.3 * S.sstep(0.010, 0.030, P[:, 1])) * (1.0 - 0.75 * gg) * (F - F0)
    F = np.minimum(F, F0 + 0.003 + 0.060 * (1.0 - gg))
    Fc = carve_holes(P, F, mandible_cavities(), MAND_DEPTHS, MAND_TAUS)
    if parts:
        return dict(D=Fc, F=F, F0=F0, Fc=Fc)
    return Fc


def mandible_tags(P, N):
    c = mandible_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.05)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    zl = LOA.zat(np.minimum(y, 0.0), x)
    infloor = (LOA.inside(x, y, 0.004) < 0.0) & (z > zl - 0.052) & (z < zl - 0.006)
    mat[infloor] = C.DARK
    mat[(depth > 0.011) & (c["Fc"] > c["F"] + 0.002)] = C.DARK           # the bottoms of the pits
    wall = C.wall_factor(mandible_shape, P, N)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32))


def tongue_field(P):
    """A low, heavy tongue lying in the jaw's floor, a groove down its middle."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    zl = LOA.zat(np.clip(y, LOA.yf, 0.0), x)
    D = H3.superellipsoid(np.stack([x, y, z - (zl + 0.028)], 1), (0.0, -0.085, -0.060), (0.046, 0.118, 0.016), 2.4)
    D = D + 0.003 * np.exp(-(x / 0.006) ** 2) * S.sstep(-0.19, -0.12, y)
    D = D + 0.0015 * S.fbm(P, 40.0, 2, seed=171)
    return D


def tongue_tags(P):
    return dict(mat=np.full(len(P), C.GUM, np.float32))


# ----------------------------------------------------------------------------- teeth

def tooth_specs(arch, which, seed):
    """Irregular, aged teeth: upper - the front ones the longest, long canines at the arch's corners,
    shorter along the sides; lower - the canines and the front ones long, shorter along the sides.
    Irregular spacing, lean and twist; some cracked, some snapped, one lost."""
    rng = np.random.default_rng(seed)
    n, (u0, u1) = (20, (0.10, 0.90)) if which == "upper" else (17, (0.12, 0.88))
    u = (np.arange(n) + 0.5) / n
    u = np.clip(u + rng.uniform(-0.34, 0.34, n) / n, 0.0, 1.0)
    s = (u0 + u * (u1 - u0)) * arch.L
    out = []
    for i, si in enumerate(s):
        p, nrm, tg = arch.at(si)
        fx = min(abs(p[0]) / arch.A, 1.0)
        side = p[1] > arch.yf + arch.rc * 1.05                    # along the straight sides
        corner = (not side) and fx > 0.55
        if which == "upper":
            if side:
                back = (p[1] - (arch.yf + arch.rc)) / (arch.yb - (arch.yf + arch.rc))
                L, r0 = rng.uniform(0.050, 0.068) * (1.0 - 0.35 * back), rng.uniform(0.0068, 0.0080)
            elif corner:
                L, r0 = rng.uniform(0.072, 0.090), rng.uniform(0.0090, 0.0104)
            else:
                L, r0 = rng.uniform(0.084, 0.112), rng.uniform(0.0086, 0.0104)
        else:
            if side:
                back = (p[1] - (arch.yf + arch.rc)) / (arch.yb - (arch.yf + arch.rc))
                L, r0 = rng.uniform(0.050, 0.068) * (1.0 - 0.30 * back), rng.uniform(0.0066, 0.0078)
            elif corner:
                L, r0 = rng.uniform(0.084, 0.100), rng.uniform(0.0092, 0.0104)
            else:
                L, r0 = rng.uniform(0.072, 0.096), rng.uniform(0.0084, 0.0100)
        broken = rng.uniform(0.45, 0.8) if rng.random() < 0.10 else 0.0
        p = p + nrm * rng.uniform(-0.003, 0.003)
        lean = (0.06 if which == "upper" else 0.02) + rng.normal(0, 0.08)
        out.append(dict(p=p, out=nrm, tang=tg, L=L, r0=r0, lean=lean, tilt=rng.normal(0, 0.10),
                        curve=rng.uniform(0.004, 0.010) if which == "upper" else rng.uniform(0.006, 0.014),
                        broken=broken, seed=seed * 100 + i))
    if which == "upper":
        out.pop(13)                                 # a lost tooth (the creature's left, at the corner)
        out[4]["broken"] = 0.42                     # a snapped one on the right
    else:
        out[3]["broken"] = 0.38
    return out


UPPER = tooth_specs(UPA, "upper", 5)
LOWER = tooth_specs(LOA, "lower", 6)
UPPER_ROOTS = [t["p"] for t in UPPER]
LOWER_ROOTS = [t["p"] for t in LOWER]


def aged(V, a, seed):
    """Old teeth: on top of the tooth generator's stains and pits, stained brown up from the gum and
    in streaks down the tooth, some teeth darker than others (the 'stain' vertex attribute, which the
    shared tooth material reads; the material itself is V3's, unchanged)."""
    rng = np.random.default_rng(seed + 17)
    age = rng.uniform(0.35, 0.90)
    streak = 0.5 + 0.5 * S.vnoise(np.stack([V[:, 0] * 160.0, V[:, 1] * 160.0, V[:, 2] * 14.0], 1), seed % 991 + 31)
    root = np.clip(1.0 - a["tt"] / 0.50, 0.0, 1.0) ** 1.2
    return np.clip(np.maximum(a["stain"], age * (0.90 * root + 0.70 * S.sstep(0.40, 0.80, streak))), 0.0, 1.0)


def teeth(which, rings=34, segs=16):
    spec, sgn = (UPPER, -1.0) if which == "upper" else (LOWER, 1.0)
    Vs, Fs, At = [], [], {"tt": [], "stain": [], "crack": []}
    n = 0
    for sp in spec:
        V, F, a = H3.tooth_mesh(sp, np.array([0.0, 0.0, sgn]), rings, segs, sink=0.008)
        a = dict(a, stain=aged(V, a, sp["seed"]))
        Vs.append(V)
        Fs.append(F + n)
        n += len(V)
        for k in At:
            At[k].append(a[k])
    return np.vstack(Vs), np.vstack(Fs), {k: np.concatenate(v) for k, v in At.items()}


# ----------------------------------------------------------------------------- cheek walls, throat

def cheek_quad(sx, deg=CHEEK_BUILD):
    """One cheek wall's corners (head frame, jaw `deg` open): top front, top back (along the upper
    jaw's side, above the gum, outside the hanging plating), bottom front, bottom back (along the
    mandible's outer side, under its gum).  The upper teeth hang inside it."""
    yt0, yt1, yb0, yb1 = -0.206, 0.012, -0.190, 0.010
    TF = np.array([sx * (UPA.A + 0.028), yt0, float(UPA.zat(yt0)) + 0.012])
    TB = np.array([sx * (UPA.A + 0.034), yt1, float(UPA.zat(yt1)) + 0.006])
    BF, BB = to_open(np.array([[sx * (LOA.A + 0.026), yb0, float(LOA.zat(yb0)) - 0.026],
                               [sx * (LOA.A + 0.030), yb1, float(LOA.zat(yb1)) - 0.020]]), deg)
    return TF, TB, BF, BB


def cheek_field(P, deg=CHEEK_BUILD, parts=False):
    """Each side of the mouth is a wall of tissue between the jaws: twisted fibrous ropes stretched top
    to bottom over a thin dark membrane torn through in places, with patches of plating on the outside
    and a ragged front edge (the corner of the mouth); it bows outward, clear of the teeth.  A curtain
    of the same tissue closes the throat."""
    D = np.full(len(P), 1.0)
    M = np.full(len(P), 1.0)
    PL = np.full(len(P), 1.0)
    V_ = np.full(len(P), -1.0)
    for sx in (-1, 1):
        TF, TB, BF, BB = cheek_quad(sx, deg)
        m = sx * P[:, 0] > 0.040
        if not m.any():
            continue
        Q = P[m]
        u, v = H3.inv_bilinear(Q[:, 1:3], TF[1:], TB[1:], BB[1:], BF[1:])
        uc, vc = np.clip(u, 0, 1), np.clip(v, 0, 1)
        xw = (1 - uc) * (1 - vc) * TF[0] + uc * (1 - vc) * TB[0] + uc * vc * BB[0] + (1 - uc) * vc * BF[0]
        xw = xw + sx * 0.014 * np.sin(np.pi * vc) * np.sin(np.pi * np.clip(uc * 1.1, 0, 1)) ** 0.5    # bowed outward
        depth = sx * (xw - Q[:, 0])
        W = float(np.linalg.norm(TB - TF))
        Lv = float(np.linalg.norm(BF - TF))
        wv = u * W + 0.011 * S.fbm(np.stack([v * 3.0, u * 2.0, np.full(len(u), sx * 0.7)], 1), 1.0, 2, seed=33 + sx)
        ropes = C.ropes(depth, wv, v * Lv, r=0.0050, spacing=0.0320, axis_depth=0.0062, seed=31 + sx, strands=3, pitch=0.060)
        gaps = S.fbm(np.stack([u * 4.5, v * 1.6, np.full(len(u), sx * 1.9)], 1), 1.0, 2, seed=34 + sx)
        ropes = np.maximum(ropes, (gaps - 0.02) * 0.05)
        memb = np.abs(depth - 0.0165) - 0.0032
        holes = S.fbm(np.stack([u * 5.0, v * 3.0, np.full(len(u), sx * 1.3)], 1), 1.0, 2, seed=35 + sx)
        memb = np.maximum(memb, (holes - 0.32) * 0.04)
        front = 0.012 * S.fbm(np.stack([v * 6.0, np.full(len(v), sx * 2.1), u * 0], 1), 1.0, 2, seed=37 + sx)
        bound = np.maximum(np.maximum(-((u - 0.04) * W) + 0.004 + 2.5 * front, (u - 1.0) * W),
                           np.maximum(-(v + 0.06) * Lv, (v - 1.06) * Lv))
        r_ = np.maximum(ropes, bound)
        mb = np.maximum(memb, bound)
        bulge = 0.010 * np.sin(np.pi * np.clip((u - 0.10) / 0.90, 0, 1)) * np.sin(np.pi * np.clip(v, 0, 1)) ** 0.7
        relief = 0.0045 * S.fbm(Q, 16.0, 2, seed=40 + sx) + C.plates(Q, 11.0, 0.0050, seed=941 + sx, warp=0.016, tilt=0.03, rim=0.0012)
        plate = np.abs(depth + 0.0065 + bulge + relief) - 0.0045
        lip = 0.30 + 0.08 * S.fbm(np.stack([v * 5.0, np.full(len(v), sx * 3.3), np.zeros(len(v))], 1), 1.0, 2, seed=38 + sx)
        win = S.fbm(np.stack([u * 3.6, v * 2.4, np.full(len(u), sx * 2.7)], 1), 1.0, 2, seed=36 + sx)
        win = win + 0.35 * S.fbm(np.stack([u * 10.0, v * 7.0, np.full(len(u), sx * 4.1)], 1), 1.0, 2, seed=37 + sx)
        pb = np.maximum(np.maximum(-((u - lip) * W), (u - 1.0) * W), np.maximum(-(v + 0.05) * Lv, (v - 1.05) * Lv))
        pb = np.maximum(pb, (win - 0.12) * 0.05)
        pl = np.maximum(plate, pb)
        dd = np.minimum(np.minimum(r_, mb), pl)
        D[m] = np.minimum(D[m], dd)
        M[m] = np.minimum(M[m], mb)
        PL[m] = np.minimum(PL[m], pl)
        V_[m] = np.where(dd < 0.02, vc, V_[m])
    # the throat curtain: across the back of the mouth, from behind the palate down to the jaw's floor
    top = np.array([UPA.yb + 0.006, float(UPA.zat(UPA.yb)) + 0.030])
    bot = to_open(np.array([[0.0, 0.022, float(LOA.zat(0.0)) - 0.040]]), deg)[0][1:]
    ax = bot - top
    Lc = float(np.linalg.norm(ax))
    ax = ax / Lc
    nrm = np.array([ax[1], -ax[0]])
    if nrm[0] > 0:
        nrm = -nrm
    rel = np.stack([P[:, 1] - top[0], P[:, 2] - top[1]], 1)
    along = rel @ ax
    depth = rel @ (-nrm)
    half = UPA.A + 0.006 - (UPA.A - LOA.A) * np.clip(along / Lc, 0, 1)
    rp = C.ropes(depth + 0.004, P[:, 0], along, r=0.0058, spacing=0.0150, axis_depth=0.0060, seed=39, strands=3, pitch=0.070)
    mt = np.abs(depth - 0.016) - 0.0035
    bound = np.maximum(np.abs(P[:, 0]) - half, np.maximum(-along - 0.012, along - Lc - 0.012))
    cur = np.maximum(np.minimum(rp, mt), bound)
    V_ = np.where(cur < D, np.clip(along / Lc, 0, 1), V_)
    D = np.minimum(D, cur)
    M = np.minimum(M, np.maximum(mt, bound))
    if parts:
        return dict(D=D, membrane=M, plate=PL, v=V_)
    return D


def cheek_tags(P):
    c = cheek_field(P, parts=True)
    mat = np.full(len(P), C.TENDON, np.int32)
    mat[c["membrane"] < c["D"] + 2e-4] = C.GUM
    pl = c["plate"] < c["D"] + 2e-4
    mat[pl] = C.CRUST
    depth = np.where(pl, 0.012, 0.0)
    jaw = S.sstep(0.10, 0.92, np.clip(c["v"], 0, 1))           # 0 = follows the head, 1 = the jaw
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=np.zeros(len(P), np.float32),
                jaw=jaw.astype(np.float32))


# ----------------------------------------------------------------------------- eyes

def eye_centres():
    """Eyeball centres (left, right): far back in the sockets, on their axes."""
    tilt = math.tan(math.radians(SOCK["tilt"]))
    out = []
    for sx in (1, -1):
        w = EYE["depth"]
        z = SOCK["z"] + SIDE[sx]["dz"] - w * tilt - 0.002
        x = sx * (SOCK["x"] - SOCK["conv"] * w)
        out.append(np.array([x, float(face_y(z, x)) + w, z]))
    return out


def pupil_centres():
    """On the front of each eyeball, looking a little down (it watches).  V5: a small bead standing
    just out of the eyeball, about 3 mm across where it shows."""
    d = np.array([0.0, -math.cos(math.radians(6.0)), -math.sin(math.radians(6.0))])
    return [c + d * (EYE["r"] - 0.0004) for c in eye_centres()]


# ----------------------------------------------------------------------------- assembly

SKULL_BOX = ((-0.240, -0.305, -0.215), (0.240, 0.300, 0.215))
MANDIBLE_BOX = ((-0.150, -0.295, -0.300), (0.150, 0.080, -0.090))
GUM_UP_BOX = ((-0.125, -0.300, -0.140), (0.125, -0.010, -0.060))
GUM_LO_BOX = ((-0.105, -0.275, -0.225), (0.105, -0.010, -0.140))
TONGUE_BOX = ((-0.060, -0.215, -0.250), (0.060, 0.050, -0.170))
CHEEK_BOX = ((-0.180, -0.240, -0.330), (0.180, 0.090, -0.040))

PIECES = ("skull", "gum_upper", "teeth_upper", "eyes", "pupils", "mandible", "gum_lower", "teeth_lower", "tongue", "cheeks")
BONE_OF = {"skull": "Head", "gum_upper": "Head", "teeth_upper": "Head", "eyes": "Head", "pupils": "Head", "mandible": "Jaw",
           "gum_lower": "Jaw", "teeth_lower": "Jaw", "tongue": "Jaw", "cheeks": None}


def largest(V, F):
    """Only the largest connected piece (the carving can leave chips floating inside the holes)."""
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    n = len(V)
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    nc, lab = connected_components(sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)), directed=False)
    flab = lab[F[:, 0]]
    F = F[flab == np.argmax(np.bincount(flab, minlength=nc))]
    used = np.zeros(n, bool)
    used[F.reshape(-1)] = True
    remap = -np.ones(n, int)
    remap[used] = np.arange(used.sum())
    return V[used], remap[F]


def build(h=0.0014, detail=1.0, teeth_rings=34, teeth_segs=16, verbose=True, only=None):
    """Every head piece in the head frame, neutral pose (the jaw closed).  The cheeks carry a 'jaw'
    weight per vertex (0 = head, 1 = jaw); everything else follows BONE_OF rigidly."""
    out = {}
    want = (lambda k: only is None or k in only)
    if want("skull"):
        V, F = S.mesh_field(lambda P: skull_field(P, detail), *SKULL_BOX, h, verbose=verbose)
        V, F = largest(*S.clean(V, F))
        out["skull"] = (V, F, skull_tags(V, S.vertex_normals(V, F)))
    if want("gum_upper"):
        V, F = S.mesh_field(gum_upper_field, *GUM_UP_BOX, min(h, 0.0012), verbose=verbose)
        V, F = S.clean(V, F)
        out["gum_upper"] = (V, F, gum_tags(V))
    if want("gum_lower"):
        V, F = S.mesh_field(gum_lower_field, *GUM_LO_BOX, min(h, 0.0012), verbose=verbose)
        V, F = S.clean(V, F)
        out["gum_lower"] = (V, F, gum_tags(V))
    if want("mandible"):
        V, F = S.mesh_field(lambda P: mandible_field(P, detail), *MANDIBLE_BOX, h, verbose=verbose)
        V, F = largest(*S.clean(V, F))
        out["mandible"] = (V, F, mandible_tags(V, S.vertex_normals(V, F)))
    if want("tongue"):
        V, F = S.mesh_field(tongue_field, *TONGUE_BOX, max(h, 0.0016), verbose=verbose)
        V, F = S.clean(V, F)
        out["tongue"] = (V, F, tongue_tags(V))
    if want("cheeks"):
        V, F = S.mesh_field(cheek_field, *CHEEK_BOX, h, verbose=verbose)
        V, F = S.clean(V, F)
        at = cheek_tags(V)
        out["cheeks"] = (blend_unopen(V, at["jaw"].astype(float), CHEEK_BUILD), F, at)
    if want("teeth_upper"):
        V, F, a = teeth("upper", teeth_rings, teeth_segs)
        out["teeth_upper"] = (V, F, dict(a, mat=np.full(len(V), C.TOOTH, np.float32)))
    if want("teeth_lower"):
        V, F, a = teeth("lower", teeth_rings, teeth_segs)
        out["teeth_lower"] = (V, F, dict(a, mat=np.full(len(V), C.TOOTH, np.float32)))
    if want("eyes"):
        Vs, Fs, n = [], [], 0
        for c in eye_centres():
            V, F = H3.sphere_mesh(c, EYE["r"], 32, 20)
            Vs.append(V)
            Fs.append(F + n)
            n += len(V)
        V = np.vstack(Vs)
        out["eyes"] = (V, np.vstack(Fs), dict(mat=np.full(len(V), C.DARK, np.float32)))
    if want("pupils"):
        Vs, Fs, n = [], [], 0
        for c in pupil_centres():
            V, F = H3.sphere_mesh(c, PUPIL_R, 24, 16)
            Vs.append(V)
            Fs.append(F + n)
            n += len(V)
        V = np.vstack(Vs)
        out["pupils"] = (V, np.vstack(Fs), dict(mat=np.full(len(V), C.EYE, np.float32)))
    return out

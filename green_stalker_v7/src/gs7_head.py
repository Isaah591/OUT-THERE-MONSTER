"""Green Stalker V7 - the head: V6's, with the eye openings and the face round them rebuilt to the concept's front.

V7 is a pass on the face round the eyes, to the concept sheet's front panel ("concept - front").  V6's
sockets were deep and dark, but from the front they read as two neat round holes of a size, side by
side under a plated forehead.  The concept's are large cavities in eroded bone, black almost to their
edges, each its own irregular shape, the forehead running down into them through broken, pitted bone,
and the tiny red pupils far inside.  V7 rebuilds them to it:

* the openings (OPEN): traced from the concept's front view - the dark round each pupil - and set on
  the head at the same size and place relative to its width at the eyes and the top of its crown;
  each its own outline, neither round nor the other's mirror image: the creature's right one the
  larger, its top peaked toward the bridge, its lower outer side running on down and out; the left
  one smaller and higher, its outer top cut back on a slant.  A few small points and bites of bone
  break their edges (POINTS, CRACKS) without shaping them;
* the sockets: V6's narrowing tunnels, each running from its opening straight back to its eye
  (open_axis; EYE: the eyeballs a little in toward the bridge, as the concept's pupils are), the
  pupils V5's tiny, dim red points (PUPIL_R), small beside the black round them;
* the darkness (SHADE): the skull's 'shade' attribute, which gs7_materials' GS7_skull_crust mixes to
  the sockets' matte black (GS7_socket, blacker than V6's, so the openings stay black where light
  falls into them).  It grades from the bone round each opening into it smoothly (tagging whole
  triangles black, as V6 did, gives a sawtoothed edge), so the cavities are black from their outline
  in and the bone round them goes into shadow - its pits and cracks more than its surface; the
  forehead's holes, the pocks' floors and the stains under the eyes darken the same way;
* the bone round the openings (RIM_FILL): no deeper than 1-2 cm behind the face's front, and worn no
  more than 1.3 cm, so it is lit right up to the black (V6's wear sank it 3-7 cm in places, in troughs
  whose shadow ran each opening's dark on 1-1.5 cm past its outline); sinking into each opening
  (RECESS; less on the side toward the bridge, so the bridge stays lit), rounded over the top (ROUND)
  with nothing hanging over it;
* the forehead: no brow, no ledge - V6's easing of the plating's edges (EASE) carried on up over the
  forehead, so no plate's edge runs across it as a visor or a brow; the bone all round the openings
  and between them eaten into a honeycomb of pits (POCKS), smaller next to the rims and never
  breaking through into a socket (which added lobes to the openings); two holes through it (CAVITY_SPECS): a large round one on the left of the dome, turned to face
  forward (TEAR_FACE), and a tall one up and outside the left opening, a bar of bone (ORBIT_BAR)
  between them;
* the bridge: lit, from the forehead down to the muzzle, as the concept's is (no nasal hollow).

The eye region is no longer mirror-symmetric (V6's SYM is gone): the concept's openings are not.  The
head's silhouette and proportions, the jaw, hinge, teeth, gums, mouth and body are V6's (gs7_build
carries the other objects over from V6's file unchanged); V7's changes stay in the face round the eyes
and over them, fading out behind the face as V6's did (face_zone).  V6's notes follow.

Green Stalker V6 - the head: V5's, with the brow ridges taken out and the eye sockets set deeper.

V6 is an eye-socket and upper-face pass on V5.  V5's two layered slabs of bone over the sockets read
as eyebrows - with the plating's edges over them they gave the face an angry, expressive look.  V6
takes them out.  The face is meant to be hard to read: the eyes unsettle by their depth and darkness
and their fixed gaze, not by an expression.

* the upper face (upper_face, LEAN): one mass of bone across both sockets and between them - no shelf
  over each socket, no notch over the bridge - its front leaning back further and further going up,
  so it runs on into the forehead in one curve: no ridge, no ledge, no raised shape over either eye;
* the bridge between the sockets (BRIDGE): given a core, so it is worn about as deep as the bone over
  the eyes and that bone runs on down between them into the muzzle (worn as V5 wore it, the bridge
  sank into a hollow just under that bone, which made the bone read as one long brow over both eyes);
* the plating over the eyes (EASE): the plates there are worn to more even depths with lower tilts,
  so their edges are low steps rather than ledges across the face (one deep plate under a shallow
  one ran a step over both sockets that read as a brow); the forehead's plating is V5's;
* the sockets: set back into the face (RECESS: the bone round each opening sinks toward it, mostly at
  its sides), the rim rounded along its top so the face rolls on into the socket (ROUND), the roof
  running on in from it rather than hiding behind a thin lip (SOCK['under_top']); dark from the rim
  and matte black a little way in (SOCKET_MAT: gs6_materials.GS6_socket, no sheen), so V5's tiny
  red pupils are two points of light deep in black holes;
* symmetry (SYM): the eye region is mirror-symmetric - the creature's right the mirror image of its
  left - so the two sockets and the bone round them match, neither eye is hooded, and both sockets
  have the left's whole outer rim (V5's right socket had lost most of its own); a strip down the
  middle, the bridge, keeps its own wear, so no small mark there meets its mirror image as a pair.

The head's silhouette and proportions, the forehead above the eyes, the jaw, hinge, teeth, gums and
body are V5's (gs6_build carries the other objects over from V5's file unchanged).  V6's changes stay
round the eyes - they fade out above the brow, at the temples, below the sockets and, behind the face,
between 6 and 10 cm deep (face_zone, EASE, SYM) - so the rest of the skull is V5's (and V4's, where
V5 kept it).  V5's notes follow.

Green Stalker V5 - the head: V4's, with the eye sockets, the brow and the bone round them rebuilt.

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
  (GS5_pupil, gs6_materials), visible from the front and the three-quarter view, not a lamp.

Everything else - the skull's proportions, the jaw, hinge, teeth, gums, mouth and body - is V4's
(gs6_build carries those objects over from V4's file unchanged).  On the skull itself V5's changes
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
# V5 rebuilt the sockets as irregular cavities worn into the skull (V4's were near-round openings with
# a smooth rolled rim, which read as goggles); V6 took the brow away over them.  V7: the openings are
# the concept-front's (OPEN) - traced from the concept sheet's front view (the dark of each opening
# round its pupil) and set on the head at the same size and place relative to the head's width at the
# eyes and the top of the crown: large, each its own irregular outline (neither round nor the other's
# mirror image), the creature's right one the larger, its top peaked, its lower outer side running on
# down and out; the left one a little smaller and higher, its outer top cut back on a slant, its inner
# side straight.  Going in, each socket is V6's: a tunnel narrowing toward the eye (depth, taper), the
# cavity opening wider behind the rim so its walls are out of sight (under; less so along the top,
# under_top, where the roof runs on in from the rim)
SOCK = dict(depth=0.125, taper=0.40, under=0.20, under_top=0.05)
# per side (+1 = the creature's left): the opening's centre at the face (x, z, m); its outline as traced -
# the distance from the centre to the edge every 10 degrees, from outward (0) through up (90), toward the
# bridge (180) and down (270), mm; the seed of its small-scale wear
OPEN = {
    -1: dict(c=(-0.0768, -0.0177), seed=3,
             R=(42, 37, 33, 31, 31, 31, 36, 44, 46, 52, 50, 46, 46, 46, 49, 61, 45, 41,
                41, 39, 40, 39, 39, 41, 39, 40, 37, 39, 42, 46, 51, 52, 54, 55, 48, 46)),
    1: dict(c=(0.0633, 0.0089), seed=7,
            R=(43, 41, 36, 31, 30, 30, 33, 34, 39, 44, 43, 46, 43, 41, 42, 42, 35, 35,
               33, 34, 36, 37, 40, 41, 40, 37, 37, 36, 37, 38, 38, 39, 40, 41, 44, 43)),
}
OPEN_HARMONICS = 9           # the trace (from a 150-pixel picture) smoothed to its first harmonics (6 lost
                             # the right one's peak toward the bridge, at 150 degrees, re-traced at 61 mm)
OPEN_SCALE = 1.0             # the cut's outline as a share of the traced dark
# V7: the eyeballs, deep in the openings, a little in toward the bridge from each opening's middle as the
# concept's pupils are; each socket's tunnel runs from its opening straight back to its eye.  (The
# concept's pupils are 2 cm apart in height, as its openings are; here 1 cm, so the stare stays level
# while the openings keep their places.)  at: the eyeball's centre seen from the front (x, z, m)
EYE = dict(depth=0.096, r=0.014, at={-1: (-0.0690, -0.0108), 1: (0.0525, -0.0010)})
PUPIL_R = 0.0017                             # V5: a tiny red point (V4: 3 mm)
SOCKET_MAT = 6                               # V6: 'mat' tag of the sockets' matte black walls (gs7_materials: GS7_socket)
# V7: the shading to black (the skull's 'shade' attribute, read by gs7_materials' GS7_skull_crust):
# full: inside an opening's outline from this share of its size in; rim: fading out by this share -
# along the top, plus this much more round the sides and below, give or take this much (noise) -
# there, on the bone's worn surface only `surface` of that (its pits and cracks take all of it); back:
# not deeper behind the face than this (m: out at the back of the skull the openings' lines come out);
# under: the stain under the eyes at most this dark; tears: the forehead holes (by seed) at most
# this dark inside, from 6 mm down to 3 cm; pocks: the pocks' floors at most this dark (from 1.2 cm down)
SHADE = dict(full=1.03, rim=(1.08, 0.08, 0.05), surface=0.4, back=0.17, under=0.55,
             tears={1: 0.92, 2: 0.92}, pocks=0.55)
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
# V7: small and few - the traced outline is the opening's shape; the points only break its edge - and
# each side its own; none hang from the top edge
POINTS = {
    -1: [(8, 10, 12, 0.09, 0.014), (-22, 9, 8, 0.08, 0.012), (-64, 10, 10, 0.07, 0.012), (-106, 12, 12, 0.06, 0.012),
         (-148, 14, 14, 0.05, 0.010), (62, 5, 6, 0.04, 0.008)],
    1: [(-4, 10, 10, 0.09, 0.014), (28, 7, 8, 0.06, 0.010), (-40, 10, 9, 0.08, 0.012), (-90, 12, 12, 0.03, 0.012),
        (-132, 14, 14, 0.06, 0.010), (172, 9, 9, 0.05, 0.010), (102, 5, 6, 0.04, 0.008)],
}
# ... and cracks running out from the opening into the bone round it (the dark reaches out between
# the points): (angle, half-width (degrees), how far out (share of the radius)).  V7: out to the side
# and down, and along the top a few short, broad bites up into the bone over the opening, so its upper
# edge is broken unevenly rather than running in one line (no long cracks up: they read as lines on a brow)
CRACKS = {
    -1: [(16, 4, 0.18), (-36, 5, 0.16), (-80, 5, 0.13), (-128, 6, 0.10), (98, 10, 0.07), (138, 8, 0.06), (154, 7, 0.10)],
    1: [(-12, 4, 0.16), (-58, 5, 0.15), (-104, 5, 0.12), (-150, 6, 0.09), (74, 9, 0.07), (124, 10, 0.06)],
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


_OPEN_FIT = {}


def _open_fit(sx):
    """V7: side sx's traced outline (OPEN) as a short Fourier series: (a0, [(a_k, b_k)]), metres."""
    f = _OPEN_FIT.get(sx)
    if f is None:
        R = np.asarray(OPEN[sx]["R"], float) / 1000.0 * OPEN_SCALE
        th = np.radians(np.arange(len(R)) * 360.0 / len(R))
        f = _OPEN_FIT[sx] = (R.mean(), [(2.0 * (R * np.cos(k * th)).mean(), 2.0 * (R * np.sin(k * th)).mean())
                                        for k in range(1, OPEN_HARMONICS + 1)])
    return f


def outline_r(sx, th):
    """V7: the distance (m) from side sx's opening's centre to its outline at the angle th (radians; 0 =
    outward, pi/2 = up): the concept's traced outline, smoothed."""
    a0, ab = _open_fit(sx)
    th = np.asarray(th, float)
    r = np.full(th.shape, a0)
    for k, (a, b) in enumerate(ab, 1):
        r = r + a * np.cos(k * th) + b * np.sin(k * th)
    return r


def open_axis(sx, w):
    """V7: side sx's socket's axis (x, z) at the depth w behind the face: from the opening's centre at the
    face straight back to its eye (EYE['at'] at EYE['depth']), and on past it."""
    cx, cz = OPEN[sx]["c"]
    ex, ez = EYE["at"][sx]
    k = np.asarray(w, float) / EYE["depth"]
    return cx + (ex - cx) * k, cz + (ez - cz) * k


def open_polar(P, sx):
    """V7: (rho, vn, th) of the points P about side sx's opening at the face: rho = the distance from its
    centre over the outline's radius that way (1 on the outline), vn = the height above the centre over
    that radius, th = the angle (0 = outward, pi/2 = up)."""
    cx, cz = OPEN[sx]["c"]
    uo = sx * (P[:, 0] - cx)
    v = P[:, 2] - cz
    th = np.arctan2(v, uo)
    R = outline_r(sx, th)
    return np.hypot(uo, v) / R, v / R, th


FACE_ZONE = (0.060, 0.100)    # the changes round the eyes (V5's, V6's) fade out between these depths behind the face (m)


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
        rho, vn, _ = open_polar(P, sx)                  # V7: round each traced opening
        n = S.sstep(1.75, 1.20, rho) * S.sstep(-0.060, -0.030, w) * fz
        near = np.maximum(near, n)
        low = np.maximum(low, n * S.sstep(0.0, -0.45, vn))
    return near, low


# V6: the bone round each opening sinks toward it, so the face runs down into the socket and the opening
# sits back in it: (from how far out it starts (share of the radius), how deep it is at the rim (m), the
# share of that below the opening (less there: a slope up to the light under the eye would be a lit shelf)
# and above it (less there too: a slope down to the rim faces down, so it lies in shadow and read as a
# ceiling over the eye, its top edge as a visor - over the eye the face runs on down and rolls into the
# socket instead, ROUND))
# V7: and less on the inner side, toward the bridge (inner: the share there), so the bridge is broad and
# lit between the openings, as the concept's is (sunk, its slopes face away from the light and ran a dark
# band down each opening's inner side)
RECESS = dict(out=1.55, depth=0.011, low=0.40, top=0.30, inner=0.30)


# V7: the bone round each opening stands no deeper than this behind the face's front (RIM_FILL: depth,
# give or take rough (two scales, m)) - filled up to it, and its wear held to `wear` (m) - within
# ring[0] times the opening's radius, fading out by ring[1]; over the top (65-115 degrees) only `top` of
# that, so the forehead still breaks off at the opening.  Worn as deep as the rest (V6's), the bone
# there sank 3-7 cm behind the face in troughs - under the right opening, at the left one's outer top
# corner (where the form itself is sunk), along its side toward the bridge - which lay in shadow, so
# from the front each opening's dark ran on 1-1.5 cm past its outline there; the concept's bone is lit
# up to the edge of the black.  (rough: fbm at two scales and ridges (m); low: it fades out going down
# between these heights (m: above the gum); back: it reaches no deeper than this (m))
RIM_FILL = dict(depth=0.010, rough=(0.008, 0.004, 0.003), ring=(1.30, 1.70), top=0.35, k=0.008, wear=0.013,
                low=(-0.085, -0.068), back=0.095)


def rim_ring(P):
    """V7: 0..1 - 1 within RIM_FILL['ring'][0] times either opening's radius (any depth, at the face:
    face_zone), fading out by ring[1]; less over the top."""
    g = np.zeros(len(P))
    for sx in (-1, 1):
        rho, vn, th = open_polar(P, sx)
        k = 1.0 - (1.0 - RIM_FILL["top"]) * S.sstep(0.82, 0.95, np.sin(th))
        g = np.maximum(g, k * S.sstep(RIM_FILL["ring"][1], RIM_FILL["ring"][0], rho))
    return g * face_zone(P) * S.sstep(RIM_FILL["low"][0], RIM_FILL["low"][1], P[:, 2])


def rim_fill(P, g=None):
    """V7: distance-like field of the bone filled up to RIM_FILL['depth'] behind the face's front round
    the openings (rim_ring); no effect beyond the ring."""
    g = rim_ring(P) if g is None else g
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    ro = RIM_FILL["rough"]
    d = (RIM_FILL["depth"] + ro[0] * S.fbm(P, 22.0, 2, seed=191) + ro[1] * S.fbm(P, 55.0, 2, seed=193)
         + ro[2] * S.ridged(P, 34.0, 2, seed=195) ** 2 + 0.05 * (1.0 - g) + 0.30 * S.sstep(0.08, 0.0, g))
    return np.maximum((d - w) * math.cos(math.radians(FACE["tilt"])), w - RIM_FILL["back"])


def recess(P):
    """V6: how far the bone round the openings is sunk (m, >= 0): nothing from RECESS['out'] times the
    radius out, the full depth at the opening's outline; at the face only (face_zone)."""
    out = np.zeros(len(P))
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    fz = face_zone(P) * S.sstep(-0.060, -0.030, w)
    for sx in (-1, 1):
        rho, vn, th = open_polar(P, sx)                 # V7: round each traced opening
        k = RECESS["depth"] * (1.0 - (1.0 - RECESS["low"]) * S.sstep(-0.2, -0.8, vn)
                               - (1.0 - RECESS["top"]) * S.sstep(0.2, 0.8, vn))
        k = k * (1.0 - (1.0 - RECESS["inner"]) * S.sstep(0.3, 0.8, -np.cos(th)))
        out = np.maximum(out, k * S.sstep(RECESS["out"], 1.0, rho) ** 1.5)
    return out * fz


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
    out = across = base = spike = None
    wc = np.clip(w, 0, None)
    wl = wc if wl is None else np.clip(wl, 0, None)
    t = np.clip(w / SOCK["depth"], 0, 1)
    taper = 1.0 - SOCK["taper"] * t ** 1.1
    rough = 0.0045 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 9.0, 2, seed=61) + 0.0020 * S.fbm(P, 24.0, 2, seed=63)
    for sx in (-1, 1):
        op = OPEN[sx]
        ax, az = open_axis(sx, wc)                                               # V7: straight back to the eye
        uo = sx * (P[:, 0] - ax)                                                 # + = outward
        v = P[:, 2] - az
        th = np.arctan2(v, uo)
        R0 = outline_r(sx, th)                                                   # V7: the concept's outline
        vn = v / R0
        top = S.sstep(0.0, 0.6, vn)                                              # V6: 0 below the middle, 1 at the top
        under = SOCK["under"] + (SOCK["under_top"] - SOCK["under"]) * top
        rm = R0 * taper * (1.0 + under * S.sstep(0.003, 0.022, wl))
        # the edge's small-scale wear (V7: the outline itself is traced, so only the finer wobble)
        wobble = 0.030 * _periodic(th, 12 + op["seed"], (6, 7, 9, 11, 13))
        pts = np.zeros_like(th)
        for at, hw0, hw1, hgt, reach in POINTS[sx]:                             # each point thins out going in
            pts = pts + hgt * _peak(th, at, hw0, hw1, 1.25) * S.sstep(reach, reach - 0.010, wl)
        cracks = np.zeros_like(th)
        for at, hw, hgt in CRACKS[sx]:
            cracks = cracks + hgt * _peak(th, at, hw, hw, 1.6)
        cracks = cracks * S.sstep(0.030, 0.012, wl)
        d0 = np.hypot(uo, v) - rm * (1.0 + wobble) + rough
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


# V7: nothing stands over the eyes.  V6's upper face - one rounded mass of bone across both sockets,
# out to the face's front - and V5's bars down each socket's outer side are gone (with the sockets cut
# under it, what was left of the mass read as a brow ridge, and the bars as posts framing the eyes, a
# mask).  Over each opening the forehead runs on down to it as it is, a little back from the face's
# front, and the openings' tops reach up into it.  Beside each opening is the side of the face
# (ORBIT_SIDE): a broad mass, its front the face's front at the middle of the opening's height, curving
# back above into the forehead and below into the cheekbone and round into the temple - the opening's
# outer side, not a bar.  (centre: across, behind the face's front, height (m); half-sizes (m); the
# superellipsoid's power; the blend)
ORBIT_SIDE = dict(c=(0.130, 0.048, -0.008), r=(0.044, 0.054, 0.060), p=2.2, k=0.026)
# V7: the bridge's bone runs on up out of the bridge, leaning back, into the forehead (V6's stopped at
# the sockets' tops, which left a knob there): (its top's height and depth behind the face's front (m))
BRIDGE_UP = (0.085, 0.022)
# V7: on the creature's left, a bar of bone along the opening's upper outer edge, from the forehead down
# to the side of the face, a little out from the opening: the concept-front has one there, lit, between
# the opening and the hole beside it (forehead hole B); without it the forehead and the side of the face
# met in a dark crease there that ran into the opening.  (side; the angles round the opening it runs
# between (degrees: 0 = outward, 90 = up); how far out (share of the opening's radius); its radius and
# how far behind the face's front its axis lies (m) - it is worn back 2-3 cm, as the bone round it is)
ORBIT_BAR = dict(sx=1, at=(72.0, 12.0), out=1.38, r=0.016, back=0.000)


def orbit_sides(P):
    """V7: the side of the face beside each opening (ORBIT_SIDE)."""
    D = None
    c = ORBIT_SIDE["c"]
    for sx in (-1, 1):
        d = H3.superellipsoid(P, (sx * c[0], float(face_y(c[2], c[0])) + c[1], c[2]), ORBIT_SIDE["r"], ORBIT_SIDE["p"])
        D = d if D is None else np.minimum(D, d)
    b, ends = ORBIT_BAR, []                               # ... and the bar on the left (ORBIT_BAR)
    cx, cz = OPEN[b["sx"]]["c"]
    for a in b["at"]:
        th = math.radians(a)
        R = float(outline_r(b["sx"], th)) * b["out"]
        x, z = cx + b["sx"] * R * math.cos(th), cz + R * math.sin(th)
        ends.append((x, float(face_y(z, x)) + b["back"], z))
    D = np.minimum(D, S.capsule(P, ends[0], ends[1], b["r"]))
    return D + 0.0030 * S.fbm(P, 16.0, 2, seed=103)


# V6: above the sockets the face's front leans back further and further going up (LEAN: from the
# sockets' top, by A * (height above it)^2 m; across the face, fading out at the temples), so the bone
# over the sockets curves on back into the forehead - one surface, no flat band standing out under
# it, no ridge.  It stops where it meets the forehead (zf), which it leaves as it is.
LEAN = dict(z0=0.021, A=4.5, zf=(0.078, 0.095), x0=0.120, x1=0.170)


def lean(z, x):
    z = np.asarray(z, float)
    dz = np.clip(z - LEAN["z0"], 0.0, None)
    return (LEAN["A"] * dz * dz * S.sstep(LEAN["zf"][1], LEAN["zf"][0], z)
            * S.sstep(LEAN["x1"], LEAN["x0"], np.abs(np.asarray(x, float))))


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
    # V7: nothing over the eyes (V6's upper face and V5's outer bars are gone): the forehead runs down to
    # the openings as it is; beside each the side of the face
    D = S.smin(D, orbit_sides(P), ORBIT_SIDE["k"])
    # the bridge between the sockets, down into the upper jaw - V7: and up, leaning back, into the forehead
    D = S.smin(D, S.capsule(P, (0.0, float(face_y(0.030)) + 0.004, 0.030), (0.0, float(face_y(-0.066)) + 0.002, -0.066), 0.024), 0.016)
    D = S.smin(D, S.capsule(P, (0.0, float(face_y(0.030)) + 0.006, 0.030),
                            (0.0, float(face_y(BRIDGE_UP[0])) + BRIDGE_UP[1], BRIDGE_UP[0]), 0.020), 0.016)
    # the face's front: leaning back, curving back toward the sides
    D = S.smax(D, (face_y(z, x) - y - 0.002) * math.cos(math.radians(FACE["tilt"])), 0.030)
    # V6: ... and above the sockets curving back on into the forehead (lean; a tight blend, so it does
    # not round the surface back further than that)
    ln = lean(z, x)
    D = D + S.sstep(0.0, 0.002, ln) * (S.smax(D, (face_y(z, x) + ln - y - 0.002) * math.cos(math.radians(FACE["tilt"])), 0.008) - D)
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
    ((-0.094, -0.126, 0.128), (1.0, 0.0, 0.6), 0.060, 0.044, 1, 1.25),      # forehead, creature's right (V7: larger, deeper)
    ((0.129, -0.171, 0.079), (-0.28, 0.0, 1.0), 0.036, 0.025, 2, 1.2),      # forehead, creature's left (V7: down beside the opening)
    ((0.012, 0.000, 0.192), (1.0, 0.2, 0.0), 0.030, 0.024, 3, 0.8),         # the crown
    ((-0.152, 0.040, 0.118), (0.0, 1.0, 0.5), 0.046, 0.032, 4, 1.0),        # right side of the crown
    ((0.160, 0.090, 0.090), (0.0, 1.0, 0.4), 0.042, 0.032, 5, 1.0),         # left side, behind
    ((-0.040, 0.205, 0.100), (1.0, 0.0, 0.3), 0.044, 0.032, 6, 1.0),        # the back, high
    ((0.070, 0.238, -0.010), (0.0, 0.3, 1.0), 0.040, 0.030, 7, 0.9),        # the back, low
]
# V7: the two forehead holes as the concept-front's (A over the right eye, B beside the left one's upper
# outer corner): A larger and deeper; B moved down beside the opening, tall, leaning in at the top as
# the concept's does, with a bar of bone left between it and the opening.  A is on the top of the
# dome, which faces up: its outline is laid out on a plane turned this far (TEAR_FACE, by seed) toward
# the front, so from in front it is a hole, not a sliver.  Both are shaded dark inside (SHADE).
TEAR_FACE = {1: 0.6}
CAV_DEPTHS = (0.010, 0.030, 0.080)
CAV_TAUS = (0.0, 0.007, 0.016)
_CAVITIES = None


def cavities():
    global _CAVITIES
    if _CAVITIES is None:
        out = []
        for c, u, a, b, sd, dk in CAVITY_SPECS:
            p, n = H3.on_surface(skull_form, c)
            if sd in TEAR_FACE:
                k = TEAR_FACE[sd]
                n = (1.0 - k) * np.asarray(n, float) + k * np.array([0.0, -1.0, 0.0])
                n = n / np.linalg.norm(n)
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


# V6: just above the sockets the plates are worn to more even depths, so their edges there are low
# steps rather than ledges: one deep plate under a shallow one ran a step across the face over both
# sockets, which read as a brow.  Elsewhere the plating is exactly V5's (ease = 0).
# (per layer: how far each plate's depth is drawn to the middle of the range, its tilt lessened, its
# raised rim lessened - the large plates' steps and rims nearly gone, as one of their edges runs a long
# line over each socket; the small plates' steps halved and their rims kept, so the bone over the eyes
# is plated and worn like the forehead it runs down from)
# V7: up to 12 cm above the eyes' middles (fading out by 16 cm) and out to 16.5 cm either side (20.5): V7's
# openings reach 2-3 cm higher than V6's sockets, and a large plate's lower edge ran across the forehead
# 3-4 cm over them - a straight step from temple to temple that read as a visor over the eyes - and
# out to 14 cm either side (18: the sides of the orbits keep their plates)
EASE = dict(z=(0.000, 0.015, 0.120, 0.160), x=(0.140, 0.180), to=0.5, big=(0.9, 0.85, 0.85), small=(0.5, 0.5, 0.0))


def plate_ease(P):
    """0..1: how far the plates' depths are evened out (1 over the sockets, 0 from the forehead up)."""
    z = P[:, 2]
    e = S.sstep(EASE["z"][0], EASE["z"][1], z) * S.sstep(EASE["z"][3], EASE["z"][2], z)
    return e * S.sstep(EASE["x"][1], EASE["x"][0], np.abs(P[:, 0])) * face_zone(P)


def plates_eased(P, ease, scale=8.0, depth=0.010, seed=0, warp=0.024, tilt=0.05, rim=0.0022, layer="big"):
    """gs3_crust.plates, each plate's depth drawn toward the middle of the range by ease * k, its tilt and
    its raised rim lessened by ease * kt and ease * kr ((k, kt, kr) = EASE[layer]), so neighbours meet
    in low steps; where ease is 0 it is gs3_crust.plates exactly."""
    ek, ekt, ekr = EASE[layer]
    W = np.stack([S.fbm(P, 7.0, 2, seed=seed + 31), S.fbm(P, 7.0, 2, seed=seed + 32), S.fbm(P, 7.0, 2, seed=seed + 33)], 1)
    W = W + 0.40 * np.stack([S.fbm(P, 21.0, 2, seed=seed + 34), S.fbm(P, 21.0, 2, seed=seed + 35), S.fbm(P, 21.0, 2, seed=seed + 36)], 1)
    F1, F2, cid, D = C.cells_fp(P + warp * W, scale, seed=seed)
    k = (cid * 1e6).astype(np.int64)
    dv = np.stack([S.hash01(k, seed + 11), S.hash01(k, seed + 12), S.hash01(k, seed + 13)], 1) - 0.5
    dv /= np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-6)
    e = 0.5 * (F2 - F1)
    c = np.where(ease > 0.0, cid + ease * ek * (EASE["to"] - cid), cid)
    return (depth * (0.12 + 0.88 * c) + tilt * (1.0 - ekt * ease) * (D * dv).sum(1)
            - rim * (1.0 - ekr * ease) * np.exp(-(e / 0.0045) ** 2))


def strata(P, F):
    """Layered, eroded plating: the outer bone in sheets a few millimetres thick whose edges are worn
    back unevenly, so the surface steps down in irregular terraces (strongest on the vault)."""
    n = S.fbm(P, 4.5, 3, seed=207) + 0.35 * S.fbm(P, 11.0, 2, seed=208)
    lv = (F + 0.016 * n) / 0.0065
    frac = lv - np.floor(lv)
    step = 0.0024 * S.sstep(0.55, 0.95, frac)
    return F + step * (0.5 + 0.5 * S.sstep(-0.10, 0.06, P[:, 2]))


# V7: the bone round and between the openings is pocked - shallow, bowl-shaped, ragged pits a
# centimetre or more across, eaten into the worn surface, all round each opening (fewer well below it)
# and thinning out up the forehead and down the cheeks, so the bone round the dark is broken and
# uneven (the concept-front's honeycomb) rather than smooth.  Near each rim they are smaller, and they
# stop short of the socket behind it (clear): where they broke into it they added lobes to the outline
# that the concept's openings do not have.  (cells per metre across the face; the share of cells
# holding one; radius (m); depth at most (m); out to this many times the openings' size, fading from
# the first; near the rim - from this share of the size out to this one - this share of their size;
# how close to a socket cavity a pit may come (m))
POCKS = dict(scale=24.0, share=0.75, r=(0.009, 0.020), cap=0.013, reach=(1.28, 1.95), near=(1.28, 1.60, 0.45),
             clear=0.006)


def pock_zone(P):
    """V7: 0..1 - where the pocks are: all round each opening, from its outline out to POCKS['reach']
    (fewer well below it), and between the two, at the face; smaller nearer the opening (near: from
    this share of the radius out to that one, from this share of their size).  (pocks keeps them clear
    of the socket behind the rim.)"""
    out = np.zeros(len(P))
    for sx in (-1, 1):
        rho, vn, _ = open_polar(P, sx)
        nr = POCKS["near"]
        size = nr[2] + (1.0 - nr[2]) * S.sstep(nr[0], nr[1], rho)
        out = np.maximum(out, S.sstep(POCKS["reach"][1], POCKS["reach"][0], rho) * S.sstep(-1.25, -0.55, vn) * size)
    return out * face_zone(P)


def cells_face(P, scale, seed=0, jitter=0.85):
    """V7: cellular noise across the face - in (x, z) only, so every cell's point is on the face, whatever
    the depth: (distance to the nearest point (m), a random number in [0, 1) for its cell)."""
    Q = np.stack([P[:, 0], P[:, 2]], 1) * scale
    i = np.floor(Q).astype(np.int64)
    f = Q - i
    F1 = np.full(len(Q), 1e9)
    cid = np.zeros(len(Q))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            cx, cz = i[:, 0] + dx, i[:, 1] + dz
            hx = S._u01(S._hash(cx, cz, 0, seed))
            hz = S._u01(S._hash(cx, cz, 0, seed + 101))
            d2 = (dx + 0.5 + jitter * (hx - 0.5) - f[:, 0]) ** 2 + (dz + 0.5 + jitter * (hz - 0.5) - f[:, 1]) ** 2
            closer = d2 < F1
            F1 = np.where(closer, d2, F1)
            cid = np.where(closer, S._u01(S._hash(cx, cz, 0, seed + 303)), cid)
    return np.sqrt(F1) / scale, cid


def pocks(P, F, sd=None):
    """V7: the pocks (POCKS), as a field to take from F: in a share of the cells of a pattern across the
    face (cells_face), a bowl-shaped pit eaten into the worn surface, sized by pock_zone.  (A pattern in
    space, as gs3_crust.bites', put most cells' points away from the surface, so few pits opened.)

    sd: the distance to the socket cavities (sockets()); a pit stops POCKS['clear'] short of them.  Each
    cavity opens wider behind its rim than at it, so the bone round an opening is a thin shell over a
    hollow: a pit eaten through it opened a window into the socket, which read as a lobe on the
    opening's outline (one at each opening's upper inner corner) - the pits now break the bone round
    the openings without breaking through it."""
    out = np.ones(len(P))
    z = pock_zone(P)
    m = z > 0.06
    if not m.any():
        return out
    Q = P[m]
    F1, cid = cells_face(Q, POCKS["scale"], seed=171)
    r = POCKS["r"][0] + (POCKS["r"][1] - POCKS["r"][0]) * S.hash01((cid * 1e6).astype(np.int64), 172)
    r = r * (0.30 + 0.70 * S.sstep(0.06, 0.55, z[m])) * (1.0 + 0.50 * S.fbm(Q, 40.0, 2, seed=173))
    cap = POCKS["cap"] * (0.45 + 0.55 * cid / POCKS["share"])
    d = -F[m]                                                    # how far below the worn surface
    bowl = r * np.sqrt(np.clip(1.0 - (np.clip(d, 0.0, None) / cap) ** 2, 0.0, 1.0))
    chip = np.maximum(F1 - bowl, d - cap)
    if sd is not None:                                           # never within `clear` of a cavity
        chip = np.maximum(chip, POCKS["clear"] - sd[m])
    out[m] = np.where(cid < POCKS["share"], chip, 1.0)
    return out


# V6: each socket's rim is cut with a tight edge (k, m) except along its top, where it is rounded (k + top):
# the face over the eye rolls on down into the socket rather than ending in a sharp lip.  V7: along the
# top the rounding comes and goes (ragged: the share of `top` where the noise is low and high), so the
# forehead rolls down into the opening in places and is broken off short in others - an uneven, damaged
# edge, not one smooth roll
# (V7: rounded less - 5 mm, not 10 - and in places not at all, so it does not read as a smooth lid)
ROUND = dict(k=0.003, top=0.005, ragged=(0.0, 1.0))


def rim_top(P):
    """V6: 0..1 - 1 along the upper part of each socket's rim, at the face (where ROUND['top'] applies)."""
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    out = np.zeros(len(P))
    for sx in (-1, 1):
        rho, vn, _ = open_polar(P, sx)                  # V7: round each traced opening
        out = np.maximum(out, S.sstep(0.15, 0.65, vn) * S.sstep(1.45, 1.0, rho))
    lo, hi = ROUND["ragged"]
    return out * S.sstep(0.060, 0.035, w) * (lo + (hi - lo) * S.sstep(-0.25, 0.35, S.fbm(P, 22.0, 2, seed=141)))


def smax_k(a, b, k):
    """gs3_sdf.smax with a blend radius k (> 0) that may vary from point to point."""
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0.0, 1.0)
    return b + (a - b) * h + k * h * (1.0 - h)


# V6: a core of bone along the bridge between the sockets, from just under the bone over the eyes down
# to the sockets' middles, so the bridge is worn about as deep as that bone.  The skull's mass there is
# thin - a rod down the middle of the face, its field shallow behind it - so the same wear cut 1-1.5 cm
# deeper than over the eyes: a hollow right under the bone over them which, in shadow and with the
# sockets either side, ran a dark band across the face and made that bone read as one long brow.  With
# the core the face over the eyes runs on down between them into the muzzle, worn like the rest.
# (the core's axis from z0 to z1 (m) at depth w behind the face, its radius, its width across as a
# share of that, and how smoothly it joins the skull)
BRIDGE = dict(z0=-0.004, z1=0.034, w=0.033, r=0.024, wide=1.25, k=0.010)


def bridge_core(P):
    """V6: the core of bone along the bridge (BRIDGE) - a rod, a little wider than deep."""
    Q = np.asarray(P, float) * np.array([1.0 / BRIDGE["wide"], 1.0, 1.0])
    a = (0.0, float(face_y(BRIDGE["z1"], 0.0)) + BRIDGE["w"], BRIDGE["z1"])
    b = (0.0, float(face_y(BRIDGE["z0"], 0.0)) + BRIDGE["w"], BRIDGE["z0"])
    return S.capsule(Q, a, b, BRIDGE["r"])


def _skull_field_raw(P, detail=1.0, parts=False):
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
    # V6: ... and sunk toward each opening (recess), before the wear, so the slope is worn like the rest
    F0 = F0 + recess(P)
    # V6: the bridge between the sockets given a core, so it is worn no deeper than the bone over them
    F0 = S.smin(F0, bridge_core(P), BRIDGE["k"])
    # V7: the bone round the openings filled up to near the face's front (RIM_FILL), its wear held back
    rg = rim_ring(P)
    F0 = S.smin(F0, rim_fill(P, rg), RIM_FILL["k"])
    ease = plate_ease(P)
    F = F0 + plates_eased(P, ease, scale=7.0, depth=0.016, seed=921, warp=0.026, tilt=0.07, rim=0.0030) * S.sstep(-0.11, -0.06, P[:, 2])
    F = F + plates_eased(P, ease, scale=17.0, depth=0.005, seed=931, warp=0.012, tilt=0.03, rim=0.0014, layer="small")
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
    # V5: on the sockets' outer rims the plating is made shallower too (V4 cut it off at 8 mm there,
    # which left the surface smooth wherever a plate went deeper).  V6: not over the sockets - there
    # the bone is worn like the forehead (shallower wear left a smooth band across the face).  V7: the
    # outer rims are the sides of the face (orbit_sides), guarded less (they are broad, not bars)
    guard = 0.4 * S.sstep(0.006, -0.008, orbit_sides(P))
    # ... and deep in the head, along the lines of V4's sockets, V4's own easing (v4_keep_deep)
    keep = v4_keep_deep(P)
    F = F0 + (1.0 - 0.6 * keep) * (1.0 - 0.45 * guard) * (1.0 - 0.55 * gm) * (1.0 - 0.45 * gg) * (1.0 - 0.4 * rg) * (F - F0)
    # ... and, at most, the sockets' outer rims are eaten about 2.8 cm deep (deeper plates would cut
    # them loose), V4's eased bone 8 mm, the upper jaw's bone 6 mm and the bone just above the gum 3 mm
    F = np.minimum(F, F0 + 0.014 + 0.034 * (1.0 - guard))
    F = np.minimum(F, F0 + 0.008 + 0.040 * (1.0 - keep))
    F = np.minimum(F, F0 + 0.006 + 0.050 * (1.0 - gm))
    F = np.minimum(F, F0 + 0.003 + 0.060 * (1.0 - gg))
    F = np.minimum(F, F0 + RIM_FILL["wear"] + 0.050 * (1.0 - rg))      # V7: round the openings, 1.3 cm
    # V5: the sockets, cut into the worn surface with tight edges, so each rim is the worn outer bone
    # broken off - its points, layers and pits included
    sd = sockets(P, wl=-F)[0]
    Fs = smax_k(F, -sd, ROUND["k"] + ROUND["top"] * rim_top(P))
    # V7: the pocks over and between the openings, eaten into the worn surface after the openings are
    # cut (they are holes, not wear: so they break the openings' edges, and the crust's depth - below the
    # worn surface - darkens their floors)
    Fs = S.smax(Fs, -pocks(P, F, sd), 0.0015)
    Fc = carve_cavities(P, Fs)
    ball = H3.ball_field(P)
    D = np.minimum(Fc, ball)
    if parts:
        return dict(D=D, F=F, F0=F0, Fs=Fs, Fc=Fc, ball=ball)
    return D


def _skull_tags_raw(P, N):
    c = skull_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.08)
    depth0 = depth.copy()
    # the sockets' walls (cut below the worn surface): dark from the rim going in and black from about
    # 3 mm below the surface (2 mm on the floor), so the cavity is dark right from its edge (V6; V5 went
    # black at 1.5 cm, V4 at 3 cm)
    wl = np.clip(-c["F"], 0, None)
    sd, across, w = sockets(P, wl=wl)
    vn = np.where(P[:, 0] < 0.0, open_polar(P, -1)[1], open_polar(P, 1)[1])      # V7: each side's own opening
    low = S.sstep(-0.3, -0.9, vn)
    wall_in = (sd < 0.004) & (c["Fs"] > c["F"] + 0.0005)
    depth = np.where(wall_in, np.maximum(depth, 0.014 + 0.016 * S.sstep(0.0, 0.003 - 0.001 * low, wl)), depth)
    mat[wall_in & (wl > 0.003 - 0.001 * low)] = C.DARK
    # the bone round each opening is stained dark, unevenly, for 2-4 cm out, darkest at the opening -
    # the slope down into it (recess) included (no clean, lit frame; V6: as much above as below)
    reach = 0.026 + 0.022 * S.fbm(P, 24.0, 3, seed=83)
    soot = np.clip(1.0 - (across - 0.006) / np.maximum(reach, 0.004), 0.0, 1.0) * (across >= 0.006)
    soot = soot * S.sstep(-0.012, 0.000, w) * S.sstep(0.060, 0.030, sd)
    depth = np.maximum(depth, 0.030 * soot ** 0.9)
    # V7: ... and the bone under the openings, down to the plating over the teeth, is stained darker in
    # uneven streaks running down from them (the concept's face is dark from the eyes down to the teeth;
    # V6's bone there was a broad lit band)
    under_eyes = (S.sstep(-0.084, -0.068, P[:, 2]) * S.sstep(0.0, -0.4, vn) * S.sstep(0.140, 0.105, np.abs(P[:, 0]))
                  * S.sstep(-0.032, -0.016, w))
    streak = S.sstep(-0.35, 0.45, S.fbm(np.stack([P[:, 0] * 50.0, P[:, 2] * 6.0, P[:, 1] * 6.0], 1), 1.0, 2, seed=87))
    depth = np.maximum(depth, 0.026 * under_eyes * (0.60 + 0.40 * streak))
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
    # V6: the sockets' walls from a little way in: matte black (GS7_socket; deep in the head, behind
    # the eyeballs, V4's marks stand)
    mat[wall_in & (wl > 0.007 - 0.002 * low) & (w < V4_CUT_ZONE[0])] = SOCKET_MAT
    # V7: whatever is seen inside an opening behind its rim - its walls, and any bone beyond them seen
    # through it - is matte black too: the openings are black right through, as the concept's are.
    # The crust there is taken to the same black first (shade, below), smoothly, so where these faces
    # begin nothing shows - no line of black faces across the bone
    mat[(across < -0.002) & (w > 0.006) & (w < V4_CUT_ZONE[0])] = SOCKET_MAT
    # ... as is any bone seen through the opening from the front, well inside its outline and 2 cm back
    # or more - the top of the cheekbone under the right one's lower outer side, the tunnel's far end
    # (not out at the back of the skull, where the openings' lines come out)
    rr, vr, _ = open_polar(P, -1)
    rl, vl, _ = open_polar(P, 1)
    rho_in = np.minimum(rr, rl)
    mat[(rho_in < 0.90) & (w > 0.020) & (w < SHADE["back"])] = SOCKET_MAT
    # ... and the dark of the walls' edges and of the deep places (GS3_dark: a dark brown with a little
    # sheen) is the sockets' black too anywhere within an opening's outline: it ran a dotted brown ring
    # round the black inside each opening, and lit the bone seen through its lower side brown
    mat[(mat == C.DARK) & (rho_in < 1.10) & (w > -0.010) & (w < SHADE["back"])] = SOCKET_MAT
    # the temples: the plating worn through to the dark fibre under it, deep in the hollows
    for sx in (-1, 1):
        cc = TEMPLE["c"]
        q = (P - np.array([sx * cc[0], cc[1], cc[2]])) / np.array(TEMPLE["r"])
        hollow = (np.einsum("ij,ij->i", q, q) < 1.15) & (sx * P[:, 0] > 0.130) & (depth > 0.004) & (mat == C.CRUST)
        mat[hollow & (depth > 0.010)] = C.TENDON
    mat[(c["ball"] < 0.002) & (c["ball"] < c["Fc"])] = C.TENDON
    wall = C.wall_factor(skull_shape, P, N)
    wall[wall_in] = 0.0                     # V5: the sockets' cut walls are not pale torn edges
    wall[rho_in < 1.10] = 0.0               # V7: nor the openings' edges (a pale lip ran round each, dotted)
    # V7: 'shade' - how far GS7_skull_crust takes the crust to the sockets' black.  Per vertex, so the
    # dark comes on smoothly across the faces: each opening black inside its outline and fading out
    # round it - narrowly along its top, where the forehead is broken off at it, more widely round its
    # sides and below, unevenly, and more in the bone's pits and cracks than on its surface - the two
    # forehead holes dark inside, the bone under the eyes stained down to the teeth
    vno = np.where(rr < rl, vr, vl)
    r_out = (SHADE["rim"][0] + SHADE["rim"][1] * S.sstep(0.35, -0.45, vno)
             + SHADE["rim"][2] * S.fbm(P, 28.0, 2, seed=161))
    fade = S.sstep(r_out, SHADE["full"], rho_in)
    fade = np.maximum(S.sstep(SHADE["full"] + 0.02, SHADE["full"] - 0.02, rho_in),
                      fade * (SHADE["surface"] + (1.0 - SHADE["surface"]) * S.sstep(0.002, 0.010, depth0)))
    shade = fade * S.sstep(SHADE["back"], SHADE["back"] - 0.03, w)
    shade = np.maximum(shade, wall_in * S.sstep(0.001, 0.005, wl))      # anything cut into a socket, from 5 mm in
    shade = np.maximum(shade, SHADE["under"] * under_eyes * (0.55 + 0.45 * streak))
    for t in cavities():
        if t.seed in SHADE["tears"]:
            inside = S.sstep(-0.004, 0.004, t.field(P, 0))
            shade = np.maximum(shade, SHADE["tears"][t.seed] * inside * S.sstep(0.006, 0.030, depth0))
    shade = np.maximum(shade, SHADE["pocks"] * pock_zone(P) * S.sstep(0.002, 0.012, depth0))
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    shade[mat != C.CRUST] = 0.0
    # ... except the sockets' black: a crust face beside it has some of its vertices tagged black, and
    # shaded 0 there it lightened toward them - a dotted ring of lit specks round the black inside each
    # opening.  1 there, it is as black as the faces beside it.
    shade[mat == SOCKET_MAT] = 1.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32),
                shade=np.clip(shade, 0.0, 1.0).astype(np.float32))


# V7: no mirroring.  V6 made the eye region mirror-symmetric (the creature's right the mirror image of
# its left); V7's openings are the concept's, each its own, and the bone round them is worn as it comes,
# side by side, as the concept's is.


def skull_field(P, detail=1.0, parts=False):
    """The skull's field (_skull_field_raw: V7 has no mirroring)."""
    return _skull_field_raw(np.asarray(P, float), detail, parts=parts)


def skull_tags(P, N):
    """The skull's tags (_skull_tags_raw)."""
    return _skull_tags_raw(np.asarray(P, float), np.asarray(N, float))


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
    """Eyeball centres (left, right): far back in the sockets, where their axes end (V7: EYE['at'])."""
    out = []
    for sx in (1, -1):
        x, z = EYE["at"][sx]
        out.append(np.array([x, float(face_y(z, x)) + EYE["depth"], z]))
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

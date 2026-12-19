"""Green Stalker V17 - the left eye's variations: what each one changes from V16 R4, as data for gs17_head.

"The left eye" here is the eye on the left as one looks at the creature: its own RIGHT eye, sx = -1 in the head
frame (+x is the creature's left; the rig's RightEye bone).  It is the larger and lower of the two, V10's in every
model up to V16.  "The right eye" (on the right as one looks at it: the creature's left, sx = +1, the rig's
LeftEye bone) is V16 R4's in every V17 variation - lowered 1 cm, its outline redrawn with a level top and turned
12 degrees (gs16_variants) - and so is everything else: the mouth, the jaw, the teeth, the head's shape, the
materials, the body.  V16 R4 is the starting point and stays as it is: with GS17_VARIANT=V16_R4, gs17_head is
gs16_head with GS16_VARIANT=R4 exactly, and with GS17_VARIANT=V10 it is gs10_head exactly (gs17_build checks both).

Each variation gives, for the left eye only (anything not given is V10's, as in V16 R4):
  l_eye     its eyeball's centre seen from the front (x, z, m) - EYE['at'][-1]; the pupil sits on the eyeball's
            front, looking a little down, as V10's
  l_move    how far its opening's centre (OPEN_C[-1]) moves (x, z, m); everything V10 places by the opening goes
            with it - the outline, the plates over its top, the slope of the bone down into it, the rough rim,
            its dark stain
  l_open    its outline redrawn: dict(open=[...], cav=[...]), OPEN_POLY[-1]'s terms - (u, v) mm about the
            opening's centre, u outward as drawn (TURN scales it by 1.026 as seen), v up, star-shaped about the
            centre, anticlockwise; 'open' the opening as seen (along its top, the plates' broken edges), 'cav'
            the cavity behind them
  l_plates  the broken plates over its top, EYE_PLATES[-1]'s terms (outline in the same mm; lift (m); rise (mm))
  l_bar     a bar of bone along part of its edge, a little out from it, framing it (as V7's ORBIT_BAR along the right
            eye's upper outer edge): dict(pts=((x, z), ...) - the points its axis runs through, as seen from the front
            (head frame, m), back=(m, ...) - how far behind the face's front (face_y) its axis lies at each, r=its
            radius (m); made as ORBIT_BAR is, part of the side of the face beside the opening)
  l_recess  the slope of the bone down into it (RECESS's terms, for the left eye only), e.g. dict(depth=0.016)

The outlines and plates are drawn as seen from the front, in mm about the left eye (u outward - toward the image's
left - and v up), and turned into V10's terms by seen_l().  Head frame: metres, +x the creature's left, -y
forward, +z up.
"""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
V16SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), "green_stalker_v16", "src")
if V16SRC not in sys.path:
    sys.path.insert(0, V16SRC)
import gs16_variants as X16                 # V16's right-eye variations: R4 is V17's starting point (read only)

ORDER = ("L1", "L2", "L3", "L4")      # round 1: the four directions
PAIR = ("L4", "L1L3")                 # round 2: the two directions compared side by side, beside V16 R4
TRIO = ("L1L3", "L4", "L4L1")         # round 3: A, B and C compared side by side, beside V16 R4
START = "V16_R4"
NAMES = {"V10": "V10", "V16_R4": "V16 R4 (start)", "L1": "L1 - hooded", "L2": "L2 - shield",
         "L3": "L3 - framed", "L4": "L4 - tilted pair", "L1L3": "L1 + L3 - hooded and framed",
         "L4L1": "L4 + L1 - tilted and hooded"}
TRIO_NAMES = {"L1L3": "A - L1 + L3", "L4": "B - L4", "L4L1": "C - L4 + L1"}      # round 3's letters
PARTS = {"L1L3": ("L1", "L3")}        # a combination: the variations it is made of, each unchanged

V10_EYE = X16.V10_EYE                 # the right eye's V10 place (EYE['at'][1]), for gs17_head's pits (V16's)
# V10's values (gs10_head) for everything a variation may change on the left eye
V10_EYE_L = (-0.0691, -0.0158)       # EYE['at'][-1]
V10_OPEN_C_L = (-0.0627, -0.0177)    # OPEN_C[-1] (OPEN[-1]['c'] moved out by TURN)
TURN_A_L = 1.026                     # TURN[-1][0]: the left opening's drawn u times this is its u as seen
V10_L = dict(l_eye=V10_EYE_L, l_move=(0.0, 0.0), l_open=None, l_plates=None, l_bar=None, l_recess=None)
# V10's own outline and plates for the left eye (gs10_head.OPEN_POLY[-1], EYE_PLATES[-1])
V10_OPEN_L = [(45.0, 6.5), (36.0, 14.5), (29.0, 27.0), (27.5, 39.0), (20.0, 42.0), (13.0, 44.5), (11.5, 57.5), (9.5, 55.0),
              (7.0, 41.5), (2.0, 40.0), (-6.0, 35.5), (-13.0, 37.0), (-28.5, 34.5), (-33.0, 29.5), (-28.5, 21.0), (-31.0, 2.0),
              (-29.5, -7.4), (-31.9, -11.6), (-28.5, -13.9), (-28.5, -14.0), (-19.6, -23.4), (-13.9, -19.9), (-16.7, -29.0), (-15.5, -31.5),
              (-10.5, -34.2), (-6.9, -39.0), (-1.9, -35.7), (0.0, -36.0), (6.7, -34.3), (7.2, -27.0), (11.6, -33.8), (17.0, -34.8),
              (24.1, -38.6), (24.9, -31.9), (27.5, -29.5), (34.2, -33.1), (32.5, -27.2), (42.7, -31.1), (44.0, -30.5), (45.0, -29.2),
              (51.0, -27.1), (50.3, -21.4), (49.0, -16.9), (40.7, -10.2), (50.0, -7.9), (51.5, -3.5)]
V10_CAV_L = (V10_OPEN_L[:2] + [(31.0, 35.0), (27.5, 47.0), (20.0, 51.0), (13.5, 51.0), (11.5, 57.5), (9.5, 55.0), (6.5, 51.0), (2.0, 50.5),
                               (-6.0, 49.5), (-13.0, 49.0), (-29.0, 44.0)] + V10_OPEN_L[13:])
V10_PLATES_L = [dict(poly=[(-34.0, 30.0), (-28.5, 31.0), (-13.0, 33.0), (-6.0, 31.5), (2.0, 36.0), (8.0, 37.5), (9.5, 50.0), (10.0, 62.0),
                           (4.0, 66.0), (-6.0, 63.0), (-14.0, 69.0), (-24.0, 66.0), (-31.0, 60.0), (-35.5, 47.0)], lift=0.0090, rise=(66.0, 46.0)),
                dict(poly=[(12.0, 38.0), (20.0, 38.0), (27.5, 35.0), (28.0, 24.0), (34.0, 30.0), (36.5, 41.0), (33.0, 52.0), (25.0, 58.0),
                           (17.0, 60.0), (12.5, 56.0)], lift=0.0055, rise=(60.0, 44.0))]
# V10's opening's centre as seen from its eye (mm; u outward)
V10_C_SEEN = (round(-(V10_OPEN_C_L[0] - V10_EYE_L[0]) * 1000.0, 3), round((V10_OPEN_C_L[1] - V10_EYE_L[1]) * 1000.0, 3))


def as_seen_l(pts, centre=V10_C_SEEN):
    """V10's terms (mm about the left opening's centre, as drawn) -> mm as seen from the front, about the left eye."""
    return [(round(u * TURN_A_L + centre[0], 3), round(v + centre[1], 3)) for u, v in pts]


V10_OPEN_SEEN = as_seen_l(V10_OPEN_L)
V10_PLATES_SEEN = [dict(poly=as_seen_l(p["poly"]), lift=p["lift"], rise=(p["rise"][0] + V10_C_SEEN[1], p["rise"][1] + V10_C_SEEN[1]))
                   for p in V10_PLATES_L]


def seen_l(eye, centre, open_, cav, plates):
    """An outline and its plates drawn as seen from the front, in mm about the left eye (u outward, v up), with the
    opening's centre `centre` (mm as seen from the eye) -> (l_move, l_open, l_plates) in V10's terms."""
    cu, cv = centre
    c = (eye[0] - cu / 1000.0, eye[1] + cv / 1000.0)              # (u outward is -x on this side)
    move = (round(c[0] - V10_OPEN_C_L[0], 6), round(c[1] - V10_OPEN_C_L[1], 6))
    t = lambda pts: [(round((u - cu) / TURN_A_L, 2), round(v - cv, 2)) for u, v in pts]
    pl = None if plates is None else [dict(poly=t(p["poly"]), lift=p["lift"], rise=(p["rise"][0] - cv, p["rise"][1] - cv)) for p in plates]
    return dict(l_move=move, l_open=dict(open=t(open_), cav=t(cav)), l_plates=pl)


def eye_moved(du, dv):
    """V10's left eye moved du mm outward and dv mm up, as seen."""
    return (round(V10_EYE_L[0] - du / 1000.0, 6), round(V10_EYE_L[1] + dv / 1000.0, 6))


def _x(right="R4", **kw):
    """A model's parameters: the right eye V16's `right` variation (r_*), the left eye V10's but for kw (l_*)."""
    p = copy.deepcopy(X16.params(right))
    p.update(copy.deepcopy(V10_L))
    for k, v in kw.items():
        assert k in V10_L, k
        p[k] = v
    return p


# ----------------------------------------------------------------------------- the variations (as seen, mm about V10's left eye)
# Each is drawn as seen from the front in mm about V10's left eye (u outward - toward the image's left - v up): its
# outline ('open'; 'cav', the cavity behind the plates, where it runs on up behind them), the centre the outline is
# drawn about ('c'), the plates of bone round it, and how far its eye (the pupil) moves ('eye', mm as seen).  The
# outline stays where it is drawn when the eye moves.
AS_SEEN = {}

# L1 - hooded: V10's outline below and on both sides; its top the lowered, level, broken edges of the two plates of the
# forehead's bone over it, about 1 cm lower over its inner and middle part, the crack running on up between them from
# the top's middle, as V10's runs up from its peak.  The cavity runs on up behind the plates as in V10.  The eye is V10's.
L1_TOP = [(26.0, 22.5), (21.0, 27.0), (15.5, 25.5), (9.5, 27.5), (6.5, 28.0), (9.4, 40.3), (4.0, 28.5), (-1.0, 26.5),
          (-7.0, 28.0), (-13.0, 26.0), (-19.5, 27.5), (-26.0, 25.5), (-32.0, 27.0), (-38.5, 25.0)]
AS_SEEN["L1"] = dict(eye=(0.0, 0.0), c=V10_C_SEEN, open=V10_OPEN_SEEN[:2] + L1_TOP + V10_OPEN_SEEN[14:],
                     cav=as_seen_l(V10_CAV_L),
                     plates=[dict(poly=[(-43.0, 21.0), (-36.0, 22.5), (-29.0, 21.0), (-22.0, 23.0), (-15.0, 21.5), (-8.0, 23.0), (-1.0, 21.5),
                                        (3.5, 24.0), (5.0, 34.0), (4.5, 48.0), (3.9, 60.1), (-2.3, 64.1), (-12.6, 61.1), (-20.8, 67.1),
                                        (-31.0, 64.1), (-38.2, 58.1), (-42.8, 45.1)], lift=0.0090, rise=(64.0, 40.0)),
                             dict(poly=[(7.0, 24.5), (12.5, 22.5), (19.0, 24.0), (23.0, 18.5), (27.5, 11.0), (32.5, 17.5), (33.5, 30.0),
                                        (31.1, 39.1), (27.5, 50.1), (19.3, 56.1), (11.0, 58.1), (6.4, 54.1)], lift=0.0060, rise=(58.0, 38.0))])

# L2 - shield: a new outline - a level top (one plate of the forehead's bone, broken off about 1 cm lower than V10's
# top, chipped along its edge) between a pointed inner corner and a pointed outer corner, and under it the dark
# narrowing down to a blunt, broken point a little outward of the eye, its sides bitten as V10's lower edge is; no
# crack.  The pupil 4 mm in and 3 mm up, close under the top.
L2_TOP = [(48.0, 27.0), (43.0, 25.5), (37.5, 26.5), (33.0, 24.0), (29.0, 26.5), (22.0, 27.0), (17.5, 25.0), (12.0, 26.0),
          (8.0, 22.5), (4.0, 26.0), (-4.0, 25.5), (-12.0, 24.5), (-18.0, 26.0), (-24.0, 24.0), (-30.0, 25.0), (-36.0, 23.5),
          (-42.0, 23.0)]
L2_BOWL = [(-39.6, 14.5), (-39.5, 7.9), (-36.3, 1.5), (-36.6, -4.7), (-32.6, -8.9), (-33.3, -13.1), (-29.5, -19.3), (-24.0, -21.5),
           (-25.2, -26.5), (-18.9, -30.8), (-14.3, -34.7), (-10.1, -30.5), (-8.9, -37.0), (-3.1, -40.5), (2.5, -41.5), (6.9, -45.3),
           (10.4, -41.5), (15.7, -43.6), (22.0, -41.1), (23.8, -34.0), (28.1, -36.9), (32.9, -31.4), (37.2, -26.1), (35.4, -20.4),
           (41.1, -17.5), (43.9, -9.9), (42.1, -4.2), (46.2, 1.6), (47.1, 9.5), (46.7, 16.6)]
L2_OPEN = L2_TOP + L2_BOWL
AS_SEEN["L2"] = dict(eye=(-4.0, 3.0), c=(3.0, -8.0), open=L2_OPEN,
                     cav=[(50.0, 31.0), (44.0, 37.0), (34.0, 40.0), (22.0, 41.5), (10.0, 42.0), (-2.0, 41.0), (-14.0, 41.5), (-26.0, 39.0),
                          (-36.0, 35.0), (-45.0, 27.0)] + L2_BOWL,
                     plates=[dict(poly=[(-47.0, 21.0), (-38.0, 22.5), (-28.0, 21.0), (-18.0, 22.5), (-8.0, 21.0), (2.0, 22.5), (12.0, 21.0),
                                        (22.0, 22.5), (32.0, 21.0), (42.0, 22.5), (51.0, 23.0), (53.0, 35.0), (47.0, 48.0), (36.0, 56.0),
                                        (22.0, 60.0), (6.0, 63.0), (-10.0, 60.0), (-24.0, 64.0), (-38.0, 58.0), (-47.0, 46.0), (-50.0, 32.0)],
                                  lift=0.0090, rise=(64.0, 40.0))])

# L3 - framed: V10's outline, its plates and its eye; a bar of bone down its outer side, a little out from it, from
# beside the outer shoulder down into the cheekbone under its outer lower corner - the counterpart of the bar along
# the right eye's upper outer edge (V7's ORBIT_BAR), made the same way - so the dark is held between the plates over
# it, the bar beside it and the cheekbone under it.  (Not under the eye: there nothing stands out in front of the
# face's front, so that no shelf catches the light under the opening - V5, V10.)
# (the bar: its axis through these points as seen about the eye (mm), each this far behind the face's front (mm) -
# set from the depth of the skull's form there before it is worn (gs17_head.skull_form), so that the bar stands
# about 1 cm proud of it; the wear then works the bar and the bone round it alike)
AS_SEEN["L3"] = dict(eye=(0.0, 0.0), c=V10_C_SEEN, open=V10_OPEN_SEEN, cav=as_seen_l(V10_CAV_L), plates=V10_PLATES_SEEN,
                     bar=dict(pts=[(40.0, 30.0), (61.0, 8.0), (66.0, -12.0), (65.0, -32.0)], back=[12.9, 7.0, 4.9, 3.2], r=0.014, k=0.008))

# L4 - tilted pair: R4's turn for the left eye.  V10's own outline, its plates and its crack, brought to 86 % of
# their height about the eye (so the opening is wider than tall, as R4's is, and has a long axis to turn), then turned
# 12 degrees about the eye so its outer side rises and its inner corner sinks (R4 is V16's R2 turned 12 degrees the
# same way for the right eye): the top, which climbed toward the nose, comes level, and the lower edge rises toward the
# outer corner, so the two openings slant alike, each its own shape and size.  The eye is V10's.
def squash_turn(pts, k, deg):
    """Points (u, v) as seen about the eye: v times k, then turned so that the outer side rises (u toward v) by deg."""
    import math
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(round(u * c - k * v * s_, 3), round(u * s_ + k * v * c, 3)) for u, v in pts]


L4_K, L4_TURN = 0.86, 12.0
AS_SEEN["L4"] = dict(eye=(0.0, 0.0), c=squash_turn([V10_C_SEEN], L4_K, L4_TURN)[0], open=squash_turn(V10_OPEN_SEEN, L4_K, L4_TURN),
                     cav=squash_turn(as_seen_l(V10_CAV_L), L4_K, L4_TURN),
                     plates=[dict(poly=squash_turn(p["poly"], L4_K, L4_TURN), lift=p["lift"],
                                  rise=(round(max(v for _, v in squash_turn(p["poly"], L4_K, L4_TURN)), 2),
                                        round(max(v for _, v in squash_turn(p["poly"], L4_K, L4_TURN)) - L4_K * (p["rise"][0] - p["rise"][1]), 2)))
                             for p in V10_PLATES_SEEN])

# L1 + L3 - hooded and framed (round 2): L1 exactly - V10's outline, its top the lowered broken edges of the two plates
# over it, the crack running on up between them - with L3's bar exactly, down the opening's outer side into the
# cheekbone.  The two change different parts of the bone round the opening: L1 its top and the plates over it, L3
# its outer side.  The eye is V10's, as in both.
AS_SEEN["L1L3"] = dict(copy.deepcopy(AS_SEEN["L1"]), bar=copy.deepcopy(AS_SEEN["L3"]["bar"]))


def turned(d, k, deg):
    """A variation drawn as seen, its outline, cavity, plates and centre brought to k of their height about the eye and
    turned deg so that the outer side rises - L4's operation (each plate's lift fading out from its top, as L4's)."""
    st = lambda pts: squash_turn(pts, k, deg)
    return dict(eye=d["eye"], c=st([d["c"]])[0], open=st(d["open"]), cav=st(d["cav"]),
                plates=[dict(poly=st(p["poly"]), lift=p["lift"],
                             rise=(round(max(v for _, v in st(p["poly"])), 2),
                                   round(max(v for _, v in st(p["poly"])) - k * (p["rise"][0] - p["rise"][1]), 2)))
                        for p in d["plates"]])


# L4 + L1 - tilted and hooded (round 3): L1 exactly - V10's sides and lower edge, its top the lowered, level, broken
# edges of the two plates over it, the crack running on up between them - turned 12 degrees about the eye so that its
# outer side rises and its inner corner sinks: L4's turn, which is R4's (V16's R4 is R2, a lowered level top, turned
# 12 degrees the same way), so the two openings slant alike.  L4 first brought V10's outline to 86 % of its height, to
# make it wider than tall and give it a long axis to turn; L1's lowered top has done that already, so L4 + L1 takes
# the turn alone (with the 86 % as well it would be about 7.3 cm tall and 0.79 as tall as wide, nearer a slit).  The
# eye is V10's.
L4L1_K = 1.0
AS_SEEN["L4L1"] = turned(AS_SEEN["L1"], L4L1_K, L4_TURN)


def _model(name):
    d = AS_SEEN[name]
    du, dv = d["eye"]
    eye = eye_moved(du, dv)
    sh = lambda pts: [(round(u - du, 3), round(v - dv, 3)) for u, v in pts]          # about the moved eye
    plates = None if d.get("plates") is None else [dict(poly=sh(p["poly"]), lift=p["lift"], rise=(p["rise"][0] - dv, p["rise"][1] - dv))
                                                   for p in d["plates"]]
    kw = seen_l(eye, (d["c"][0] - du, d["c"][1] - dv), sh(d["open"]), sh(d.get("cav", d["open"])), plates)
    if plates is None:
        kw.pop("l_plates")
    if d.get("bar"):                                                                # as seen (mm) -> head frame (m)
        b = d["bar"]
        kw["l_bar"] = dict(pts=tuple((round(eye[0] - (u - du) / 1000.0, 5), round(eye[1] + (v - dv) / 1000.0, 5)) for u, v in b["pts"]),
                           back=tuple(round(x / 1000.0, 5) for x in b["back"]), r=b["r"], k=b["k"])
    if d.get("recess"):
        kw["l_recess"] = d["recess"]
    if (du, dv) != (0.0, 0.0):
        kw["l_eye"] = eye
    return _x("R4", **kw)


PARAMS = {"V10": _x("V10"), "V16_R4": _x("R4")}
for _n in AS_SEEN:
    PARAMS[_n] = _model(_n)


def params(name):
    return PARAMS[name]


def changed(name):
    """The parameters variation `name` changes from V16 R4's."""
    p, b = PARAMS[name], PARAMS[START]
    return sorted(k for k in p if p[k] != b[k])


# one line each, for the sheets
SUMMARY = {
    "L1": "V10's outline, its top (the two plates' broken edges) brought down about 1.4 cm over the pupil and less steep, the crack running on up between them.",
    "L2": "a new outline: a level, chipped top (one plate, about 1.5 cm lower) between pointed corners, the dark narrowing under it to a blunt broken point; the pupil 4 mm in and 3 mm up.",
    "L3": "V10's outline, framed: a bar of bone down its outer side into the cheekbone, the counterpart of the right eye's bar along its upper outer edge.",
    "L4": "V10's outline, plates and crack brought to 86 % of their height and turned 12 degrees, outer side up - R4's turn: its lower edge rises outward, its top peaks at the crack over the eye and climbs about half as steeply.",
    "L1L3": "L1 and L3 together, each unchanged: L1's top (the two plates' broken edges brought down over the pupil, less steep, the crack running on up between them) and L3's bar of bone down the outer side into the cheekbone.",
    "L4L1": "L1 turned 12 degrees about the eye, outer side up - L4's turn: L1's lowered top (the two plates' broken edges) and its crack, with V10's sides and lower edge, the lower edge rising outward and the inner corner sinking; not first brought to 86 % as L4 is (L1's lowered top already makes it wider than tall).",
}

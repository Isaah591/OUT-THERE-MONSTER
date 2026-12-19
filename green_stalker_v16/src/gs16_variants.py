"""Green Stalker V16 - the right eye's variations: what each one changes from V10, as data for gs16_head.

"The right eye" here is the eye on the right as one looks at the creature: its own LEFT eye, sx = +1 in the
head frame (+x is the creature's left).  It is the higher of the two in V10.  "The left eye" (on the left as one
looks at it: the creature's right, sx = -1) is V10's in every variation, and so is everything else - the
mouth, the jaw, the teeth, the head's shape, the materials, the body.  V10 is the baseline and stays as it is:
with GS16_VARIANT=V10, gs16_head is gs10_head exactly (gs16_build checks it).

Each variation gives, for the right eye only, in V10's own terms (gs10_head):
  r_eye     its eyeball's centre seen from the front (x, z, m) - EYE['at'][1]; the pupil sits on the eyeball's
            front, looking a little down, as V10's
  r_move    how far its opening's centre (OPEN_C[1]) moves (x, z, m); everything V10 places by the opening goes
            with it - the outline, the plates over its top, the bone bar along its upper outer edge, the slope
            of the bone down into it, the rough rim, the pits round it, the dark stain round it
  r_open    its outline redrawn: dict(open=[...], cav=[...]), OPEN_POLY[1]'s terms - (u, v) mm about the
            opening's centre, u outward as drawn (TURN scales it by 0.908 as seen), v up, star-shaped about the
            centre, anticlockwise; 'open' the opening as seen (along its top, the plates' broken edges), 'cav' the
            cavity behind them
  r_plates  the broken plates over its top, EYE_PLATES[1]'s terms (outline in the same mm; lift (m); rise (mm))
  r_bar     the bone bar along its upper outer edge: ORBIT_BAR's terms, e.g. dict(at=(deg, deg), out=share)
  r_hole    forehead hole B, beside its upper outer corner: (dx, dz) m to move it

R2 and R4 are drawn as seen from the front, about the eye (seen(), below, turns them into V10's terms).
Anything not given is V10's.  Head frame: metres, +x the creature's left, -y forward, +z up.
"""
import copy

ORDER = ("R1", "R2", "R3", "R4")
NAMES = {"V10": "V10", "R1": "R1 - lowered", "R2": "R2 - level top", "R3": "R3 - plated corner", "R4": "R4 - tilted"}

# V10's values (gs10_head) for everything a variation may change
V10_EYE = (0.0525, 0.0040)          # EYE['at'][1]; the left eye's is (-0.0691, -0.0158), and stays so
V10_OPEN_C = (0.0756, 0.0089)       # OPEN_C[1] (OPEN[1]['c'] moved by TURN)
TURN_A = 0.908                      # TURN[1][0]: the right opening's drawn u times this is its u as seen
V10 = dict(r_eye=V10_EYE, r_move=(0.0, 0.0), r_open=None, r_plates=None, r_bar=None, r_hole=None)
# V10's own outline and plate for the right eye (gs10_head.OPEN_POLY[1], EYE_PLATES[1]), for R3, which keeps them
V10_OPEN = [(38.3, 3.4), (39.1, 6.9), (34.1, 9.1), (31.5, 12.5), (24.0, 17.5), (14.5, 20.0), (7.0, 27.0), (3.5, 33.0),
            (-3.0, 38.5), (-12.0, 40.0), (-20.0, 46.0), (-29.0, 50.5), (-38.0, 47.5), (-43.0, 37.0), (-46.0, 30.0), (-49.9, 23.2),
            (-50.3, 18.3), (-46.1, 12.4), (-46.0, 12.0), (-44.0, 1.0), (-46.0, -7.5), (-41.0, -17.5), (-39.2, -19.1), (-31.3, -18.1),
            (-34.7, -23.4), (-33.0, -25.0), (-22.5, -23.0), (-22.3, -23.1), (-20.9, -26.8), (-16.0, -25.7), (-14.0, -26.5), (-6.0, -21.0),
            (-0.4, -21.9), (2.3, -26.2), (4.4, -22.5), (10.0, -22.5), (8.4, -15.9), (14.1, -22.5), (17.0, -22.5), (23.0, -20.0),
            (29.3, -20.5), (28.4, -15.7), (30.0, -13.4), (26.3, -9.6), (38.1, -10.9), (43.0, -6.0)]
V10_CAV = [(41.2, 3.6), (43.5, 7.7), (39.7, 10.6), (34.0, 22.0), (26.0, 28.0), (15.5, 31.0), (8.0, 35.0), (4.0, 38.0)] + V10_OPEN[8:]
V10_PLATE = dict(poly=[(2.0, 29.0), (6.0, 23.0), (14.5, 16.0), (24.0, 13.5), (31.5, 8.5), (37.0, 0.0), (41.5, -1.0), (46.0, 8.0),
                       (46.5, 22.0), (41.0, 33.0), (33.0, 41.0), (22.0, 46.0), (12.0, 46.5), (4.0, 43.0), (1.0, 36.0)],
                 lift=0.0090, rise=(47.0, 30.0))


def _x(**kw):
    p = copy.deepcopy(V10)
    for k, v in kw.items():
        assert k in p, k
        p[k] = v
    return p


def seen(eye, centre, open_, cav, plates):
    """An outline and its plates drawn as seen from the front, in mm about the eye (u outward, v up), with the
    opening's centre `centre` (mm as seen from the eye) -> (r_move, r_open, r_plates) in V10's terms."""
    cu, cv = centre
    c = (eye[0] + cu / 1000.0, eye[1] + cv / 1000.0)
    move = (round(c[0] - V10_OPEN_C[0], 6), round(c[1] - V10_OPEN_C[1], 6))
    t = lambda pts: [(round((u - cu) / TURN_A, 2), round(v - cv, 2)) for u, v in pts]
    pl = [dict(poly=t(p["poly"]), lift=p["lift"], rise=(p["rise"][0] - cv, p["rise"][1] - cv)) for p in plates]
    return dict(r_move=move, r_open=dict(open=t(open_), cav=t(cav)), r_plates=pl)


# ----------------------------------------------------------------------------- the variations

# R1, the control: V10's eye exactly - its outline, plate, bar and pupil - moved straight down 1.3 cm, half the
# 2.66 cm its opening's centre stands over the left one's.  It shows what lowering alone does.
DROP_R1 = 0.013

# R2 to R4: the eye lowered 1 cm (its pupil then 1 cm over the left one's, not 2) and the opening reshaped round it,
# each in its own way, so that the pupil sits in the upper part of its dark, as the left eye's does.  (V10's
# right pupil has 5.5 cm of dark over it and 2.4 cm under it, the left one's 3.8 and 4.5: the right opening reads
# as raised over its eye, like a lifted brow.)
DROP = 0.010
EYE_LOW = (V10_EYE[0], V10_EYE[1] - DROP)

# R2 - level top: V10's own outline, moved down 1 cm with the eye, with two changes.  Its raised inner corner - the
# top climbing 2 cm toward the nose from the end of V10's plate - is broken off level with that end, so from there
# the top runs level, in small broken steps, over the pupil to the inner corner; and the inner half of its lower
# edge (its bites and points of bone included) sits 1 cm lower, fading back to V10's toward the outer point.  The
# outer point, the plate over the outer part of the top, the inner side and the bone round it are V10's.  (Round 1
# redrew the whole outline level-topped round the pupil: the opening went round and as large as the left eye's -
# two dark ovals, V9's goggles again - so R2 keeps V10's.)  V10's terms (mm about the opening's centre, as drawn):
R2_TOP = [(3.5, 30.5), (-2.0, 29.5), (-7.5, 28.0), (-13.0, 29.0), (-18.5, 27.5), (-24.0, 29.0), (-30.0, 27.0),
          (-35.5, 28.5), (-41.0, 27.0), (-46.0, 27.5)]          # in place of V10's 7 to 14


def _drop(pts, d=10.0, u=(-12.0, 22.0), v=(8.0, -6.0)):
    """V10's lower edge, its inner half d mm lower: all of it inward of u[0], none outward of u[1]; on the inner
    side, from none at v[0] to all at v[1]."""
    out = []
    for x, y in pts:
        su = min(max((u[1] - x) / (u[1] - u[0]), 0.0), 1.0)
        sv = min(max((v[0] - y) / (v[0] - v[1]), 0.0), 1.0)
        out.append((x, round(y - d * su * sv, 2)))
    return out


R2_LOW = _drop(V10_OPEN[15:])
R2_OPEN = V10_OPEN[:7] + R2_TOP + R2_LOW
R2_CAV = [(41.2, 3.6), (43.5, 7.7), (39.7, 10.6), (34.0, 22.0), (26.0, 28.0), (15.5, 31.0), (8.0, 33.0), (4.0, 34.0)] + R2_TOP[1:] + R2_LOW
R2_PLATES = [V10_PLATE]

# R3 - plated corner: R2's opening - the same place, the same outer point and lower edge - but its raised inner
# corner not broken away: a second broken plate of the forehead's bone has slid down over it, its jagged lower edge
# the top as seen, a little lower than R2's (about 3 cm over the pupil), and behind it V10's cavity runs on up into
# the dark, as behind V10's plate.  The new plate's outer side runs in under V10's plate, standing a little less
# far off the bone, so the two meet in a small step, layered.  (Round 2 left a gap between them: a notch up into the
# dark at the top, which read as a new crack.)  R2 against R3 shows the plating doing what R2's broken bone does.
# V10's terms:
R3_TOP = [(3.5, 30.5), (-1.0, 28.5), (-6.5, 27.5), (-12.0, 25.5), (-17.5, 27.0), (-23.0, 25.0), (-28.5, 26.5),
          (-34.0, 24.5), (-39.5, 26.0), (-46.0, 25.0)]
R3_OPEN = V10_OPEN[:7] + R3_TOP + R2_LOW
R3_CAV = V10_CAV[:15] + R2_LOW
R3_PLATE = dict(poly=[(6.0, 26.5), (-1.0, 25.5), (-6.5, 24.5), (-12.0, 22.5), (-17.5, 24.0), (-23.0, 22.0), (-28.5, 23.5),
                      (-34.0, 21.5), (-39.5, 23.0), (-47.5, 22.0), (-51.5, 31.0), (-48.0, 44.0), (-39.0, 55.0), (-27.0, 58.5),
                      (-15.0, 54.5), (-6.0, 49.0), (2.0, 44.0), (6.5, 36.0)],
                lift=0.0065, rise=(58.5, 33.0))

# R4 - tilted: R2 exactly - its outline, its plate - turned 12 degrees about the eye, so the outer point rises and
# the inner corner sinks: a long, sidelong opening, its lower edge rising to the outer point.  R2 against R4 shows
# the tilt alone.  (The bone bar along the upper outer edge turns with it.)
R4_TURN = 12.0
V10_CENTRE_FROM_EYE = (round((V10_OPEN_C[0] - V10_EYE[0]) * 1000.0, 2), round((V10_OPEN_C[1] - V10_EYE[1]) * 1000.0, 2))


def as_seen(pts, centre=V10_CENTRE_FROM_EYE):
    """V10's terms (mm about the opening's centre, as drawn) -> mm as seen from the front, about the eye."""
    return [(u * TURN_A + centre[0], v + centre[1]) for u, v in pts]


def rot(pts, deg):
    """Points (u, v) as seen about the eye, turned anticlockwise as seen (the outer side up) by deg."""
    import math
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(round(u * c - v * s_, 3), round(u * s_ + v * c, 3)) for u, v in pts]


def _rot_plates(plates, deg):
    out = []
    for p in plates:
        poly = rot(as_seen(p["poly"]), deg)
        top = max(v for _, v in poly)
        out.append(dict(poly=poly, lift=p["lift"], rise=(round(top, 2), round(top - (p["rise"][0] - p["rise"][1]), 2))))
    return out


R4_CENTRE = rot([V10_CENTRE_FROM_EYE], R4_TURN)[0]
R4_OPEN, R4_CAV = rot(as_seen(R2_OPEN), R4_TURN), rot(as_seen(R2_CAV), R4_TURN)
R4_PLATES = _rot_plates(R2_PLATES, R4_TURN)

PARAMS = {
    "V10": _x(),
    "R1": _x(r_eye=(V10_EYE[0], V10_EYE[1] - DROP_R1), r_move=(0.0, -DROP_R1)),
    "R2": _x(r_eye=EYE_LOW, r_move=(0.0, -DROP), r_open=dict(open=R2_OPEN, cav=R2_CAV), r_plates=R2_PLATES),
    "R3": _x(r_eye=EYE_LOW, r_move=(0.0, -DROP), r_open=dict(open=R3_OPEN, cav=R3_CAV), r_plates=[V10_PLATE, R3_PLATE]),
    "R4": _x(r_eye=EYE_LOW, r_bar=dict(at=(72.0 + R4_TURN, 12.0 + R4_TURN)), **seen(EYE_LOW, R4_CENTRE, R4_OPEN, R4_CAV, R4_PLATES)),
}


def params(name):
    return PARAMS[name]


def changed(name):
    """The parameters variation `name` changes from V10's."""
    p = PARAMS[name]
    return sorted(k for k in p if p[k] != V10[k])


# one line each, for the sheets
SUMMARY = {
    "R1": "the control: V10's right eye exactly - outline, plate, pupil - moved straight down 1.3 cm.",
    "R2": "V10's outline moved down 1 cm, its raised inner corner broken off level and the inner half of its lower edge 1 cm lower.",
    "R3": "R2's opening, but a second broken plate slid down over the raised inner corner instead, layered under V10's plate, the cavity running on up behind it.",
    "R4": "R2 turned 12 degrees about the eye, so the outer point rises and the inner corner sinks: a long, sidelong opening.",
}

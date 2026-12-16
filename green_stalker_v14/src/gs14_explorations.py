"""Green Stalker V14 - the four eye-shape explorations (data).  Each one changes only the top of each eye
opening as seen, the skull's broken plating over it, and the pocket behind that plating; gs14_head reads
one of them (env GS14_EXPLORATION; "V10", the default, is V10 itself).

Everything here is drawn as V10's openings and plates are (gs10_head's OPEN_POLY and EYE_PLATES): u outward,
v up, mm about the opening's centre OPEN[sx]['c'], before TURN.  sx = -1 is the creature's right eye (the
picture's left), +1 its left.  Its pupil, as drawn, is at about (6, 0) on the right and (-25, -6) on the left.

V10's openings are tall, and their tops rise toward the nose - the left one by about 27 degrees, the right
one's dome-shaped top peaked over its pupil - which reads as wide-eyed, brows raised.  Each exploration
brings the top down, so that the pupil sits high in its opening, under the bone, with the dark below it:

A  the overhang: the top comes down least (about 2.2 cm over the pupils as seen from the front), level,
   and the plating over it stands out furthest - up to 1.5 cm off the bone at its broken lower edge, tilting
   out from its top - so its edge hangs over the opening as a thick broken shelf;
B  narrower, angular openings: the tops lowest (about 1.7 cm over the pupils), level, broken into straight
   pieces at angles to each other; the plating stands out as V10's;
C  the inclination: the tops fall toward the nose, about 10 degrees over the inner half of each opening
   (about 1.9 cm over the pupils, less toward the nose); the plating as V10's;
D  the three together, each held back: tops about 1.75 cm over the pupils, falling about 6 degrees toward
   the nose, the plating standing out up to 1.2 cm.

Every top is broken plate edge, not a cut: straight pieces at slight angles to each other, small steps where
one plate ends and the next begins, a chip broken out of the edge here and there and a point of bone left
hanging - the same breaks in all four (BREAKS, FEATURES), so they differ only in their height, their
inclination and the plating's lift.  (The first round had straight tops, which read as sawn; and its
"hood", the plating bending forward and down over the eye, made a smooth rounded shelf - a brow ridge - and
was dropped.)

The rest of each opening - its outer shoulder, its inner side down the bridge, its whole lower edge with
its points and bites - is V10's (KEEP), and so is the cavity behind, but for the pocket that runs on up
behind the plating over each opening's top: V10's runs 0.5-1.5 cm up behind its plates' edges; here it is
cut 1 cm up behind the new edge (CAV_MARGIN) - otherwise the plating that now covers the old top would be a
thin shell over a hollow 2-3 cm tall, and broke through where the bone is pitted.  Deep in the head (from
7.5 cm behind the face) the sockets are V10's.  The tops never rise above V10's but on the left eye's outer
shoulder, where V10's top falls away outward on a slant; there the plating's edge is broken back by a few mm,
inside V10's cavity.
"""
import math

ORDER = ("A", "B", "C", "D")
TITLE = {
    "A": "A - overhang",
    "B": "B - narrower, angular",
    "C": "C - falling toward the nose",
    "D": "D - combined, held back",
}
SUMMARY = {
    "A": "The broken plating over each eye stands out up to 1.5 cm off the bone, tilting out from its top, so its edge hangs over "
         "the opening as a thick broken shelf; the top comes down least (about 2.2 cm over the pupil from the front), level.",
    "B": "Each opening's top brought down lowest (about 1.7 cm over the pupil from the front), level, its broken edge in straight "
         "pieces at angles; the plating stands out as V10's.",
    "C": "Each opening's top falls toward the nose, about 10 degrees over its inner half (about 1.9 cm over the pupil from the "
         "front, less toward the nose); the plating as V10's.",
    "D": "The three held back and combined: tops about 1.75 cm over the pupil from the front, falling about 6 degrees toward the "
         "nose, the plating standing out up to 1.2 cm.",
}

# each top's trend: (u, v) stations, outer to inner, straight between them (mm, as drawn; the opening as seen
# from the front is about 4.5 mm lower, the plates' edges hanging DROP under it)
TREND = {
    "A": {-1: [(30.0, 27.1), (6.2, 26.8), (-30.0, 27.1)], 1: [(26.0, 22.0), (-25.4, 21.5), (-48.8, 22.0)]},
    "B": {-1: [(30.0, 21.8), (6.2, 21.7), (-30.0, 22.3)], 1: [(26.0, 14.6), (-25.4, 14.3), (-48.0, 14.9)]},
    "C": {-1: [(30.0, 26.3), (6.2, 23.7), (-30.0, 18.4)], 1: [(26.0, 22.0), (-25.4, 16.0), (-48.0, 13.2)]},
    "D": {-1: [(30.0, 24.6), (6.2, 22.7), (-30.0, 20.4)], 1: [(26.0, 19.0), (-25.4, 15.3), (-48.0, 13.9)]},
}
# where each top ends on the inside (u, mm): it meets V10's inner side there (KEEP)
INNER_END = {"A": {-1: -30.0, 1: -48.8}, "B": {-1: -30.0, 1: -47.5}, "C": {-1: -30.0, 1: -47.5}, "D": {-1: -30.0, 1: -47.5}}
# the broken edge, the same in all four: its height off the trend (mm) at these u, straight between them -
# straight pieces at slight angles, a small step where one plate ends and the next begins (the right eye's
# two plates either side of the crack at u 11; the left eye's three at u 2.5 and -23.5, the inner one hanging
# lower), the inner end dipping
BREAKS = {
    -1: [(30.0, 1.0), (24.0, -0.2), (19.0, 0.6), (14.0, -1.0), (9.5, 1.4), (4.0, 0.3), (-1.0, 0.7), (-9.0, -0.5), (-15.0, 0.3),
         (-21.0, -0.9), (-26.0, -0.1), (-30.0, -0.6)],
    1: [(26.0, 0.8), (19.0, -0.3), (13.0, 0.5), (7.0, -0.4), (3.5, -1.2), (1.5, 0.8), (-5.0, 0.2), (-12.0, 0.8), (-18.0, -0.3),
        (-22.5, 0.6), (-24.5, -1.0), (-31.0, -0.2), (-37.0, 0.5), (-43.0, -0.4), (-48.0, -0.9)],
}
# chips broken out of the edge (depth + : up into the plating) and points of bone left hanging (- : down into
# the opening), each a narrow V along the ray from the opening's centre (so the outline stays star-shaped
# about it): (u at its middle, depth, half its width at the edge, mm).  On the right eye the first is the crack
# up between its two plates, where V10's top peaked (as V10's).
FEATURES = {
    -1: [(11.75, 3.0, 1.4), (-4.5, 2.4, 1.8), (-18.0, -2.6, 2.0)],
    1: [(10.0, 2.0, 1.8), (-8.0, -2.2, 2.0), (-34.0, 2.2, 1.8)],
}
CRACK_A = 4.0          # A's crack runs further up (its plates stand out further)
# the left eye's outer shoulder, from V10's corner (KEEP) up to the trend's start at u 26: its two vertices'
# u and how far up that way they are (a share of the rise, and a small break, mm)
LEAD_IN = {1: [(35.0, 0.40, -0.4), (30.5, 0.75, 0.5)]}
# V10's vertices kept round the rest of the opening: (the last one kept on the outer side, the first kept on
# the inner side) - everything from the inner one round the bottom to the outer one is V10's
KEEP = {
    "A": {-1: ((36.0, 14.5), (-31.0, 2.0)), 1: ((39.1, 6.9), (-50.3, 18.3))},
    "B": {-1: ((36.0, 14.5), (-31.0, 2.0)), 1: ((39.1, 6.9), (-46.1, 12.4))},
    "C": {-1: ((36.0, 14.5), (-31.0, 2.0)), 1: ((39.1, 6.9), (-46.1, 12.4))},
    "D": {-1: ((36.0, 14.5), (-31.0, 2.0)), 1: ((39.1, 6.9), (-46.1, 12.4))},
}
DROP = 3.5            # each plate's lower edge this far under the top (mm), for the cut to break it off there
CAV_MARGIN = 10.0     # the pocket behind the plating runs this far up behind the new top (mm, along the ray)

# the plates: V10's three, each brought down to the new top (its upper outline, where it rises out of the
# bone, V10's), and two new ones over the left eye's inner part, which V10 left bare.  Per exploration, each
# plate's lift at its lower edge (mm).  Each rises as V10's do (a smooth step from 0 at its top), over V10's
# height for V10's lift and proportionally further for more - so a plate standing out further tilts out over
# more of its height rather than stepping up
LIFT = {
    "A": dict(R_in=15.0, R_out=11.0, L_out=13.0, L_mid=14.0, L_in=12.0),
    "B": dict(R_in=9.0, R_out=5.5, L_out=9.0, L_mid=9.5, L_in=6.5),
    "C": dict(R_in=9.0, R_out=5.5, L_out=9.0, L_mid=9.5, L_in=6.5),
    "D": dict(R_in=12.0, R_out=8.5, L_out=11.0, L_mid=11.5, L_in=9.5),
}
BASE_LIFT = LIFT["B"]
# V10's plates' upper outlines (from gs10_head.EYE_PLATES), from the foot of one side round the top to the
# foot of the other; the lower edges are made from the new top
UPPER = {
    "R_in": [(9.5, 50.0), (10.0, 62.0), (4.0, 66.0), (-6.0, 63.0), (-14.0, 69.0), (-24.0, 66.0), (-31.0, 60.0), (-35.5, 47.0)],
    "R_out": [(34.0, 30.0), (36.5, 41.0), (33.0, 52.0), (25.0, 58.0), (17.0, 60.0), (12.5, 56.0)],
    "L_out": [(37.0, 0.0), (41.5, -1.0), (46.0, 8.0), (46.5, 22.0), (41.0, 33.0), (33.0, 41.0), (22.0, 46.0), (12.0, 46.5),
              (4.0, 43.0), (1.0, 36.0)],
    "L_mid": [(2.5, 38.0), (-3.0, 45.0), (-10.0, 47.5), (-17.0, 52.0), (-24.5, 55.0)],
    "L_in": [(-21.5, 56.5), (-29.0, 58.5), (-37.0, 55.0), (-44.0, 48.0), (-50.0, 38.0), (-53.0, 28.0)],
}
# where each rises from 0 (v, mm) and, for the base lift (BASE_LIFT: V10's), all of it
RISE = {"R_in": (66.0, 46.0), "R_out": (60.0, 44.0), "L_out": (47.0, 30.0), "L_mid": (54.0, 34.0), "L_in": (58.0, 38.0)}
# each plate's lower edge: (side, u from, u to (outer end first))
SPAN = {"R_in": (-1, 9.0, -34.0), "R_out": (-1, 31.0, 12.5), "L_out": (1, 35.0, 1.0), "L_mid": (1, 3.5, -24.5),
        "L_in": (1, -21.5, -52.0)}


def _interp(pts, u):
    """Piecewise straight through pts (u, v) at u, held level past their ends."""
    pts = sorted(pts)
    if u <= pts[0][0]:
        return pts[0][1]
    if u >= pts[-1][0]:
        return pts[-1][1]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u0 <= u <= u1:
            return v0 + (v1 - v0) * (u - u0) / (u1 - u0)


def _line(name, sx):
    """The top without its chips and points: (u, v) from its outer end to its inner one (mm, as drawn)."""
    trend, brk = TREND[name][sx], BREAKS[sx]
    u0 = max(u for u, _ in trend)
    u1 = INNER_END[name][sx]
    us = sorted({u for u, _ in trend + brk if u1 < u <= u0} | {u0, u1}, reverse=True)
    pts = [(u, round(_interp(trend, u) + _interp(brk, u), 2)) for u in us]
    if sx in LEAD_IN:
        v_corner = KEEP[name][sx][0][1]
        top0 = pts[0][1]
        pts = [(u, round(v_corner + k * (top0 - v_corner) + dv, 2)) for u, k, dv in LEAD_IN[sx]] + pts
    return pts


def _with_features(name, sx, pts):
    """The top with its chips, points and crack (FEATURES): each a V along the ray from the opening's centre,
    its foot on the line either side."""
    out = list(pts)
    for uc, depth, hw in FEATURES[sx]:
        if sx == -1 and uc == FEATURES[-1][0][0] and name == "A":
            depth = CRACK_A
        ua, ub = uc + hw, uc - hw
        foot_a = (ua, round(_interp(pts, ua), 2))
        foot_b = (ub, round(_interp(pts, ub), 2))
        mv = _interp(pts, uc)
        r = math.hypot(uc, mv)
        tip = (round(uc / r * (r + depth), 2), round(mv / r * (r + depth), 2))
        i = next(k for k, (u, _) in enumerate(out) if u < ua)              # the first vertex past the V's outer foot
        j = next(k for k, (u, _) in enumerate(out) if u <= ub)             # ... and past its inner foot
        out = out[:i] + [foot_a, tip, foot_b] + out[j:]
    return out


def top(name, sx):
    """Side sx's top in exploration `name`: (u, v) from its outer end to its inner one (mm, as drawn)."""
    pts = _with_features(name, sx, _line(name, sx))
    ang = [math.atan2(v, u) for u, v in pts]
    assert all(b > a for a, b in zip(ang, ang[1:])), (name, sx, "the top is not star-shaped about the centre")
    return pts


TOPS = {name: {sx: top(name, sx) for sx in (-1, 1)} for name in ORDER}


def opening(name, sx, v10_open):
    """Side sx's opening as seen in exploration `name`: V10's (v10_open, gs10_head's OPEN_POLY[sx]['open'])
    round its sides and bottom, the new top over it."""
    outer, inner = KEEP[name][sx]
    v10 = [tuple(p) for p in v10_open]
    i_out, i_in = v10.index(outer), v10.index(inner)
    kept = v10[i_in:] + v10[:i_out + 1]
    return kept + TOPS[name][sx]


def _lower_edge(name, key):
    """A plate's lower edge, DROP under the new top (its chips and points too), from its outer end to its inner one."""
    sx, ua, ub = SPAN[key]
    line, full = _line(name, sx), TOPS[name][sx]
    inside = [(u, v) for u, v in full if ub < u < ua]
    ends = [(ua, _interp(line, ua)), (ub, _interp(line, ub))]
    return [(u, round(v - DROP, 2)) for u, v in [ends[0]] + inside + [ends[1]]]


def plates(name):
    """Exploration `name`'s plates, as gs14_head.EYE_PLATES: {sx: [dict(name, poly, lift (m), rise=(v0, v1) mm)]}
    - gs10_head.plate_lift's smooth step from 0 at v0 to all of the lift at v1."""
    L = LIFT[name]
    out = {-1: [], 1: []}
    for key in ("R_in", "R_out", "L_out", "L_mid", "L_in"):
        sx = SPAN[key][0]
        poly = _lower_edge(name, key) + list(reversed(UPPER[key]))     # along its lower edge, then back over its top
        v0, v1 = RISE[key]
        v1 = v0 - (v0 - v1) * max(1.0, L[key] / BASE_LIFT[key])
        out[sx].append(dict(name=key, poly=[(float(u), float(v)) for u, v in poly], lift=L[key] / 1000.0,
                            rise=(float(v0), float(v1))))
    return out


def describe(name):
    """Per side, as drawn: the top's height over the pupil (mm), its fall toward the nose over the inner half
    of the opening's top (degrees, + = its inner end lower; u as seen, TURN's scale), the plates' largest lift (mm)."""
    pupil = {-1: (6.2, 0.5), 1: (-25.4, -6.3)}
    turn = {-1: 1.026, 1: 0.908}
    out = {}
    for sx in (-1, 1):
        line = _line(name, sx)
        u_out = 30.0 if sx == -1 else 26.0
        u_in = INNER_END[name][sx]
        u_mid = 0.5 * (u_out + u_in)
        fall = _interp(line, u_mid) - _interp(line, u_in)
        out[sx] = dict(over_pupil_mm=round(_interp(line, pupil[sx][0]) - pupil[sx][1], 1),
                       fall_toward_nose_deg=round(math.degrees(math.atan2(fall, (u_mid - u_in) * turn[sx])), 1),
                       plate_lift_mm=max(v for k, v in LIFT[name].items() if SPAN[k][0] == sx))
    return out

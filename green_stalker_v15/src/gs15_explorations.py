"""Green Stalker V15 - the four facial explorations: what each one changes from V10, as data for gs15_head.

V10 is the baseline and stays as it is.  Each exploration is V10's head with some of these changed; anything not
given is V10's, and with GS15_EXPLORATION=V10 gs15_head is gs10_head exactly (gs15_build checks it).

  A  eyes and upper face   the mouth V10's
  B  mouth and jaw         the eyes V10's
  C  the whole face        eyes, upper face, mouth and jaw together
  D  my own direction      asymmetry, and the eyes and mouth joined by the broken face

Head frame (gs15_head): metres, origin at the cranium's centre, +x the creature's left, -y forward, +z up.
"""
import copy

ORDER = ("A", "B", "C", "D")
NAMES = {"V10": "V10", "A": "A - eyes and upper face", "B": "B - mouth and jaw", "C": "C - the whole face",
         "D": "D - the broken face"}

# V10's values (gs10_head), for every parameter an exploration may change
V10 = dict(
    # the jaw's rest: degrees open from closed (the rig's Neutral; PartlyOpen and FullyOpen are 18 and 40 more)
    rest_open=8.0,
    # the dental arches (gs3_head.Arch): half-width at the back, front, back, front radius, slope, droop
    upa=dict(A=0.086, yf=-0.272, yb=0.010, rc=0.072, slope=-0.03, droop=-0.008),
    loa=dict(A=0.068, yf=-0.246, yb=0.010, rc=0.056, slope=0.08, droop=-0.004),
    # the mouth's corners: the cheek walls' front edges, top and bottom (y, m)
    cheek_front=(-0.220, -0.196),
    # the teeth: None = V10's (TEETH, tooth_specs); else a dict for gs15_head.tooth_specs_x
    teeth=None,
    # the jaws' plated edges over the teeth: None = V10's torn shards; else a dict for the broken, stepped edge
    upper_edge=None,
    lower_edge=None,
    # the gums: how far the margin reaches toward the tips where whole / drawn back (upper, lower), thickness
    gum=dict(reach=(0.0095, 0.0015), reach_lower=(0.0055, 0.0005), thick=0.0080),
    # the maxilla's lower edge raised inside the gum (m), so more of the gum shows under the plates
    maxilla_up=0.0,
    # how black the bone round the upper teeth's roots goes (gs10_head.MOUTH_SHADE['most'])
    mouth_shade=0.96,
    # the gums' and tongue's material: "GS9_gum" (V10's near-black burgundy) or "GS3_tendon" (the body's red-brown fibre)
    gum_material="GS9_gum",
    # the lower jaw: the chin block (centre offset, half-extents, rounding), the body's rounding
    chin=((0.0, 0.003, -0.060), (0.036, 0.022, 0.025), 0.018),
    mand_round=0.012,
    # the eyes: how far behind the face's front the eyeballs' centres are, their radius, the eyeball's material
    eye_depth=0.096,
    eye_r=0.014,
    eye_at={-1: (-0.0691, -0.0158), 1: (0.0525, 0.0040)},       # (x, z) of each eye's centre (-1: the creature's right)
    # the sockets' axes: None = from each opening's centre straight back to its eye (V10's); or a dict(depth, at)
    # to keep V10's sockets when the eyes move
    socket_axis=None,
    eye_material="GS5_eyeball",
    # the upper face: LEAN (gs10_head) - how far the face's front leans back above the sockets
    lean_A=4.5,
    # cracks through the face's plating (polylines in the head frame, on the face): [] in V10
    fissures=(),
)


def _x(**kw):
    p = copy.deepcopy(V10)
    for k, v in kw.items():
        assert k in p, k
        p[k] = v
    return p


# ----------------------------------------------------------------------------- the explorations

# B: the mouth closed and too wide, its teeth chunky, uneven and interlocking, its edges broken plates
#    with the gum showing under them; the lower jaw heavier
MOUTH_B = dict(
    rest_open=1.5,
    upa=dict(A=0.100, yf=-0.276, yb=0.010, rc=0.082, slope=-0.03, droop=-0.010),
    loa=dict(A=0.082, yf=-0.250, yb=0.010, rc=0.066, slope=0.08, droop=-0.006),
    cheek_front=(-0.170, -0.150),
    teeth=dict(style="uneven", seed=(171, 183)),
    # the plating comes down over the upper teeth and up round the lower ones, so the closed mouth is a long
    # band of crossing teeth between broken edges (round 2's edges at the gums showed the teeth whole, bared)
    upper_edge=dict(seed=501, up=-0.020, range=(-0.014, 0.020), seg=(0.016, 0.040), tilt=0.20, shard=0.014),
    lower_edge=dict(seed=511, up=0.018, range=(-0.016, 0.010), seg=(0.016, 0.040), tilt=0.15, shard=0.008),
    maxilla_up=0.003,
    mouth_shade=0.82,                 # (the plating over the teeth in shade, as V10's band over them: lit, round 4's read as a lip)
    gum=dict(reach=(0.0095, 0.0020), reach_lower=(0.0070, 0.0015), thick=0.0085),
    chin=((0.0, 0.002, -0.062), (0.050, 0.024, 0.027), 0.010),
    mand_round=0.007,
)

# A: the eyes - wet black eyeballs nearer the openings, carrying V10's tiny red pupils
EYES_A = dict(eye_depth=0.062, eye_r=0.018, eye_material="GS15_eyeball_wet", lean_A=2.0,
              eye_at={-1: (-0.0691, -0.0060), 1: (0.0525, 0.0150)},
              socket_axis=dict(depth=0.096, at={-1: (-0.0691, -0.0158), 1: (0.0525, 0.0040)}))

# C: A's eyes and upper face with B's mouth, joined by a crack from under each eye down through the plating to
#    the mouth's edge (the burgundy under the plating in them)
CRACKS_C = (       # (round 1's, 3.6 mm wide at the eye, read only close up)
    dict(pts=[(-0.0735, -0.0440), (-0.0775, -0.0600), (-0.0830, -0.0760), (-0.0865, -0.0920)], w=(0.0052, 0.0024), seed=901),
    dict(pts=[(0.0850, -0.0080), (0.0885, -0.0300), (0.0960, -0.0520), (0.1015, -0.0720), (0.1050, -0.0900)], w=(0.0052, 0.0024), seed=902),
)
CRACK_D = dict(pts=[(0.0850, -0.0080), (0.0885, -0.0300), (0.0960, -0.0520), (0.1015, -0.0720), (0.1050, -0.0900)], w=(0.0052, 0.0024), seed=902)   # (round 3: 3.6 mm, too fine to see)

# D: my own direction, from the reference's proportions and its unevenness: a wider mouth, still, its edges
#    broken off in steps over the teeth, which are broken shards along both edges with a dark slit left open
#    between them (round 1's short blocky pegs, in a mouth 3 degrees open, read as a wide, human grin); the
#    eyes mismatched - the left one near and seen, the right one a deep hole with only its point of red - and
#    one crack from the seen eye down to the mouth
MOUTH_D = dict(
    rest_open=2.0,
    upa=dict(A=0.110, yf=-0.278, yb=0.010, rc=0.094, slope=-0.03, droop=-0.010),
    loa=dict(A=0.092, yf=-0.252, yb=0.010, rc=0.078, slope=0.06, droop=-0.006),
    cheek_front=(-0.150, -0.130),
    teeth=dict(style="shard", seed=(271, 283)),
    # ... and over the creature's left side of the front, a stretch of it broken away 4 cm higher, in steps, up
    # toward the left eye: the bone, roots and burgundy tissue under it bared (arc length along the jaw, m:
    # from, to, how much higher, the steps' width)
    upper_edge=dict(seed=601, up=-0.018, range=(-0.012, 0.016), seg=(0.022, 0.046), tilt=0.16, shard=0.012, soft=0.0012,
                    breaks=((0.405, 0.455, 0.040, 0.014),)),
    lower_edge=dict(seed=611, up=0.016, range=(-0.014, 0.010), seg=(0.020, 0.044), tilt=0.20, shard=0.010, soft=0.0014),   # (round 3: level pieces, sharp steps: battlements)
    maxilla_up=0.004,
    mouth_shade=0.82,
    gum=dict(reach=(0.0080, 0.0020), reach_lower=(0.0065, 0.0015), thick=0.0085),
    chin=((0.0, 0.002, -0.062), (0.050, 0.024, 0.027), 0.010),
    mand_round=0.007,
)
EYES_D = dict(eye_depth={-1: 0.096, 1: 0.060}, eye_r={-1: 0.014, 1: 0.017}, eye_material="GS15_eyeball_wet",
              eye_at={-1: (-0.0691, -0.0158), 1: (0.0525, 0.0150)},
              socket_axis=dict(depth=0.096, at={-1: (-0.0691, -0.0158), 1: (0.0525, 0.0040)}),
              fissures=(CRACK_D,))

PARAMS = {
    "V10": _x(),
    "A": _x(**EYES_A),
    "B": _x(**MOUTH_B),
    "C": _x(**EYES_A, **MOUTH_B, fissures=CRACKS_C),
    "D": _x(**MOUTH_D, **EYES_D),
}


def params(name):
    return PARAMS[name]


def changed(name):
    """The parameters exploration `name` changes from V10's."""
    p = PARAMS[name]
    return sorted(k for k in p if p[k] != V10[k])


# one line each, for the sheets
SUMMARY = {
    "A": "the eyes brought forward and up in their sockets, dark and faintly wet, so they are seen watching from "
         "under a heavier upper face; the openings, the pupils and the mouth V10's.",
    "B": "the mouth shut: crooked, crowded, uneven teeth, the upper row hanging down past the lower, between broken plates brought down over them; a "
         "wider jaw, its corners further back; the eyes V10's.",
    "C": "A's eyes and upper face with B's mouth and jaw, joined by a crack from under each eye down to the mouth.",
    "D": "asymmetric: a dark slit lined with broken shards, the plating over the teeth broken away up toward the left "
         "eye, a crack between them; the left eye near and seen, the right a deep hole.",
}

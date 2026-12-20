"""Green Stalker V17 final - the skeleton: 20 bones, their joints, the cuts that make the limbs' rigid
segments, and the skin weights of the pieces that bend smoothly.

    Root
    └ LowerTorso                        (the pelvis)
      ├ UpperTorso                      (the chest; the waist joint between them)
      │ ├ Neck
      │ │ └ Head
      │ │   ├ Jaw
      │ │   ├ LeftEye
      │ │   └ RightEye
      │ ├ LeftUpperArm > LeftLowerArm > LeftHand      (shoulder, elbow, wrist; the hand is the blunt stump)
      │ └ RightUpperArm > RightLowerArm > RightHand
      ├ LeftUpperLeg > LeftLowerLeg > LeftFoot        (hip, knee, ankle; the foot is the plinth)
      └ RightUpperLeg > RightLowerLeg > RightFoot

"Left" and "Right" are the creature's own sides (+x is its left).  World frame of the Blender files,
metres, bind pose: -y = front, +z = up.

Where the joints come from:
  * the body's (shoulders, elbows, wrists, hips, knees, the pelvis, the waist, the base of the neck): V3's
    joints (green_stalker_v3/src/gs3_body.J, measured from the concept on this same body - V17 C's body is
    V3's byte for byte), except the ankle: it sits at the top of the plinth foot, where the leg is cut
    (ANKLE_Z), 4 cm above V3's;
  * the head's (Neck, Head, Jaw): V17 C's head rig exactly (read from the final high-detail model);
  * the eyes': each eyeball's centre (V17 C's rig had the eye bones on the pupils themselves, so turning
    them would only have spun the 3 mm bead in place and swung the eyeball out of its socket).

Bone axes (as V3's and ASTRA R08's): local Y runs from the bone's head to its tail; local X points to
the creature's left (square to the bone).  So for an arm or leg hanging down, +X rotation swings it
backward (-X forward; the elbow and knee bend about X); for the torso, neck and head +X bends them
forward, +Y turns them toward the creature's left, +Z tilts them toward its right; for the jaw, +X
opens it (checked against V17 C's own jaw positions by the build).

The limbs are rigid segments (as ASTRA R08 v2's armoured joints): each arm and leg is cut at the elbow
and wrist, or the knee and ankle, into segments that each follow one bone with weight 1.  At each cut
both segments end in a rounded knuckle that reaches into the other, hidden inside it at rest; as the
joint bends the knuckles fill the outside of the bend, so no opening or cut face shows (cuts(),
gs17f_mesh.py).  The torso (with the neck) is one smooth skin: LowerTorso and UpperTorso blended across the waist, then
UpperTorso, Neck and Head up the neck, and the throat under the lower jaw follows the Jaw part of the
way.  The cheek walls blend Head (top) to Jaw (bottom) as V17 C's do.  The skull, the upper gum and
teeth follow Head; the lower jaw, its gum and teeth and the tongue follow Jaw; the eyeballs and pupils
their eye bones.  At most 4 influences per vertex, normalised; nothing on Root.
"""
import math
import numpy as np

STUD = 0.28                       # metres per stud (Roblox: 1 stud = 0.28 m)
ARMATURE = "GreenStalkerV17"
PREFIX = "GreenStalkerV17"
GROUPS = ("Head", "Jaw", "Eyes", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")
MESHES = {g: f"{PREFIX}_{g}" for g in GROUPS}

# V3's body joints (gs3_body.J), +x = the creature's left; mirrored for its right
J = {
    "Pelvis": (0.0, 0.025, 1.130), "Waist": (0.0, 0.025, 1.330), "Neck": (0.0, -0.080, 1.890),
    "UpperArm": (0.420, 0.060, 1.770), "LowerArm": (0.530, 0.015, 1.320), "Hand": (0.566, -0.080, 0.975),
    "HandEnd": (0.588, -0.150, 0.700),
    "UpperLeg": (0.170, 0.030, 1.080), "LowerLeg": (0.235, 0.012, 0.620), "FootEnd": (0.275, -0.240, 0.050),
}
V3_ANKLE = np.array([0.270, 0.040, 0.200])
ANKLE_Z = 0.240                   # the top of the plinth foot (the leg's sections widen below about 0.2 m)


def _ankle():
    k = np.array(J["LowerLeg"])
    t = (k[2] - ANKLE_Z) / (k[2] - V3_ANKLE[2])
    return k + t * (V3_ANKLE - k)


J["Foot"] = tuple(float(v) for v in _ankle())


def joint(name, side=1):
    p = J[name]
    return np.array([p[0] * side, p[1], p[2]], float)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def bones(head_rig):
    """(name, parent, head, tail) in metres, bind pose.  head_rig: {bone: (head, tail)} for Neck, Head and
    Jaw from V17 C's rig, and {LeftEye/RightEye: (eyeball centre, pupil centre)}."""
    nk_h, nk_t = head_rig["Neck"]
    out = [
        ("Root", None, (0.0, 0.0, 0.0), (0.0, 0.0, 0.30)),
        ("LowerTorso", "Root", joint("Pelvis"), joint("Waist")),
        ("UpperTorso", "LowerTorso", joint("Waist"), joint("Neck")),
        ("Neck", "UpperTorso", nk_h, nk_t),
        ("Head", "Neck", *head_rig["Head"]),
        ("Jaw", "Head", *head_rig["Jaw"]),
    ]
    for nm in ("LeftEye", "RightEye"):
        c, p = (np.asarray(v, float) for v in head_rig[nm])
        out.append((nm, "Head", c, c + unit(p - c) * 0.05))
    for side, s in ((1, "Left"), (-1, "Right")):
        out += [(s + "UpperArm", "UpperTorso", joint("UpperArm", side), joint("LowerArm", side)),
                (s + "LowerArm", s + "UpperArm", joint("LowerArm", side), joint("Hand", side)),
                (s + "Hand", s + "LowerArm", joint("Hand", side), joint("HandEnd", side))]
    for side, s in ((1, "Left"), (-1, "Right")):
        out += [(s + "UpperLeg", "LowerTorso", joint("UpperLeg", side), joint("LowerLeg", side)),
                (s + "LowerLeg", s + "UpperLeg", joint("LowerLeg", side), joint("Foot", side)),
                (s + "Foot", s + "LowerLeg", joint("Foot", side), joint("FootEnd", side))]
    return [(n, p, tuple(float(v) for v in h), tuple(float(v) for v in t)) for n, p, h, t in out]


def build_armature(bone_list, name=ARMATURE):
    """The armature from (name, parent, head, tail); every bone's local X to the creature's left (bones
    that themselves run sideways keep local Z up).  Bones are not connected (Roblox reads every joint
    as its own transform)."""
    import bpy
    from mathutils import Vector
    arm = bpy.data.armatures.new(name + "_Skeleton")
    ao = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(ao)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ao.select_set(True)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    for (nm, parent, head, tail) in bone_list:
        eb = arm.edit_bones.new(nm)
        eb.head, eb.tail = Vector(head), Vector(tail)
        y = unit(np.array(tail) - np.array(head))
        if abs(y @ X) < 0.80:
            x = unit(X - (X @ y) * y)
            z = np.cross(x, y)
        else:
            z = unit(Z - (Z @ y) * y)
        eb.align_roll(Vector(z))
        if parent:
            eb.parent = arm.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.display_type = "OCTAHEDRAL"
    ao.show_in_front = True
    return ao


# ----------------------------------------------------------------------------- the limbs' cuts

def chains(side):
    """Each limb's bones, in order from the body, with the joint between each pair."""
    s = "Left" if side > 0 else "Right"
    return {"Arm": [s + "UpperArm", s + "LowerArm", s + "Hand"], "Leg": [s + "UpperLeg", s + "LowerLeg", s + "Foot"]}


def cuts(side):
    """{limb: [cut, ...]}: each cut = dict(name, point (the joint), normal (pointing away from the body,
    along the limb), upper bone, lower bone).  The elbow, wrist and knee are cut on the plane that bisects
    the joint's angle; the ankle square to the shin (a bisecting plane would slice along the top of the
    plinth).  Both segments of a cut end in a rounded knuckle (gs17f_mesh.py)."""
    s = "Left" if side > 0 else "Right"
    sh, el, wr, he = (joint(k, side) for k in ("UpperArm", "LowerArm", "Hand", "HandEnd"))
    hp, kn, an = (joint(k, side) for k in ("UpperLeg", "LowerLeg", "Foot"))

    def bis(a, p, b):
        return unit(unit(p - a) + unit(b - p))
    return {
        "Arm": [dict(name="elbow", point=el, normal=bis(sh, el, wr), upper=s + "UpperArm", lower=s + "LowerArm"),
                dict(name="wrist", point=wr, normal=bis(el, wr, he), upper=s + "LowerArm", lower=s + "Hand")],
        "Leg": [dict(name="knee", point=kn, normal=bis(hp, kn, an), upper=s + "UpperLeg", lower=s + "LowerLeg"),
                dict(name="ankle", point=an, normal=unit(an - kn), upper=s + "LowerLeg", lower=s + "Foot")],
    }


# ----------------------------------------------------------------------------- smooth skin (metres, bind pose)

def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# the torso: LowerTorso below the waist band, UpperTorso above it (a band about as tall as the waist is deep);
# up the neck UpperTorso -> Neck -> Head along the neck's axis (fractions of the neck's length), only near
# the axis so the shoulders stay on UpperTorso (V3's neck bands, which were measured on this torso)
WAIST = (1.200, 1.470)
NECK = dict(r=(0.08, 0.45), neck_t=(-0.35, 0.55), head_t=(0.35, 1.06))


def torso_weights(V, neck_axis):
    """{bone: weights} for the torso skin.  neck_axis = (the base of the neck, the skull joint)."""
    V = np.asarray(V, float)
    wu = sstep(WAIST[0], WAIST[1], V[:, 2])
    w = {"LowerTorso": 1.0 - wu, "UpperTorso": wu}
    a, b = (np.asarray(p, float) for p in neck_axis)
    L = float(np.linalg.norm(b - a))
    ax = (b - a) / L
    d = V - a
    t = (d @ ax) / L
    r = np.linalg.norm(d - (d @ ax)[:, None] * ax[None], axis=1)
    near = sstep(NECK["r"][1], NECK["r"][0], r)
    wn = near * sstep(NECK["neck_t"][0], NECK["neck_t"][1], t)
    wh = near * sstep(NECK["head_t"][0], NECK["head_t"][1], t)
    wn = wn * (1.0 - wh)
    keep = 1.0 - wn - wh
    w = {k: v * keep for k, v in w.items()}
    w["Neck"] = wn
    w["Head"] = wh
    return w


def add_jaw_share(w, share_jaw):
    """Move a share of each vertex's weight to the Jaw (the throat under the lower jaw), taken from the
    Head's weight first (the throat hangs from the skull), then evenly from the rest."""
    w = dict(w)
    s = np.clip(np.asarray(share_jaw, float), 0.0, 1.0)
    from_head = np.minimum(w.get("Head", 0.0), s)
    w["Head"] = w.get("Head", 0.0) - from_head
    rest = s - from_head
    others = [k for k in w if k != "Head"]
    tot = sum(w[k] for k in others)
    for k in others:
        w[k] = w[k] - rest * np.where(tot > 1e-9, w[k] / np.maximum(tot, 1e-9), 0.0)
    w["Jaw"] = w.get("Jaw", 0.0) + s
    return w


def limit(w, k=4):
    """At most k influences per vertex, tiny weights dropped, renormalised to sum 1."""
    names = list(w)
    M = np.stack([np.broadcast_to(np.asarray(w[n], float), np.shape(w[names[0]])) for n in names], 1).copy()
    M[M < 1e-3] = 0.0
    if M.shape[1] > k:
        idx = np.argsort(-M, axis=1)[:, k:]
        np.put_along_axis(M, idx, 0.0, axis=1)
    M /= np.maximum(M.sum(1, keepdims=True), 1e-9)
    return {n: M[:, i] for i, n in enumerate(names)}

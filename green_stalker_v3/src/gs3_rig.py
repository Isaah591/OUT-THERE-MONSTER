"""Green Stalker V3 - the skeleton: 23 bones, names, hierarchy, bind pose, bone axes and skin weights.

    Root
    └ Pelvis
      ├ Spine
      │ └ Chest
      │   ├ Neck
      │   │ └ Head
      │   │   ├ Jaw
      │   │   ├ LeftEye
      │   │   └ RightEye
      │   ├ LeftShoulder > LeftUpperArm > LeftLowerArm > LeftHand
      │   └ RightShoulder > RightUpperArm > RightLowerArm > RightHand
      ├ LeftUpperLeg > LeftLowerLeg > LeftFoot
      └ RightUpperLeg > RightLowerLeg > RightFoot

The joints are the V3 body's (gs3_body.J, measured from the concept) and the head's (gs3_head:
the skull-base knuckle, the jaw hinge, the pupils).  The bind pose is the model's own: standing,
hunched, head thrust forward, arms hanging a little away from the body, mouth open JAW_OPEN degrees.

Bone axes (Blender convention): local Y runs along the bone; local X points to the creature's left
(square to the bone), except for bones that themselves run sideways (the shoulders), whose local Z
points up.  So for a limb hanging down, +X rotation swings it backward; for the spine, chest, neck and
head, +X bends them forward; +Y turns them toward the creature's left; for the jaw, +X opens it.

Skin (smooth, for continuous meshes): the arms and legs are single columns, so their weights blend
along each limb across the shoulder, elbow, wrist, knee and ankle (bands 0.2-0.4 m long, about
the limb's thickness); the
torso blends Pelvis - Spine - Chest by height and, up the neck, Chest - Neck - Head, and the throat
under the mandible follows the Jaw part of the way (so the opening jaw stretches it instead of sinking
into it); the cheek fibres blend from Head (top) to Jaw (bottom) so they stretch as the jaw moves.
Every vertex has at most 4
influences (Roblox's limit), normalised to 1.
"""
import math
import numpy as np
import gs3_sdf as S
import gs3_body as B
import gs3_head as H

STUD = 0.28
ARMATURE = "GreenStalkerV3"
MESHES = {g: "GreenStalkerV3_" + g for g in ("Head", "Jaw", "Eyes", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")}


def hw(p):
    return B.head_to_world(np.asarray([p], float))[0]


def skull_joint():
    return hw(H.BALL["c"])


def bones():
    """(name, parent, head, tail) in metres, bind pose."""
    j = lambda n, s=1: B.joint(n, s)
    skull = skull_joint()
    out = [
        ("Root", None, (0.0, 0.0, 0.0), (0.0, 0.0, 0.30)),
        ("Pelvis", "Root", j("Pelvis"), j("Spine")),
        ("Spine", "Pelvis", j("Spine"), j("Chest")),
        ("Chest", "Spine", j("Chest"), j("Neck")),
        ("Neck", "Chest", j("Neck"), skull),
        ("Head", "Neck", skull, hw((0.0, 0.020, 0.170))),
        ("Jaw", "Head", hw(H.HINGE), hw(H.to_open(np.array([[0.0, H.LOA.yf - 0.01, H.GUM_LO_Z - 0.06]]))[0])),
    ]
    for i, c in enumerate(H.pupil_centres()):
        nm = "LeftEye" if i == 0 else "RightEye"
        out.append((nm, "Head", hw(c), hw(c + np.array([0.0, -0.05, 0.0]))))
    for side, nm in ((1, "Left"), (-1, "Right")):
        out += [
            (nm + "Shoulder", "Chest", j("Shoulder", side), j("UpperArm", side)),
            (nm + "UpperArm", nm + "Shoulder", j("UpperArm", side), j("LowerArm", side)),
            (nm + "LowerArm", nm + "UpperArm", j("LowerArm", side), j("Hand", side)),
            (nm + "Hand", nm + "LowerArm", j("Hand", side), j("HandEnd", side)),
        ]
    for side, nm in ((1, "Left"), (-1, "Right")):
        out += [
            (nm + "UpperLeg", "Pelvis", j("UpperLeg", side), j("LowerLeg", side)),
            (nm + "LowerLeg", nm + "UpperLeg", j("LowerLeg", side), j("Foot", side)),
            (nm + "Foot", nm + "LowerLeg", j("Foot", side), j("FootEnd", side)),
        ]
    return [(n, p, tuple(float(v) for v in h), tuple(float(v) for v in t)) for n, p, h, t in out]


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def build_armature(bone_list=None):
    import bpy
    from mathutils import Vector
    bl = bone_list or bones()
    arm = bpy.data.armatures.new(ARMATURE + "_Skeleton")
    ao = bpy.data.objects.new(ARMATURE, arm)
    bpy.context.scene.collection.objects.link(ao)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ao.select_set(True)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    for (name, parent, head, tail) in bl:
        eb = arm.edit_bones.new(name)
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


# ----------------------------------------------------------------------------- skin weights (metres, bind pose)

# blend bands (metres; neck_t and head_t are fractions of the neck's length): how far each joint's
# weight change is spread.  The limbs are 40-50 cm thick and the neck is short and broad, so the bands
# are about as long as the limb is thick (shorter ones shear the plating far from the bone axis: at
# 0.20 m a 30 degree elbow bend squashed edges to 0.28); measured with src/gs3_audit.py.
BANDS = dict(elbow=0.42, wrist=0.28, knee=0.42, ankle=(0.13, 0.10),
             neck_r=(0.08, 0.45), neck_t=(-0.35, 0.55), head_t=(0.35, 1.06))


def _along(V, pts):
    """A smooth coordinate along the polyline pts (metres from pts[0]; negative before the first point,
    past the end beyond the last).  Each interior point has a plane bisecting the angle of the two
    segments meeting there (the end points have planes square to their segments); a vertex between the
    planes of points k and k+1, at signed distances dk >= 0 and dk1 < 0, sits at arc length
    c_k + (c_k1 - c_k) * dk / (dk - dk1).  This is continuous everywhere, however far a vertex lies off
    the axis; the nearest point on a bent polyline is not - it jumps from one segment to the next across
    the inside of a bend, which split the weights of neighbouring vertices at the elbows and knees."""
    pts = np.asarray(pts, float)
    V = np.asarray(V, float)
    m = len(pts) - 1
    u = [(pts[k + 1] - pts[k]) / np.linalg.norm(pts[k + 1] - pts[k]) for k in range(m)]
    c = np.concatenate([[0.0], np.cumsum([np.linalg.norm(pts[k + 1] - pts[k]) for k in range(m)])])
    nrm = [u[0]] + [(u[k - 1] + u[k]) / np.linalg.norm(u[k - 1] + u[k]) for k in range(1, m)] + [u[m - 1]]
    d = np.stack([(V - pts[k]) @ nrm[k] for k in range(m + 1)], 1)
    s = np.where(d[:, 0] < 0.0, d[:, 0], c[m] + d[:, m])          # before the start / past the end
    done = (d[:, 0] < 0.0) | (d[:, m] >= 0.0)
    for k in range(m):
        inside = ~done & (d[:, k] >= 0.0) & (d[:, k + 1] < 0.0)
        t = d[inside, k] / (d[inside, k] - d[inside, k + 1])
        s[inside] = c[k] + t * (c[k + 1] - c[k])
        done |= inside
    return s


def _chain_weights(s, joints, names, band):
    """Weights for bones in sequence along a chain: joints[k] (arc length) separates names[k] from
    names[k+1]; the weight passes from one to the next over band[k] metres centred on the joint."""
    n = len(names)
    w = np.zeros((len(s), n))
    for i in range(n):
        a = np.ones(len(s)) if i == 0 else S.sstep(joints[i - 1] - band[i - 1] / 2, joints[i - 1] + band[i - 1] / 2, s)
        b = np.ones(len(s)) if i == n - 1 else 1.0 - S.sstep(joints[i] - band[i] / 2, joints[i] + band[i] / 2, s)
        w[:, i] = a * b
    w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    return {nm: w[:, i] for i, nm in enumerate(names)}


def arm_weights(V, side):
    nm = "Left" if side > 0 else "Right"
    sh, el, wr, he = (B.joint(k, side) for k in ("UpperArm", "LowerArm", "Hand", "HandEnd"))
    s = _along(V, [sh, el, wr, he])
    L1 = float(np.linalg.norm(el - sh))
    L2 = L1 + float(np.linalg.norm(wr - el))
    w = _chain_weights(s, [L1, L2], [nm + "UpperArm", nm + "LowerArm", nm + "Hand"], [BANDS["elbow"], BANDS["wrist"]])
    # the shoulder bone takes part of the dome over the joint (above it along the arm), nothing below
    ws = 0.45 * S.sstep(0.04, -0.12, s)
    w = {k: v * (1.0 - ws) for k, v in w.items()}
    w[nm + "Shoulder"] = ws
    return w


def leg_weights(V, side):
    nm = "Left" if side > 0 else "Right"
    hp, kn, an = (B.joint(k, side) for k in ("UpperLeg", "LowerLeg", "Foot"))
    s = _along(V, [hp, kn, an])
    L1 = float(np.linalg.norm(kn - hp))
    w = _chain_weights(s, [L1], [nm + "UpperLeg", nm + "LowerLeg"], [BANDS["knee"]])
    # the foot: the plinth and the ankle above it, by height
    wf = S.sstep(an[2] + BANDS["ankle"][0], an[2] - BANDS["ankle"][1], V[:, 2])
    w = {k: v * (1.0 - wf) for k, v in w.items()}
    w[nm + "Foot"] = wf
    return w


def torso_weights(V):
    z = V[:, 2]
    wp = 1.0 - S.sstep(1.17, 1.36, z)
    wc = S.sstep(1.42, 1.64, z)
    ws = np.clip(1.0 - wp - wc, 0.0, 1.0)
    w = {"Pelvis": wp, "Spine": ws, "Chest": wc}
    # up the neck: Chest -> Neck -> Head along the neck's axis, only near the axis (not the shoulders)
    a, b = B.neck_axis()
    L = float(np.linalg.norm(b - a))
    ax = (b - a) / L
    d = V - a
    t = (d @ ax) / L
    r = np.linalg.norm(d - (d @ ax)[:, None] * ax[None], axis=1)
    near = S.sstep(BANDS["neck_r"][1], BANDS["neck_r"][0], r)
    wn = near * S.sstep(BANDS["neck_t"][0], BANDS["neck_t"][1], t)
    wh = near * S.sstep(BANDS["head_t"][0], BANDS["head_t"][1], t)
    wn = wn * (1.0 - wh)
    keep = 1.0 - wn - wh
    w = {k: v * keep for k, v in w.items()}
    w["Neck"] = wn
    w["Head"] = wh
    # the throat under the mandible follows the jaw part of the way; behind the hinge that share goes to the head
    share, wj = throat_jaw(V)
    w = {k: v * (1.0 - share) for k, v in w.items()}
    w["Jaw"] = wj
    w["Head"] = w["Head"] + (share - wj)
    return w


# 0.7 / 0.36 m: the most share that still keeps the head's turns (+-30), nods and tilts (+-25) within the
# audit limits - the share swings across the upper chest whenever the head moves, and a steeper or stronger
# one drags the chest with it; a weaker one lets more of the mandible sink in as it opens.  back 0.18 m:
# the sides of the neck behind the hinge, where the share rises steeply just under the hinge, follow the
# head rather than the jaw - following the jaw they were pinched (squash 0.39 at +15 degrees) as the
# opening jaw swung them upwards; the head's own tests are unchanged, as the head carries the jaw
THROAT = dict(top=0.7, reach=0.36, back=0.18)


def throat_jaw(V, top=None, reach=None, back=None):
    """(share, jaw): how much of the throat's skin (world metres, bind pose) follows the skull - `top`
    on the mandible, fading to nothing `reach` metres away, and only below the hinge - and how much
    of that follows the jaw: all of it in front of the hinge, fading to none `back` metres behind it,
    where the rest follows the head (the nape does not lift as the mouth opens, and a turning head
    still carries the whole share).  Without it an opening jaw sinks into the throat; with it the
    throat stretches as the mouth opens."""
    top = THROAT["top"] if top is None else top
    reach = THROAT["reach"] if reach is None else reach
    back = THROAT.get("back") if back is None else back
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    Vh = ((np.asarray(V, float) - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])
    Pc = (Vh - H.HINGE) @ H.jaw_rotation() + H.HINGE       # undo the bind-pose opening
    d = H.mandible_shape(Pc)
    below = S.sstep(H.HINGE[2], H.HINGE[2] - 0.05, Vh[:, 2])
    share = top * S.sstep(reach, 0.0, d) * below
    jaw = share * S.sstep(H.HINGE[1] + back, H.HINGE[1], Vh[:, 1]) if back else share
    return share, jaw


def cheek_weights(V):
    """Head at the top of the cheek fibres and the throat curtain, Jaw at the bottom (head frame)."""
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    Vh = (V - B.HEAD_T) @ R
    TF, TB, BF, BB = H.cheek_quad(1)
    zt = 0.5 * (TF[2] + TB[2])
    zb = 0.5 * (BF[2] + BB[2])
    wj = np.clip((zt - Vh[:, 2]) / (zt - zb), 0, 1)
    return {"Head": 1.0 - wj, "Jaw": wj}


def limit(w, k=4):
    """At most k influences per vertex, renormalised."""
    names = list(w)
    M = np.stack([w[n] for n in names], 1)
    if M.shape[1] > k:
        idx = np.argsort(-M, axis=1)[:, k:]
        np.put_along_axis(M, idx, 0.0, axis=1)
    M /= np.maximum(M.sum(1, keepdims=True), 1e-9)
    return {n: M[:, i] for i, n in enumerate(names)}


def weights_for(piece, V):
    """Skin weights for a piece's vertices (world metres, bind pose): {bone: array}."""
    if piece == "Torso":
        return limit(torso_weights(V))
    if piece in ("LeftArm", "RightArm"):
        return limit(arm_weights(V, 1 if piece.startswith("Left") else -1))
    if piece in ("LeftLeg", "RightLeg"):
        return limit(leg_weights(V, 1 if piece.startswith("Left") else -1))
    if piece == "CheekFibres":
        return cheek_weights(V)
    rigid = {"Skull": "Head", "TeethUpper": "Head", "Mandible": "Jaw", "TeethLower": "Jaw",
             "LeftPupil": "LeftEye", "RightPupil": "RightEye"}
    return {rigid[piece]: np.ones(len(V))}

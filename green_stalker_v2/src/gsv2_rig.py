"""Green Stalker v2 - the skeleton: 23 bones, names, hierarchy, bind pose and bone axes.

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

Bone axes (Blender convention): local Y runs along the bone; local X points to the creature's left
(square to the bone), except for bones that themselves run sideways (the shoulders), whose local Z
points up.  So for a limb hanging down, +X rotation swings it backward; for the spine, chest, neck and
head, +X bends them forward; +Y turns them toward the creature's left; for the jaw, +X opens it.
"""
import math
import numpy as np
import gsv2_body as B
import gsv2_head as H

STUD = 0.28
ARMATURE = "GreenStalkerV2"
MESHES = {g: "GreenStalker_" + g for g in ("Head", "Jaw", "Eyes", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")}


def group_of(name):
    if name in ("Torso", "Neck"):
        return "Torso"
    for side in ("Left", "Right"):
        if name.startswith(side):
            return side + ("Arm" if any(k in name for k in ("Shoulder", "Arm", "Hand")) else "Leg")
    return "Torso"


def bones():
    """(name, parent, head, tail) in metres, bind pose."""
    j = lambda n, s=1: B.joint(n, s)
    hw = lambda p: B.head_to_world(np.asarray([p], float))[0]
    skull = hw((0.0, 0.122, -0.172))
    out = [
        ("Root", None, (0.0, 0.0, 0.0), (0.0, 0.0, 0.30)),
        ("Pelvis", "Root", j("Pelvis"), j("Spine")),
        ("Spine", "Pelvis", j("Spine"), j("Chest")),
        ("Chest", "Spine", j("Chest"), j("Neck")),
        ("Neck", "Chest", j("Neck"), skull),
        ("Head", "Neck", skull, hw((0.0, 0.050, 0.17))),
        ("Jaw", "Head", hw(H.HINGE), hw(H.to_open(np.array([[0.0, H.LOA.yf - 0.01, H.GUM_LO_Z - 0.10]]))[0])),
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

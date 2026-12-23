"""Green Stalker V17 - FlashReact: the one-second reaction to the player's flashlight.

    python flash_react.py <green_stalker_v17_final_game.blend> <out.blend>

Opens the original rigged game model, adds ONE action ("FlashReact") and saves a copy.  The mesh, weights, textures,
skeleton and the four existing clips are not touched.

One shot, 30 fps, frames 0-30 (exactly 1.0 s).  Frames 0 and 30 are the rest pose exactly.  Angles are degrees about
each bone's own axes (docs/RIG_HIERARCHY.md of green_stalker_v17_final): for torso, neck and head  -x back, -y toward
the creature's right, +z tilt to its right; the jaw opens with +x; arms swing back with +x, the elbow bends with -x.

    0.00 - 0.10 s   the hit: the head snaps back and away from the light; the neck drives it, the skull whips after it
    0.10 - 0.20 s   the weight arrives: the chest rocks back, the jaw drops a little late, the arms lag, then drag after
    0.20 - 0.47 s   held off balance, straining: a fine tremor - and the eyes come back to the player first
    0.47 - 1.00 s   a slow, heavy return to the stare, a touch past it, and still

Root, the pelvis and the legs carry no keys: the feet cannot slide, and the clip can play over another one.
"""
import math, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator      # before bpy
import bpy
from mathutils import Euler, Quaternion

NAME, FPS, LAST = "FlashReact", 30, 30
ARMATURE = "GreenStalkerV17"

# (bone, axis): [(frame, degrees), ...] - every channel starts and ends at 0; PCHIP between keys (no overshoot of its own)
C = {
    # the neck leads
    ("Neck", "x"): [(0, 0), (1, -4.5), (3, -11.0), (5, -10.2), (9, -9.4), (14, -7.4), (19, -3.2), (24, 0.5), (27, 0.35), (30, 0)],
    ("Neck", "y"): [(0, 0), (1, -1.0), (4, -5.0), (9, -5.2), (14, -4.4), (20, -1.6), (25, 0.0), (30, 0)],
    ("Neck", "z"): [(0, 0), (4, 2.0), (10, 2.4), (16, 1.6), (23, 0.2), (27, 0), (30, 0)],
    # the skull is thrown up for one frame, then tucks and turns away as the neck drags it back
    ("Head", "x"): [(0, 0), (1, -1.6), (2, -1.2), (4, 6.0), (6, 9.6), (10, 9.0), (15, 6.6), (20, 2.6), (25, 0.7), (28, 0.2), (30, 0)],
    ("Head", "y"): [(0, 0), (1, -2.2), (3, -8.6), (5, -10.2), (7, -9.0), (10, -9.2), (15, -7.2), (21, -2.2), (26, 0.0), (30, 0)],
    ("Head", "z"): [(0, 0), (1, 0.9), (4, 5.8), (6, 6.6), (9, 5.7), (14, 4.8), (20, 1.6), (26, 0.0), (30, 0)],
    # the chest takes the weight two frames later
    ("UpperTorso", "x"): [(0, 0), (1, -0.4), (3, -2.2), (6, -3.8), (10, -3.3), (16, -1.8), (22, -0.2), (25, 0.4), (30, 0)],
    ("UpperTorso", "y"): [(0, 0), (2, -0.6), (6, -3.2), (11, -2.9), (17, -1.4), (24, 0.0), (30, 0)],
    ("UpperTorso", "z"): [(0, 0), (6, 0.9), (12, 0.8), (20, 0.2), (25, 0), (30, 0)],
    # slack jaw: left behind by the skull, then drawn shut
    ("Jaw", "x"): [(0, 0), (1, 0.6), (4, 3.8), (6, 4.4), (9, 2.0), (12, 1.6), (17, 1.4), (23, 0.3), (27, 0), (30, 0)],
    # arms: dead weight first (they stay while the chest goes), then a small hunch, outward only (clear of the thighs)
    ("LeftUpperArm", "x"): [(0, 0), (3, 1.2), (7, -1.6), (11, -2.4), (16, -1.6), (22, -0.2), (26, 0.4), (30, 0)],
    ("LeftUpperArm", "z"): [(0, 0), (3, -0.8), (7, -3.0), (12, -2.8), (18, -1.2), (25, 0), (30, 0)],
    ("LeftLowerArm", "x"): [(0, 0), (3, -0.6), (8, -5.0), (12, -4.8), (18, -2.4), (25, -0.2), (28, 0), (30, 0)],
    ("LeftHand", "x"): [(0, 0), (4, 1.4), (9, -3.2), (13, -3.6), (19, -1.8), (26, 0), (30, 0)],
    ("RightUpperArm", "x"): [(0, 0), (3, 1.4), (7, 1.0), (11, 0.4), (16, 0.0), (22, 0.2), (26, 0.3), (30, 0)],
    ("RightUpperArm", "z"): [(0, 0), (4, 1.2), (8, 2.6), (13, 2.2), (19, 0.8), (25, 0), (30, 0)],
    ("RightLowerArm", "x"): [(0, 0), (4, -0.6), (9, -3.0), (13, -2.9), (19, -1.2), (26, 0), (30, 0)],
    ("RightHand", "x"): [(0, 0), (5, 1.0), (10, -2.0), (14, -2.2), (20, -0.9), (27, 0), (30, 0)],
}
# strain: a fine, irregular tremor while it is held off balance (degrees at full envelope, phase)
TREMOR = {("Neck", "x"): (0.45, 0.3), ("Neck", "z"): (0.30, 2.1), ("Head", "y"): (0.75, 1.2), ("Head", "z"): (0.55, 4.0),
          ("Jaw", "x"): (0.55, 0.9), ("UpperTorso", "x"): (0.12, 2.6)}
TREMOR_ENV = [(0, 0), (4, 0), (6, 1), (11, 0.8), (16, 0.25), (20, 0), (30, 0)]
# 0 = the eyes are thrown with the skull, 1 = they hold the stare they have at rest, whatever the skull does
EYE_LOCK = [(0, 0), (3, 0), (7, 0.9), (9, 1), (30, 1)]
EYE_MAX = 14.0
BONES = list(dict.fromkeys(b for b, _ in C)) + ["LeftEye", "RightEye"]


def curve(keys):
    f, v = zip(*keys, (LAST + 3, keys[-1][1]))         # a flat tail: every channel comes to rest without a hard stop
    return PchipInterpolator(f, v)


def channels():
    """{(bone, axis): 31 values in degrees}"""
    fr = np.arange(LAST + 1, dtype=float)
    out = {k: curve(v)(fr) for k, v in C.items()}
    env = curve(TREMOR_ENV)(fr)
    t = fr / FPS
    for k, (amp, ph) in TREMOR.items():
        out[k] = out[k] + env * amp * (0.62 * np.sin(2 * math.pi * 9.1 * t + ph) + 0.38 * np.sin(2 * math.pi * 12.7 * t + 2.3 * ph))
    for v in out.values():
        v[0] = v[-1] = 0.0
    return out


def make_action(ao):
    ch = channels()
    lock = curve(EYE_LOCK)(np.arange(LAST + 1.0))
    old = bpy.data.actions.get(NAME)
    if old:
        bpy.data.actions.remove(old)
    pb = ao.pose.bones
    for p in pb:
        p.rotation_mode = "QUATERNION"
        p.rotation_quaternion, p.location, p.scale = Quaternion(), (0, 0, 0), (1, 1, 1)
    if ao.animation_data is None:
        ao.animation_data_create()
    act = bpy.data.actions.new(NAME)
    act.use_fake_user = True
    ao.animation_data.action = act
    rest = {b.name: b.matrix_local.to_quaternion() for b in ao.data.bones}
    prev, eye_peak = {}, 0.0
    for f in range(LAST + 1):
        for b in BONES[:-2]:
            e = [math.radians(float(ch[(b, a)][f])) if (b, a) in ch else 0.0 for a in "xyz"]
            pb[b].rotation_quaternion = Euler(e, "XYZ").to_quaternion()
        # how far the skull is turned from rest, in armature space
        q = Quaternion()
        for b in ("UpperTorso", "Neck", "Head"):
            q = q @ (rest[b] @ pb[b].rotation_quaternion @ rest[b].inverted())
        for b in ("LeftEye", "RightEye"):
            full = rest[b].inverted() @ q.inverted() @ rest[b]           # undoes the skull's turn exactly
            if full.w < 0:
                full.negate()
            w = float(lock[f])
            if full.angle * w > math.radians(EYE_MAX):
                w = math.radians(EYE_MAX) / full.angle
            pb[b].rotation_quaternion = Quaternion() if f in (0, LAST) else Quaternion().slerp(full, w)
            eye_peak = max(eye_peak, math.degrees(pb[b].rotation_quaternion.angle))
        for b in BONES:
            r = pb[b].rotation_quaternion.copy()
            if b in prev and prev[b].dot(r) < 0:
                r.negate()
                pb[b].rotation_quaternion = r
            prev[b] = r
            pb[b].keyframe_insert("rotation_quaternion", frame=f, group=b)
    for fc in fcurves(act):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    act.frame_range = (0, LAST)
    act.use_frame_range = True
    act.use_cyclic = False
    return act, eye_peak


def fcurves(act):
    try:
        return list(act.fcurves)
    except AttributeError:
        return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]


def main(src, dst):
    bpy.ops.wm.open_mainfile(filepath=src)
    sc = bpy.context.scene
    ao = bpy.data.objects[ARMATURE]
    act, eye = make_action(ao)
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    sc.frame_start, sc.frame_end = 0, LAST
    sc.frame_set(0)
    for i in bpy.data.images:                       # one self-contained file
        if i.source == "FILE" and not i.packed_file:
            i.pack()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst), compress=True)
    ch = channels()
    print(f"[flash_react] {NAME}: frames 0-{LAST}, {len(BONES)} bones, eyes at most {eye:.1f} deg")
    for k, v in ch.items():
        print(f"    {k[0]:14s}{k[1]}  min {v.min():6.2f}  max {v.max():6.2f}")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a.endswith(".blend")][:2])

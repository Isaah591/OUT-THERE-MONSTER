"""Green Stalker V3 - animation preparation: test clips that exercise the rig.

    bvenv/bin/python green_stalker_v3/src/gs3_anim.py [game.blend]

Rig tests and starting points for the animations to come, not gameplay.  The creature watches; it
does not perform.  Everything is slow and small, and its eyes stay on the player.

    Idle         6.0 s, loops   almost motionless: a long, shallow breath; the gaze never moves
    SlowWalk     3.4 s, loops   unusually slow and deliberate, in place: heavy plinth feet planted by a
                                two-bone solver, arms hanging almost still, the head holding its stare
                                against the sway (ground speed in analysis/game_animations.json)
    HeadTrack    7.0 s          Neck, Head and the eyes only (layer over anything): the pupils lead,
                                the head follows slowly - left, hold, right, hold, up, down
    Stare        6.0 s, loops   eye contact held: a slow lean in, the head steady, the jaw parting a
                                little, the pupils drifting a fraction
    HeadTilt     5.0 s          Neck and Head only: the head rolls slowly over to one side, stops,
                                holds, and comes back a little faster - small and wrong
    PsychAttack 10.0 s          the psychological attack, eye contact never broken: stillness, a slow
                                lean and tilt, the jaw falling open, a tremor, the head snapping
                                upright, the full gape
    JawOpen      2.5 s          the Jaw only (layer over anything): a slow open to the full gape and back

All in place (the Root never moves); 30 fps, keyed every second frame.  Axes: see gs3_rig.py.
"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Quaternion, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "model", "green_stalker_v3_game.blend")
ARMATURE = "GreenStalkerV3"
FPS = 30
STUD = 0.28
import gs3_body as _B
LEGS = dict(L1=float(np.linalg.norm(_B.joint("LowerLeg") - _B.joint("UpperLeg"))) / STUD,
            L2=float(np.linalg.norm(_B.joint("Foot") - _B.joint("LowerLeg"))) / STUD)
# a short, low, flat-footed stride: the legs barely fold (knee within 36 degrees of rest, ankle 20), so
# the skin stays within the audit's limits on every frame; the ankle relaxes a little in the swing
WALK = dict(T=3.4, stride=0.30 / STUD, stance=0.66, crouch=0.015 / STUD, lift=0.027 / STUD, toe=5.0, relax=0.45)
GROUND_SPEED = {"SlowWalk": WALK["stride"] / (WALK["stance"] * WALK["T"])}       # studs per second
PARTIAL = {"HeadTrack": ["Neck", "Head", "LeftEye", "RightEye"], "HeadTilt": ["Neck", "Head"], "JawOpen": ["Jaw"]}


def sm(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def seg(u, a, b):
    return sm((u - a) / (b - a)) if b > a else float(u >= b)


class Rig:
    def __init__(self, ao):
        self.ao = ao
        self.pb = ao.pose.bones
        for p in self.pb:
            p.rotation_mode = "QUATERNION"
        self.rest = {b.name: b.matrix_local.copy() for b in ao.data.bones}

    def reset(self):
        for p in self.pb:
            p.rotation_quaternion = Quaternion()
            p.location = (0, 0, 0)
            p.scale = (1, 1, 1)

    def rot(self, bone, x=0.0, y=0.0, z=0.0):
        q = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()
        self.pb[bone].rotation_quaternion = q

    def key(self, frame, bones=None):
        for p in self.pb:
            if bones is not None and p.name not in bones:
                continue
            p.keyframe_insert("rotation_quaternion", frame=frame, group=p.name)
            p.keyframe_insert("location", frame=frame, group=p.name)

    def leg(self, side, foot_y, foot_z, hip_drop, foot_pitch=0.0, level=1.0):
        """Two-bone solve in the leg's plane: the ankle `foot_y` studs ahead (-) / behind (+) of its
        rest place and `foot_z` studs above it, with the hips lowered by `hip_drop`.  Angles are
        measured from the rest pose, whose knee is already bent a little.  The ankle takes back
        `level` of the shin's tilt (1: the foot stays level; less: it follows the shin part of the way)."""
        hip = self.rest[f"{side}UpperLeg"].translation
        kne = self.rest[f"{side}LowerLeg"].translation
        ank = self.rest[f"{side}Foot"].translation
        L1, L2 = LEGS["L1"], LEGS["L2"]
        t0 = math.atan2(-(kne.y - hip.y), -(kne.z - hip.z))          # rest thigh angle, forward of straight down
        s0 = math.atan2(-(ank.y - kne.y), -(ank.z - kne.z))          # rest shin angle
        k0 = t0 - s0                                                  # rest knee bend
        dy = (ank.y - hip.y) + foot_y
        dz = (ank.z + foot_z) - (hip.z - hip_drop)
        d = min(math.hypot(dy, dz), L1 + L2 - 1e-4)
        knee = math.pi - math.acos(np.clip((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1))
        alpha = math.atan2(-dy, -dz)
        beta = math.acos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
        thigh = alpha + beta
        self.rot(f"{side}UpperLeg", x=-math.degrees(thigh - t0))
        self.rot(f"{side}LowerLeg", x=math.degrees(knee - k0))
        self.rot(f"{side}Foot", x=level * math.degrees((thigh - knee) - (t0 - k0)) + foot_pitch)


# ------------------------------------------------------------------------------- clips

def idle(g, u):
    b = math.sin(2 * math.pi * u)
    g.rot("Spine", x=0.35 * b)
    g.rot("Chest", x=0.55 * b, z=0.12 * math.sin(2 * math.pi * u + 1.0))
    for s, k in (("Left", 1), ("Right", -1)):
        g.rot(f"{s}Shoulder", z=k * 0.5 * b)
        g.rot(f"{s}UpperArm", x=-0.4 * b)
    # the head holds its stare against the breath
    g.rot("Neck", x=-0.5 * b)
    g.rot("Head", x=-0.35 * b)
    g.rot("Jaw", x=0.6 * (0.5 - 0.5 * math.cos(2 * math.pi * u)))


def slow_walk(g, u):
    T, S, st = WALK["T"], WALK["stride"], WALK["stance"]
    drop = WALK["crouch"] + 0.012 / STUD * (0.5 - 0.5 * math.cos(4 * math.pi * u))
    g.pb["Pelvis"].location = (0, -drop, 0)
    for side, ph0 in (("Left", 0.0), ("Right", 0.5)):
        ph = (u + ph0) % 1.0
        if ph < st:
            k = ph / st
            fy, fz, pitch = -S / 2 + S * k, 0.0, 0.0
            if k > 0.85:                                    # the heel of the plinth lifts a little at push-off
                r = (k - 0.85) / 0.15
                pitch, fz = 8.0 * r, 0.032 / STUD * r
        else:
            k = (ph - st) / (1 - st)
            fy = S / 2 - S * sm(k)
            fz = WALK["lift"] * math.sin(math.pi * k)
            pitch = -WALK["toe"] * math.sin(math.pi * k)      # toe raised to clear the ground
        level = 1.0 - WALK["relax"] * (math.sin(math.pi * k) if ph >= st else 0.0)
        g.leg(side, fy, fz, drop, pitch, level)
    sway = math.sin(2 * math.pi * u)
    g.rot("Pelvis", y=2.5 * sway, z=1.4 * sway)
    g.rot("Spine", x=1.5, y=-1.5 * sway)
    g.rot("Chest", x=2.5, y=-2.0 * sway, z=-0.8 * sway)
    for side, sgn in (("Left", 1), ("Right", -1)):
        g.rot(f"{side}UpperArm", x=-3.0 * sgn * sway - 2.0, z=-sgn * 1.0)
        g.rot(f"{side}LowerArm", x=-4.0 - 1.5 * sgn * sway)
    # the stare stays fixed ahead
    g.rot("Neck", x=-2.5, y=1.8 * sway)
    g.rot("Head", x=-1.5, y=1.6 * sway, z=0.8 * sway)


def head_track(g, u):
    # (time, neck yaw, head yaw, head pitch, eye yaw, eye pitch); the eyes lead by about 0.4 s
    # neck 12 + head 22 degrees: each within its clean range in the audit, 34 degrees together,
    # and the eyes take the gaze 12 degrees further
    keys = [(0.00, 0, 0, 0, 0, 0), (0.05, 0, 0, 0, 12, 0), (0.24, 12, 22, 0, 3, 0), (0.38, 12, 22, 0, 3, 0),
            (0.43, 12, 22, 0, -12, 0), (0.64, -12, -22, 0, -3, 0), (0.74, -12, -22, 0, -3, 0),
            (0.78, -8, -8, 0, 0, 8), (0.86, 0, 0, -12, 0, 3), (0.92, 0, 0, 10, 0, -6), (1.00, 0, 0, 0, 0, 0)]
    for (a, b) in zip(keys[:-1], keys[1:]):
        if a[0] <= u <= b[0]:
            w = sm((u - a[0]) / (b[0] - a[0]))
            v = [a[i] + (b[i] - a[i]) * w for i in range(1, 6)]
            break
    else:
        v = keys[-1][1:]
    g.rot("Neck", y=v[0], x=0.4 * v[2])
    g.rot("Head", x=v[2], y=v[1])
    for e in ("LeftEye", "RightEye"):
        g.rot(e, x=-v[4], z=-v[3])


def stare(g, u):
    w = math.sin(math.pi * u) ** 2
    g.rot("Spine", x=1.5 * w)
    g.rot("Chest", x=3.0 * w)
    g.rot("Neck", x=-2.0 * w)
    g.rot("Head", x=-2.0 * w)                              # the face stays on the player as the body leans in
    g.rot("Jaw", x=4.0 * w)
    drift = math.sin(2 * math.pi * u * 2)
    g.rot("LeftEye", z=2.0 * drift)
    g.rot("RightEye", z=2.0 * drift)
    for side in ("Left", "Right"):
        g.rot(f"{side}UpperArm", x=-1.5 * w)


def head_tilt(g, u):
    t = u * 5.0
    roll = 14.0 * seg(t, 0.4, 2.4) * (1 - seg(t, 3.6, 4.4))
    g.rot("Neck", z=-0.35 * roll)
    g.rot("Head", z=-roll, x=0.12 * roll, y=0.10 * roll)


def psych_attack(g, u):
    t = u * 10.0
    tilt = seg(t, 1.8, 5.0)
    lean = seg(t, 2.2, 5.5) + 0.6 * seg(t, 9.4, 9.8)
    jaw = 11.0 * seg(t, 4.8, 7.4) + 4.0 * seg(t, 9.4, 9.75)     # 15 past rest at the end: 51 degrees in all
    snap = seg(t, 7.6, 7.82)
    trem = math.sin(2 * math.pi * 9.0 * t) * (seg(t, 7.8, 8.2) - seg(t, 9.2, 9.5))
    reach = seg(t, 5.5, 7.5)
    g.rot("Spine", x=3.0 * lean)
    g.rot("Chest", x=6.0 * lean)
    # neck and head keep the face on the player while the body leans
    g.rot("Neck", x=3.0 * lean + 1.0 * trem, z=-5.0 * tilt * (1 - snap))
    g.rot("Head", x=-6.0 * lean + 5.0 * tilt * (1 - snap) - 3.0 * snap + 1.4 * trem,
          z=-18.0 * tilt * (1 - snap), y=0.8 * trem)
    g.rot("Jaw", x=jaw + 1.5 * trem)
    for e in ("LeftEye", "RightEye"):
        g.rot(e, x=-3.0 * tilt * (1 - snap))
    for side, s in (("Left", 1), ("Right", -1)):
        g.rot(f"{side}Shoulder", z=s * 2.0 * reach)
        g.rot(f"{side}UpperArm", x=-10.0 * reach - 5.0 * seg(t, 9.4, 9.8), z=-s * 3.0 * reach)
        g.rot(f"{side}LowerArm", x=-12.0 * reach)
        g.rot(f"{side}Hand", x=-6.0 * reach)


def jaw_open(g, u):
    g.rot("Jaw", x=15.0 * (seg(u, 0.05, 0.45) - seg(u, 0.65, 0.98)))


CLIPS = [("Idle", 6.0, True, idle), ("SlowWalk", WALK["T"], True, slow_walk), ("HeadTrack", 7.0, False, head_track),
         ("Stare", 6.0, True, stare), ("HeadTilt", 5.0, False, head_tilt), ("PsychAttack", 10.0, False, psych_attack),
         ("JawOpen", 2.5, False, jaw_open)]


def make_actions(ao, step=2):
    g = Rig(ao)
    if ao.animation_data is None:
        ao.animation_data_create()
    info = []
    for (name, secs, loop, fn) in CLIPS:
        old = bpy.data.actions.get(name)
        if old is not None:
            bpy.data.actions.remove(old)
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        ao.animation_data.action = act
        n = int(round(secs * FPS))
        frames = sorted(set(list(range(0, n + 1, step)) + [n]))
        for f in frames:
            g.reset()
            fn(g, 0.0 if (loop and f == n) else f / n)
            g.key(f, PARTIAL.get(name))
        act.frame_range = (0, n)
        act.use_frame_range = True
        try:
            act.use_cyclic = loop
        except Exception:
            pass
        info.append(dict(name=name, frames=n + 1, seconds=secs, fps=FPS, loop=loop, keys=len(frames),
                         bones=PARTIAL.get(name, "all"),
                         ground_speed_studs_s=round(GROUND_SPEED[name], 2) if name in GROUND_SPEED else None))
        print(f"[gs3_anim]    {name}: {n + 1} frames", flush=True)
    g.reset()
    ao.animation_data.action = None
    return info


def set_clip(ao, name):
    sc = bpy.context.scene
    if ao.animation_data is None:
        ao.animation_data_create()
    for p in ao.pose.bones:
        p.rotation_mode = "QUATERNION"
        p.rotation_quaternion = Quaternion()
        p.location = (0, 0, 0)
        p.scale = (1, 1, 1)
    if name is None:
        ao.animation_data.action = None
        sc.frame_set(0)
        return
    act = bpy.data.actions[name]
    ao.animation_data.action = act
    try:
        if ao.animation_data.action_slot is None and len(act.slots):
            ao.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    sc.frame_start, sc.frame_end = int(act.frame_range[0]), int(act.frame_range[1])


def main(path=GAME):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    sc.render.fps = FPS
    ao = bpy.data.objects[ARMATURE]
    info = make_actions(ao)
    json.dump(dict(fps=FPS, walk=WALK, legs_studs=LEGS, clips=info), open(os.path.join(ROOT, "analysis", "game_animations.json"), "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print("[gs3_anim] saved", path, flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])

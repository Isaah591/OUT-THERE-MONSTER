"""Green Stalker - animation preparation: test clips that exercise the rig.

    bvenv/bin/python green_stalker/src/gs_anim.py [game.blend]

These are rig tests and starting points for the animations to come, not gameplay: the creature's
personality is stillness and observation, so the clips are slow and small.

    Idle         4.0 s, loops   standing still; a slow breath in the chest; the gaze never moves
    SlowWalk     2.4 s, loops   a heavy, deliberate walk in place; feet planted by a two-bone solver;
                                arms hanging almost still; the head holds its stare against the sway
    HeadTrack    6.0 s          Neck, Head and the eyes only (layer over anything): the eyes move
                                first, the head follows - left, right, up, down
    Stare        6.0 s, loops   subtle staring: a slow head tilt, a lean in, the eyes drifting, the
                                fingers flexing once
    PsychAttack 10.0 s          the psychological-attack sequence: stillness, a slow tilt and lean,
                                the jaw opening, a tremor, the head snapping straight, the gape
    JawOpen      2.5 s          the Jaw bone only (layer over anything): a slow open and close

All in place (the Root never moves); 30 fps, keyed every second frame.  Bone axes (gs_game.py):
local Y along the bone, local X toward the creature's left; so for a limb hanging down, +X turns
it backward, for the chest, neck and head +X bends them forward, +Y turns them to the creature's
left, +Z tilts them to its right; for the jaw +X opens it.
"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Quaternion, Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "model", "green_stalker_game.blend")
ARMATURE = "GreenStalker"
FPS = 30
STUD = 0.28
LEGS = dict(L1=0.40 / STUD, L2=0.34 / STUD)
WALK = dict(T=2.4, stride=0.50 / STUD, stance=0.62, crouch=0.06 / STUD, lift=0.075 / STUD)
GROUND_SPEED = {"SlowWalk": WALK["stride"] / (WALK["stance"] * WALK["T"])}       # studs per second
PARTIAL = {"HeadTrack": ["Neck", "Head", "LeftEye", "RightEye"], "JawOpen": ["Jaw"]}
FINGERS = [f"{s}{n}{k}" for s in ("Left", "Right") for n in ("Index", "Middle", "Ring") for k in (1, 2)]


def sm(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def seg(u, a, b):
    """0 -> 1 over [a, b] (smooth)."""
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
        """Local rotation in degrees, applied X then Y then Z."""
        q = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()
        self.pb[bone].rotation_quaternion = q

    def add(self, bone, x=0.0, y=0.0, z=0.0):
        q = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()
        self.pb[bone].rotation_quaternion = self.pb[bone].rotation_quaternion @ q

    def key(self, frame, bones=None):
        for p in self.pb:
            if bones is not None and p.name not in bones:
                continue
            p.keyframe_insert("rotation_quaternion", frame=frame, group=p.name)
            p.keyframe_insert("location", frame=frame, group=p.name)

    def leg(self, side, foot_y, foot_z, hip_drop, foot_pitch=0.0, toes=0.0):
        """Two-bone solve in the leg's plane: put the ankle `foot_y` studs ahead (-) / behind (+) of
        the hip line and `foot_z` studs above its rest height, with the hips lowered by `hip_drop`."""
        hip = self.rest[f"{side}UpperLeg"].translation
        ank = self.rest[f"{side}Foot"].translation
        L1, L2 = LEGS["L1"], LEGS["L2"]
        dy = foot_y
        dz = (ank.z + foot_z) - (hip.z - hip_drop)
        d = min(math.hypot(dy, dz), L1 + L2 - 1e-4)
        knee = math.pi - math.acos(np.clip((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1))
        alpha = math.atan2(-dy, -dz)                         # forward of straight down = positive
        beta = math.acos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
        thigh = alpha + beta
        self.rot(f"{side}UpperLeg", x=-math.degrees(thigh))
        self.rot(f"{side}LowerLeg", x=math.degrees(knee))
        self.rot(f"{side}Foot", x=math.degrees(thigh - knee) + foot_pitch)
        self.rot(f"{side}Toes", x=toes)


# ------------------------------------------------------------------------------- clips

def idle(g, u):
    b = math.sin(2 * math.pi * u)
    g.rot("Chest", x=0.9 * b, z=0.15 * math.sin(2 * math.pi * u + 1.0))
    for s in ("Left", "Right"):
        g.rot(f"{s}Shoulder", z=(0.6 if s == "Left" else -0.6) * b)
        g.rot(f"{s}UpperArm", x=-0.5 * b)
    # the head holds its stare against the breath
    g.rot("Neck", x=-0.6 * b)
    g.rot("Head", x=-0.25 * b)


def slow_walk(g, u):
    T, S, st = WALK["T"], WALK["stride"], WALK["stance"]
    drop = WALK["crouch"] + 0.012 / STUD * (0.5 - 0.5 * math.cos(4 * math.pi * u))
    g.pb["Pelvis"].location = (0, -drop, 0)              # Pelvis points up: -Y = down
    for side, ph0 in (("Left", 0.0), ("Right", 0.5)):
        ph = (u + ph0) % 1.0
        if ph < st:                                         # stance: the foot slides back under the body
            k = ph / st
            fy, fz, pitch, toes = -S / 2 + S * k, 0.0, 0.0, 0.0
            if k > 0.80:                                    # heel rises, the toes bend at push-off
                r = (k - 0.80) / 0.20
                pitch, toes = -14.0 * r, 22.0 * r
                fz = 0.02 / STUD * r
        else:                                               # swing: lifted and carried forward
            k = (ph - st) / (1 - st)
            fy = S / 2 - S * sm(k)
            fz = WALK["lift"] * math.sin(math.pi * k)
            pitch, toes = 10.0 * math.sin(math.pi * k), 6.0 * math.sin(math.pi * k)
        g.leg(side, fy, fz, drop, pitch, toes)
    sway = math.sin(2 * math.pi * u)
    g.rot("Pelvis", y=3.0 * sway, z=1.2 * sway)
    g.rot("Chest", x=4.0, y=-4.5 * sway, z=-1.0 * sway)
    for side, sgn in (("Left", 1), ("Right", -1)):
        g.rot(f"{side}UpperArm", x=-4.0 * sgn * sway - 3.0, z=-sgn * 2.0)
        g.rot(f"{side}LowerArm", x=-6.0)
    # the head cancels the sway: the stare stays fixed ahead
    g.rot("Neck", x=-3.0, y=1.5 * sway)
    g.rot("Head", x=-1.0, y=-1.5 * sway, z=0.5 * sway)


def head_track(g, u):
    # (time, neck yaw, head yaw, head pitch, eye yaw, eye pitch); the eyes lead by about 0.3 s
    keys = [(0.00, 0, 0, 0, 0, 0), (0.06, 0, 0, 0, 14, 0), (0.22, 22, 26, 0, 4, 0), (0.36, 22, 26, 0, 4, 0),
            (0.42, 22, 26, 0, -14, 0), (0.60, -22, -28, 0, -4, 0), (0.70, -22, -28, 0, -4, 0),
            (0.74, -6, -6, 0, 0, 10), (0.82, 0, 0, -16, 0, 4), (0.88, 0, 0, 14, 0, -8), (1.00, 0, 0, 0, 0, 0)]
    for (a, b) in zip(keys[:-1], keys[1:]):
        if a[0] <= u <= b[0]:
            w = sm((u - a[0]) / (b[0] - a[0]))
            v = [a[i] + (b[i] - a[i]) * w for i in range(1, 6)]
            break
    else:
        v = keys[-1][1:]
    g.rot("Neck", y=v[0])
    g.rot("Head", x=v[2], y=v[1])
    for e in ("LeftEye", "RightEye"):
        g.rot(e, x=-v[4], z=-v[3])


def stare(g, u):
    w = math.sin(math.pi * u) ** 2                          # in and back out over the loop
    g.rot("Chest", x=4.0 * w)
    g.rot("Neck", x=-2.5 * w, z=-3.0 * w)
    g.rot("Head", x=-1.0 * w, z=-11.0 * w)
    drift = math.sin(2 * math.pi * u * 2)
    g.rot("LeftEye", z=4.0 * drift)
    g.rot("RightEye", z=4.0 * drift)
    flex = seg(u, 0.35, 0.5) - seg(u, 0.6, 0.8)
    for f in FINGERS:
        s = 1 if f.startswith("Left") else -1
        g.rot(f, z=s * (14.0 if f.endswith("1") else 18.0) * flex)
    for side in ("Left", "Right"):
        g.rot(f"{side}UpperArm", x=-2.0 * w)


def psych_attack(g, u):
    t = u * 10.0
    tilt = seg(t, 2.0, 5.0)
    lean = seg(t, 2.5, 5.5) + 0.5 * seg(t, 9.5, 9.85)
    jaw = 22.0 * seg(t, 5.0, 7.5) + 8.0 * seg(t, 9.5, 9.8)
    snap = seg(t, 7.6, 7.85)                                 # the head snaps back to straight
    trem = math.sin(2 * math.pi * 9.0 * t) * (seg(t, 7.8, 8.2) - seg(t, 9.2, 9.5))
    reach = seg(t, 5.5, 7.5)
    g.rot("Chest", x=8.0 * lean)
    g.rot("Neck", x=4.0 * lean + 1.2 * trem, z=-6.0 * tilt * (1 - snap))
    g.rot("Head", x=6.0 * tilt * (1 - snap) - 4.0 * snap + 1.5 * trem, z=-20.0 * tilt * (1 - snap), y=0.8 * trem)
    g.rot("Jaw", x=jaw + 1.5 * trem)
    for e in ("LeftEye", "RightEye"):
        g.rot(e, x=3.0 * tilt * (1 - snap), z=0.0)
    for side, s in (("Left", 1), ("Right", -1)):
        g.rot(f"{side}Shoulder", z=s * 2.5 * reach)
        g.rot(f"{side}UpperArm", x=-12.0 * reach - 6.0 * seg(t, 9.5, 9.85), z=-s * 3.0 * reach)
        g.rot(f"{side}LowerArm", x=-14.0 * reach)
        g.rot(f"{side}Hand", x=-8.0 * reach)
    spread = seg(t, 5.5, 7.0)
    curl = seg(t, 9.4, 9.9)
    for f in FINGERS:
        s = 1 if f.startswith("Left") else -1
        g.rot(f, z=s * ((-10.0 if f.endswith("1") else -6.0) * spread * (1 - curl) + (35.0 if f.endswith("1") else 45.0) * curl))
    for side in ("Left", "Right"):
        g.rot(f"{side}Thumb1", x=-12.0 * spread + 25.0 * curl)


def jaw_open(g, u):
    g.rot("Jaw", x=26.0 * (seg(u, 0.05, 0.45) - seg(u, 0.65, 0.98)))


CLIPS = [("Idle", 4.0, True, idle), ("SlowWalk", WALK["T"], True, slow_walk), ("HeadTrack", 6.0, False, head_track),
         ("Stare", 6.0, True, stare), ("PsychAttack", 10.0, False, psych_attack), ("JawOpen", 2.5, False, jaw_open)]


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
        print(f"[gs_anim]    {name}: {n + 1} frames", flush=True)
    g.reset()
    ao.animation_data.action = None
    return info


def set_clip(ao, name):
    """Make one clip the armature's current animation (frame range set to match). None = rest."""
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
    json.dump(dict(fps=FPS, walk=WALK, clips=info), open(os.path.join(ROOT, "analysis", "game_animations.json"), "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print("[gs_anim] saved", path, flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])

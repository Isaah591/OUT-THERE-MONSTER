"""Green Stalker V17 final - the test poses and test clips that exercise the full-body rig.

    (called by gs17f_build.py; the poses are also used by gs17f_audit.py and gs17f_preview.py)

POSES: each test pose moves one part on its own (head, jaw, eyes, each arm, elbow and wrist, each leg, knee and
ankle, the torso), then three combined poses check the parts together.  Angles are in degrees about the bones'
own axes (gs17f_rig.py): for an arm or leg, -X swings it forward and +X back; the elbow bends with -X, the
knee with +X; for the torso, neck and head +X bends forward and +Y turns toward the creature's own left; the
jaw opens with +X (V17 C's own positions: 18 degrees partly open, 40 fully open); a foot tips toe-down with
+X; the eyes turn toward the creature's left with -Z and look down with +X.

Clips (30 fps, keyed every second frame, the Root never moves; one clip per FBX on export):
    PoseTest    every test pose in turn - eased in, held, eased out - neutral between them
    JawOpen     the Jaw only (layers over anything): V17 C's partly-open position, the full opening, closed
    HeadTrack   Neck, Head and the eyes only (layers over anything): the eyes lead, the head follows
    Idle        6 s, loops: a slow, shallow breath; the stare holds
"""
import math
import numpy as np

FPS = 30
STUD = 0.28
JAW_PARTLY, JAW_FULL = 18.0, 40.0


def sm(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def seg(u, a, b):
    return sm((u - a) / (b - a)) if b > a else float(u >= b)


class Rig:
    """Pose helper: rotations in degrees about each bone's own axes (XYZ Euler, applied as quaternions).
    `w` scales every pose's inputs (angles, hip drop, foot offsets): the test clip eases each pose in and out
    with it, so the legs are solved again on every frame and the feet stay on the ground in between."""
    w = 1.0

    def __init__(self, ao):
        from mathutils import Quaternion
        self.ao = ao
        self.pb = ao.pose.bones
        for p in self.pb:
            p.rotation_mode = "QUATERNION"
        self.rest = {b.name: b.matrix_local.copy() for b in ao.data.bones}
        self.stud = float(ao.get("stud_m", 0.0)) or None
        self.Quaternion = Quaternion

    def reset(self):
        for p in self.pb:
            p.rotation_quaternion = self.Quaternion()
            p.location = (0, 0, 0)
            p.scale = (1, 1, 1)

    def _set(self, bone, x=0.0, y=0.0, z=0.0):
        from mathutils import Euler
        self.pb[bone].rotation_quaternion = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()

    def rot(self, bone, x=0.0, y=0.0, z=0.0):
        self._set(bone, x * self.w, y * self.w, z * self.w)

    def drop_hips(self, metres):
        """Lower the pelvis (and everything on it) by `metres`; LowerTorso's local -Y is down."""
        u = metres * self.w / STUD if self.stud else metres * self.w
        self.pb["LowerTorso"].location = (0, -u, 0)

    def leg(self, side, foot_dy=0.0, foot_dz=0.0, hip_drop=0.0, foot_pitch=0.0, pelvis_x=0.0):
        """Two-bone solve in the leg's plane (metres): the ankle `foot_dy` ahead (-) / behind (+) of its rest
        place and `foot_dz` above it, with the hips lowered by `hip_drop`; the foot kept level (+ foot_pitch).
        `pelvis_x`: the pelvis's own forward tilt (LowerTorso x), which also swings the legs, taken back out of
        the thigh so the feet stay where they are put.  Angles are measured from the rest pose, whose knee is
        already bent a little."""
        w = self.w
        foot_dy, foot_dz, hip_drop, foot_pitch, pelvis_x = (v * w for v in (foot_dy, foot_dz, hip_drop, foot_pitch, pelvis_x))
        k = 1.0 / STUD if self.stud else 1.0
        hip = self.rest[f"{side}UpperLeg"].translation
        kne = self.rest[f"{side}LowerLeg"].translation
        ank = self.rest[f"{side}Foot"].translation
        L1 = (kne - hip).length
        L2 = (ank - kne).length
        t0 = math.atan2(-(kne.y - hip.y), -(kne.z - hip.z))
        s0 = math.atan2(-(ank.y - kne.y), -(ank.z - kne.z))
        k0 = t0 - s0
        dy = (ank.y - hip.y) + foot_dy * k
        dz = (ank.z + foot_dz * k) - (hip.z - hip_drop * k)
        d = min(math.hypot(dy, dz), L1 + L2 - 1e-4)
        knee = math.pi - math.acos(np.clip((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1))
        alpha = math.atan2(-dy, -dz)
        beta = math.acos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
        thigh = alpha + beta
        self._set(f"{side}UpperLeg", x=-math.degrees(thigh - t0) - pelvis_x)
        self._set(f"{side}LowerLeg", x=math.degrees(knee - k0))
        self._set(f"{side}Foot", x=math.degrees((thigh - knee) - (t0 - k0)) + foot_pitch)

    def key(self, frame, bones=None):
        for p in self.pb:
            if bones is not None and p.name not in bones:
                continue
            p.keyframe_insert("rotation_quaternion", frame=frame, group=p.name)
            p.keyframe_insert("location", frame=frame, group=p.name)


# ----------------------------------------------------------------------------- the test poses

def _arm(g, s, sh_x=0.0, sh_y=0.0, sh_z=0.0, el=0.0, wr=0.0):
    """One arm: shoulder swing (x: -forward/+back; z: out is -z for the left arm, +z for the right), twist y,
    elbow (degrees of bend, positive = bent), wrist (positive = the stump bent forward)."""
    o = 1 if s == "Left" else -1
    g.rot(f"{s}UpperArm", x=sh_x, y=sh_y, z=-o * sh_z)
    g.rot(f"{s}LowerArm", x=-el)
    g.rot(f"{s}Hand", x=-wr)


def _hip(g, s, x=0.0, z=0.0, knee=0.0, ankle=0.0):
    """One leg: hip swing (x: -forward/+back; z: out positive), knee bend (positive), ankle (positive = toe down)."""
    o = 1 if s == "Left" else -1
    g.rot(f"{s}UpperLeg", x=x, z=-o * z)
    g.rot(f"{s}LowerLeg", x=knee)
    g.rot(f"{s}Foot", x=ankle)


def _eyes(g, yaw, pitch):
    """Both eyes: yaw positive = toward the creature's own left, pitch positive = down."""
    for e in ("LeftEye", "RightEye"):
        g.rot(e, x=pitch, z=-yaw)


def lunge_reach(g):
    """Combined: a long step forward on the left leg, the body leaning over it, the left arm reaching forward,
    the right drawn back with the elbow bent, the head turned and the jaw opening."""
    g.drop_hips(0.12)
    g.leg("Left", foot_dy=-0.34, hip_drop=0.12, pelvis_x=8)
    g.leg("Right", foot_dy=0.18, hip_drop=0.12, pelvis_x=8)
    g.rot("LowerTorso", x=8)
    g.rot("UpperTorso", x=14, y=8)
    _arm(g, "Left", sh_x=-70, el=25, wr=10)
    _arm(g, "Right", sh_x=30, sh_z=12, el=70)
    g.rot("Neck", x=-10, y=10)
    g.rot("Head", x=-12, y=14)
    g.rot("Jaw", x=26)


def crouch_menace(g):
    """Combined: a deep crouch on both legs, the torso bent forward, both arms raised out to the sides with the
    elbows bent, the head tilted and the jaw fully open."""
    g.drop_hips(0.30)
    g.leg("Left", foot_dy=0.02, hip_drop=0.30, pelvis_x=12)
    g.leg("Right", foot_dy=0.02, hip_drop=0.30, pelvis_x=12)
    g.rot("LowerTorso", x=12)
    g.rot("UpperTorso", x=18)
    _arm(g, "Left", sh_x=-35, sh_z=55, el=60, wr=15)
    _arm(g, "Right", sh_x=-35, sh_z=55, el=60, wr=15)
    g.rot("Neck", x=-14, z=-5)
    g.rot("Head", x=-14, z=-16, y=-8)
    g.rot("Jaw", x=JAW_FULL)
    _eyes(g, 0, -6)


def stalking_stride(g):
    """Combined: mid-stride - the right leg lifted and swinging through with the knee bent, the left planted
    behind, the arms swinging against the legs, the shoulders turning, the head holding its stare."""
    g.drop_hips(0.05)
    g.leg("Left", foot_dy=0.22, hip_drop=0.05, pelvis_x=4)
    g.leg("Right", foot_dy=-0.16, foot_dz=0.16, hip_drop=0.05, foot_pitch=-10, pelvis_x=4)
    g.rot("LowerTorso", x=4, y=-6)
    g.rot("UpperTorso", x=6, y=10)
    _arm(g, "Left", sh_x=-28, el=30)
    _arm(g, "Right", sh_x=22, el=15)
    g.rot("Neck", y=-6)
    g.rot("Head", y=-8, x=-4)
    g.rot("Jaw", x=6)


# (name, what it shows, pose function, group of the part it moves)
POSES = [
    ("HeadTurnLeft", "head and neck turned to the creature's left", lambda g: (g.rot("Neck", y=12), g.rot("Head", y=25)), "head"),
    ("HeadTurnRight", "head and neck turned to the creature's right", lambda g: (g.rot("Neck", y=-12), g.rot("Head", y=-25)), "head"),
    ("HeadNodDown", "head bowed", lambda g: (g.rot("Neck", x=8), g.rot("Head", x=18)), "head"),
    ("HeadRaise", "head raised", lambda g: (g.rot("Neck", x=-8), g.rot("Head", x=-16)), "head"),
    ("HeadTilt", "head tilted toward the creature's right", lambda g: (g.rot("Neck", z=6), g.rot("Head", z=18)), "head"),
    ("JawPartlyOpen", "jaw at V17 C's partly-open position (18 degrees)", lambda g: g.rot("Jaw", x=JAW_PARTLY), "jaw"),
    ("JawFullyOpen", "jaw at V17 C's fully-open position (40 degrees)", lambda g: g.rot("Jaw", x=JAW_FULL), "jaw"),
    ("EyesLook", "both eyes turned to the creature's left and down", lambda g: _eyes(g, 18, 10), "eyes"),
    ("LeftArmForward", "left arm swung forward 60 degrees", lambda g: _arm(g, "Left", sh_x=-60), "left arm"),
    ("LeftArmBack", "left arm swung back 35 degrees", lambda g: _arm(g, "Left", sh_x=35), "left arm"),
    ("LeftArmOut", "left arm raised out to the side 50 degrees", lambda g: _arm(g, "Left", sh_z=50), "left arm"),
    ("LeftElbowBend", "left elbow bent 90 degrees", lambda g: _arm(g, "Left", el=90), "left arm"),
    ("LeftWristBend", "left hand (the stump) bent 40 degrees at the wrist", lambda g: _arm(g, "Left", wr=40), "left arm"),
    ("RightArmForward", "right arm swung forward 60 degrees", lambda g: _arm(g, "Right", sh_x=-60), "right arm"),
    ("RightArmBack", "right arm swung back 35 degrees", lambda g: _arm(g, "Right", sh_x=35), "right arm"),
    ("RightArmOut", "right arm raised out to the side 50 degrees", lambda g: _arm(g, "Right", sh_z=50), "right arm"),
    ("RightElbowBend", "right elbow bent 90 degrees", lambda g: _arm(g, "Right", el=90), "right arm"),
    ("RightWristBend", "right hand (the stump) bent 40 degrees at the wrist", lambda g: _arm(g, "Right", wr=40), "right arm"),
    ("LeftLegForward", "left leg swung forward 45 degrees", lambda g: _hip(g, "Left", x=-45), "left leg"),
    ("LeftLegBack", "left leg swung back 30 degrees", lambda g: _hip(g, "Left", x=30), "left leg"),
    ("LeftLegOut", "left leg swung out to the side 25 degrees (the left arm lifted 15 degrees to clear the thigh)",
     lambda g: (_hip(g, "Left", z=25), _arm(g, "Left", sh_z=15)), "left leg"),
    ("LeftKneeBend", "left knee bent 80 degrees", lambda g: _hip(g, "Left", knee=80), "left leg"),
    ("LeftAnkleBend", "left foot (the plinth) tipped toe-down 25 degrees", lambda g: _hip(g, "Left", ankle=25), "left leg"),
    ("RightLegForward", "right leg swung forward 45 degrees", lambda g: _hip(g, "Right", x=-45), "right leg"),
    ("RightLegBack", "right leg swung back 30 degrees", lambda g: _hip(g, "Right", x=30), "right leg"),
    ("RightLegOut", "right leg swung out to the side 25 degrees (the right arm lifted 15 degrees to clear the thigh)",
     lambda g: (_hip(g, "Right", z=25), _arm(g, "Right", sh_z=15)), "right leg"),
    ("RightKneeBend", "right knee bent 80 degrees", lambda g: _hip(g, "Right", knee=80), "right leg"),
    ("RightAnkleBend", "right foot (the plinth) tipped toe-down 25 degrees", lambda g: _hip(g, "Right", ankle=25), "right leg"),
    ("TorsoBend", "upper and lower torso bent forward", lambda g: (g.rot("LowerTorso", x=12), g.rot("UpperTorso", x=20)), "torso"),
    ("TorsoTwist", "upper torso turned to the creature's left at the waist", lambda g: g.rot("UpperTorso", y=25), "torso"),
    ("LungeReach", "combined: lunge, reach, head turn, jaw opening", lunge_reach, "combined"),
    ("CrouchMenace", "combined: deep crouch, arms raised and bent, head tilted, jaw fully open", crouch_menace, "combined"),
    ("StalkingStride", "combined: mid-stride, arms swinging, shoulders turning", stalking_stride, "combined"),
]
POSE = {p[0]: p for p in POSES}


def pose(g, name):
    g.reset()
    if name not in (None, "Neutral"):
        POSE[name][2](g)


# ----------------------------------------------------------------------------- clips

PER_POSE = 1.6          # seconds per test pose: 0.5 in, 0.6 held, 0.5 out
PARTIAL = {"JawOpen": ["Jaw"], "HeadTrack": ["Neck", "Head", "LeftEye", "RightEye"]}


def pose_test(g, u):
    n = len(POSES)
    t = u * n
    i = min(int(t), n - 1)
    f = t - i
    g.reset()
    g.w = seg(f, 0.0, 0.5 / PER_POSE) * (1 - seg(f, 1.1 / PER_POSE, 1.0))     # eased in, held, eased out
    try:
        POSES[i][2](g)
    finally:
        g.w = 1.0


def jaw_open(g, u):
    a = JAW_PARTLY * seg(u, 0.05, 0.25) * (1 - seg(u, 0.35, 0.45))
    b = JAW_FULL * seg(u, 0.45, 0.70) * (1 - seg(u, 0.80, 0.97))
    g.rot("Jaw", x=a + b)


def head_track(g, u):
    # (time, neck yaw, head yaw, head pitch, eye yaw, eye pitch); the eyes lead by about 0.4 s
    keys = [(0.00, 0, 0, 0, 0, 0), (0.05, 0, 0, 0, 12, 0), (0.24, 12, 22, 0, 3, 0), (0.38, 12, 22, 0, 3, 0),
            (0.43, 12, 22, 0, -12, 0), (0.64, -12, -22, 0, -3, 0), (0.74, -12, -22, 0, -3, 0),
            (0.78, -8, -8, 0, 0, 8), (0.86, 0, 0, -12, 0, 3), (0.92, 0, 0, 10, 0, -6), (1.00, 0, 0, 0, 0, 0)]
    v = keys[-1][1:]
    for (a, b) in zip(keys[:-1], keys[1:]):
        if a[0] <= u <= b[0]:
            w = sm((u - a[0]) / (b[0] - a[0]))
            v = [a[i] + (b[i] - a[i]) * w for i in range(1, 6)]
            break
    g.rot("Neck", y=v[0], x=0.4 * v[2])
    g.rot("Head", x=v[2], y=v[1])
    _eyes(g, v[3], -v[4])


def idle(g, u):
    b = math.sin(2 * math.pi * u)
    g.rot("LowerTorso", x=0.3 * b)
    g.rot("UpperTorso", x=0.7 * b, z=0.15 * math.sin(2 * math.pi * u + 1.0))
    for s in ("Left", "Right"):
        g.rot(f"{s}UpperArm", x=-0.5 * b)
        g.rot(f"{s}LowerArm", x=-0.6 * b)
    g.rot("Neck", x=-0.6 * b)                  # the head holds its stare against the breath
    g.rot("Head", x=-0.4 * b)
    g.rot("Jaw", x=1.2 * (0.5 - 0.5 * math.cos(2 * math.pi * u)))


CLIPS = [("PoseTest", PER_POSE * len(POSES), False, pose_test), ("JawOpen", 4.0, False, jaw_open),
         ("HeadTrack", 7.0, False, head_track), ("Idle", 6.0, True, idle)]


def make_actions(ao, step=2):
    import bpy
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
        if name == "PoseTest":           # every pose's held middle keyed exactly
            frames = sorted(set(frames) | {int(round((i + 0.5) * PER_POSE * FPS)) for i in range(len(POSES))})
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
        info.append(dict(name=name, frames=n + 1, seconds=round(secs, 2), fps=FPS, loop=loop, keys=len(frames),
                         bones=PARTIAL.get(name, "all")))
        if name == "PoseTest":
            info[-1]["poses"] = [dict(name=p[0], shows=p[1], held_frame=int(round((i + 0.5) * PER_POSE * FPS)))
                                 for i, p in enumerate(POSES)]
        print(f"[gs17f_anim]    {name}: {n + 1} frames", flush=True)
    g.reset()
    ao.animation_data.action = None
    return info


def set_clip(ao, name):
    import bpy
    from mathutils import Quaternion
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

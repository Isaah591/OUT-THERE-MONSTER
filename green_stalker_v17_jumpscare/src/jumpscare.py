"""Green Stalker V17 - Jumpscare: it coils, stops dead, and throws itself into the player's face.  One shot.

    python jumpscare.py <file.blend holding the V17 rig> <out.blend>

Opens the rigged game model, adds ONE action ("Jumpscare") and saves a copy.  Mesh, weights, textures and skeleton are not
touched, and StalkWalk is neither read nor changed.

30 fps, frames 0-42 (1.4 s):

     0 -  6   HOLD     hunched, still, watching
     6 - 14   COIL     sinks back onto its legs, chest and arms drawn back, jaw clenched, the head tipping to one side
    14 - 16   FREEZE   dead still
    16 - 22   LAUNCH   hips, then chest, then neck, then jaw; both feet leave the ground; the arms come round last
    22 - 24   IMPACT   the front foot slams down, the face overshoots, the arms close in either side of the camera
    24 - 42   HOLD     in the player's face: first all mouth, then the skull tips down until both red eyes show over the teeth;
                       still creeping closer, the jaw still opening

The game carries the MODEL forward: TRAVEL studs between LAUNCH and IMPACT, share (t)^2 (TweenService: Quad, In).  Everything
here is posed against that, so the feet push off from and land on ground that stands still.  CAM is where the player's camera
is: CAM_DIST studs in front of the model once it has landed, CAM_Z above the ground.
"""
import math, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator        # before bpy
import bpy
from mathutils import Matrix, Quaternion, Vector

NAME, FPS, T = "Jumpscare", 30, 42
ARMATURE = "GreenStalkerV17"
LAUNCH, IMPACT = 16, 22
TRAVEL = 4.5
CAM_DIST, CAM_Z = 6.0, 5.1
CAM_PITCH = 3.0, 13.0              # degrees the camera looks up: before the launch, after the impact (it follows the travel)
TOE_Y = -0.90

# (frame, value): degrees about the bone's own axes, or studs
K = {
    ("eyes", "x"): [(0, 0.0), (6, 0.0), (14, -0.15), (16, -0.15), (20, 0.0), (28, 0.0), (38, -0.12), (42, -0.12)],          # the hips are moved sideways to put them here
    ("hips", "ahead"): [(0, 0.20), (6, 0.18), (14, -0.42), (16, -0.44), (18, 0.10), (20, 0.74), (22, 1.20), (23, 1.33), (26, 1.24), (42, 1.38)],
    ("hips", "down"): [(0, 0.24), (6, 0.27), (14, 0.80), (16, 0.82), (18, 0.40), (20, 0.20), (22, 0.44), (24, 0.66), (28, 0.56), (42, 0.50)],
    ("LowerTorso", "x"): [(0, 6), (6, 6.5), (14, 13), (16, 13), (18, 19), (20, 22), (22, 25), (24, 26), (28, 24.5), (42, 25)],
    ("LowerTorso", "y"): [(0, 0), (6, 0), (14, -6), (16, -6), (20, 3), (23, 5), (42, 4)],
    ("LowerTorso", "z"): [(0, 0), (14, 1.5), (16, 1.5), (22, -1), (42, -1)],
    ("UpperTorso", "x"): [(0, 10), (6, 10.5), (14, 1), (16, 0), (18, 3), (20, 8), (22, 13), (23, 14), (27, 13), (42, 16)],
    ("UpperTorso", "y"): [(0, 0), (6, 0), (14, -9), (16, -9.5), (19, -4), (22, 6), (24, 8), (42, 6)],
    ("UpperTorso", "z"): [(0, 0), (14, 1.5), (16, 1.5), (22, -1), (42, -1)],
    ("Neck", "x"): [(0, 8), (6, 8), (14, -14), (16, -16), (18, -20), (20, -13), (22, -5), (23, -3), (27, -4), (42, 0)],
    ("Jaw", "x"): [(0, 4), (6, 4), (13, -2), (16, -2), (18, 6), (20, 34), (22, 54), (23, 58), (27, 51), (42, 58)],
    # the skull in the world
    ("skull", "pitch"): [(0, 7), (6, 7.5), (14, 13), (16, 13.5), (18, 8), (20, -7), (21, -8), (22, 0), (23, 5), (24, 7), (28, 7), (38, 17.5), (42, 18)],
    ("skull", "roll"): [(0, 0), (6, 0.5), (14, -7), (16, -7), (20, 0), (23, 7), (30, 8), (42, 9)],
    # arms in the world: fore (- = forward and up), out, twist (+ = the elbow folds inward), elbow, wrist
    ("LeftArm", "fore"): [(0, 3), (6, 4), (14, 34), (16, 38), (18, 30), (20, -40), (22, -116), (24, -100), (28, -96), (42, -98)],
    ("LeftArm", "out"): [(0, 8), (6, 8), (14, 20), (16, 21), (18, 30), (20, 50), (22, 52), (24, 38), (28, 40), (42, 37)],
    ("LeftArm", "twist"): [(0, 0), (16, 0), (20, 30), (24, 74), (42, 76)],
    ("LeftArm", "elbow"): [(0, -7), (6, -8), (14, -46), (16, -50), (18, -58), (21, -44), (24, -26), (28, -33), (42, -38)],
    ("LeftArm", "wrist"): [(0, -3), (16, -10), (20, 14), (24, -22), (42, -30)],
    ("RightArm", "fore"): [(0, 2), (6, 3), (14, 40), (16, 45), (18, 40), (20, -14), (22, -58), (24, -74), (28, -70), (42, -72)],
    ("RightArm", "out"): [(0, 8), (6, 8), (14, 18), (16, 19), (18, 26), (20, 46), (22, 54), (24, 43), (28, 45), (42, 44)],
    ("RightArm", "twist"): [(0, 0), (16, 0), (20, 26), (24, 66), (42, 70)],
    ("RightArm", "elbow"): [(0, -9), (6, -10), (14, -54), (16, -58), (18, -66), (21, -46), (24, -22), (28, -25), (42, -27)],
    ("RightArm", "wrist"): [(0, -4), (16, -12), (20, 14), (24, -20), (42, -28)],
    # feet: ahead is where the foot is on the GROUND, measured from where the model stood at the start
    ("LeftFoot", "ahead"): [(0, 0.40), (17, 0.40), (18, 1.10), (20, 3.80), (22, 6.22), (42, 6.22)],
    ("LeftFoot", "up"): [(0, 0), (17, 0), (19, 0.55), (20, 0.62), (21, 0.42), (22, 0), (42, 0)],
    ("LeftFoot", "pitch"): [(0, 0), (16, 0), (18, 26), (20, -4), (21, -10), (22, 0), (42, 0)],
    ("LeftFoot", "out"): [(0, 0.0), (17, 0.0), (22, 0.16), (42, 0.16)],
    ("RightFoot", "ahead"): [(0, -0.45), (18.5, -0.45), (20, 0.90), (22, 3.00), (24, 3.35), (42, 3.35)],
    ("RightFoot", "up"): [(0, 0), (19, 0), (20.5, 0.22), (22, 0.12), (23, 0), (42, 0)],
    ("RightFoot", "pitch"): [(0, 0), (13, 0), (16, 8), (18, 34), (20, 46), (23, 40), (26, 36), (42, 38)],
    ("RightFoot", "out"): [(0, 0.05), (19, 0.05), (24, 0.12), (42, 0.12)],
}
LEGS = {s: [s + b for b in ("UpperLeg", "LowerLeg", "Foot")] for s in ("Left", "Right")}
BONES = ["LowerTorso", "UpperTorso", "Neck", "Head", "Jaw", "LeftEye", "RightEye"] + [s + b for s in ("Left", "Right") for b in ("UpperArm", "LowerArm", "Hand")] + LEGS["Left"] + LEGS["Right"]
CURVE = {k: PchipInterpolator(*zip(*v)) for k, v in K.items()}


def val(b, c, f):
    return float(CURVE[(b, c)](f)) if (b, c) in CURVE else 0.0


def travel(f):
    """How far the game has carried the model, in studs."""
    return TRAVEL * min(max((f - LAUNCH) / (IMPACT - LAUNCH), 0.0), 1.0) ** 2


def camera(f):
    """The player's camera, seen from the model."""
    return np.array([0.0, -(CAM_DIST + TRAVEL - travel(f)), CAM_Z])


def rot(x=0.0, y=0.0, z=0.0):
    x, y, z = (math.radians(v) for v in (x, y, z))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    M = np.eye(4)
    M[:3, :3] = (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
                 @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))
    return M


def move(x, y, z):
    M = np.eye(4)
    M[:3, 3] = x, y, z
    return M


class Jumpscare:
    """Poses in armature space: world(bone) = world(parent) @ rest offset @ basis.  The model stands at the origin, facing -y."""

    def __init__(self, ao):
        self.rest = {b.name: np.array(b.matrix_local, float) for b in ao.data.bones}
        self.parent = {b.name: b.parent.name if b.parent else None for b in ao.data.bones}
        self.rel = {n: (np.linalg.inv(self.rest[p]) @ self.rest[n] if p else self.rest[n]) for n, p in self.parent.items()}
        self.guess = {"Left": np.array([0, 0, 25.0]), "Right": np.array([0, 0, 25.0])}
        self.aim, self.sole = 1.0, {}
        for s in ("Left", "Right"):
            o = bpy.data.objects[f"{ARMATURE}_{s}Leg"]
            g = o.vertex_groups[s + "Foot"].index
            self.sole[s] = np.array([(*v.co, 1.0) for v in o.data.vertices if v.groups[0].group == g and v.co.z < 0.5])

    def _put(self, W, B, b, M):
        B[b], W[b] = M, W[self.parent[b]] @ self.rel[b] @ M

    def _face(self, W, B, b, M):
        """Turn bone b so that in the world it is its rest orientation turned by M."""
        A = np.eye(4)
        A[:3, :3] = np.linalg.inv((W[self.parent[b]] @ self.rel[b])[:3, :3]) @ M[:3, :3] @ self.rest[b][:3, :3]
        self._put(W, B, b, A)

    def foot(self, side, f):
        g = side + "Foot"
        toe = move(0, TOE_Y, 0) @ rot(x=val(g, "pitch", f)) @ move(0, -TOE_Y, 0)
        low = (self.sole[side] @ toe.T)[:, 2].min()         # the sole's lowest point is held exactly at the wanted height
        out = val(g, "out", f)
        return move(out if side == "Left" else -out, -(val(g, "ahead", f) - travel(f)), val(g, "up", f) - low) @ toe

    def leg(self, side, W, target, f):
        up, lo, ft = LEGS[side]

        def ankle(q):
            a = W["LowerTorso"] @ self.rel[up] @ rot(x=q[0], z=q[1])
            b = a @ self.rel[lo] @ rot(x=q[2])
            return a, b, (b @ self.rel[ft])[:3, 3]
        q = self.guess[side].copy()
        for _ in range(80):
            e = target[:3, 3] - ankle(q)[2]
            if np.linalg.norm(e) < 1e-9:
                break
            J = np.stack([(ankle(q + d)[2] - ankle(q - d)[2]) / 0.02 for d in np.eye(3) * 0.01], axis=1)
            q = q + np.clip(np.linalg.lstsq(J, e, rcond=None)[0], -8, 8)
        else:
            raise RuntimeError(f"frame {f}: {side} leg cannot reach (short by {np.linalg.norm(e):.3f} studs)")
        if q[2] < 0:
            raise RuntimeError(f"frame {f}: {side} knee bends backward")
        self.guess[side] = q
        W[up], W[lo], _ = ankle(q)
        B = {up: rot(x=q[0], z=q[1]), lo: rot(x=q[2])}
        B[ft] = np.linalg.inv(W[lo] @ self.rel[ft]) @ target
        B[ft][:3, 3] = 0
        W[ft] = target
        return B

    def frame(self, f):
        W, B = {"Root": self.rest["Root"]}, {}
        hips, side = rot(*(val("LowerTorso", a, f) for a in "xyz")), 0.0
        for _ in range(2):                                                                                    # the second time with the eyes in line
            hips[:3, 3] = side, -val("hips", "down", f), val("hips", "ahead", f)                              # left, up, front
            self._put(W, B, "LowerTorso", hips)
            for b in ("UpperTorso", "Neck"):
                self._put(W, B, b, rot(*(val(b, a, f) for a in "xyz")))
            self._face(W, B, "Head", rot(y=-val("skull", "roll", f)) @ rot(x=val("skull", "pitch", f)))
            side = val("eyes", "x", f) - sum((W["Head"] @ self.rel[e])[0, 3] for e in ("LeftEye", "RightEye")) / 2
        self._put(W, B, "Jaw", rot(x=val("Jaw", "x", f)))
        for e in ("LeftEye", "RightEye"):                                                                     # locked on the camera
            d = camera(f) - (W["Head"] @ self.rel[e])[:3, 3]
            self._face(W, B, e, rot(z=math.degrees(math.atan2(d[0], -d[1]))) @ rot(x=-self.aim * math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))))
        yaw = val("LowerTorso", "y", f) + val("UpperTorso", "y", f)
        for side in ("Left", "Right"):
            o, a = (1 if side == "Left" else -1), side + "Arm"
            self._face(W, B, side + "UpperArm", rot(z=yaw + o * val(a, "out", f) * SPREAD(val(a, "fore", f))) @ rot(y=-o * val(a, "out", f) * (1 - SPREAD(val(a, "fore", f))))
                       @ rot(x=val(a, "fore", f)) @ rot(z=-o * val(a, "twist", f)))
            self._put(W, B, side + "LowerArm", rot(x=val(a, "elbow", f)))
            self._put(W, B, side + "Hand", rot(x=val(a, "wrist", f)))
        for side in ("Left", "Right"):
            B.update(self.leg(side, W, self.foot(side, f) @ self.rest[side + "Foot"], f))
        return B, W


def SPREAD(fore):
    """How much of "out" turns the arm about the vertical: none while it hangs, all once it points forward."""
    return math.sin(math.radians(min(max(-fore, 0.0), 90.0))) ** 2


def make_action(ao):
    if NAME in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions[NAME])
    pb = ao.pose.bones
    for p in pb:
        p.rotation_mode = "QUATERNION"
        p.rotation_quaternion, p.location, p.scale = Quaternion(), (0, 0, 0), (1, 1, 1)
    if ao.animation_data is None:
        ao.animation_data_create()
    act = bpy.data.actions.new(NAME)
    act.use_fake_user = True
    ao.animation_data.action = act
    G, prev = Jumpscare(ao), {}
    for f in range(T + 1):
        B, _ = G.frame(f)
        for b in BONES:
            q = Matrix(B[b].tolist()).to_quaternion().normalized()
            if b in prev and prev[b].dot(q) < 0:
                q.negate()
            prev[b] = q
            pb[b].rotation_quaternion = q
            pb[b].keyframe_insert("rotation_quaternion", frame=f, group=b)
        pb["LowerTorso"].location = Vector(B["LowerTorso"][:3, 3])
        pb["LowerTorso"].keyframe_insert("location", frame=f, group="LowerTorso")
    for l in act.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
    act.frame_range = (0, T)
    act.use_frame_range = True
    return G


def report(G):
    ang = lambda M: np.degrees(np.array(Matrix(M.tolist()).to_euler("XYZ")))
    for f in list(range(0, LAUNCH, 4)) + list(range(LAUNCH, 28)) + [34, T]:
        B, W = G.frame(f)
        eye = (W["LeftEye"][:3, 3] + W["RightEye"][:3, 3]) / 2
        h = ang(B["Head"])
        ank = {s: ang(B[s + "Foot"])[0] for s in LEGS}
        c = camera(f)
        hands = {s: W[s + "Hand"] @ np.array([0, 1.0, 0, 1]) for s in LEGS}
        print(f"[jump] f{f:02d} eyes to camera {-c[1] + eye[1]:5.2f} z{eye[2]:.2f} | head nod{h[0]:+6.1f} turn{h[1]:+6.1f} tilt{h[2]:+6.1f} | knee {G.guess['Left'][2]:5.1f} {G.guess['Right'][2]:5.1f} "
              f"hip {G.guess['Left'][0]:+6.1f} {G.guess['Right'][0]:+6.1f} ankle {ank['Left']:+6.1f} {ank['Right']:+6.1f} | hands: left x{hands['Left'][0]:+.2f} to cam {-c[1] + hands['Left'][1]:+.2f} z{hands['Left'][2]:.2f}"
              f"  right x{hands['Right'][0]:+.2f} to cam {-c[1] + hands['Right'][1]:+.2f} z{hands['Right'][2]:.2f}")


def main(src, dst):
    bpy.ops.wm.open_mainfile(filepath=src)
    sc, ao = bpy.context.scene, bpy.data.objects[ARMATURE]
    G = make_action(ao)
    for a in [a for a in bpy.data.actions if a.name != NAME]:        # this file holds the jumpscare only
        bpy.data.actions.remove(a)
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    sc.frame_start, sc.frame_end = 0, T
    sc.frame_set(0)
    for i in bpy.data.images:
        if i.source == "FILE" and not i.packed_file:
            i.pack()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst), compress=True)
    report(G)


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a.endswith(".blend")][:2])

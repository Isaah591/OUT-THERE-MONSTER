"""Green Stalker V17 - Jumpscare V5: the whole upper body hurls itself at the player, again and again.  One shot.

    python jumpscare.py <file.blend holding the V17 rig> <out.blend>

Opens the rigged game model, adds ONE action ("JumpscareV5") and saves a copy.  Mesh, weights, textures and skeleton are not
touched, and StalkWalk is neither read nor changed.

30 fps, frames 0-42 (1.4 s).  BEATS below names the parts.

THE LUNGES.  Hips, both halves of the torso, neck, head, jaw and arms go together: rear back (trunk upright, an arm up, jaw closing), then
slam (hips forward and down, trunk thrown over, arms past the camera, jaw at its widest) in two frames.  "gap" is the distance of
the eyes from the camera; the hips are moved to make it so.

THE FACE.  The pupils can be seen only from a narrow cone in front of the face (green_stalker_v17_jumpscare_v4/analysis/eye_cone.json), so
the skull is not turned by hand: "gaze" says from where, measured from the skull itself, the camera is to look into the face.

The game carries the MODEL forward: TRAVEL studs between LAUNCH and IMPACT, share (t)^2 (TweenService: Quad, In).  Everything
after that is in the animation.  CAM is where the player's camera is: CAM_DIST studs in front of the model once it has landed,
CAM_Z above the ground; CAM_PITCH and CAM_FOV go from their first to their second value with the travel.
"""
import math, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator        # before bpy
from scipy.optimize import minimize
import bpy
from mathutils import Matrix, Quaternion, Vector

NAME, FPS, T = "JumpscareV5", 30, 42
ARMATURE = "GreenStalkerV17"
LAUNCH, IMPACT = 2, 5
TRAVEL = 4.25
CAM_DIST, CAM_Z = 5.25, 6.1
CAM_PITCH = 2.0, 3.0               # degrees the camera looks up
CAM_FOV = 70.0, 60.0               # its (vertical) field of view: Roblox's default, then closer in
TOE_Y = -0.90
LIMIT = 35, 12, 40, 16            # skull turn, skull tilt, neck turn, neck side lean
BEATS = [(0, "Standing"), (2, "Launch"), (5, "First slam"), (7, "Rears back"), (10, "Slam from its left"), (14, "Rears back"), (17, "Slam from its right"), (20, "Jab"), (25, "Rears up"), (29, "Final slam"), (34, "Tearing in")]

# (frame, value): degrees about the bone's own axes, or studs
K = {
    # where the head is: sideways, and how far the eyes are from the camera (the hips are moved to put them there)
    ("eyes", "x"): [(0, 0), (5, 0), (6, 0.05), (9, 0.30), (10, 0.36), (12, 0.20), (13, 0.08), (15, -0.20), (17, -0.38), (19, -0.24), (20, -0.12), (22, 0.05), (24, 0.12), (27, 0), (29, -0.05), (32, 0), (34, 0.10), (36, -0.12), (38, 0.08), (42, 0)],
    ("eyes", "gap"): [(0, 6.68), (2, 6.68), (3, 6.05), (4, 4.10), (5, 1.42), (6, 0.98), (7, 1.10), (9, 2.05), (10, 2.22), (11, 1.66), (12, 1.00), (13, 1.02), (14, 1.30), (16, 2.05), (17, 2.15), (18, 1.58), (19, 0.98), (20, 1.08), (22, 1.68), (23, 1.40), (24, 1.00), (25, 1.15), (28, 2.45), (29, 2.58), (30, 2.35), (31, 1.55), (32, 0.99), (33, 0.98), (35, 1.47), (37, 0.97), (39, 1.30), (41, 0.99), (42, 0.93)],
    ("hips", "down"): [(0, 0.22), (2, 0.22), (5, 0.28), (6, 0.40), (9, 0.18), (10, 0.16), (12, 0.40), (14, 0.34), (17, 0.18), (19, 0.42), (22, 0.26), (24, 0.40), (29, 0.14), (32, 0.42), (33, 0.46), (35, 0.30), (37, 0.42), (39, 0.34), (42, 0.38)],
    # the trunk: x bends forward, y turns to the creature's left, z leans sideways
    ("LowerTorso", "x"): [(0, 6), (2, 6), (4, 10), (5, 11), (6, 12), (9, 4), (10, 3), (12, 12), (13, 13), (17, 3), (19, 13), (22, 5), (24, 12), (28, 1), (29, 0), (32, 11), (33, 13), (35, 8), (37, 12), (39, 9), (41, 10), (42, 11)],
    ("LowerTorso", "y"): [(0, 0), (5, 2), (6, 0), (10, 5), (12, -2), (14, -4), (17, -5), (19, 2), (21, 3), (24, -2), (29, 0), (32, 1), (35, -2), (37, 2), (42, 0)],
    ("LowerTorso", "z"): [(0, 0), (42, 0)],
    ("UpperTorso", "x"): [(0, 10), (2, 10), (4, 12), (5, 14), (6, 17), (7, 16), (9, 7), (10, 5), (12, 17), (13, 19), (16, 7), (17, 5), (19, 18), (20, 17), (22, 7), (24, 17), (28, 1), (29, 0), (31, 9), (32, 15), (33, 17), (35, 10), (37, 17), (39, 12), (41, 13), (42, 15)],
    ("UpperTorso", "y"): [(0, 0), (2, 0), (5, 5), (6, 1), (10, 14), (12, -11), (14, -9), (17, -15), (19, 11), (21, 9), (24, -7), (29, 3), (32, -3), (35, 9), (37, -8), (39, 5), (42, 0)],
    ("UpperTorso", "z"): [(0, 0), (6, 0), (10, 4), (12, -8), (14, -5), (17, -4), (19, 7), (22, 3), (24, -5), (29, 0), (32, 0), (35, 4), (37, -5), (39, 3), (42, 0)],
    ("Neck", "x"): [(0, 8), (2, 8), (4, 0), (5, -3), (6, 1), (7, 3), (10, -2), (11, -4), (12, 0), (13, 3), (17, -2), (18, -4), (19, 1), (22, 0), (23, -3), (24, 1), (29, -4), (31, -6), (32, 0), (33, 3), (35, 0), (37, 1), (39, 2), (42, 2)],
    ("Jaw", "x"): [(0, 3), (2, 3), (3, 20), (4, 48), (5, 60), (6, 60), (8, 34), (9, 22), (10, 24), (11, 46), (12, 60), (13, 58), (14, 30), (15, 22), (17, 28), (18, 50), (19, 60), (20, 58), (21, 34), (22, 26), (23, 46), (24, 60), (25, 54), (27, 22), (28, 14), (29, 16), (30, 32), (31, 52), (32, 60), (34, 58), (35, 34), (36, 42), (37, 60), (38, 56), (39, 38), (41, 60), (42, 60)],
    # the face: where the camera is as seen from the skull, degrees above (up) and to the creature's left (side) of straight ahead
    ("gaze", "up"): [(0, 1), (2, 1), (4, -6), (5, -14), (6, -10), (8, -11), (10, -16), (11, -16), (12, -10), (15, -12), (17, -16), (18, -16), (19, -10), (22, -14), (24, -10), (29, -18), (31, -16), (32, -10), (35, -14), (37, -10), (39, -13), (42, -11)],
    ("gaze", "side"): [(0, 1), (2, 1), (5, 6), (42, 6)],
    ("skull", "roll"): [(0, 0), (4, 0), (6, 3), (10, -12), (12, 11), (14, 6), (17, 13), (19, -12), (21, -8), (24, 7), (29, -4), (32, 2), (35, -9), (37, 9), (39, -5), (42, 2)],
    # arms in the world: fore (- = forward and up), out, twist (+ = the elbow folds inward), elbow, wrist
    ("LeftArm", "fore"): [(0, 3), (2, 3), (3, 12), (4, -10), (5, -45), (6, -62), (8, -66), (10, -100), (12, -50), (14, -28), (17, -12), (18, -26), (19, -52), (21, -48), (24, -60), (27, -88), (29, -105), (32, -58), (33, -50), (35, -72), (37, -48), (39, -62), (42, -52)],
    ("LeftArm", "out"): [(0, 8), (2, 8), (4, 14), (6, 27), (10, 42), (12, 27), (14, 34), (17, 44), (19, 28), (24, 27), (29, 48), (32, 26), (35, 34), (37, 25), (42, 25)],
    ("LeftArm", "twist"): [(0, 0), (3, 0), (6, 20), (10, 0), (12, 26), (17, 14), (19, 22), (24, 22), (29, 0), (32, 26), (42, 28)],
    ("LeftArm", "elbow"): [(0, -7), (2, -7), (3, -30), (4, -60), (5, -50), (6, -28), (8, -50), (10, -80), (12, -34), (14, -44), (17, -52), (19, -34), (21, -56), (24, -32), (27, -70), (29, -82), (32, -28), (35, -58), (37, -30), (39, -48), (42, -30)],
    ("LeftArm", "wrist"): [(0, -3), (2, -3), (4, 8), (6, -20), (10, 16), (12, -22), (17, 6), (19, -18), (24, -18), (29, 18), (32, -24), (35, 0), (37, -22), (42, -22)],
    ("RightArm", "fore"): [(0, 2), (2, 2), (3, 11), (4, -6), (5, -38), (6, -56), (8, -36), (10, -12), (11, -24), (12, -50), (14, -66), (17, -100), (19, -50), (21, -36), (22, -34), (24, -58), (27, -84), (29, -100), (31, -80), (32, -56), (33, -48), (35, -40), (37, -60), (39, -50), (42, -58)],
    ("RightArm", "out"): [(0, 8), (2, 8), (4, 14), (6, 27), (8, 38), (10, 44), (12, 29), (14, 32), (17, 42), (19, 27), (22, 38), (24, 27), (29, 48), (32, 26), (35, 36), (37, 25), (42, 25)],
    ("RightArm", "twist"): [(0, 0), (3, 0), (6, 18), (10, 14), (12, 22), (17, 0), (19, 26), (24, 22), (29, 0), (32, 26), (42, 28)],
    ("RightArm", "elbow"): [(0, -9), (2, -9), (3, -34), (4, -62), (5, -54), (6, -32), (8, -44), (10, -50), (12, -34), (14, -50), (17, -80), (19, -34), (22, -46), (24, -32), (27, -70), (29, -84), (32, -28), (35, -48), (37, -32), (39, -44), (42, -30)],
    ("RightArm", "wrist"): [(0, -4), (2, -4), (4, 8), (6, -18), (10, -8), (12, -18), (17, 16), (19, -22), (24, -18), (29, 18), (32, -24), (35, 4), (37, -20), (42, -22)],
    # feet: ahead is where the foot is on the GROUND, measured from where the model stood at the start
    ("LeftFoot", "ahead"): [(0, 0.40), (2, 0.40), (3, 1.60), (4, 3.70), (5, 5.25), (8, 5.25), (10, 5.32), (11, 5.45), (12, 5.50), (42, 5.50)],
    ("LeftFoot", "up"): [(0, 0), (2, 0), (3, 0.22), (4, 0.22), (5, 0), (8, 0), (10, 0.28), (11, 0.20), (12, 0), (42, 0)],
    ("LeftFoot", "pitch"): [(0, 0), (2, 0), (3, 14), (4, -8), (5, 0), (8, 0), (10, -8), (12, 0), (42, 0)],
    ("LeftFoot", "out"): [(0, 0), (2, 0), (5, 0.08), (42, 0.08)],
    ("RightFoot", "ahead"): [(0, -0.45), (2, -0.45), (3, -0.20), (4, 1.50), (5, 3.30), (6, 3.70), (15, 3.70), (17, 3.80), (18, 4.00), (19, 4.10), (28, 4.10), (30, 4.60), (31, 5.10), (32, 5.40), (42, 5.40)],
    ("RightFoot", "up"): [(0, 0), (3, 0), (4, 0.08), (5, 0), (15, 0), (17, 0.22), (18, 0.20), (19, 0), (28, 0), (30, 0.40), (31, 0.34), (32, 0), (42, 0)],
    ("RightFoot", "pitch"): [(0, 0), (1, 0), (3, 28), (4, 32), (6, 28), (15, 25), (17, 30), (19, 22), (28, 22), (30, 28), (31, 8), (32, 0), (42, 0)],
    ("RightFoot", "out"): [(0, 0.05), (3, 0.05), (6, 0.08), (28, 0.08), (32, 0.25), (42, 0.25)],
}
LEGS = {s: [s + b for b in ("UpperLeg", "LowerLeg", "Foot")] for s in ("Left", "Right")}
BONES = ["LowerTorso", "UpperTorso", "Neck", "Head", "Jaw", "LeftEye", "RightEye"] + [s + b for s in ("Left", "Right") for b in ("UpperArm", "LowerArm", "Hand")] + LEGS["Left"] + LEGS["Right"]
CURVE = {k: PchipInterpolator(*zip(*v)) for k, v in K.items()}


def val(b, c, f):
    return float(CURVE[(b, c)](f)) if (b, c) in CURVE else 0.0


def travel(f):
    """How far the game has carried the model, in studs."""
    return TRAVEL * min(max((f - LAUNCH) / (IMPACT - LAUNCH), 0.0), 1.0) ** 2


def share(f):
    return travel(f) / TRAVEL


def look(d):
    """The turn that points something facing straight ahead (-y) along d."""
    return rot(z=math.degrees(math.atan2(d[0], -d[1]))) @ rot(x=-math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))))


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
        self.sole = {}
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

    def neck(self, W, B, skull, f):
        """Turn and side lean of the neck: the ones that leave the skull's own joint least bent (LIMIT: what counts as much, in degrees)."""
        def cost(q):
            self._put(W, B, "Neck", rot(x=val("Neck", "x", f), y=q[0], z=q[1]))
            self._face(W, B, "Head", skull)
            M = B["Head"]
            tilt, turn = math.degrees(math.atan2(M[1, 0], M[0, 0])), math.degrees(math.asin(max(-1.0, min(1.0, -M[2, 0]))))
            return sum((a / b) ** 2 for a, b in zip((turn, tilt, q[0], q[1]), LIMIT))
        q = minimize(cost, [0.0, 0.0], method="Nelder-Mead", options=dict(initial_simplex=[[0, 0], [8, 0], [0, 4]], xatol=1e-3, fatol=1e-8)).x
        return dict(y=float(q[0]), z=float(q[1]))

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
        hips, side, ahead = rot(*(val("LowerTorso", a, f) for a in "xyz")), 0.0, 0.0
        up, left = math.radians(val("gaze", "up", f)), math.radians(val("gaze", "side", f))
        seen = look((math.sin(left) * math.cos(up), -math.cos(left) * math.cos(up), math.sin(up)))            # the camera, from the skull
        want = np.array([val("eyes", "x", f), camera(f)[1] + val("eyes", "gap", f), 6.6])                       # where the eyes are to be; the height is what the body makes it
        for _ in range(9):                                                                                    # until the eyes are in place and on the camera
            hips[:3, 3] = side, -val("hips", "down", f), ahead                                                # left, up, front
            self._put(W, B, "LowerTorso", hips)
            self._put(W, B, "UpperTorso", rot(*(val("UpperTorso", a, f) for a in "xyz")))
            skull = look(camera(f) - want) @ rot(y=-val("skull", "roll", f)) @ np.linalg.inv(seen)
            self._put(W, B, "Neck", rot(x=val("Neck", "x", f), **self.neck(W, B, skull, f)))
            self._face(W, B, "Head", skull)
            eye = sum((W["Head"] @ self.rel[e])[:3, 3] for e in ("LeftEye", "RightEye")) / 2
            side, ahead, want[2] = side + want[0] - eye[0], ahead + eye[1] - want[1], (want[2] + eye[2]) / 2
        self._put(W, B, "Jaw", rot(x=val("Jaw", "x", f)))
        for e in ("LeftEye", "RightEye"):                                                                     # locked on the camera
            self._face(W, B, e, look(camera(f) - (W["Head"] @ self.rel[e])[:3, 3]))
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
    for f in range(T + 1):
        B, W = G.frame(f)
        eye = (W["LeftEye"][:3, 3] + W["RightEye"][:3, 3]) / 2
        h = ang(B["Head"])
        c, n = camera(f), ang(B["Neck"])
        hands = {s: W[s + "Hand"] @ np.array([0, 1.0, 0, 1]) for s in LEGS}
        h2 = B["LowerTorso"][:3, 3]
        print(f"[jump] f{f:02d} gap {-c[1] + eye[1]:4.2f} z{eye[2]:.2f} | head nod{h[0]:+4.0f} turn{h[1]:+4.0f} tilt{h[2]:+4.0f} neck turn{n[1]:+4.0f} | hips left{h2[0]:+.2f} down{-h2[1]:+.2f} ahead{h2[2]:+.2f} | "
              f"knee {G.guess['Left'][2]:3.0f} {G.guess['Right'][2]:3.0f} | hands (x, to cam, z): left {hands['Left'][0]:+.1f} {-c[1] + hands['Left'][1]:+.1f} {hands['Left'][2]:.1f}"
              f"  right {hands['Right'][0]:+.1f} {-c[1] + hands['Right'][1]:+.1f} {hands['Right'][2]:.1f}")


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

"""Green Stalker V17 - Jumpscare V3: it rushes into the player's face and then tears at it.  One shot.

    python jumpscare.py <file.blend holding the V17 rig> <out.blend>

Opens the rigged game model, adds ONE action ("JumpscareV3") and saves a copy.  Mesh, weights, textures and skeleton are not
touched, and StalkWalk is neither read nor changed.

30 fps, frames 0-54 (1.8 s).  BEATS below names the parts; no two of them move alike or last equally long.

The game carries the MODEL forward: TRAVEL studs between LAUNCH and IMPACT, share (t)^2 (TweenService: Quad, In).  Everything
after that - the thrashing, the step, the last thrust - is in the animation.  CAM is where the player's camera is: CAM_DIST
studs in front of the model once it has landed, CAM_Z above the ground.  Shaking the camera is NOT done here: that is
scripts/JumpscareCameraShake.lua, which works on its own.
"""
import math, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator        # before bpy
from scipy.optimize import minimize
import bpy
from mathutils import Matrix, Quaternion, Vector

NAME, FPS, T = "JumpscareV3", 30, 54
ARMATURE = "GreenStalkerV17"
LAUNCH, IMPACT = 3, 7
TRAVEL = 4.25
CAM_DIST, CAM_Z = 4.75, 5.9
CAM_PITCH = 0.0, 12.0              # degrees the camera looks up: before the rush, after the impact (it follows the travel)
TOE_Y = -0.90
LIMIT = 35, 12, 40, 16            # skull turn, skull tilt, neck turn, neck side lean
BEATS = [(0, "Standing"), (3, "Rush"), (7, "Slam"), (11, "Wrench"), (17, "Hitch"), (20, "Bite"), (26, "Frenzy"), (37, "Stare"), (41, "Final thrust")]

# (frame, value): degrees about the bone's own axes, or studs
K = {
    # where the head is: sideways, and how far the eyes are from the camera (the hips are moved to put them there)
    ("eyes", "x"): [(0, 0), (7, 0), (8, 0.06), (10, -0.12), (12, 0.52), (14, -0.55), (16, -0.32), (17, -0.38), (19, -0.32), (21, 0.12), (23, 0.05), (25, -0.22), (27, 0.18), (28, -0.30), (30, 0.55), (31, 0.22), (32, 0.44), (34, -0.58), (35, -0.28), (36, -0.40), (39, 0.08), (41, 0.05), (43, 0), (44, -0.20), (46, 0.22), (47, 0.02), (49, -0.26), (50, 0.04), (52, 0.06), (54, 0)],
    ("eyes", "gap"): [(0, 6.18), (3, 6.18), (4, 5.87), (5, 4.83), (6, 3.26), (7, 1.13), (8, 0.94), (10, 1.18), (12, 1.04), (14, 1.08), (16, 1.10), (19, 1.18), (21, 0.98), (22, 0.93), (24, 1.02), (26, 1.18), (28, 1.05), (30, 1.08), (32, 0.99), (34, 1.12), (36, 1.17), (39, 1.42), (41, 1.32), (43, 0.93), (45, 1.06), (47, 0.97), (49, 1.06), (51, 0.91), (52, 0.95), (54, 0.86)],
    ("hips", "down"): [(0, 0.22), (3, 0.22), (5, 0.20), (7, 0.24), (9, 0.30), (11, 0.36), (14, 0.66), (16, 0.48), (17, 0.40), (21, 0.42), (23, 0.36), (24, 0.38), (26, 0.52), (28, 0.52), (30, 0.64), (31, 0.46), (34, 0.66), (39, 0.42), (43, 0.42), (46, 0.34), (49, 0.42), (54, 0.28)],
    # the trunk: x bends forward, y turns to the creature's left, z leans sideways
    ("LowerTorso", "x"): [(0, 6), (3, 6), (5, 8), (7, 10), (8, 11), (10, 8), (12, 10), (14, 12), (17, 9), (21, 11), (24, 9), (27, 12), (30, 8), (34, 13), (39, 6), (43, 12), (46, 11), (54, 12)],
    ("LowerTorso", "y"): [(0, 0), (3, 0), (7, 3), (10, -2), (12, 6), (14, -7), (17, -5), (21, 6), (25, -2), (28, -5), (30, 6), (32, 5), (34, -8), (36, -5), (39, 3), (43, -2), (44, -4), (46, 4), (49, -5), (51, 2), (54, 0)],
    ("LowerTorso", "z"): [(0, 0), (7, 0), (12, -2), (14, 2), (19, 2), (22, -2), (28, 2), (30, -2), (34, 2), (39, -2), (43, 0), (54, 0)],
    ("UpperTorso", "x"): [(0, 10), (3, 10), (4, 9), (6, 12), (7, 14), (8, 15), (10, 9), (12, 13), (14, 14), (16, 12), (19, 10), (21, 15), (23, 13), (25, 8), (27, 14), (29, 10), (31, 16), (32, 13), (33, 11), (35, 17), (39, 5), (41, 9), (43, 17), (45, 11), (47, 16), (49, 10), (51, 15), (52, 12), (54, 14)],
    ("UpperTorso", "y"): [(0, 0), (3, 0), (7, 5), (8, 6), (10, 2), (12, 14), (14, -16), (16, -10), (19, -11), (21, 10), (23, 9), (25, -6), (26, -8), (27, 4), (28, -11), (30, 14), (31, 6), (32, 12), (34, -17), (35, -8), (36, -11), (39, 6), (43, -2), (44, -8), (46, 9), (47, 0), (49, -11), (50, 1), (51, 5), (54, 1)],
    ("UpperTorso", "z"): [(0, 0), (7, 0), (8, 2), (10, -2), (12, -5), (14, 6), (16, 4), (19, 5), (21, -3), (24, -4), (26, 4), (27, -3), (28, 4), (30, -6), (31, -3), (32, -5), (34, 7), (35, 3), (37, 5), (39, -5), (43, 0), (44, -4), (46, 5), (47, -2), (49, 6), (51, -3), (54, 0)],
    ("Neck", "x"): [(0, 8), (3, 8), (4, 4), (6, 9), (7, 14), (8, 15), (10, 6), (12, 10), (14, 5), (17, 5), (19, 4), (21, 8), (22, 10), (23, 9), (25, 2), (27, 8), (28, 9), (30, 7), (32, 9), (34, 6), (39, -4), (41, 4), (43, 11), (45, 8), (48, 10), (54, 10)],
    ("Jaw", "x"): [(0, 3), (3, 3), (4, 13), (5, 38), (6, 56), (7, 60), (8, 58), (10, 34), (12, 60), (13, 46), (14, 58), (16, 40), (17, 47), (18, 41), (19, 50), (21, 60), (22, 14), (23, 6), (24, 20), (26, 60), (28, 32), (29, 55), (31, 44), (32, 60), (33, 38), (35, 58), (37, 34), (39, 22), (41, 36), (43, 60), (45, 42), (46, 60), (48, 30), (50, 60), (51, 60), (52, 50), (54, 60)],
    # the skull in the world (the neck takes its share of the turn, see neck())
    ("skull", "pitch"): [(0, 8), (3, 8), (5, 0), (6, 0), (7, 6), (8, 11), (10, -2), (12, 10), (14, 6), (16, 10), (19, 12), (20, 4), (21, 0), (22, 6), (23, 9), (24, 4), (26, -4), (27, 4), (28, 10), (30, 5), (31, 10), (32, 6), (34, 9), (36, 6), (39, 18), (41, 12), (43, 4), (44, 10), (46, 3), (48, 10), (50, 4), (52, 7), (54, 6)],
    ("skull", "roll"): [(0, 0), (7, 0), (8, 6), (10, -8), (12, -20), (14, 28), (16, 20), (17, 26), (19, 22), (21, -8), (22, -5), (24, -20), (26, 16), (27, -12), (28, 20), (30, -28), (31, -10), (32, -24), (34, 32), (35, 12), (37, 20), (39, -18), (41, -12), (43, 2), (44, -14), (46, 14), (47, -6), (49, 18), (50, -5), (52, -7), (54, 4)],
    ("skull", "yaw"): [(0, 0), (7, 0), (8, -5), (10, 6), (12, 30), (14, -34), (15, -20), (16, -24), (19, -18), (21, 8), (23, 5), (24, 14), (26, -18), (27, 12), (28, -24), (30, 28), (31, 14), (32, 26), (34, -34), (35, -16), (36, -24), (39, 4), (41, 2), (43, 0), (44, -14), (46, 14), (47, -3), (49, -20), (50, 4), (52, 5), (54, 0)],
    # arms in the world: fore (- = forward and up), out, twist (+ = the elbow folds inward), elbow, wrist
    ("LeftArm", "fore"): [(0, 3), (3, 3), (4, 10), (5, 10), (6, -6), (7, -26), (8, -38), (11, -16), (14, -54), (17, -48), (20, -24), (22, -30), (26, -88), (29, -34), (33, -52), (36, -16), (39, -14), (43, -60), (45, -46), (48, -62), (51, -54), (54, -60)],
    ("LeftArm", "out"): [(0, 8), (3, 8), (5, 10), (6, 13), (7, 21), (8, 25), (11, 34), (14, 28), (20, 36), (26, 32), (29, 26), (33, 34), (36, 38), (39, 40), (43, 28), (48, 25), (54, 26)],
    ("LeftArm", "twist"): [(0, 0), (4, 0), (7, 14), (8, 18), (14, 10), (20, 24), (26, 6), (29, 26), (39, 10), (43, 26), (54, 28)],
    ("LeftArm", "elbow"): [(0, -7), (3, -7), (5, -30), (6, -52), (7, -62), (8, -52), (11, -88), (14, -44), (17, -52), (20, -98), (22, -92), (26, -58), (29, -48), (33, -90), (36, -104), (39, -96), (43, -46), (45, -66), (48, -50), (54, -56)],
    ("LeftArm", "wrist"): [(0, -3), (3, -3), (6, 6), (8, -8), (14, 6), (20, -14), (26, 14), (29, -18), (39, 4), (43, -18), (54, -16)],
    ("RightArm", "fore"): [(0, 2), (3, 2), (4, 9), (5, 11), (6, -2), (7, -20), (8, -32), (10, -18), (13, -70), (16, -76), (19, -30), (22, -46), (25, -20), (28, -42), (31, -14), (34, -72), (36, -64), (39, -18), (42, -50), (45, -40), (47, -56), (50, -44), (54, -52)],
    ("RightArm", "out"): [(0, 8), (3, 8), (5, 10), (6, 13), (7, 21), (8, 25), (10, 30), (13, 34), (19, 26), (22, 32), (25, 38), (31, 38), (34, 28), (39, 40), (42, 28), (54, 26)],
    ("RightArm", "twist"): [(0, 0), (4, 0), (7, 12), (8, 16), (13, 4), (19, 28), (25, 14), (34, 8), (39, 12), (42, 24), (54, 26)],
    ("RightArm", "elbow"): [(0, -9), (3, -9), (5, -34), (6, -56), (7, -68), (8, -58), (10, -80), (13, -70), (16, -62), (19, -42), (22, -74), (25, -102), (28, -66), (31, -100), (34, -46), (36, -56), (39, -98), (42, -52), (45, -70), (47, -50), (54, -60)],
    ("RightArm", "wrist"): [(0, -4), (3, -4), (6, 6), (8, -6), (13, 12), (19, -18), (25, 6), (34, -14), (39, 4), (42, -16), (54, -14)],
    # feet: ahead is where the foot is on the GROUND, measured from where the model stood at the start
    ("LeftFoot", "ahead"): [(0, 0.40), (3, 0.40), (4, 1.10), (6, 4.00), (7, 5.25), (26, 5.25), (28, 5.32), (30, 5.45), (54, 5.45)],
    ("LeftFoot", "up"): [(0, 0), (3, 0), (4, 0.16), (5.5, 0.26), (6.5, 0.10), (7, 0), (26, 0), (28, 0.30), (29, 0.18), (30, 0), (54, 0)],
    ("LeftFoot", "pitch"): [(0, 0), (3, 0), (4, 14), (6, -8), (7, 0), (54, 0)],
    ("LeftFoot", "out"): [(0, 0), (3, 0), (7, 0.08), (26, 0.08), (30, 0.20), (54, 0.20)],
    ("RightFoot", "ahead"): [(0, -0.45), (4, -0.45), (5, 0.40), (6, 1.70), (7, 3.10), (8, 3.25), (37, 3.25), (39, 3.60), (41, 4.60), (43, 5.30), (54, 5.30)],
    ("RightFoot", "up"): [(0, 0), (4, 0), (5.5, 0.08), (7, 0), (37, 0), (39, 0.22), (41, 0.40), (42, 0.22), (43, 0), (54, 0)],
    ("RightFoot", "pitch"): [(0, 0), (2, 0), (4, 26), (6, 34), (8, 28), (36, 25), (39, 30), (41, 8), (43, 0), (54, 0)],
    ("RightFoot", "out"): [(0, 0.05), (4, 0.05), (8, 0.08), (37, 0.08), (43, 0.25), (54, 0.25)],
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
        for _ in range(2):                                                                                    # the second time with the eyes in place
            hips[:3, 3] = side, -val("hips", "down", f), ahead                                                # left, up, front
            self._put(W, B, "LowerTorso", hips)
            self._put(W, B, "UpperTorso", rot(*(val("UpperTorso", a, f) for a in "xyz")))
            skull = rot(z=val("skull", "yaw", f)) @ rot(y=-val("skull", "roll", f)) @ rot(x=val("skull", "pitch", f))
            self._put(W, B, "Neck", rot(x=val("Neck", "x", f), **self.neck(W, B, skull, f)))
            self._face(W, B, "Head", skull)
            eye = sum((W["Head"] @ self.rel[e])[:3, 3] for e in ("LeftEye", "RightEye")) / 2
            side, ahead = side + val("eyes", "x", f) - eye[0], ahead + eye[1] - camera(f)[1] - val("eyes", "gap", f)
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

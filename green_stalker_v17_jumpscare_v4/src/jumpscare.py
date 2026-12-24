"""Green Stalker V17 - Jumpscare V4: its face is in yours, and it does not look away.  One shot.

    python jumpscare.py <file.blend holding the V17 rig> <out.blend>

Opens the rigged game model, adds ONE action ("JumpscareV4") and saves a copy.  Mesh, weights, textures and skeleton are not
touched, and StalkWalk is neither read nor changed.

30 fps, frames 0-51 (1.7 s).  BEATS below names the parts.

THE STARE.  The pupils are tiny and lie deep in the sockets: both can be seen only from a narrow cone in front of the face
(analysis/eye_cone.json).  So the skull is not turned by hand.  "gaze" says from where, measured from the skull itself, the
camera is to look into the face, and the skull is turned to make it so on every frame, wherever the body has got to.  "roll"
cocks the head about the line of sight, which cannot hide an eye.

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

NAME, FPS, T = "JumpscareV4", 30, 51
ARMATURE = "GreenStalkerV17"
LAUNCH, IMPACT = 3, 7
TRAVEL = 4.25
CAM_DIST, CAM_Z = 5.25, 6.1
CAM_PITCH = 2.0, 7.5               # degrees the camera looks up
CAM_FOV = 70.0, 50.0               # its (vertical) field of view: Roblox's default, then closer in
TOE_Y = -0.90
LIMIT = 35, 12, 40, 16            # skull turn, skull tilt, neck turn, neck side lean
BEATS = [(0, "Standing"), (3, "Rush"), (7, "Impact"), (11, "Stare"), (17, "Tick"), (22, "Thrust"), (27, "Glare"), (33, "Tick"), (37, "Final thrust"), (42, "In your face")]

# (frame, value): degrees about the bone's own axes, or studs
K = {
    # where the head is: sideways, and how far the eyes are from the camera (the hips are moved to put them there)
    ("eyes", "x"): [(0, 0), (51, 0)],
    ("eyes", "gap"): [(0, 6.68), (3, 6.68), (4, 6.37), (5, 5.30), (6, 3.70), (7, 1.62), (8, 1.40), (11, 1.73), (17, 1.50), (18, 1.46), (22, 1.58), (24, 1.32), (27, 1.60), (33, 1.66), (37, 1.74), (39, 1.42), (40, 1.27), (43, 1.44), (47, 1.33), (51, 1.21)],
    ("hips", "down"): [(0, 0.22), (3, 0.22), (5, 0.20), (7, 0.24), (9, 0.32), (12, 0.28), (18, 0.36), (22, 0.32), (24, 0.36), (28, 0.26), (36, 0.24), (40, 0.38), (44, 0.30), (51, 0.32)],
    # the trunk: x bends forward, y turns to the creature's left, z leans sideways
    ("LowerTorso", "x"): [(0, 6), (3, 6), (5, 8), (7, 10), (8, 11), (11, 8), (17, 9), (22, 8), (24, 11), (27, 8), (37, 7), (40, 12), (43, 10), (51, 12)],
    ("LowerTorso", "y"): [(0, 0), (7, 2), (12, 0), (22, -1), (24, -3), (28, 0), (37, 1), (40, 2), (51, 1)],
    ("LowerTorso", "z"): [(0, 0), (51, 0)],
    ("UpperTorso", "x"): [(0, 10), (3, 10), (4, 9), (6, 12), (7, 13), (8, 15), (11, 9), (17, 11), (22, 9), (24, 16), (27, 10), (33, 11), (37, 7), (40, 17), (43, 12), (47, 14), (51, 16)],
    ("UpperTorso", "y"): [(0, 0), (3, 0), (7, 4), (8, 4), (11, 0), (16, 0), (18, -3), (22, -2), (24, 5), (27, 1), (32, 0), (34, 3), (37, 2), (40, -3), (44, 0), (51, 0)],
    ("UpperTorso", "z"): [(0, 0), (16, 0), (18, 2), (22, 2), (24, 0), (32, 0), (34, -2), (37, -2), (40, 0), (51, 0)],
    ("Neck", "x"): [(0, 8), (3, 8), (4, 4), (6, 7), (7, 9), (8, 11), (11, 3), (17, 5), (22, 3), (24, 10), (27, 4), (37, 0), (40, 10), (43, 6), (51, 9)],
    ("Jaw", "x"): [(0, 3), (3, 3), (4, 13), (5, 38), (6, 56), (7, 60), (8, 60), (10, 32), (11, 30), (16, 57), (17, 56), (18, 34), (20, 42), (22, 38), (23, 58), (24, 60), (26, 46), (32, 24), (33, 26), (34, 16), (37, 24), (39, 58), (40, 60), (43, 48), (45, 60), (47, 52), (49, 60), (51, 60)],
    # the stare: where the camera is as seen from the skull, degrees above (up) and to the creature's left (side) of straight ahead
    ("gaze", "up"): [(0, 1), (3, 1), (5, -3), (7, -9), (8, -10), (51, -10)],
    ("gaze", "side"): [(0, 1), (3, 1), (7, 6), (51, 6)],
    ("skull", "roll"): [(0, 0), (7, 0), (8, 2), (11, 0), (16, 0), (17, 1), (18, 8), (22, 7), (24, 0), (32, -1), (33, -2), (34, -7), (37, -6), (40, 1), (43, 3), (46, 3), (47, -4), (51, -3)],
    # arms in the world: fore (- = forward and up), out, twist (+ = the elbow folds inward), elbow, wrist
    ("LeftArm", "fore"): [(0, 3), (3, 3), (4, 10), (5, 10), (6, -4), (7, -24), (8, -38), (11, -30), (17, -34), (22, -30), (24, -44), (27, -36), (37, -27), (40, -48), (43, -40), (51, -46)],
    ("LeftArm", "out"): [(0, 8), (3, 8), (5, 10), (6, 14), (7, 22), (8, 25), (11, 27), (22, 27), (24, 23), (27, 26), (37, 29), (40, 22), (51, 22)],
    ("LeftArm", "twist"): [(0, 0), (4, 0), (7, 14), (8, 22), (24, 28), (37, 24), (40, 32), (51, 32)],
    ("LeftArm", "elbow"): [(0, -7), (3, -7), (5, -30), (6, -50), (7, -52), (8, -34), (11, -42), (22, -44), (24, -28), (27, -38), (37, -48), (40, -26), (43, -36), (51, -30)],
    ("LeftArm", "wrist"): [(0, -3), (3, -3), (6, 6), (8, -14), (24, -20), (37, -12), (40, -24), (51, -24)],
    ("RightArm", "fore"): [(0, 2), (3, 2), (4, 9), (5, 11), (6, 0), (7, -18), (8, -30), (9, -34), (12, -25), (18, -29), (22, -25), (25, -39), (28, -31), (37, -22), (41, -42), (44, -34), (51, -40)],
    ("RightArm", "out"): [(0, 8), (3, 8), (5, 10), (6, 14), (7, 22), (8, 25), (11, 27), (22, 28), (25, 24), (28, 27), (37, 30), (41, 23), (51, 23)],
    ("RightArm", "twist"): [(0, 0), (4, 0), (7, 12), (8, 20), (25, 26), (37, 22), (41, 30), (51, 30)],
    ("RightArm", "elbow"): [(0, -9), (3, -9), (5, -34), (6, -54), (7, -58), (8, -42), (9, -36), (12, -46), (22, -48), (25, -32), (28, -43), (37, -52), (41, -30), (44, -40), (51, -34)],
    ("RightArm", "wrist"): [(0, -4), (3, -4), (6, 6), (8, -12), (25, -18), (37, -10), (41, -22), (51, -22)],
    # feet: ahead is where the foot is on the GROUND, measured from where the model stood at the start
    ("LeftFoot", "ahead"): [(0, 0.40), (3, 0.40), (4, 1.10), (6, 4.00), (7, 5.25), (51, 5.25)],
    ("LeftFoot", "up"): [(0, 0), (3, 0), (4, 0.16), (5.5, 0.26), (6.5, 0.10), (7, 0), (51, 0)],
    ("LeftFoot", "pitch"): [(0, 0), (3, 0), (4, 14), (6, -8), (7, 0), (51, 0)],
    ("LeftFoot", "out"): [(0, 0), (3, 0), (7, 0.08), (51, 0.08)],
    ("RightFoot", "ahead"): [(0, -0.45), (4, -0.45), (5, 0.40), (6, 1.70), (7, 3.10), (8, 3.25), (34, 3.25), (36, 3.60), (38, 4.60), (40, 5.30), (51, 5.30)],
    ("RightFoot", "up"): [(0, 0), (4, 0), (5.5, 0.08), (7, 0), (34, 0), (36, 0.22), (38, 0.40), (39, 0.22), (40, 0), (51, 0)],
    ("RightFoot", "pitch"): [(0, 0), (2, 0), (4, 26), (6, 34), (8, 28), (33, 25), (36, 30), (38, 8), (40, 0), (51, 0)],
    ("RightFoot", "out"): [(0, 0.05), (4, 0.05), (8, 0.08), (34, 0.08), (40, 0.25), (51, 0.25)],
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

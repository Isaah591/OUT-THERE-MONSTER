"""Green Stalker V17 - Jumpscare V6: one straight lunge into the player's face.  One shot, not a loop.

    python jumpscare.py <file.blend holding the V17 rig> <out.blend>

Opens the rigged game model, adds ONE action ("JumpscareV6") and saves a copy.  Mesh, weights, textures and skeleton are not
touched, and StalkWalk is neither read nor changed.

30 fps, frames 0-30 (1.0 s).  BEATS below names the parts.

STRAIGHT.  The trunk only bends forward: it never twists or leans sideways.  Both arms go forward together, once, and stay there.
"gap" is the distance of the eyes from the camera; the hips are moved to make it so.  It only ever closes, apart from a few hundredths
of a stud of mechanical judder in the close-up.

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

NAME, FPS, T = "JumpscareV6", 30, 30
ARMATURE = "GreenStalkerV17"
LAUNCH, IMPACT = 4, 7
TRAVEL = 4.25
CAM_DIST, CAM_Z = 5.25, 6.1
CAM_PITCH = 2.0, -1.5               # degrees the camera looks up
CAM_FOV = 70.0, 60.0               # its (vertical) field of view: Roblox's default, then closer in
TOE_Y = -0.90
LIMIT = 35, 12, 40, 16            # skull turn, skull tilt, neck turn, neck side lean
BEATS = [(0, "Still"), (4, "Rush"), (7, "Face attack"), (11, "Close-up")]

# (frame, value): degrees about the bone's own axes, or studs
K = {
    # where the head is: sideways, and how far the eyes are from the camera (the hips are moved to put them there)
    ("eyes", "x"): [(0, 0), (30, 0)],
    ("eyes", "gap"): [(0, 6.68), (4, 6.68), (5, 5.85), (6, 3.70), (7, 1.50), (8, 1.18), (9, 1.03), (10, 0.99), (11, 1.08), (12, 1.04), (13, 1.07), (14, 1.02), (15, 1.05), (16, 1.01), (18, 1.03), (19, 1.00), (20, 1.02), (21, 0.98), (22, 1.03), (24, 1.00), (25, 1.03), (26, 0.985), (27, 1.00), (28, 0.975), (29, 0.99), (30, 0.965)],
    ("hips", "down"): [(0, 0.22), (4, 0.22), (6, 0.26), (7, 0.32), (10, 0.46), (30, 0.48)],
    # the trunk: x bends forward, y turns to the creature's left, z leans sideways
    ("LowerTorso", "x"): [(0, 6), (4, 6), (5, 10), (6, 13), (7, 13), (10, 13), (30, 13)],
    ("LowerTorso", "y"): [(0, 0), (30, 0)],
    ("LowerTorso", "z"): [(0, 0), (30, 0)],
    ("UpperTorso", "x"): [(0, 10), (4, 10), (5, 13), (6, 15), (7, 13), (8, 15), (10, 18), (11, 16), (12, 17), (13, 16.4), (14, 17.6), (15, 16.8), (16, 17.4), (20, 17.4), (21, 18.4), (22, 17), (24, 17.4), (25, 16.8), (26, 18), (28, 18), (30, 18.2)],
    ("UpperTorso", "y"): [(0, 0), (30, 0)],
    ("UpperTorso", "z"): [(0, 0), (30, 0)],
    ("Neck", "x"): [(0, 8), (4, 8), (5, 4), (6, -1), (7, -5), (8, -3), (10, 1), (11, -1), (30, 0)],
    ("Jaw", "x"): [(0, 3), (4, 3), (5, 14), (6, 28), (7, 42), (8, 53), (9, 60), (11, 60), (12, 50), (13, 60), (14, 47), (15, 60), (16, 60), (18, 56), (19, 60), (20, 58), (21, 44), (22, 60), (24, 57), (25, 51), (26, 60), (27, 54), (28, 60), (29, 57), (30, 60)],
    # the face: where the camera is as seen from the skull, degrees above (up) and to the creature's left (side) of straight ahead
    ("gaze", "up"): [(0, 1), (4, 1), (6, -8), (7, -15), (8, -14), (10, -11), (11, -13), (12, -11), (13, -12.5), (14, -10.5), (15, -12.5), (16, -12), (18, -11), (19, -12.2), (20, -12), (21, -9.5), (22, -12.5), (24, -12), (25, -10.5), (26, -12.5), (28, -11.5), (30, -12)],
    ("gaze", "side"): [(0, 1), (4, 1), (7, 6), (30, 6)],
    ("skull", "roll"): [(0, 0), (10, 0), (11, 1), (12, -0.6), (14, 0.8), (15, 0), (20, 0), (21, -1.2), (22, 0.8), (24, 0.5), (25, -0.8), (26, 0.4), (30, 0)],
    # arms in the world: fore (- = forward and up), out, twist (+ = the elbow folds inward), elbow, wrist
    ("LeftArm", "fore"): [(0, 3), (4, 3), (5, -14), (6, -38), (7, -48), (8, -51), (10, -54), (30, -55)],
    ("LeftArm", "out"): [(0, 8), (4, 8), (5, 9), (6, 12), (7, 21), (8, 25), (10, 26), (30, 26)],
    ("LeftArm", "twist"): [(0, 0), (4, 0), (6, 12), (8, 20), (10, 24), (30, 26)],
    ("LeftArm", "elbow"): [(0, -7), (4, -7), (5, -34), (6, -40), (7, -28), (10, -24), (12, -28), (14, -26), (16, -28), (20, -28), (21, -25), (22, -30), (26, -28), (30, -29)],
    ("LeftArm", "wrist"): [(0, -3), (4, -3), (6, -6), (8, -18), (10, -22), (30, -24)],
    ("RightArm", "fore"): [(0, 2), (4, 2), (5, -13), (6, -37), (7, -47), (8, -50), (10, -53), (30, -54)],
    ("RightArm", "out"): [(0, 8), (4, 8), (5, 9), (6, 12), (7, 21), (8, 25), (10, 26), (30, 26)],
    ("RightArm", "twist"): [(0, 0), (4, 0), (6, 12), (8, 20), (10, 24), (30, 26)],
    ("RightArm", "elbow"): [(0, -9), (4, -9), (5, -36), (6, -42), (7, -30), (10, -25), (12, -29), (14, -27), (16, -29), (20, -29), (21, -26), (22, -31), (26, -29), (30, -30)],
    ("RightArm", "wrist"): [(0, -4), (4, -4), (6, -6), (8, -18), (10, -22), (30, -24)],
    # feet: ahead is where the foot is on the GROUND, measured from where the model stood at the start
    ("LeftFoot", "ahead"): [(0, 0.40), (4, 0.40), (5, 1.60), (6, 3.70), (7, 5.40), (30, 5.40)],
    ("LeftFoot", "up"): [(0, 0), (4, 0), (5, 0.22), (6, 0.22), (7, 0), (30, 0)],
    ("LeftFoot", "pitch"): [(0, 0), (4, 0), (5, 14), (6, -8), (7, 0), (30, 0)],
    ("LeftFoot", "out"): [(0, 0), (4, 0), (7, 0.08), (30, 0.08)],
    ("RightFoot", "ahead"): [(0, -0.45), (4, -0.45), (5, -0.20), (6, 1.50), (7, 3.30), (8, 3.70), (30, 3.70)],
    ("RightFoot", "up"): [(0, 0), (5, 0), (6, 0.08), (7, 0), (30, 0)],
    ("RightFoot", "pitch"): [(0, 0), (3, 0), (5, 28), (6, 32), (8, 30), (30, 30)],
    ("RightFoot", "out"): [(0, 0.05), (5, 0.05), (8, 0.08), (30, 0.08)],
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

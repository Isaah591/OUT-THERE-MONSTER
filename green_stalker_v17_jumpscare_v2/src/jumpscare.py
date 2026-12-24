"""Green Stalker V17 - Jumpscare V2: it stands there, and then its face is in the player's face.  One shot.

    python jumpscare.py <file.blend holding the V17 rig> <out.blend>

Opens the rigged game model, adds ONE action ("JumpscareV2") and saves a copy.  Mesh, weights, textures and skeleton are not
touched, and StalkWalk is neither read nor changed.

30 fps, frames 0-27 (0.9 s):

     0 -  3   STAND    the upright stalking posture, no preparation
     3 -  7   RUSH     the whole model is thrown at the camera, upright and level; the head thrusts out, the jaw is open before it lands
     7 - 12   IMPACT   it stops dead: skull, jaw and shoulders rattle with the blow
    12 - 27   IN THE FACE   it drives in closer still and ends there, jaw at its widest

The game carries the MODEL forward: TRAVEL studs between LAUNCH and IMPACT, share (t)^2 (TweenService: Quad, In).  Everything
here is posed against that.  CAM is where the player's camera is: CAM_DIST studs in front of the model once it has landed,
CAM_Z above the ground.  knock() is the blow to the camera, also done by the game.
"""
import math, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator        # before bpy
import bpy
from mathutils import Matrix, Quaternion, Vector

NAME, FPS, T = "JumpscareV2", 30, 27
ARMATURE = "GreenStalkerV17"
LAUNCH, IMPACT = 3, 7
TRAVEL = 4.25
CAM_DIST, CAM_Z = 4.75, 5.9
CAM_PITCH = 0.0, 12.0              # degrees the camera looks up: before the rush, after the impact (it follows the travel)
TOE_Y = -0.90

# (frame, value): degrees about the bone's own axes, or studs
K = {
    ("eyes", "x"): [(0, 0), (9, 0), (15, -0.06), (27, -0.07)],          # the hips are moved sideways to put them here
    ("hips", "ahead"): [(0, 0.22), (3, 0.22), (5, 0.45), (7, 0.66), (8, 0.76), (10, 0.73), (13, 0.82), (27, 0.92)],
    ("hips", "down"): [(0, 0.22), (3, 0.22), (5, 0.20), (7, 0.24), (9, 0.30), (12, 0.25), (27, 0.30)],
    ("LowerTorso", "x"): [(0, 6), (3, 6), (5, 8), (7, 10), (8, 11), (10, 9.5), (13, 10), (27, 10.5)],
    ("LowerTorso", "y"): [(0, 0), (3, 0), (7, 3), (27, 2)],
    ("UpperTorso", "x"): [(0, 10), (3, 10), (4, 9), (6, 12), (7, 14), (8, 15), (10, 13), (13, 13.5), (27, 14)],
    ("UpperTorso", "y"): [(0, 0), (3, 0), (7, 5), (8, 6), (10, -2), (12, 3), (14, 1), (27, 2)],
    ("Neck", "x"): [(0, 8), (3, 8), (4, 4), (6, 9), (7, 14), (8, 16), (10, 12), (13, 14), (27, 14)],
    ("Jaw", "x"): [(0, 3), (3, 3), (4, 13), (5, 38), (6, 56), (7, 60), (8, 60), (9, 49), (10, 58), (12, 53), (14, 59), (27, 60)],
    # the skull in the world
    ("skull", "pitch"): [(0, 8), (3, 8), (5, 0), (6, 0), (7, 6), (8, 11), (10, 7), (13, 11), (20, 11), (27, 10)],
    ("skull", "roll"): [(0, 0), (6, 0), (7, 0), (8, 6), (9, -4), (10, 5), (11, -2), (12, 4), (14, 3), (27, 6)],
    ("skull", "yaw"): [(0, 0), (7, 0), (8, -4), (9, 3), (10, -2.5), (11, 1.5), (12, 0), (27, 0)],
    # arms in the world: fore (- = forward and up), out, twist (+ = the elbow folds inward), elbow, wrist
    ("LeftArm", "fore"): [(0, 3), (3, 3), (4, 10), (5, 10), (6, -6), (7, -26), (8, -38), (10, -28), (13, -33), (27, -35)],
    ("LeftArm", "out"): [(0, 8), (3, 8), (5, 10), (6, 13), (7, 21), (8, 25), (27, 25)],
    ("LeftArm", "twist"): [(0, 0), (4, 0), (7, 14), (8, 18), (27, 20)],
    ("LeftArm", "elbow"): [(0, -7), (3, -7), (5, -30), (6, -52), (7, -62), (8, -52), (10, -62), (27, -66)],
    ("LeftArm", "wrist"): [(0, -3), (3, -3), (6, 6), (8, -8), (27, -10)],
    ("RightArm", "fore"): [(0, 2), (3, 2), (4, 9), (5, 11), (6, -2), (7, -20), (8, -32), (10, -22), (13, -27), (27, -29)],
    ("RightArm", "out"): [(0, 8), (3, 8), (5, 10), (6, 13), (7, 21), (8, 25), (27, 25)],
    ("RightArm", "twist"): [(0, 0), (4, 0), (7, 12), (8, 16), (27, 18)],
    ("RightArm", "elbow"): [(0, -9), (3, -9), (5, -34), (6, -56), (7, -68), (8, -58), (10, -68), (27, -72)],
    ("RightArm", "wrist"): [(0, -4), (3, -4), (6, 6), (8, -6), (27, -8)],
    # feet: ahead is where the foot is on the GROUND, measured from where the model stood at the start
    ("LeftFoot", "ahead"): [(0, 0.40), (3, 0.40), (4, 1.10), (6, 4.00), (7, 5.25), (27, 5.25)],
    ("LeftFoot", "up"): [(0, 0), (3, 0), (4, 0.16), (5.5, 0.26), (6.5, 0.10), (7, 0), (27, 0)],
    ("LeftFoot", "pitch"): [(0, 0), (3, 0), (4, 14), (6, -8), (7, 0), (27, 0)],
    ("LeftFoot", "out"): [(0, 0), (3, 0), (7, 0.08), (27, 0.08)],
    ("RightFoot", "ahead"): [(0, -0.45), (4, -0.45), (5, 0.40), (6, 1.70), (7, 3.10), (8, 3.25), (27, 3.25)],
    ("RightFoot", "up"): [(0, 0), (4, 0), (5.5, 0.08), (7, 0), (27, 0)],
    ("RightFoot", "pitch"): [(0, 0), (2, 0), (4, 26), (6, 34), (8, 28), (27, 25)],
    ("RightFoot", "out"): [(0, 0.05), (4, 0.05), (8, 0.08), (27, 0.08)],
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


def knock(f):
    """The blow to the player's camera: degrees (up, roll), dying away in about a third of a second."""
    t = (f - IMPACT) / FPS
    if t < 0:
        return 0.0, 0.0
    e = math.exp(-t / 0.09)
    return 5.0 * e * math.cos(2 * math.pi * 8 * t), 3.0 * e * math.sin(2 * math.pi * 8 * t)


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
            self._face(W, B, "Head", rot(z=val("skull", "yaw", f)) @ rot(y=-val("skull", "roll", f)) @ rot(x=val("skull", "pitch", f)))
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
    for f in list(range(0, 13)) + [16, 20, T]:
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

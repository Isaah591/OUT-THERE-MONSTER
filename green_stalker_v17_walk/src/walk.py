"""Green Stalker V17 - StalkWalk: a slow, heavy, stiff walk toward the player.  In place, and it loops.

    python walk.py <green_stalker_v17_final_game.blend> <out.blend>

Opens the rigged game model, adds ONE action ("StalkWalk") and saves a copy.  Mesh, weights, textures, skeleton and the
existing clips are not touched.

30 fps, frames 0-96 (3.2 s, frame 96 = frame 0), two steps.  The game moves the model forward at SPEED = 1 stud per second
(3.2 studs per loop); at exactly that speed the planted foot stands still on the ground.

Time inside the cycle is s, in frames; s = 0 is the left foot leaving the ground.

    s  0 - 34   LEFT foot: up, a short hang, forward, down flat      weight on the right leg
    s 34 - 48   both feet down: the body drops onto the step, settles, and heaves over to the left leg
    s 48 - 84   RIGHT foot: the same, a little lower and slower      weight on the left leg
    s 84 - 96   both feet down

What makes it unlike a person: the foot goes up before it goes forward and hangs there; the body stalls while it waits and
lurches as the foot comes down; the swinging side's hip is hitched up; the chest turns WITH the leading leg, late, instead of
against it; the two steps are not the same length in time; the arms are not swung, they are dragged (each is a damped
pendulum solved from the shoulder's own motion); the skull stays on the player through all of it.
"""
import math, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator        # before bpy
import bpy
from mathutils import Matrix, Quaternion, Vector

NAME, FPS, T = "StalkWalk", 30, 96
ARMATURE = "GreenStalkerV17"
STUD = 0.28
STRIDE = 3.2                       # studs per loop
SPEED = STRIDE / (T / FPS)         # studs per second: 1.0
V = STRIDE / T                     # studs per frame
S0 = 16                            # frame 0 of the clip: mid-swing, feet side by side, so it blends in from standing

OFF = {"Left": 0, "Right": 48}     # each foot leaves the ground ...
DOWN = {"Left": 34, "Right": 84}   # ... and lands
HEIGHT = {"Left": 0.80, "Right": 0.66}         # clearance under the sole at the top of the step (studs)
PEEL = {"Left": 17.0, "Right": 14.0}           # heel up on the toe edge as the foot leaves (degrees)
PEEL_FRAMES = 11
WIDE = {"Left": 0.04, "Right": 0.08}           # the swinging foot arcs outward (studs)
TOE_Y = -0.90                      # the toe edge the foot peels on

# swing, by share of its time: (share, value)
FORWARD = [(0, 0), (0.16, 0.03), (0.44, 0.44), (0.60, 0.56), (0.86, 0.975), (1, 1)]
UP = [(0, 0), (0.07, 0.06), (0.22, 0.50), (0.40, 0.97), (0.52, 1.0), (0.66, 0.88), (0.82, 0.40), (0.93, 0.09), (1, 0)]
TOE = [(0, 1), (0.08, 0.97), (0.30, 0.55), (0.55, -0.40), (0.74, -0.34), (0.94, 0), (1, 0)]       # x PEEL

# the body, by s: degrees about the bone's own axes, or studs
K = {
    ("hips", "side"): [(0, -0.27), (16, -0.33), (30, -0.27), (41, 0.02), (50, 0.27), (66, 0.32), (80, 0.26), (90, -0.02)],
    ("hips", "ahead"): [(9, -0.18), (38, 0.18), (57, -0.18), (88, 0.18)],
    ("hips", "down"): [(0, 0.21), (15, 0.13), (25, 0.16), (34, 0.29), (40, 0.36), (48, 0.25), (54, 0.20), (65, 0.13), (75, 0.16), (84, 0.28), (90, 0.35)],
    ("LowerTorso", "x"): [(14, 5.0), (31, 5.0), (40, 7.0), (50, 5.4), (64, 5.0), (81, 5.0), (90, 7.0)],
    ("LowerTorso", "y"): [(8, 2.0), (34, -6.5), (52, -4.0), (84, 6.0), (92, 5.5)],
    ("LowerTorso", "z"): [(0, 3.6), (15, 4.6), (30, 3.4), (41, 0), (50, -3.2), (66, -4.2), (80, -3.0), (90, 0.4)],
    ("UpperTorso", "x"): [(12, 9.0), (32, 9.0), (43, 11.8), (52, 10.0), (62, 9.0), (82, 9.0), (93, 11.6)],
    ("UpperTorso", "y"): [(14, 1.0), (40, -4.6), (58, -2.5), (90, 4.6)],
    ("UpperTorso", "z"): [(4, -2.0), (20, -2.8), (36, -1.6), (47, 0.8), (56, 2.0), (71, 2.6), (86, 1.4)],
    ("Neck", "x"): [(16, 8.0), (34, 7.6), (46, 9.2), (60, 8.0), (84, 7.6), (95, 9.2)],
    ("Jaw", "x"): [(30, 2.0), (34, 2.0), (41, 6.0), (52, 2.6), (84, 2.0), (91, 5.4)],
    # the skull in the world: it settles to one side, stays, and after the next step settles to the other
    ("skull", "pitch"): [(20, 5.0), (34, 5.0), (42, 6.5), (54, 5.0), (84, 5.0), (92, 6.5)],
    ("skull", "roll"): [(4, -3.4), (34, -3.0), (52, 3.0), (84, 3.4)],
}
AHEAD0 = 0.24                      # the hips ride this far in front of the feet's middle (studs)
ARM_HANG = {"Left": (4.0, 8.0), "Right": (2.0, 8.0)}         # how the arms hang: degrees (+ = back, out)
ELBOW, WRIST = {"Left": -6.0, "Right": -8.0}, {"Left": -3.0, "Right": -4.0}

ARMS = [s + b for s in ("Left", "Right") for b in ("UpperArm", "LowerArm", "Hand")]
LEGS = {s: [s + b for b in ("UpperLeg", "LowerLeg", "Foot")] for s in ("Left", "Right")}
BONES = ["LowerTorso", "UpperTorso", "Neck", "Head", "Jaw", "LeftEye", "RightEye"] + ARMS + LEGS["Left"] + LEGS["Right"]


def loop(keys):
    f, v = np.array(keys, float).T
    c = PchipInterpolator(np.concatenate([f + k * T for k in (-2, -1, 0, 1, 2)]), np.tile(v, 5))
    return lambda s: float(c(s % T))


def once(keys):
    f, v = zip(*keys)
    return PchipInterpolator(f, v)


CURVE = {k: loop(v) for k, v in K.items()}
Q_FORWARD, Q_UP, Q_TOE = once(FORWARD), once(UP), once(TOE)


def val(b, c, s):
    return CURVE[(b, c)](s) if (b, c) in CURVE else 0.0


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


def pendulum(drive, w0, zeta):
    """Steady-state answer of a damped pendulum to a periodic drive (both sampled on the loop's frames)."""
    k = 2 * math.pi * np.fft.rfftfreq(T, 1 / FPS)
    return np.fft.irfft(np.fft.rfft(drive) / (w0 ** 2 - k ** 2 + 2j * zeta * w0 * k), T)


class Walk:
    """Poses in armature space: world(bone) = world(parent) @ rest offset @ basis.  The model stands at the origin, facing -y;
    the ground slides back (+y) under it at V studs per frame."""

    def __init__(self, ao, objs=None):
        self.rest = {b.name: np.array(b.matrix_local, float) for b in ao.data.bones}
        self.parent = {b.name: b.parent.name if b.parent else None for b in ao.data.bones}
        self.rel = {n: (np.linalg.inv(self.rest[p]) @ self.rest[n] if p else self.rest[n]) for n, p in self.parent.items()}
        self.guess = {"Left": np.array([0, 0, 20.0]), "Right": np.array([0, 0, 20.0])}
        self.sole = {}
        for s in ("Left", "Right"):
            o = bpy.data.objects[f"{ARMATURE}_{s}Leg"]
            g = o.vertex_groups[s + "Foot"].index
            self.sole[s] = np.array([(*v.co, 1.0) for v in o.data.vertices if v.groups[0].group == g and v.co.z < 0.5])
        self.swing = None
        self._arms()

    # ---------------------------------------------------------------- feet
    def foot(self, side, s):
        """World matrix of the foot's motion from rest."""
        u = (s - OFF[side]) % T
        n = DOWN[side] - OFF[side]
        half = V * (T - n) / 2                              # planted from +half (ahead) to -half (behind)
        if u < n:
            q = u / n
            ahead, up = -half + STRIDE * float(Q_FORWARD(q)) - V * u, HEIGHT[side] * float(Q_UP(q))
            pitch, out = PEEL[side] * float(Q_TOE(q)), WIDE[side] * math.sin(math.pi * q) ** 2
        else:
            ahead, up, out = half - V * (u - n), 0.0, 0.0
            p = max(0.0, (u - (T - PEEL_FRAMES)) / PEEL_FRAMES)
            pitch = PEEL[side] * p * p * (3 - 2 * p) if p < 1 else PEEL[side]
        toe = move(0, TOE_Y, 0) @ rot(x=pitch) @ move(0, -TOE_Y, 0)
        low = (self.sole[side] @ toe.T)[:, 2].min()         # the sole's lowest point, held exactly at the wanted height
        return move((out if side == "Left" else -out), -ahead, up - low) @ toe

    def leg(self, side, W, target):
        """Hip swing (x, z) and knee bend that put the ankle on the target; the foot keeps the target's orientation."""
        up, lo, ft = LEGS[side]

        def ankle(q):
            a = W["LowerTorso"] @ self.rel[up] @ rot(x=q[0], z=q[1])
            b = a @ self.rel[lo] @ rot(x=q[2])
            return a, b, (b @ self.rel[ft])[:3, 3]
        q = self.guess[side].copy()
        for _ in range(60):
            e = target[:3, 3] - ankle(q)[2]
            if np.linalg.norm(e) < 1e-9:
                break
            J = np.stack([(ankle(q + d)[2] - ankle(q - d)[2]) / 0.02 for d in np.eye(3) * 0.01], axis=1)
            q = q + np.clip(np.linalg.lstsq(J, e, rcond=None)[0], -8, 8)
        else:
            raise RuntimeError(f"{side} leg cannot reach (short by {np.linalg.norm(e):.3f} studs)")
        if q[2] < 0:
            raise RuntimeError(f"{side} knee bends backward")
        self.guess[side] = q
        W[up], W[lo], _ = ankle(q)
        B = {up: rot(x=q[0], z=q[1]), lo: rot(x=q[2])}
        B[ft] = np.linalg.inv(W[lo] @ self.rel[ft]) @ target
        B[ft][:3, 3] = 0
        W[ft] = target
        return B

    # ---------------------------------------------------------------- body
    def trunk(self, s):
        W, B = {"Root": self.rest["Root"]}, {}
        hips = rot(*(val("LowerTorso", a, s) for a in "xyz"))
        hips[:3, 3] = (val("hips", "side", s), -val("hips", "down", s), AHEAD0 + val("hips", "ahead", s))    # left, up, front
        self._put(W, B, "LowerTorso", hips)
        for b in ("UpperTorso", "Neck"):
            self._put(W, B, b, rot(*(val(b, a, s) for a in "xyz")))
        return W, B

    def _put(self, W, B, b, M):
        B[b], W[b] = M, W[self.parent[b]] @ self.rel[b] @ M

    def _face(self, W, B, b, M):
        """Turn bone b so that in the world it is its rest orientation turned by M."""
        A = np.eye(4)
        A[:3, :3] = np.linalg.inv((W[self.parent[b]] @ self.rel[b])[:3, :3]) @ M[:3, :3] @ self.rest[b][:3, :3]
        self._put(W, B, b, A)

    def _arms(self):
        """Each arm hangs from its shoulder as a heavy damped pendulum; the forearm drags after it and the hand after that."""
        P = {s: np.array([(self.trunk(f)[0]["UpperTorso"] @ self.rel[s + "UpperArm"])[:3, 3] for f in range(T)]) * STUD for s in ("Left", "Right")}
        k = 2 * math.pi * np.fft.rfftfreq(T, 1 / FPS)
        k[12:] = 0                                          # nothing faster than 3.75 Hz
        L, w = 0.77, 3.57                                   # metres to the arm's centre of swing; sqrt(g / L)
        self.swing = {}
        for s, p in P.items():
            acc = lambda c: np.fft.irfft(np.fft.rfft(p[:, c]) * -(k ** 2), T)
            fore = pendulum(np.degrees(-acc(1) / L), w, 0.42)        # + = hand behind the shoulder
            side = pendulum(np.degrees(-acc(0) / L), w, 0.55)        # + = hand toward its left
            lag = lambda a, w0, z: pendulum(a * w0 ** 2, w0, z)
            f2, s2 = lag(fore, 5.5, 0.55), lag(side, 6.5, 0.7)
            f3 = lag(f2, 7.0, 0.6)
            self.swing[s] = dict(fore=fore, side=side, elbow=f2 - fore, elbow_side=s2 - side, wrist=f3 - f2)

    def frame(self, f):
        s = (f + S0) % T
        W, B = self.trunk(s)
        self._face(W, B, "Head", rot(y=-val("skull", "roll", s)) @ rot(x=val("skull", "pitch", s)))
        self._put(W, B, "Jaw", rot(x=val("Jaw", "x", s)))
        for e in ("LeftEye", "RightEye"):
            self._face(W, B, e, np.eye(4))
        yaw = val("LowerTorso", "y", s) + val("UpperTorso", "y", s)
        for side in ("Left", "Right"):
            a, o = self.swing[side], 1 if side == "Left" else -1
            i = int(s)
            hang, out = ARM_HANG[side]
            self._face(W, B, side + "UpperArm", rot(z=0.8 * yaw) @ rot(y=-(o * out + a["side"][i])) @ rot(x=hang + a["fore"][i]))
            self._put(W, B, side + "LowerArm", rot(x=min(ELBOW[side] + a["elbow"][i], 0.0), z=-a["elbow_side"][i]))
            self._put(W, B, side + "Hand", rot(x=WRIST[side] + a["wrist"][i]))
        for side in ("Left", "Right"):
            B.update(self.leg(side, W, self.foot(side, s) @ self.rest[side + "Foot"]))
        return B, W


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
    G, prev = Walk(ao), {}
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
    act.use_cyclic = True
    return G


def report(G):
    leg = {s: sum(np.linalg.norm(G.rest[a][:3, 3] - G.rest[b][:3, 3]) for a, b in zip(LEGS[s], LEGS[s][1:])) for s in LEGS}
    for s in range(0, T, 6):
        B, W = G.frame(s - S0)
        head = W["Head"][:3, 3] - G.rest["Head"][:3, 3]
        r = {k: np.linalg.norm(W[LEGS[k][0]][:3, 3] - W[LEGS[k][2]][:3, 3]) / leg[k] for k in LEGS}
        e = {k: (W[LEGS[k][2]] - G.rest[LEGS[k][2]])[:3, 3] for k in LEGS}
        a = G.swing
        print(f"[walk] s{s:02d}  head x{head[0]:+.2f} ahead{-head[1]:+.2f} z{head[2]:+.2f} | L ahead{-e['Left'][1]:+.2f} up{e['Left'][2]:.2f} knee{G.guess['Left'][2]:5.1f} "
              f"| R ahead{-e['Right'][1]:+.2f} up{e['Right'][2]:.2f} knee{G.guess['Right'][2]:5.1f} | reach {r['Left']:.2f} {r['Right']:.2f} "
              f"| arms fore {a['Left']['fore'][s]:+.1f} {a['Right']['fore'][s]:+.1f} side {a['Left']['side'][s]:+.1f} elbow {a['Left']['elbow'][s]:+.1f}")


def main(src, dst):
    bpy.ops.wm.open_mainfile(filepath=src)
    sc, ao = bpy.context.scene, bpy.data.objects[ARMATURE]
    G = make_action(ao)
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    sc.frame_start, sc.frame_end = 0, T
    sc.frame_set(0)
    for i in bpy.data.images:                       # one self-contained file
        if i.source == "FILE" and not i.packed_file:
            i.pack()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst), compress=True)
    report(G)


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a.endswith(".blend")][:2])

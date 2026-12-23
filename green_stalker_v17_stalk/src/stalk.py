"""Green Stalker V17 - Stalk: caught in the flashlight, it does not react; it creeps toward the player.

    python stalk.py <green_stalker_v17_final_game.blend> <out.blend>

Opens the rigged game model, adds ONE action ("Stalk") and saves a copy.  Mesh, weights, textures, skeleton and the
existing clips are not touched.

One shot, 30 fps, frames 0-60 (2.0 s).  Frame 0 is the rest pose exactly; the last frame is a held, forward-leaning pose.
Every movement is a sum of glides that start and stop with no speed and no jolt, so nothing snaps, hits or shakes.

  * The head leads and is solved, not keyed: whatever the body does under it, the skull keeps its face on the player,
    sinking and cocking very slowly to one side.  The pupils never leave the player.
  * The body follows it in order: neck, chest, one shoulder, hips.
  * The weight sinks onto the planted left foot while the right foot is dragged forward once, flat, barely off the ground.
    The same-side shoulder comes with it (a person's would be the opposite one).
"""
import math, os, sys
import numpy as np
import bpy
from mathutils import Matrix, Quaternion, Vector

NAME, FPS, LAST = "Stalk", 30, 60
ARMATURE = "GreenStalkerV17"

# channel: [(amount, first frame, last frame), ...]; degrees about the bone's own axes, or studs (1 stud = 0.28 m)
R = {
    # the reach of the head: the neck first, then the chest, then the pelvis
    ("Neck", "x"): [(13.0, 0, 46)],
    ("UpperTorso", "x"): [(11.0, 0, 54)],
    ("LowerTorso", "x"): [(5.0, 4, 58)],
    # the right shoulder comes through with the right foot
    ("UpperTorso", "y"): [(5.0, 8, 54)],
    ("UpperTorso", "z"): [(3.4, 2, 29), (-2.4, 28, 58)],          # leans back over the hips: the head stays on its line
    # the pelvis itself (studs): over the planted foot, down and forward, then onto both feet
    ("hips", "side"): [(0.16, 2, 28), (-0.12, 28, 58)],
    ("hips", "down"): [(0.17, 2, 44)],
    ("hips", "forward"): [(0.60, 4, 58)],
    # the dragged foot (studs, degrees)
    ("foot", "forward"): [(0.90, 14, 52)],
    ("foot", "lift"): [(0.09, 10, 23), (-0.09, 40, 54)],
    ("foot", "toe"): [(4.0, 12, 26), (-4.0, 34, 51)],
    # the skull, in the world: + pitch = face down, + roll = tilted to its right
    ("skull", "pitch"): [(4.0, 6, 56)],
    ("skull", "roll"): [(-6.0, 18, 59)],
    ("Jaw", "x"): [(3.0, 14, 58)],
    # the arms hang like dead weight (they swing to stay under the shoulders, late), then drift a little ahead of the body
    ("LeftUpperArm", "x"): [(-16.0, 10, 59)],
    ("LeftUpperArm", "z"): [(-3.0, 8, 44)],
    ("LeftLowerArm", "x"): [(-6.0, 16, 59)],
    ("LeftHand", "x"): [(-4.0, 22, 59)],
    ("RightUpperArm", "x"): [(-16.0, 8, 54), (-2.0, 20, 59)],
    ("RightUpperArm", "z"): [(4.0, 8, 44)],
    ("RightLowerArm", "x"): [(-8.0, 14, 59)],
    ("RightHand", "x"): [(-4.0, 20, 59)],
}
ARMS = [s + b for s in ("Left", "Right") for b in ("UpperArm", "LowerArm", "Hand")]
LEGS = {s: [s + b for b in ("UpperLeg", "LowerLeg", "Foot")] for s in ("Left", "Right")}
BONES = ["LowerTorso", "UpperTorso", "Neck", "Head", "Jaw", "LeftEye", "RightEye"] + ARMS + LEGS["Left"] + LEGS["Right"]


def _glide(ease_in=0.30, ease_out=0.42, n=4000):
    """0 to 1 at an even, creeping pace: speed eases up smoothly, holds, and eases away more slowly than it came."""
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    u = np.linspace(0, 1, n + 1)
    v = sm(u / ease_in) * sm((1 - u) / ease_out)
    c = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)])
    return u, c / c[-1]


_U, _S = _glide()


def ramp(f, a, b):
    return float(np.interp((f - a) / (b - a), _U, _S))


def val(k, f):
    return sum(amt * ramp(f, a, b) for amt, a, b in R.get(k, ()))


def rot(x=0.0, y=0.0, z=0.0):
    x, y, z = (math.radians(v) for v in (x, y, z))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    M = np.eye(4)
    M[:3, :3] = (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
                 @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))
    return M


class Solver:
    """Poses in armature space: world(bone) = world(parent) @ rest offset @ basis."""

    def __init__(self, ao):
        self.rest = {b.name: np.array(b.matrix_local, float) for b in ao.data.bones}
        self.parent = {b.name: b.parent.name if b.parent else None for b in ao.data.bones}
        self.rel = {n: (np.linalg.inv(self.rest[p]) @ self.rest[n] if p else self.rest[n]) for n, p in self.parent.items()}
        self.guess = {"Left": np.zeros(3), "Right": np.zeros(3)}

    def leg(self, side, W, target):
        """Hip swing (x, z) and knee bend that put the ankle on the target; the foot keeps the target's orientation."""
        up, lo, ft = LEGS[side]

        def ankle(q):
            a = W["LowerTorso"] @ self.rel[up] @ rot(x=q[0], z=q[1])
            b = a @ self.rel[lo] @ rot(x=q[2])
            return a, b, (b @ self.rel[ft])[:3, 3]
        q = self.guess[side].copy()
        for _ in range(30):
            e = target[:3, 3] - ankle(q)[2]
            if np.linalg.norm(e) < 1e-9:
                break
            J = np.stack([(ankle(q + d)[2] - ankle(q - d)[2]) / 0.02 for d in np.eye(3) * 0.01], axis=1)
            q = q + np.clip(np.linalg.solve(J, e), -8, 8)
        else:
            raise RuntimeError(f"{side} leg cannot reach")
        self.guess[side] = q
        W[up], W[lo], _ = ankle(q)
        B = {up: rot(x=q[0], z=q[1]), lo: rot(x=q[2])}
        B[ft] = np.linalg.inv(W[lo] @ self.rel[ft]) @ target
        B[ft][:3, 3] = 0
        return B

    def frame(self, f):
        v = lambda b, c: val((b, c), f)
        W, B = {"Root": self.rest["Root"]}, {}

        def put(b, M):
            B[b], W[b] = M, W[self.parent[b]] @ self.rel[b] @ M
        hips = rot(*(v("LowerTorso", a) for a in "xyz"))
        hips[:3, 3] = (v("hips", "side"), -v("hips", "down"), v("hips", "forward"))      # the bone's own axes: left, up, front
        put("LowerTorso", hips)
        for b in ["UpperTorso", "Neck"]:
            put(b, rot(*(v(b, a) for a in "xyz")))

        def face(b, M):                                  # turn bone b so that it is its rest orientation turned by M, in the world
            A = np.linalg.inv((W[self.parent[b]] @ self.rel[b])[:3, :3]) @ M[:3, :3] @ self.rest[b][:3, :3]
            out = np.eye(4)
            out[:3, :3] = A
            put(b, out)
        face("Head", rot(y=-v("skull", "roll")) @ rot(x=v("skull", "pitch")))
        put("Jaw", rot(x=v("Jaw", "x")))
        for e in ("LeftEye", "RightEye"):
            face(e, np.eye(4))
        for b in ARMS:
            put(b, rot(*(v(b, a) for a in "xyz")))
        B.update(self.leg("Left", W, self.rest["LeftFoot"]))
        t = rot(x=v("foot", "toe")) @ self.rest["RightFoot"]
        t[:3, 3] = self.rest["RightFoot"][:3, 3] + (0, -v("foot", "forward"), v("foot", "lift"))
        B.update(self.leg("Right", W, t))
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
    S, prev = Solver(ao), {}
    for f in range(LAST + 1):
        B, _ = S.frame(f)
        for b in BONES:
            q = Quaternion() if f == 0 else Matrix(B[b].tolist()).to_quaternion().normalized()
            if b in prev and prev[b].dot(q) < 0:
                q.negate()
            prev[b] = q
            pb[b].rotation_quaternion = q
            pb[b].keyframe_insert("rotation_quaternion", frame=f, group=b)
        pb["LowerTorso"].location = Vector(B["LowerTorso"][:3, 3])
        pb["LowerTorso"].keyframe_insert("location", frame=f, group="LowerTorso")
    for l in act.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
    act.frame_range = (0, LAST)
    act.use_frame_range = True
    act.use_cyclic = False
    return act


def main(src, dst):
    bpy.ops.wm.open_mainfile(filepath=src)
    sc, ao = bpy.context.scene, bpy.data.objects[ARMATURE]
    make_action(ao)
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    sc.frame_start, sc.frame_end = 0, LAST
    sc.frame_set(0)
    for i in bpy.data.images:                       # one self-contained file
        if i.source == "FILE" and not i.packed_file:
            i.pack()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst), compress=True)
    S = Solver(ao)
    for f in range(LAST + 1):
        B, W = S.frame(f)
        if f % 10 == 0:
            h = W["Head"][:3, 3] - S.rest["Head"][:3, 3]
            deg = lambda b: math.degrees(Matrix(B[b].tolist()).to_quaternion().angle)
            print(f"[stalk] f{f:02d}  head forward {-h[1]:.2f} down {-h[2]:.2f} side {h[0]:+.2f} studs   head joint {deg('Head'):.1f}  "
                  f"eyes {deg('LeftEye'):.1f}  knees L {S.guess['Left'][2]:.1f} R {S.guess['Right'][2]:.1f}")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a.endswith(".blend")][:2])

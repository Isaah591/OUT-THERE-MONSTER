"""Preview poses for the two shutter close calls (NOT an animation).  Solves each pose so that the palm lies flat against the
shutter's bottom edge, both feet stand flat, and no part of the body is in the shutter or the floor.

    python poses.py <V17 game .blend> <out.blend> [pose,pose]

Frame 0 is the rest pose; every pose is one frame of the action "ShutterPosePreview".
"""
import json, math, os, sys
import numpy as np
from scipy.optimize import least_squares
import bpy
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as C

S = C.SCALE
ARM, ACTION = "GreenStalkerV17", "ShutterPosePreview"
CAM = np.array([0, -C.CAM_AHEAD, C.CAM_Z])
# joint: axes -> (lowest, highest) angle.  The torso, neck and head are kept well inside the clean range of each single axis:
# used together at their limits they overstretch the skin
LIM = {"UpperTorso": ((-18, 18), (-14, 14), (-9, 9)), "Neck": ((-13, 15), (-22, 22), (-6, 6)), "Head": ((-22, 14), (-22, 22), (-9, 9)),
       "UpperArm": ((-120, 60), (-90, 90), (-10, 120)), "LowerArm": ((-140, 5),), "Hand": ((-70, 70),),
       "UpperLeg": ((-92, 30), (-40, 40), (-20, 60)), "LowerLeg": ((0, 115),)}
FREE = ["hx", "hy", "hz", "LTx", "LTy", "LTz", "UTx", "UTy", "UTz", "Nx", "Ny", "Nz", "Hx", "Hy", "Hz"] + \
       [s + k for s in "RL" for k in ("Ax", "Ay", "Az", "E", "W", "Wy", "Wz", "Gx", "Gy", "Gz", "K")]

# want: angle -> (value, weight).  Distances in in-game studs; "ahead" is towards the shutter, x is the creature's left.
# feet: x, ahead, yaw (toe turned to the creature's left).  palm: x, ahead of the hand's front end, yaw.  eyes: x, ahead, height
POSES = {
    "catch":    dict(frame=1, time="0.51 s", title="Right-hand catch", edge=2.0, jaw=20, hip=(-1.1, -2.0, 3.0),
                     feet=dict(R=(-2.6, 0.45, 38), L=(1.05, -3.2, 65)), palm=dict(R=(-0.5, 2.94, 0)), eyes=(1.2, 0.45, 4.9), left=(3.25, -0.6, 0.32),
                     want=dict(LTy=(45, .5), UTy=(12, .3), LTz=(5, .3), UTz=(5, .3), LTx=(42, .5), UTx=(18, .3))),
    "struggle": dict(frame=2, time="1.70 s", title="One-handed struggle", edge=1.6, jaw=24, tilt=.09, hip=(-1.1, -2.0, 2.85),
                     feet=dict(R=(-2.6, 0.45, 38), L=(1.05, -3.2, 65)), palm=dict(R=(-0.4, 2.78, 0)), eyes=(1.2, 0.45, 4.4), left=(3.25, -0.6, 0.32),
                     want=dict(LTy=(45, .5), UTy=(12, .3), LTz=(8, .3), UTz=(8, .3), LTx=(48, .5), UTx=(20, .3))),
    "raised":   dict(frame=3, time="2.10 s", title="Safe ending: shutter raised", edge=2.8, jaw=24, hip=(-1.1, -2.0, 3.4),
                     feet=dict(R=(-2.6, 0.45, 38), L=(1.05, -3.2, 65)), palm=dict(R=(-0.5, 3.0, 0)), eyes=(1.2, 0.45, 5.7), left=(3.2, -0.8, 1.5),
                     want=dict(LTy=(45, .5), UTy=(12, .3), LTz=(3, .3), UTz=(3, .3), LTx=(36, .5), UTx=(15, .3))),
    "second4":  dict(frame=4, time="2.60 s", title="Failed ending: second hand, shutter at 4.0", edge=4.0, jaw=22, hip=(-0.1, -2.8, 2.95),
                     feet=dict(R=(-2.1, -0.5, 0), L=(2.3, -1.9, 25)), palm=dict(R=(-1.9, 3.3, 0), L=(1.9, 3.3, 0)), eyes=(0.0, 1.45, 3.9), left="palm",
                     want=dict(LTy=(6, 3), UTy=(0, 3), LTz=(0, 3), UTz=(0, 1), LTx=(52, .5), UTx=(20, .3))),
    "second5":  dict(frame=5, time="2.60 s", title="Failed ending: second hand, shutter at 5.0", edge=5.0, jaw=30, hip=(-0.3, -2.7, 3.0),
                     feet=dict(R=(-1.6, -0.5, 10), L=(1.5, -2.9, 30)), palm=dict(R=(-1.9, 3.3, 0), L=(1.9, 3.3, 0)), eyes=(0.0, 1.5, 4.2), left="palm",
                     want=dict(LTy=(6, 3), UTy=(0, 3), LTz=(0, 3), UTz=(0, 1), LTx=(44, .5), UTx=(18, .3))),
}


# where the solver starts looking, so that every pose of a family bends the same way
ONE = dict(hx=-1, hy=-2.2, hz=-2.6, LTx=24, LTy=45, LTz=-2, UTx=16, UTy=11, UTz=-1, Nx=-12, Ny=-20, Nz=4, Hx=-5, Hy=-20, Hz=7, RAx=-48, RAy=30, RAz=-8, RE=-8, RW=-55, RWy=5, RWz=0,
           LAx=-64, LAy=-5, LAz=-8, LE=0, LW=0, LWy=0, LWz=0, RGx=-88, RGy=11, RGz=50, RK=92, LGx=-88, LGy=9, LGz=45, LK=110)
TWO = dict(hx=-0.4, hy=-2.9, hz=-2.1, LTx=41, LTy=4, LTz=-1, UTx=17, UTy=-1, UTz=1, Nx=-12, Ny=-8, Nz=-1, Hx=-20, Hy=6, Hz=2, RAx=-114, RAy=5, RAz=-8, RE=-16, RW=-8, RWy=2, RWz=1, RGx=-90, RGy=10, RGz=24, RK=5, LAx=-118, LAy=11, LAz=-8, LE=-8, LW=-12, LWy=8, LWz=2, LGx=-90, LGy=8, LGz=30, LK=89)


def rot(x=0.0, y=0.0, z=0.0):
    x, y, z = math.radians(x), math.radians(y), math.radians(z)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    M = np.eye(4)
    M[:3, :3] = np.array([[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx], [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx], [-sy, cy * sx, cy * cx]])
    return M


class Rig:
    def __init__(self, ao):
        bones = ao.data.bones
        self.names = [b.name for b in bones]
        self.rest = {b.name: np.array(b.matrix_local, float) for b in bones}
        self.par = {b.name: b.parent.name if b.parent else None for b in bones}
        self.rel = {n: (np.linalg.inv(self.rest[p]) @ self.rest[n] if p else self.rest[n]) for n, p in self.par.items()}
        inv = {n: np.linalg.inv(m) for n, m in self.rest.items()}
        P, w, self.part = [], [], []
        for o in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
            g = {v.index: v.name for v in o.vertex_groups}
            for v in o.data.vertices:
                P.append((*v.co, 1.0))
                k = np.zeros(len(self.names))
                for q in v.groups:
                    k[self.names.index(g[q.group])] = q.weight
                w.append(k / k.sum())
                self.part.append(self.names[int(k.argmax())])
        self.P, self.w, self.part = np.array(P), np.array(w), np.array(self.part)
        self.inv = np.stack([inv[n] for n in self.names])
        self.hand = {s: self.palm(s) for s in ("Right", "Left")}
        r = np.random.default_rng(1)
        arm = np.flatnonzero(np.isin(self.part, ("RightLowerArm", "LeftLowerArm")))
        self.some = np.unique(np.r_[r.choice(len(P), 2600, replace=False), r.choice(arm, 1500, replace=False)])

    def palm(self, s):
        """The hand's front face (local -z) beyond the wrist: its plane, and the highest it stands out from it."""
        V = self.P[self.part == s + "Hand"] @ np.linalg.inv(self.rest[s + "Hand"]).T
        q = V[(V[:, 1] > .3) & (V[:, 2] < -.3)]
        a = np.linalg.lstsq(np.c_[q[:, :2], np.ones(len(q))], q[:, 2], rcond=None)[0]
        off = (q[:, 2] - q[:, :2] @ a[:2]).min()
        return [np.array([x, y, a[0] * x + a[1] * y + off, 1]) for x, y in ((-.42, .55), (.42, .55), (0, .97))]

    def skin(self, W, idx=slice(None)):
        M = np.stack([W[n] for n in self.names]) @ self.inv
        return np.einsum("ij,jkl,il->ik", self.w[idx], M, self.P[idx], optimize=True)[:, :3] * S

    def fk(self, v, pose):
        B, W = {}, {"Root": self.rest["Root"]}

        def put(b, M):
            B[b], W[b] = M, W[self.par[b]] @ self.rel[b] @ M
        g = lambda *k: rot(*(v[i] for i in k))
        M = g("LTx", "LTy", "LTz")
        M[:3, 3] = v["hx"] / S, v["hz"] / S, v["hy"] / S                 # bone axes: left, up, ahead
        put("LowerTorso", M)
        put("UpperTorso", g("UTx", "UTy", "UTz"))
        put("Neck", g("Nx", "Ny", "Nz"))
        put("Head", g("Hx", "Hy", "Hz"))
        put("Jaw", rot(pose["jaw"]))
        for s, n, o in (("R", "Right", 1), ("L", "Left", -1)):           # z and y mirrored, so that + means "out" on both sides
            put(n + "UpperArm", rot(v[s + "Ax"], o * v[s + "Ay"], o * v[s + "Az"]))
            put(n + "LowerArm", rot(v[s + "E"]))
            put(n + "Hand", rot(v[s + "W"], o * v[s + "Wy"], o * v[s + "Wz"]))
            put(n + "UpperLeg", rot(v[s + "Gx"], o * v[s + "Gy"], o * v[s + "Gz"]))
            put(n + "LowerLeg", rot(v[s + "K"]))
            x, d, yaw = pose["feet"][s]
            F = W[n + "LowerLeg"] @ self.rel[n + "Foot"]
            want = rot(z=yaw)[:3, :3] @ self.rest[n + "Foot"][:3, :3]
            A = np.eye(4)
            A[:3, :3] = F[:3, :3].T @ want                               # flat on the ground, whatever the shin does
            put(n + "Foot", A)
        aim = np.array(pose.get("look", CAM))
        for e in ("LeftEye", "RightEye"):
            F = W["Head"] @ self.rel[e]
            B[e], W[e] = self.eye(e, F, aim)
        return B, W

    def eye(self, e, F, aim):
        d = aim / S - F[:3, 3]
        d /= np.linalg.norm(d)
        front = np.array([0, -1.0, 0])                                   # in the rest pose both look straight ahead
        loc = self.rest[e][:3, :3].T @ front
        to = F[:3, :3].T @ d
        ang = math.degrees(math.acos(np.clip(loc @ to, -1, 1)))
        k = min(1.0, 24 / max(ang, 1e-6))                                # no further than the socket allows
        ax = np.cross(loc, to)
        A = np.eye(4)
        if np.linalg.norm(ax) > 1e-9:
            A[:3, :3] = np.array(Matrix.Rotation(math.radians(ang * k), 3, ax.tolist()))
        return A, F @ A


def solve(R, pose, start=None):
    x0 = np.array([float((start or (TWO if pose["left"] == "palm" else ONE))[k]) for k in FREE])
    edge = pose["edge"]

    def res(x, full=False):
        v = dict(zip(FREE, x))
        B, W = R.fk(v, pose)
        r = []
        for s, (px, pd, yaw) in pose["palm"].items():                    # the palm flat against the edge
            n = {"R": "Right", "L": "Left"}[s] + "Hand"
            q = np.array([(W[n] @ p)[:3] * S for p in R.hand[n[:-4]]])
            r += list((q[:, 2] - edge - pose.get("fix", {}).get(s, 0) + np.array([0, 0, pose.get("tilt", 0)])) * 60) + [(-q[2, 1] - pd) * 12, (q[2, 0] - px) * 3, (q[1, 1] - q[0, 1] - math.sin(math.radians(yaw))) * 1.5]
        for s, n in (("R", "Right"), ("L", "Left")):
            px, pd, yaw = pose["feet"][s]
            a = W[n + "Foot"][:3, 3] * S
            r += list((a - [px, -pd, R.rest[n + "Foot"][2, 3] * S]) * 60)
        eye = (W["LeftEye"][:3, 3] + W["RightEye"][:3, 3]) / 2 * S
        ex, ed, ez = pose["eyes"]
        r += [(eye[0] - ex) * .6, (-eye[1] - ed) * 3, (eye[2] - ez) * 2.5]
        hip = W["LowerTorso"][:3, 3] * S
        r += [(hip[0] - pose["hip"][0]) * 1.5, (-hip[1] - pose["hip"][1]) * 1.5, (hip[2] - pose["hip"][2]) * 3]
        H = W["Head"][:3, :3] @ R.rest["Head"][:3, :3].T                 # the face turned to the player, roughly level
        d = np.array(pose.get("look", CAM)) - eye
        d /= np.linalg.norm(d)
        r += list((H @ [0, -1, 0] - d) * 5) + [(H @ [1, 0, 0])[2] * 2]
        if pose["left"] != "palm":
            h = (W["LeftHand"] @ [0, .95, 0, 1])[:3] * S
            t = pose["left"]                                             # where the end of the left hand is
            r += [(h[0] - t[0]) * 2, (-h[1] - t[1]) * 2, (h[2] - t[2]) * 4]
        for k, (a, w) in pose["want"].items():
            r.append((v[k] - a) * w * .1)
        P = R.skin(W, R.some)                                            # nothing in the floor, the shutter or the lintel
        part = R.part[R.some]
        r += list(np.minimum(P[:, 2] - .01, 0) * 25)
        head = np.isin(part, ("Head", "Jaw"))
        m = np.where(head, .45, .06)
        depth = np.minimum(P[:, 2] - edge, -P[:, 1] - (C.OUTER - m))      # how deep: above the edge AND past the outer face
        r += list(np.maximum(depth, 0) * 60)

        def lim(k, lo, hi):
            return (max(v[k] - hi, 0) + min(v[k] - lo, 0)) * .8
        for b, p in (("UpperTorso", "UT"), ("Neck", "N"), ("Head", "H")):
            for a, l in zip("xyz", LIM[b]):
                r += [lim(p + a, *l), v[p + a] * (.06 if a == "z" else .012)]
        for s in "RL":
            for a, l in zip("xyz", LIM["UpperArm"]):
                r += [lim(s + "A" + a, *l), v[s + "A" + a] * .006]
            r += [lim(s + "E", *LIM["LowerArm"][0]), lim(s + "W", -65, 65), v[s + "W"] * .01, v[s + "Wy"] * .08, v[s + "Wz"] * .08]
            r += [lim(s + "K", *LIM["LowerLeg"][0])]
            for a, l in zip("xyz", LIM["UpperLeg"]):
                r += [lim(s + "G" + a, *l), v[s + "G" + a] * (.03 if a == "y" else .006)]
            A = B[{"R": "Right", "L": "Left"}[s] + "Foot"]
            r.append(math.degrees(math.acos(np.clip((np.trace(A[:3, :3]) - 1) / 2, -1, 1))) * .02)
        return np.array(r)
    s = least_squares(res, x0, method="trf", x_scale=np.array([.3, .3, .3] + [12.0] * (len(FREE) - 3)), max_nfev=90)
    v = dict(zip(FREE, s.x))
    return v, *R.fk(v, pose), s


def measure(R, pose, v, W):
    P = R.skin(W)
    e = pose["edge"]
    out = {"edge": e}
    for s in pose["palm"]:
        n = {"R": "Right", "L": "Left"}[s]
        m = R.part == n + "Hand"
        under = m & (-P[:, 1] > C.OUTER) & (-P[:, 1] < C.INNER)
        out[n + " palm: gap to the edge / tip ahead"] = [round(float(e - P[under, 2].max()), 3), round(float((-P[m, 1]).max()), 2)]
        q = (W[n + "Hand"] @ np.array([0, .7, 0, 1]))[:3] * S
        sh, el, wr = (W[n + b][:3, 3] * S for b in ("UpperArm", "LowerArm", "Hand"))
        out[n + " arm: shoulder, elbow, wrist"] = [x.round(2).tolist() for x in (sh, el, wr)]
    inside = np.minimum(P[:, 2] - e, np.minimum(-P[:, 1] - C.OUTER, C.INNER + P[:, 1]))
    k = inside.argmax()
    out["deepest in the shutter"] = [round(float(inside.max()), 3), str(R.part[k])]
    k = P[:, 2].argmin()
    out["lowest point"] = [round(float(P[k, 2]), 3), str(R.part[k])]
    out["top of the body"] = round(float(P[:, 2].max()), 2)
    head = np.isin(R.part, ("Head", "Jaw"))
    out["face: nearest to the shutter's outer face"] = round(float(C.OUTER - (-P[head, 1]).max()), 2)
    out["eyes"] = ((W["LeftEye"][:3, 3] + W["RightEye"][:3, 3]) / 2 * S).round(2).tolist()
    out["angles"] = {k: round(float(a), 1) for k, a in v.items()}
    return out


def main(src, dst, only=None):
    bpy.ops.wm.open_mainfile(filepath=src)
    ao = bpy.data.objects[ARM]
    R = Rig(ao)
    info, res = {}, {}
    for n, p in POSES.items():
        if only and n not in only.split(","):
            continue
        v, B, W, s = solve(R, p)
        for _ in range(3):                                               # the bumpy palm itself, not its average plane, meets the edge
            P, fix = R.skin(W), p.setdefault("fix", {})
            for h in p["palm"]:
                m = (R.part == {"R": "Right", "L": "Left"}[h] + "Hand") & (-P[:, 1] > C.OUTER) & (-P[:, 1] < C.INNER)
                fix[h] = fix.get(h, 0) + float(p["edge"] - P[m, 2].max())
            v, B, W, s = solve(R, p, v)
        info[n] = measure(R, p, v, W)
        res[n] = B
        print("[pose]", n, "cost", round(float(s.cost), 2), s.nfev, json.dumps(info[n]), flush=True)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    act = bpy.data.actions.new(ACTION)
    act.use_fake_user = True
    ao.animation_data_create()
    ao.animation_data.action = act
    for f, B in [(0, {})] + [(POSES[n]["frame"], b) for n, b in res.items()]:
        for p in ao.pose.bones:
            p.rotation_mode = "QUATERNION"
            M = Matrix(B[p.name].tolist()) if p.name in B else Matrix()
            p.rotation_quaternion = M.to_quaternion()
            p.location = M.translation
            if p.name != "Root":
                p.keyframe_insert("rotation_quaternion", frame=f)
        ao.pose.bones["LowerTorso"].keyframe_insert("location", frame=f)
    ao.scale = (S,) * 3                                                  # the 1.238, once, on the object only
    json.dump(info, open(os.path.splitext(dst)[0] + ".json", "w"), indent=1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst), compress=False)


if __name__ == "__main__":
    main(*sys.argv[1:4])

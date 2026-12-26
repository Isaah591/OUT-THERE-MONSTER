"""Key poses for the FAILED shutter close call, fourth version: he intercepts the falling shutter and fights it (blocking, NOT the final animation).

    python poses.py <V17 game .blend> <out.blend> [pose,pose]

Each pose is solved so that the palm lies flat against the shutter's bottom edge, the feet stand flat and nothing is in the
shutter, the block above the doorway or the floor.  Every pose is one frame of the action "ShutterPosePreview"; frame 0 is the rest pose.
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

# Distances in in-game studs; "ahead" is towards the shutter, x is the creature's left.
# feet: x, ahead, yaw (toe to the creature's left), height.   palm: x, ahead of the hand's front end.   face: the way the face points
# hip: x, ahead, height of the pelvis joint (4.996 when he stands).   want: angle -> (value, weight)
STAND = dict(R=(-1.2, -0.7, 12, 0), L=(1.2, -2.1, 20, 0))                    # before the catch: upright, close behind the doorway
BRACE = dict(R=(-1.2, -0.7, 12, 0), L=(1.1, -4.0, 35, 0))                    # right foot in front, left leg stretched out behind: planted for the whole fight
DRIVE = dict(R=(-1.2, -0.7, 12, 0), L=(1.5, -2.4, 20, 0))                    # the left foot comes through with the throw
POSES = {
    "start":    dict(frame=1, title="Stands behind the doorway", edge=8.1, jaw=0, hip=(0.0, -0.95, 4.98), palm={}, eyes=(0.0, 0.95, 9.5),
                     feet=STAND, left=(2.5, -1.0, 3.0), right=(-2.5, -0.9, 3.0), face=(0, -1, .08),
                     want=dict(LTy=(4, 3), UTy=(1, 1), LTz=(0, 3), UTz=(0, 2), LTx=(0, 4), UTx=(0, 3))),
    "coil":     dict(frame=2, title="Arm drawn back while the shutter falls", edge=5.9, jaw=4, hip=(0.1, -1.2, 4.9), palm={}, eyes=(-0.1, 0.8, 9.35),
                     feet=STAND, left=(2.7, 0.2, 3.6), right=(-2.7, 0.2, 5.6), face=(0, -1, -.1),
                     want=dict(LTy=(-10, 3), UTy=(-9, 2), LTz=(-3, 3), UTz=(-3, 2), LTx=(3, 4), UTx=(3, 3), RE=(-85, 1))),
    "catch":    dict(frame=3, title="Intercepts it with one hand", edge=2.0, jaw=5, hip=(-0.1, -2.35, 4.4), tilt=.28,
                     feet=BRACE, palm=dict(R=(-1.0, 2.95)), left=(3.4, -2.4, 4.6), face=(.4, -1, -.8),
                     want=dict(LTy=(28, 3), UTy=(12, 1), LTz=(23, 3), UTz=(9, 2), LTx=(36, 3), UTx=(13, 3), LAz=(20, 1))),
    "driven":   dict(frame=4, title="Its weight drives him down", edge=1.65, jaw=3, hip=(-0.1, -2.6, 4.1), tilt=.2,
                     feet=BRACE, palm=dict(R=(-1.0, 2.95)), left=(3.1, -1.4, 2.8), face=(.4, -1, -.9),
                     want=dict(LTy=(28, 3), UTy=(12, 1), LTz=(25, 3), UTz=(9, 2), LTx=(40, 3), UTx=(13, 4), LAz=(12, 1))),
    "up1":      dict(frame=5, title="He forces it up", edge=2.6, jaw=30, hip=(-0.15, -2.2, 4.65), tilt=.28,
                     feet=BRACE, palm=dict(R=(-1.0, 2.95)), left=(3.6, -2.8, 5.0), face=(.45, -1, -.4),
                     want=dict(LTy=(34, 3), UTy=(13, 1), LTz=(16, 3), UTz=(6, 2), LTx=(28, 3), UTx=(3, 4), LAz=(26, 1), LE=(-60, 1))),
    "down1":    dict(frame=6, title="It pushes back down", edge=2.4, jaw=14, hip=(0.0, -2.55, 4.0), tilt=.24,
                     feet=BRACE, palm=dict(R=(-1.0, 2.95)), left=(3.9, -1.6, 3.6), face=(.35, -1, -.95),
                     want=dict(LTy=(22, 3), UTy=(8, 1), LTz=(24, 3), UTz=(9, 2), LTx=(39, 3), UTx=(17, 4), LAz=(14, 1))),
    "up2":      dict(frame=7, title="He forces it up again", edge=3.7, jaw=26, hip=(-0.15, -2.0, 4.75), tilt=.28,
                     feet=BRACE, palm=dict(R=(-1.15, 2.92)), left=(3.2, -1.2, 3.2), face=(.2, -1, -.6),
                     want=dict(LTy=(28, 3), UTy=(11, 1), LTz=(12, 3), UTz=(5, 2), LTx=(24, 3), UTx=(3, 4), LAz=(16, 1), LE=(-40, 1))),
    "down2":    dict(frame=8, title="It is winning; the second hand is on its way", edge=3.4, jaw=16, hip=(0.0, -2.35, 4.15), tilt=.28,
                     feet=BRACE, palm=dict(R=(-1.3, 2.92)), left=(3.0, .9, 2.4), face=(.3, -1, -.85),
                     want=dict(LTy=(16, 3), UTy=(5, 1), LTz=(14, 3), UTz=(6, 2), LTx=(36, 3), UTx=(16, 4))),
    "second":   dict(frame=9, title="Second hand grips", edge=3.6, jaw=10, hip=(0.0, -2.2, 4.35), tilt=.28,
                     feet=BRACE, palm=dict(R=(-1.6, 2.9), L=(1.6, 2.9)), left="palm", face=(.2, -1, -.9),
                     want=dict(LTy=(8, 3), UTy=(3, 1), LTz=(3, 3), UTz=(0, 2), LTx=(35, 4), UTx=(14, 3))),
    "lift":     dict(frame=10, title="Throws it up with both arms", edge=5.85, jaw=2, hip=(0.0, -1.3, 4.95), tilt=.15, eyes=(0.0, 1.2, 8.35),
                     feet=dict(DRIVE, L=(1.4, -3.0, 25, .3)), palm=dict(R=(-1.8, 2.9), L=(1.8, 2.9)), left="palm", face=(0, -1, .05),
                     want=dict(LTy=(2, 3), UTy=(0, 1), LTz=(0, 3), UTz=(0, 2), LTx=(10, 4), UTx=(3, 3), RE=(-35, .3), LE=(-35, .3))),
    "peak":     dict(frame=11, title="Full height, head still behind the shutter", edge=7.15, jaw=0, hip=(0.0, -1.0, 5.0), eyes=(0.0, .9, 9.55),
                     feet=DRIVE, palm=dict(R=(-1.85, 3.0), L=(1.85, 3.0)), left="palm", face=(0, -1, .15),
                     want=dict(LTy=(0, 3), UTy=(0, 1), LTz=(0, 3), UTz=(0, 2), LTx=(-3, 4), UTx=(-3, 3), RE=(-30, 1), LE=(-30, 1))),
    "open":     dict(frame=12, title="Fully open: first look at his face", edge=8.1, jaw=38, hip=(0.0, -1.4, 4.92), eyes=(0.0, 1.25, 8.1),
                     feet=DRIVE, palm=dict(R=(-1.9, 3.1), L=(1.9, 3.1)), palm_z=dict(R=7.95, L=7.95), left="palm", face=(0, -1, -.4), look=6,
                     want=dict(LTy=(0, 3), UTy=(0, 1), LTz=(0, 3), UTz=(0, 2), LTx=(10, 3), UTx=(6, 2))),
}
MAIN = list(POSES)
# where the solver starts looking
ONE = dict(hx=-.3, hy=-1.8, hz=-.5, LTx=12, LTy=28, LTz=4, UTx=11, UTy=10, UTz=4, Nx=0, Ny=-10, Nz=0, Hx=5, Hy=-10, Hz=0, RAx=-25, RAy=0, RAz=5, RE=-20, RW=-50, RWy=0, RWz=0,
           LAx=0, LAy=0, LAz=5, LE=-15, LW=0, LWy=0, LWz=0, RGx=-45, RGy=0, RGz=5, RK=30, LGx=0, LGy=0, LGz=10, LK=35)
LOW = dict(LTx=34, LTy=25, LTz=16, UTx=13, hy=-2.5, RAx=-60, RE=-10, RW=-30, LAx=-40, RGx=-60, RK=25, LGx=-35, LK=25)      # bent down from the hips
TWO = dict(ONE, hx=0, hy=-2.2, LTy=6, LTz=0, UTy=2, UTz=0, RAx=-55, RAz=2, RE=-35, RW=-15, LAx=-60, LAz=2, LE=-35, LW=-15, LGx=-15)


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
            yaw = pose["feet"][s][2]
            F = W[n + "LowerLeg"] @ self.rel[n + "Foot"]
            want = rot(z=yaw)[:3, :3] @ self.rest[n + "Foot"][:3, :3]
            A = np.eye(4)
            A[:3, :3] = F[:3, :3].T @ want                               # flat on the ground, whatever the shin does
            put(n + "Foot", A)
        aim = CAM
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


def solve(R, pose, start=None, tol=1e-8):
    edge = pose["edge"]
    first = start or dict(TWO if "L" in pose["palm"] else ONE, **(LOW if edge < 3.6 else dict(LTx=30, UTx=13) if edge < 4 else {}))
    x0 = np.array([float(first[k]) for k in FREE])

    def res(x, full=False):
        v = dict(zip(FREE, x))
        B, W = R.fk(v, pose)
        r = []
        for s, (px, pd) in pose["palm"].items():                    # the palm flat against the edge
            n = {"R": "Right", "L": "Left"}[s] + "Hand"
            q = np.array([(W[n] @ p)[:3] * S for p in R.hand[n[:-4]]])
            r += list((q[:, 2] - pose.get("palm_z", {}).get(s, edge) - pose.get("fix", {}).get(s, 0) + np.array([0, 0, pose.get("tilt", 0)])) * 60) + [(-q[2, 1] - pd) * 12, (q[2, 0] - px) * 3, (q[1, 1] - q[0, 1]) * 1.5]
        for s, n in (("R", "Right"), ("L", "Left")):
            px, pd, _, pz = pose["feet"][s]
            a = W[n + "Foot"][:3, 3] * S
            r += list((a - [px, -pd, R.rest[n + "Foot"][2, 3] * S + pz]) * 60)
        eye = (W["LeftEye"][:3, 3] + W["RightEye"][:3, 3]) / 2 * S
        if pose.get("eyes"):
            r += [(e - w) * 3 for e, w in zip((eye[0], -eye[1], eye[2]), pose["eyes"])]
        hip = W["LowerTorso"][:3, 3] * S
        if pose["hip"] is not None:
            r += [(hip[0] - pose["hip"][0]) * 1.5, (-hip[1] - pose["hip"][1]) * 1.5, (hip[2] - pose["hip"][2]) * 3]
        if pose["face"] is not None:                                     # which way the face points, roughly level
            H = W["Head"][:3, :3] @ R.rest["Head"][:3, :3].T
            d = np.array(pose["face"], float)
            d /= np.linalg.norm(d)
            r += list((H @ [0, -1, 0] - d) * pose.get("look", 2.5)) + [(H @ [1, 0, 0])[2] * 2]
        for n in ("left", "right"):
            t = pose.get(n)                                              # where the end of a free hand is
            if t not in ("palm", None):
                h = (W[n.title() + "Hand"] @ [0, .95, 0, 1])[:3] * S
                r += [(h[0] - t[0]) * 1.5, (-h[1] - t[1]) * 1.5, (h[2] - t[2]) * 1.5]
        for k, (a, w) in pose["want"].items():
            r.append((v[k] - a) * w * .1)
        P = R.skin(W, R.some)                                            # nothing in the floor, the shutter or the lintel
        part = R.part[R.some]
        r += list(np.minimum(P[:, 2] - .01, 0) * 25)
        head = np.isin(part, ("Head", "Jaw"))
        m = np.where(head, .2, .06)
        depth = np.minimum(P[:, 2] - edge, -P[:, 1] - (C.OUTER - m))      # how deep: above the edge AND past the outer face
        r += list(np.maximum(depth, 0) * 60)
        m = np.where(head, .2, .04)
        block = np.minimum(P[:, 2] - C.OPENING + m, C.WALL_T / 2 - np.abs(P[:, 1] + C.SHUTTER_AHEAD) + m)      # the block above the doorway
        r += list(np.maximum(block, 0) * 60)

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
    s = least_squares(res, x0, method="trf", x_scale=np.array([.3, .3, .3] + [12.0] * (len(FREE) - 3)), max_nfev=90, ftol=tol, xtol=tol)
    v = dict(zip(FREE, s.x))
    return v, *R.fk(v, pose), s


def settle(R, p, start=None, tol=1e-8):
    """solve(), then again until the bumpy palm itself, not its average plane, meets the edge."""
    v, B, W, s = solve(R, p, start, tol)
    for _ in range(3 if p["palm"] else 0):
        P, fix = R.skin(W), p.setdefault("fix", {})
        for h in p["palm"]:
            m = (R.part == {"R": "Right", "L": "Left"}[h] + "Hand") & (-P[:, 1] > C.OUTER) & (-P[:, 1] < C.INNER)
            if m.any():
                fix[h] = fix.get(h, 0) + float(p.get("palm_z", {}).get(h, p["edge"]) - P[m, 2].max())
        v, B, W, s = solve(R, p, v, tol)
    return v, B, W, s


def measure(R, pose, v, W):
    P = R.skin(W)
    e = pose["edge"]
    out = {"edge": e}
    for s in pose["palm"]:
        n = {"R": "Right", "L": "Left"}[s]
        m = R.part == n + "Hand"
        under = m & (-P[:, 1] > C.OUTER) & (-P[:, 1] < C.INNER)
        out[n + " palm: gap to the edge / tip ahead"] = [round(float(e - P[under, 2].max()), 3) if under.any() else None, round(float((-P[m, 1]).max()), 2)]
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
    d = -P[head, 1]
    out["head below the player's line of sight"] = round(float((C.CAM_Z + (e - C.CAM_Z) * (C.CAM_AHEAD - d) / (C.CAM_AHEAD - (C.OUTER if e > C.CAM_Z else C.INNER)) - P[head, 2]).max()), 2)
    out["hips, shoulder R"] = [round(float(W["LowerTorso"][2, 3] * S), 2), round(float(W["RightUpperArm"][2, 3] * S), 2)]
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
        v, B, W, s = settle(R, p)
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

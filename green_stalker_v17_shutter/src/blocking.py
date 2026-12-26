"""ROUGH motion through the key poses (blocking, NOT the final animation), then the approved jumpscare from its 7th frame.

    python blocking.py keys  <V17 game .blend> <work dir> <i> <n>         solve every n-th key pose, starting at i
    python blocking.py part  <V17 game .blend> <work dir> <i> <n>         solve every n-th frame, starting at i
    python blocking.py build <V17 game .blend> <work dir> <jumpscare V6 .blend> <out.blend>
"""
import json, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.interpolate import PchipInterpolator as Curve
import bpy
from mathutils import Matrix
import scene as C, poses as Q

# Times are in frames of 1/30 s; the motion itself is solved at 60 a second, so every half frame.
STRIKE, CATCH, GRIP = 14, 15.5, 50                                       # his first movement; the hand meets the moving shutter; the second hand grips and the throw starts at once
KEYS = [(0, "start"), (STRIKE, "start"), (14.5, ("start", "catch", .1)), (15, ("start", "catch", .52)), (CATCH, "catch"), (17.8, "driven"), (19.5, ("driven", "up1", .12)), (23, ("driven", "up1", .6)),
        (26, "up1"), (28.5, ("up1", "down1", .5)), (31, "down1"), (34, ("down1", "up2", .24)), (37, ("down1", "up2", .47)), (40.5, ("down1", "up2", .73)), (44.5, "up2"), (46.3, ("up2", "down2", .5)),
        (48, "down2"), (GRIP, "second"), (51.5, "drive"), (53, "lift"), (54, "peak"), (55, ("peak", "open", .5)), (57, "open"), (57.5, "open")]
# Up to the catch this is the fall from the brief, at full speed into his hand.  Then its weight drives him down, he forces it up, it pushes him down again, he gains
# ground bit by bit, and loses some of it as the second hand comes.  Small hitches all the way: neither side ever gives in
EDGE = Curve([0, 6, 9, 12, 13.5, 15, 15.5, 16.5, 17.8, 19, 20, 21, 23, 24, 26, 27, 28.5, 29.5, 31, 32, 34, 35, 37, 38, 40, 41, 43.5, 44.5, 45.5, 47, 48, 49.2, 50, 50.5, 51, 52, 53, 54, 54.5, 57.5],
             [8.10, 7.96, 7.39, 5.86, 4.52, 2.64, 2.0, 1.76, 1.66, 1.71, 1.84, 1.82, 2.16, 2.14, 2.51, 2.43, 2.23, 2.21, 2.02, 2.10, 2.46, 2.42, 2.86, 2.80, 3.26, 3.20, 3.72, 3.80, 3.72, 3.55, 3.57, 3.43, 3.40, 3.55, 3.88, 4.80, 6.0, 7.2, 8.1, 8.1])
LAST, JUMP = 57.5, 7                                                     # the jumpscare goes on from its own frame 7, already past the block above the doorway
STEPS = [(CATCH, 18, Q.STAND, Q.BRACE, .12), (51.5, 54.5, Q.BRACE, Q.DRIVE, .35)]      # the left foot: driven out behind him by the blow, planted for the whole fight, through with the throw
# In the fight the load travels: when the shutter pushes, hand first, then chest, hips, head; when he pushes, legs and hips first and the chest after them (delay in frames)
LAG = dict(UT=.4, LT=.6, h=.9, N=.9, H=1.1, LA=.9, LE=1.1, LW=1.1)
PUSH = Curve([15.5, 17.8, 20, 25, 27, 30, 32.5, 43, 45.5, 50], [1, 1, -.7, -.5, 1, .8, -.7, -.4, 1, 0])
# small changes of leverage under the load: he settles his weight over the right leg, turns the elbow in, drops the shoulder, tries again
SHIFT = [Curve([15.5, 18, 22, 25, 29, 33, 36, 39, 42, 46, 50], y) for y in ([0, .5, -.6, .3, .9, -.8, .3, -.7, .5, .6, 0], [0, .8, .1, -.7, .6, .7, -.6, .4, -.8, .5, 0])]


def fight(f):
    """0 before the shutter hits his hand, 1 in the fight, 0 once the second hand has gripped."""
    return float(np.clip((f - CATCH) / 1.5, 0, 1) * np.clip((GRIP - f) / 2, 0, 1))


def strain(f):
    """How hard he shakes: from the blow until the moment the second hand grips, never less than 3/4."""
    return float(np.clip((f - CATCH) / 1.5, 0, 1) * np.clip(GRIP + .5 - f, 0, 1) * (.75 + .25 * np.sin(f / 30 * 9 + 1)))


def tremble(f, k):
    """Several quick rhythms on top of each other, so that no moment of the fight is at rest."""
    t = f / 30
    return (np.sin(2 * np.pi * 6.7 * t + 1.7 * k) + .7 * np.sin(2 * np.pi * 10.3 * t + 2.9 * k) + .4 * np.sin(2 * np.pi * 14.9 * t + 4.1 * k)) / 1.5


def edge(f):
    return float(EDGE(f) + (.05 * strain(f) * tremble(f, 0) if f < GRIP else 0))


def keys(R, wd, i, n):
    pickle.dump({k: Q.settle(R, Q.POSES[k])[0] for k in list(Q.POSES)[i::n]}, open(f"{wd}/keys{i}", "wb"))


def frame(R, K, f):
    mix = lambda k, g: g(k) if isinstance(k, str) else g(k[0]) * (1 - k[2]) + g(k[1]) * k[2]
    t = [a for a, _ in KEYS]
    at = lambda g, f=f: Curve(t, [mix(k, g) for _, k in KEYS])(f)
    lag = lambda k: next((x for n, x in LAG.items() if k.startswith(n)), 0) * fight(f) * float(PUSH(np.clip(f, CATCH, GRIP)))
    v = {k: float(at(lambda n: K[n][k], f - lag(k))) for k in Q.FREE}
    a = strain(f)
    for i, (k, x) in enumerate(dict(UTx=.8, UTz=.8, UTy=.6, LTx=.55, LTz=.5, Hx=1.0, Hy=1.1, Hz=.8, LAx=1.2, LE=1.6, RAy=1.2, hx=.03, hy=.03, hz=.036).items()):
        v[k] += x * a * tremble(f - .6, i + 1)
    a, b = (fight(f) * float(c(np.clip(f, CATCH, GRIP))) for c in SHIFT)
    for k, x in dict(hx=-.1 * a, hz=-.06 * b, LTz=1.8 * a, UTz=1.2 * b, UTy=1.5 * a, LTx=1.2 * b, RAy=5 * a, Hz=-1.5 * b).items():
        v[k] += x
    p = dict(edge=edge(f), tilt=float(at(lambda n: Q.POSES[n].get("tilt", 0))), jaw=float(max(at(lambda n: Q.POSES[n]["jaw"]) + strain(f) * tremble(f, 9), 0)), palm={}, palm_z={}, left=None, face=None, hip=None)
    t0, t1, u, w, up = STEPS[0] if f < 30 else STEPS[1]
    s = float(np.clip((f - t0) / (t1 - t0), 0, 1))
    e = s * (2 - s) if f < 30 else s * s * (3 - 2 * s)                   # the blow throws it back at once
    heel = [float(at(lambda n: (*Q.POSES[n]["feet"][k], 0)[4])) for k in "RL"]
    p["feet"] = dict(R=(*u["R"], heel[0]), L=tuple(x + (y - x) * e for x, y in zip(u["L"], w["L"]))[:3] + (up * np.sin(np.pi * s), heel[1]))
    if CATCH <= f:
        g = lambda n, i: Q.POSES[n]["palm"].get("R", (-1.0, 2.9))[i]
        p["palm"]["R"] = (float(at(lambda n: g(n, 0))), float(at(lambda n: g(n, 1))))
        p["palm_z"]["R"] = min(p["edge"], 7.95)
    if GRIP <= f:
        g = lambda n, i: Q.POSES[n]["palm"].get("L", (1.4, 2.9))[i]
        p["palm"]["L"] = (float(at(lambda n: g(n, 0))), float(at(lambda n: g(n, 1))))
        p["palm_z"]["L"] = min(p["edge"], 7.95)
    p["want"] = {k: (x, 4) for k, x in v.items() if k[0] != "h"}
    p["want"].update({k: (v[k], 60) for k in ("hx", "hy", "hz")})
    v, B, W, s = Q.settle(R, p, v, 1e-4)
    return p, v, B


def build(R, ao, wd, jump, out):
    F = {}
    for n in os.listdir(wd):
        if n.startswith("part"):
            F.update(pickle.load(open(f"{wd}/{n}", "rb")))
    here = bpy.data.filepath
    bpy.ops.wm.open_mainfile(filepath=jump)
    j, sc = bpy.data.objects[Q.ARM], bpy.context.scene
    J = {}
    N = int(LAST * 2) + 1                                                # from here on everything is counted in 1/60 s
    for i in range((30 - JUMP) * 2 + 1):
        f = JUMP + i / 2
        sc.frame_set(int(f), subframe=f % 1)
        J[N + i] = {b.name: np.array(b.matrix_basis) for b in j.pose.bones}, 4.25 * min(max((f - 4) / 3, 0), 1) ** 2
    bpy.ops.wm.open_mainfile(filepath=here)
    ao = bpy.data.objects[Q.ARM]
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    act = bpy.data.actions.new("ShutterBlockingRough")
    ao.animation_data_create()
    ao.animation_data.action = act
    ao.scale = (Q.S,) * 3
    shots = {}
    for f in range(N + len(J)):
        if f < N:
            B, y = F[f][1], 0.0
            shots[f] = dict(edge=F[f][0]["edge"])
        else:                                                            # as 2_FullJumpscare_LocalScript.lua places it for a player standing here
            B, tr = J[f]
            y = -(C.CAM_AHEAD - 9.5 * Q.S) - tr * Q.S
            shots[f] = dict(edge=C.OPENING, jump=tr / 4.25)
        ao.location = 0, y, 0
        ao.keyframe_insert("location", frame=f)
        for p in ao.pose.bones:
            p.rotation_mode = "QUATERNION"
            M = Matrix(np.asarray(B[p.name]).tolist()) if p.name in B else Matrix()
            q = M.to_quaternion()
            if f and q.dot(p.rotation_quaternion) < 0:
                q.negate()
            p.rotation_quaternion, p.location = q, M.translation
            p.keyframe_insert("rotation_quaternion", frame=f)
        ao.pose.bones["LowerTorso"].keyframe_insert("location", frame=f)
    bpy.context.scene["shots"] = json.dumps(shots)
    bpy.context.scene.render.fps = 60
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
    print("[build]", len(shots), "frames")


if __name__ == "__main__":
    mode, src, wd = sys.argv[1:4]
    bpy.ops.wm.open_mainfile(filepath=src)
    ao = bpy.data.objects[Q.ARM]
    R = Q.Rig(ao)
    if mode == "keys":
        keys(R, wd, *map(int, sys.argv[4:6]))
    elif mode == "part":
        i, n, K = int(sys.argv[4]), int(sys.argv[5]), {}
        for f in os.listdir(wd):
            if f.startswith("keys"):
                K.update(pickle.load(open(f"{wd}/{f}", "rb")))
        pickle.dump({f: frame(R, K, f / 2)[::2] for f in range(i, int(LAST * 2) + 1, n)}, open(f"{wd}/part{i}", "wb"))
    else:
        build(R, ao, wd, *sys.argv[4:6])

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
CATCH, GRIP = 15.5, 50                                                   # the hand meets the moving shutter; the second hand grips and the throw starts at once
KEYS = [(0, "start"), (7, "start"), (12, "coil"), (15.5, "catch"), (17.5, "driven"), (19.5, ("driven", "up1", .5)), (21, ("driven", "down1", .5)), (24, "up1"), (26, "down1"),
        (29.5, "up1"), (31.5, "down1"), (35, ("up1", "up2", .5)), (37, ("down1", "down2", .35)), (40.5, "up2"), (42.5, ("down1", "down2", .6)), (45.5, ("up2", "down2", .3)), (47.5, "down2"),
        (50, "second"), (53, "lift"), (54, "peak"), (55, ("peak", "open", .5)), (57, "open"), (57.5, "open")]
# he gains, it takes some back, he gains: never still.  Up to the catch this is the fall from the brief, at full speed into his hand
EDGE = Curve([0, 6, 9, 12, 13.5, 15, 15.5, 16.5, 17.5, 19.5, 21, 24, 26, 29.5, 31.5, 35, 37, 40.5, 42.5, 45.5, 47.5, 49, 50, 50.5, 51, 52, 53, 54, 54.5, 57.5],
             [8.10, 7.96, 7.39, 5.86, 4.52, 2.64, 2.0, 1.75, 1.66, 2.05, 1.8, 2.6, 2.1, 3.0, 2.5, 3.4, 2.85, 3.8, 3.25, 4.0, 3.55, 3.75, 3.6, 3.75, 4.1, 4.95, 6.05, 7.2, 8.1, 8.1])
LAST, JUMP = 57.5, 7                                                     # the jumpscare goes on from its own frame 7, already past the block above the doorway
STEPS = [(11, 15.5, Q.STAND, Q.BRACE), (51, 54.5, Q.BRACE, Q.DRIVE)]     # the left foot: shoots back to brace him, stays planted for the whole fight, drives through with the throw
# in the fight the blow travels through him: hand first, then chest, hips, head, free arm (delay in frames)
LAG = dict(UT=.5, LT=.8, h=.9, N=1.1, H=1.4, LA=1.6, LE=1.9, LW=1.9)


def fight(f):
    """0 before the shutter hits his hand, 1 in the fight, 0 once the second hand has gripped."""
    return float(np.clip((f - CATCH) / 1.5, 0, 1) * np.clip((GRIP - f) / 2, 0, 1))


def tremble(f, k):
    """Several quick rhythms on top of each other, so that no moment of the fight is at rest."""
    t = f / 30
    return (np.sin(2 * np.pi * 6.7 * t + 1.7 * k) + .7 * np.sin(2 * np.pi * 10.3 * t + 2.9 * k) + .4 * np.sin(2 * np.pi * 14.9 * t + 4.1 * k)) / 1.5


def edge(f):
    return float(EDGE(f) + .055 * fight(f) * tremble(f, 0) * min(1, max(f - 17, 0) / 2))


def keys(R, wd, i, n):
    pickle.dump({k: Q.settle(R, Q.POSES[k])[0] for k in list(Q.POSES)[i::n]}, open(f"{wd}/keys{i}", "wb"))


def frame(R, K, f):
    mix = lambda k, g: g(k) if isinstance(k, str) else g(k[0]) * (1 - k[2]) + g(k[1]) * k[2]
    t = [a for a, _ in KEYS]
    at = lambda g, f=f: Curve(t, [mix(k, g) for _, k in KEYS])(f)
    lag = lambda k: next((x for n, x in LAG.items() if k.startswith(n)), 0) * fight(f)
    v = {k: float(at(lambda n: K[n][k], f - lag(k))) for k in Q.FREE}
    a = fight(f)
    for i, (k, x) in enumerate(dict(UTx=1.1, UTz=1.0, UTy=.8, LTx=.8, LTz=.7, Hx=1.6, Hy=1.8, Hz=1.2, LAx=2.5, LE=3.0, hx=.03, hy=.03, hz=.035).items()):
        v[k] += x * a * tremble(f - .6, i + 1)
    p = dict(edge=edge(f), tilt=float(at(lambda n: Q.POSES[n].get("tilt", 0))), jaw=float(at(lambda n: Q.POSES[n]["jaw"], f - a) + 2 * a * tremble(f, 9)), palm={}, palm_z={}, left=None, face=None, hip=None)
    t0, t1, u, w = STEPS[0] if f < 30 else STEPS[1]
    s = float(np.clip((f - t0) / (t1 - t0), 0, 1))
    e = s * s * (3 - 2 * s)
    p["feet"] = dict(R=u["R"], L=tuple(x + (y - x) * e for x, y in zip(u["L"], w["L"]))[:3] + (.35 * np.sin(np.pi * s),))
    if 15 <= f:                                                          # half a frame before the hit the hand is still on its way down, just ahead of the edge
        g = lambda n, i: Q.POSES[n]["palm"].get("R", (-1.0, 2.9))[i]
        p["palm"]["R"] = (float(at(lambda n: g(n, 0))), float(at(lambda n: g(n, 1))))
        p["palm_z"]["R"] = 2.3 if f < CATCH else min(p["edge"], 7.95)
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

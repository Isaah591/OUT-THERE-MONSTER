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

# frame (30 a second): key pose, or a mix of two
KEYS = [(0, "start"), (4, "start"), (10, "reach"), (14, "catch"), (18, "sag"), (30, "struggle"), (38, ("sag", "struggle")), (51, "struggle"), (72, "gain"),
        (79, "second"), (86, "load"), (90, "lift"), (94, "open"), (95, "open")]
EDGE = Curve([0, 6, 9, 12, 13.5, 14, 18, 30, 38, 51, 72, 79, 86, 88, 90, 93, 95], [8.10, 7.96, 7.39, 5.86, 4.52, 4.1, 3.8, 4.4, 4.0, 4.4, 5.3, 5.4, 5.2, 5.6, 6.9, 8.1, 8.1])
LAST, JUMP = 95, 7                                                       # the jumpscare goes on from its own frame 7, already past the block above the doorway
STEP = (57, 67)                                                          # the left foot steps up beside the right one


def edge(f):
    shake = 0.05 * (np.sin(f * 2.3) + .6 * np.sin(f * 3.9 + 1)) if 18 < f < 72 else 0.03 * np.sin(f * 2.7) if 72 <= f < 86 else 0
    return float(EDGE(f) + shake * min(1, (f - 18) / 4 if f > 18 else 0))


def keys(R, wd, i, n):
    pickle.dump({k: Q.settle(R, Q.POSES[k])[0] for k in list(Q.POSES)[i::n]}, open(f"{wd}/keys{i}", "wb"))


def frame(R, K, f):
    mix = lambda k, g: g(k) if isinstance(k, str) else (g(k[0]) + g(k[1])) / 2
    t = [a for a, _ in KEYS]
    at = lambda g: Curve(t, [mix(k, g) for _, k in KEYS])(f)
    v = {k: float(at(lambda n: K[n][k])) for k in Q.FREE}
    if 18 < f < 88:
        v["UTx"] += .5 * np.sin(f * 2.3)
        v["UTz"] += .4 * np.sin(f * 3.1)
    p = dict(edge=edge(f), jaw=float(at(lambda n: Q.POSES[n]["jaw"])), palm={}, palm_z={}, left=None, face=None, hip=None)
    s = float(np.clip((f - STEP[0]) / (STEP[1] - STEP[0]), 0, 1))
    e = s * s * (3 - 2 * s)
    a, b = Q.SIDE["L"], Q.SQUARE["L"]
    p["feet"] = dict(R=Q.SIDE["R"], L=tuple(x + (y - x) * e for x, y in zip(a, b))[:3] + (.4 * np.sin(np.pi * s),))
    if 10 <= f:                                                          # the right palm waits for the shutter, then stays on it
        g = lambda n, i: Q.POSES[n]["palm"].get("R", (-1.35, 2.6))[i]
        p["palm"]["R"] = (float(at(lambda n: g(n, 0))), float(at(lambda n: g(n, 1))))
        p["palm_z"]["R"] = 3.9 + .2 * (f - 10) / 4 if f < 14 else min(p["edge"], 7.95)
    if 79 <= f:
        g = lambda n, i: Q.POSES[n]["palm"].get("L", (1.6, 2.95))[i]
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
    for f in range(JUMP, 31):
        sc.frame_set(f)
        J[LAST + 1 + f - JUMP] = {b.name: np.array(b.matrix_basis) for b in j.pose.bones}, 4.25 * min(max((f - 4) / 3, 0), 1) ** 2
    bpy.ops.wm.open_mainfile(filepath=here)
    ao = bpy.data.objects[Q.ARM]
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    act = bpy.data.actions.new("ShutterBlockingRough")
    ao.animation_data_create()
    ao.animation_data.action = act
    ao.scale = (Q.S,) * 3
    shots = {}
    for f in range(LAST + 1 + len(J)):
        if f <= LAST:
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
    bpy.context.scene.render.fps = 30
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
        pickle.dump({f: frame(R, K, f)[::2] for f in range(i, LAST + 1, n)}, open(f"{wd}/part{i}", "wb"))
    else:
        build(R, ao, wd, *sys.argv[4:6])

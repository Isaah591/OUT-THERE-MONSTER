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

# Times are in frames of 1/30 s from the start of the shutter's fall; the motion itself is solved at 60 a second, so every half frame.
# at(t) turns seconds counted from his first movement, as in the brief for the timing, into such frames.
STRIKE, CATCH = 14, 15.5                                                 # his first movement (0.00 s); the hand meets the moving shutter (0.05 s)
at = lambda t: STRIKE + 30 * t
GRIP, OPEN, LAST, JUMP = at(1.7), 78, at(2.5), 7                    # the second hand has gripped and the throw starts at once; fully open; the jumpscare goes on from its own frame 7
KEYS = [(0, "start"), (STRIKE, "start"), (14.5, ("start", "catch", .1)), (15, ("start", "catch", .52)), (CATCH, "catch"), (at(.13), "driven"),
        (at(.24), ("driven", "legs", .25)), (at(.42), "legs"), (at(.62), "back"), (at(.8), "sag"), (at(.93), ("sag", "brace", .5)), (at(1.05), "brace"), (at(1.18), ("brace", "gain", .45)),
        (at(1.4), "gain"), (at(1.56), "reach"), (GRIP, "second"), (at(1.836), "explode"), (at(1.927), "drive"), (at(2.022), "lift"), (at(2.088), "peak"), (OPEN, "top"),
        (at(2.21), ("top", "open", .35)), (at(2.32), "open"), (LAST, "loom")]
# Up to the catch this is the fall from the brief, at full speed into his hand.  Then it stays near that height: its weight sinks it a little, he creeps it up, it sinks a little again
EDGE = Curve([0, 6, 9, 12, 13.5, 15, 15.5, at(.085), at(.13), at(.22), at(.42), at(.6), at(.8), at(.88), at(1.02), at(1.1), at(1.18), at(1.38), at(1.48), at(1.6), GRIP],
             [8.10, 7.96, 7.39, 5.86, 4.52, 2.64, 2.0, 1.82, 1.77, 1.79, 1.97, 2.09, 2.01, 2.03, 2.16, 2.20, 2.19, 2.47, 2.49, 2.46, 2.45])
POWER = 1.7                                                              # the throw: already faster than anything before it after 1/20 s, and faster and faster until the shutter slams into the top
STEPS = [(CATCH, 18, Q.STAND, Q.BRACE, .12), (at(1.88), at(2.12), Q.BRACE, Q.DRIVE, .35)]      # the left foot: driven out behind him by the blow, planted for the whole fight, through with the throw
# In the fight the load travels: when the shutter pushes, hand first, then chest, hips, head; when he pushes, legs and hips first and the chest after them (delay in frames)
LAG = dict(UT=.5, LT=.8, h=1.2, N=1.2, H=1.5, LA=1.3, LE=1.6, LW=1.6)
PUSH = Curve([CATCH, at(.13), at(.24), at(.55), at(.7), at(.82), at(.95), at(1.35), at(1.5), GRIP], [1, 1, -.7, -.5, 1, .8, -.7, -.4, .8, 0])


def fight(f):
    """0 before the shutter hits his hand, 1 in the fight, 0 once the second hand has gripped."""
    return float(np.clip((f - CATCH) / 1.5, 0, 1) * np.clip((GRIP - f) / 2, 0, 1))


def strain(f):
    """How hard he shakes: from the blow until the moment the second hand grips, never less than 3/4."""
    return float(np.clip((f - CATCH) / 1.5, 0, 1) * np.clip(GRIP + .5 - f, 0, 1) * (.8 + .2 * np.sin(f / 30 * 7 + 1)))


def tremble(f, k):
    """Several quick rhythms on top of each other: muscles at their limit."""
    t = f / 30
    return (np.sin(2 * np.pi * 6.7 * t + 1.7 * k) + .7 * np.sin(2 * np.pi * 10.3 * t + 2.9 * k) + .4 * np.sin(2 * np.pi * 14.9 * t + 4.1 * k)) / 1.5


def adjust(f, k):
    """Slower, uneven: he settles his weight, turns the elbow in, drops the shoulder, tries again."""
    t = f / 30
    return (np.sin(2 * np.pi * 1.55 * t + 2.3 * k) + .6 * np.sin(2 * np.pi * 2.7 * t + 1.1 * k + 1)) / 1.3


def edge(f):
    if f > GRIP:
        return float(EDGE(GRIP) + (C.OPENING - EDGE(GRIP)) * min((f - GRIP) / (OPEN - GRIP), 1) ** POWER)
    return float(EDGE(f) + .008 * strain(f) * tremble(f, 0))             # a shiver, no more: the weight is far too great to bounce


def keys(R, wd, i, n):
    pickle.dump({k: Q.settle(R, Q.POSES[k])[0] for k in list(Q.POSES)[i::n]}, open(f"{wd}/keys{i}", "wb"))


def frame(R, K, f):
    mix = lambda k, g: g(k) if isinstance(k, str) else g(k[0]) * (1 - k[2]) + g(k[1]) * k[2]
    t = [a for a, _ in KEYS]
    val = lambda g, f=f: Curve(t, [mix(k, g) for _, k in KEYS])(f)
    lag = lambda k: next((x for n, x in LAG.items() if k.startswith(n)), 0) * fight(f) * float(PUSH(np.clip(f, CATCH, GRIP)))
    v = {k: float(val(lambda n: K[n][k], f - lag(k))) for k in Q.FREE}
    a = strain(f)
    for i, (k, x) in enumerate(dict(UTx=1.0, UTz=1.0, UTy=.8, LTx=.65, LTz=.6, Hx=1.0, Hy=1.1, Hz=.8, LAx=1.2, LE=1.6, RAy=1.2, hx=.036, hy=.036, hz=.043).items()):
        v[k] += x * a * tremble(f - .6, i + 1)
    a, b, c = (fight(f) * adjust(f, k) for k in (0, 1, 2))
    for k, x in dict(hx=-.16 * a, hy=.12 * c, hz=-.1 * b, LTz=2.4 * a, UTz=2 * b, UTy=2.4 * a, LTx=2 * b, RAy=5 * a, Hz=-1.5 * b, Hy=2 * c, LAx=2 * c, LE=3 * a).items():
        v[k] += x
    p = dict(edge=edge(f), tilt=float(val(lambda n: Q.POSES[n].get("tilt", 0))), jaw=float(max(val(lambda n: Q.POSES[n]["jaw"]) + strain(f) * tremble(f, 9), 0)), palm={}, palm_z={}, left=None, face=None, hip=None)
    t0, t1, u, w, up = STEPS[0] if f < 30 else STEPS[1]
    s = float(np.clip((f - t0) / (t1 - t0), 0, 1))
    e = s * (2 - s) if f < 30 else s * s * (3 - 2 * s)                   # the blow throws it back at once
    heel = [float(val(lambda n: (*Q.POSES[n]["feet"][k], 0)[4])) for k in "RL"]
    p["feet"] = dict(R=(*u["R"], heel[0]), L=tuple(x + (y - x) * e for x, y in zip(u["L"], w["L"]))[:3] + (up * np.sin(np.pi * s), heel[1]))
    if CATCH <= f:
        g = lambda n, i: Q.POSES[n]["palm"].get("R", (-1.0, 2.9))[i]
        p["palm"]["R"] = (float(val(lambda n: g(n, 0))), float(val(lambda n: g(n, 1))))
        p["palm_z"]["R"] = min(p["edge"], 7.95)
        w = strain(f)                                                    # the hand works under the edge: it slips a little and digs in again
        p["palm"]["R"] = (p["palm"]["R"][0] + w * (.07 * adjust(f, 3) + .015 * tremble(f, 10)), p["palm"]["R"][1] + w * .04 * adjust(f, 4))
        p["tilt"] += w * (.05 * adjust(f, 5) + .02 * tremble(f, 11))
    if GRIP - .5 <= f:                                                   # it comes up from below and closes on the edge
        g = lambda n, i: Q.POSES[n]["palm"].get("L", (1.4, 2.9))[i]
        p["palm"]["L"] = (float(val(lambda n: g(n, 0))), float(val(lambda n: g(n, 1))))
        p["palm_z"]["L"] = min(p["edge"], 7.95) - .08 * max(GRIP - f, 0)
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

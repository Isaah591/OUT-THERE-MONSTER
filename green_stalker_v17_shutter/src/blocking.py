"""The motion through the key poses for both endings (approved; build_final.py makes the final clips from it).
fail: he gets his second hand on it and throws it open, then the approved jumpscare from its 7th frame.   safe: he loses his grip and it slams shut.
Both are the same, frame by frame, up to SPLIT.

    python blocking.py keys  <V17 game .blend> <work dir> <i> <n>                 solve every n-th key pose, starting at i
    python blocking.py part  <V17 game .blend> <work dir> <i> <n> <fail|safe>     solve every n-th frame, starting at i (safe: from SPLIT on)
    python blocking.py build <V17 game .blend> <work dir> <jumpscare V6 .blend> <out.blend> <fail|safe>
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
SPLIT = at(1.2)                                                          # up to here both endings are the same frames
GRIP, RELEASE, OPEN = at(1.7), 72, 74                                    # fail: the second hand has gripped and the throw starts at once; the shutter leaves his hands; it is fully open
SLIP, SHUT = at(1.65), at(1.85)                                          # safe: the hand slips off the edge and the shutter drops; it slams shut
LAST, JUMP = at(2.5), 7                                                  # the end of both; the jumpscare goes on from its own frame 7
HOLD = dict(fail=GRIP, safe=SLIP)                                        # the end of the one-handed push
_push = [(0, "start"), (STRIKE, "start"), (14.5, ("start", "catch", .1)), (15, ("start", "catch", .52)), (CATCH, "catch"), (at(.13), "driven"), (at(.36), "set"), (at(.82), "push"),
         (at(1.27), "grind"), (at(1.36), ("grind", "strain", .22))]
KEYS = dict(fail=_push + [(at(1.52), "reach"), (GRIP, "second"), (68.5, "explode"), (70.5, "drive"), (RELEASE, "release"), (73.5, "follow"), (75, "snap"), (at(2.12), "overhead"), (at(2.3), "face"), (LAST, "loom")],
            safe=_push + [(SLIP, "strain"), (at(1.74), "lost"), (SHUT, "slam"), (at(2.0), "recoil"), (at(2.2), ("recoil", "after", .5)), (LAST, "after")])
# Up to the catch this is the fall from the brief, at full speed into his hand.  He stops it within 0.13 studs, and from there it only ever goes up: slowly, now a little faster, now a little
# slower, as the weight and his push nearly balance, but it never stops and never sinks
_edge = [(0, 8.10), (6, 7.96), (9, 7.39), (12, 5.86), (13.5, 4.52), (15, 2.64), (15.5, 2.0), (at(.085), 1.90), (at(.13), 1.87), (at(.22), 1.885), (at(.32), 1.92), (at(.44), 2.01), (at(.56), 2.13),
         (at(.68), 2.19), (at(.8), 2.28), (at(.92), 2.42), (at(1.04), 2.50), (at(1.15), 2.61), (at(1.27), 2.77), (at(1.36), 2.84)]
EDGE = {e: Curve(*zip(*_edge, *k)) for e, k in dict(fail=[(at(1.46), 2.93), (at(1.58), 3.07), (GRIP, 3.2)], safe=[(at(1.46), 2.95), (at(1.56), 3.06), (SLIP, 3.14)]).items()}
# The push is a row of heaves without a gap between them: he gathers himself under the weight (-1), then drives up with legs, back and shoulder (+1), and that is when the shutter rises faster
HEAVE = Curve([CATCH, at(.13), at(.32), at(.52), at(.68), at(.88), at(1.04), at(1.24), at(1.38), at(1.54), GRIP, LAST], [0, 0, -1, 1, -1, 1, -1, 1, -.7, .7, 0, 0])
POWER = 1.9                                                              # the throw: faster and faster until the shutter slams into the top
STEPS = [(CATCH, 18, Q.STAND, Q.BRACE, .12), dict(fail=(at(1.8), at(2.06), Q.BRACE, Q.DRIVE, .3), safe=(at(2.02), at(2.36), Q.BRACE, Q.STAND, .2))]      # the left foot: thrown back by the blow, planted for the whole push, then forward
# The blow goes through him hand first, then chest, then hips.  When he pushes it is the other way round: legs and hips lead, then the back, then the shoulder, the shutter last (frames)
LAG = dict(UT=.6, LT=1.2, h=2.0)
WAY = Curve([CATCH, at(.1), at(.3), at(.5), LAST], [1, 1, -1, -1, -1])
DRAG = dict(N=.5, H=.8, LA=1.3, LE=1.6, LW=1.6)                          # head and free arm come after him


def fight(f, e):
    """0 before the shutter hits his hand, 1 in the push, then 0 again: he settles into the two-handed grip, or his strength runs on for a moment after the slip."""
    x = (GRIP - f) / 5 if e == "fail" else (SLIP + 4 - f) / 4
    return float(np.clip((f - CATCH) / 1.5, 0, 1) * np.clip(x, 0, 1))


def strain(f, e):
    """How hard his muscles quiver: from the blow until the end of the push."""
    return float(np.clip((f - CATCH) / 1.5, 0, 1) * np.clip(HOLD[e] + .5 - f, 0, 1))


def tremble(f, k):
    """Several quick rhythms on top of each other: muscles at their limit."""
    t = f / 30
    return (np.sin(2 * np.pi * 6.7 * t + 1.7 * k) + .7 * np.sin(2 * np.pi * 10.3 * t + 2.9 * k) + .4 * np.sin(2 * np.pi * 14.9 * t + 4.1 * k)) / 1.5


def edge(f, e):
    if e == "fail" and f > GRIP:
        return float(EDGE[e](GRIP) + (C.OPENING - EDGE[e](GRIP)) * min((f - GRIP) / (OPEN - GRIP), 1) ** POWER)
    if e == "safe" and f > SLIP:                                         # nothing holds it any more: it drops, faster and faster
        return float(EDGE[e](SLIP) * (1 - min((f - SLIP) / (SHUT - SLIP), 1) ** 2))
    return float(EDGE[e](f))


def keys(R, wd, i, n):
    for k in list(Q.POSES)[i::n]:
        at_, name = repr(Q.POSES[k]), f"{wd}/key_{k}"                    # a pose that has not changed is not solved again
        if os.path.exists(name) and pickle.load(open(name, "rb"))[0] == at_:
            continue
        v, _, W, _ = Q.settle(R, dict(Q.POSES[k]))
        q = {s: (W[m + "Hand"] @ [0, .95, 0, 1])[:3] * Q.S for s, m in (("L", "Left"), ("R", "Right"))}
        pickle.dump((at_, {k: v, "at " + k: {s: (float(p[0]), float(-p[1]), float(p[2])) for s, p in q.items()}}), open(name, "wb"))      # the angles, and where the ends of the hands are


def frame(R, K, f, e):
    mix = lambda k, g: g(k) if isinstance(k, str) else g(k[0]) * (1 - k[2]) + g(k[1]) * k[2]
    t = [a for a, _ in KEYS[e]]
    val = lambda g, f=f: Curve(t, [mix(k, g) for _, k in KEYS[e]])(f)
    of = lambda D, k: next((x for n, x in D.items() if k.startswith(n)), 0)
    lag = lambda k: (of(LAG, k) * float(WAY(max(f, CATCH))) + of(DRAG, k)) * fight(f, e)
    when = lambda k: f - lag(k) if e == "fail" else min(f - lag(k), SLIP if f <= SLIP else f)      # the slip surprises him: nothing leads it
    v = {k: float(val(lambda n: K[n][k], when(k))) for k in Q.FREE}
    a = strain(f, e)
    for i, (k, x) in enumerate(dict(UTx=.3, UTz=.3, UTy=.25, LTx=.2, LTz=.2, Hx=.35, Hy=.35, Hz=.25, LAx=.4, LE=.5, RAy=.4).items()):
        v[k] += x * a * tremble(f - .6, i + 1)
    if STRIKE < f < CATCH:                                               # the striking arm passes clear of his thigh
        v["RAz"] += 5
    legs, back, arm = (fight(f, e) * float(HEAVE(np.clip(f + d, CATCH, LAST))) for d in (1.2, .3, -.6))      # legs first, then the back, then shoulder and elbow
    for k, x in dict(hz=.05 * legs, hy=.06 * legs, LTx=-2.2 * back, UTx=-1.5 * back, LTy=1.8 * back, UTy=1.6 * arm, LTz=-1.6 * back, Hx=-2.5 * arm, Hz=1.2 * arm, RE=-11 * (fight(f, e) - arm), LE=-4 * arm, LAx=2 * arm).items():
        v[k] += x
    p = dict(edge=edge(f, e), tilt=float(val(lambda n: Q.POSES[n].get("tilt", 0))), jaw=float(max(val(lambda n: Q.POSES[n]["jaw"]) + .4 * strain(f, e) * tremble(f, 9), 0)), palm={}, palm_z={}, left=None, face=None, hip=None)
    t0, t1, u, w, up = STEPS[0] if f < 30 else STEPS[1][e]
    s = float(np.clip((f - t0) / (t1 - t0), 0, 1))
    g = s * (2 - s) if f < 30 else s * s * (3 - 2 * s)                   # the blow throws it back at once
    heel = [float(val(lambda n: (*Q.POSES[n]["feet"][k], 0)[4])) for k in "RL"]
    heel[1] = max(heel[1] + 2.5 * legs, 0)
    p["feet"] = dict(R=(*u["R"], heel[0]), L=tuple(x + (y - x) * g for x, y in zip(u["L"], w["L"]))[:3] + (up * np.sin(np.pi * s), heel[1]))
    if CATCH <= f <= (RELEASE if e == "fail" else SLIP):
        g = lambda n, i: Q.POSES[n]["palm"].get("R", (-1.0, 2.9))[i]
        p["palm"]["R"] = (float(val(lambda n: g(n, 0))), float(val(lambda n: g(n, 1))))
        p["palm_z"]["R"] = min(p["edge"], 7.95)
    if e == "fail" and GRIP <= f <= RELEASE:                             # both palms under the edge
        g = lambda n, i: Q.POSES[n]["palm"].get("L", (1.4, 2.9))[i]
        p["palm"]["L"] = (float(val(lambda n: g(n, 0))), float(val(lambda n: g(n, 1))))
        p["palm_z"]["L"] = min(p["edge"], 7.95)
    p["want"] = {k: (x, 4) for k, x in v.items() if k[0] != "h"}
    if e == "fail" and f > RELEASE:                                      # off the shutter: the hands follow a path through the air, the arms go with them
        for s, n in (("L", "left"), ("R", "right")):
            x, y, z = (float(val(lambda n: K["at " + n][s][i])) for i in range(3))
            under = K["at release"][s][2] - Q.POSES["release"]["edge"] - .06      # as far below the edge as when it left them, until they are clear of the doorway
            p[n] = x, y, min(z, p["edge"] + under) if y > 1.75 else z
            p["want"].update({s + k: (v[s + k], 1) for k in ("Ax", "Ay", "Az", "E")})
        p["firm"] = 4
    if e == "fail" and at(1.36) < f < GRIP:                          # the second hand's way to the edge
        p["left"], p["firm"] = tuple(float(val(lambda n: K["at " + n]["L"][i])) for i in range(3)), 7 * min((f - at(1.36)) / 5, 1)
    if e == "safe" and SLIP < f <= at(2):                                # off the edge: the hand shoots back, clear of the falling shutter
        p["right"], p["firm"] = tuple(float(val(lambda n: K["at " + n]["R"][i])) for i in range(3)), 6
        p["want"].update({"R" + k: (v["R" + k], 1) for k in ("Ax", "Ay", "Az", "E")})
    p["want"].update({k: (v[k], 60) for k in ("hx", "hy", "hz")})
    v, B, W, s = Q.settle(R, p, v, 1e-4)
    return p, v, B


def frames(wd, e):
    F = {}
    for n in os.listdir(wd):
        if n.startswith("part_" + e):
            F.update(pickle.load(open(f"{wd}/{n}", "rb")))
    return F


def build(R, ao, wd, jump, out, e):
    F = {**{f: x for f, x in frames(wd, "fail").items() if f <= SPLIT * 2}, **frames(wd, e)}
    here = bpy.data.filepath
    bpy.ops.wm.open_mainfile(filepath=jump)
    j, sc = bpy.data.objects[Q.ARM], bpy.context.scene
    J = {}
    N = int(LAST * 2) + 1                                                # from here on everything is counted in 1/60 s
    for i in range((30 - JUMP) * 2 + 1 if e == "fail" else 0):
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
            shots[f] = dict(edge=max(F[f][0]["edge"], C.CLOSED))
        else:                                                            # as 2_FullJumpscare_LocalScript.lua places it for a player standing here
            B, tr = J[f]
            y = -(C.CAM_AHEAD + C.JUMP_BACK - 9.5 * Q.S) - tr * Q.S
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
            if f.startswith("key_"):
                K.update(pickle.load(open(f"{wd}/{f}", "rb"))[1])
        e = sys.argv[6]
        pickle.dump({f: frame(R, K, f / 2, e)[::2] for f in range(i + (0 if e == "fail" else int(SPLIT * 2)), int(LAST * 2) + 1, n)}, open(f"{wd}/part_{e}{i}", "wb"))
    else:
        build(R, ao, wd, *sys.argv[4:7])

"""Checks the motion of one ending frame by frame, on the meshes Blender itself deforms, and that rig and model are the V17 originals.

    python check.py <fail|safe> <reference scene .blend> <GreenStalkerV17.fbx> <out.json> <json files written by visible.py ...>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, addon_utils
import scene as C, poses as Q, blocking as B
end, blend, fbx, out = sys.argv[1:5]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("io_scene_fbx")
bpy.ops.import_scene.fbx(filepath=fbx)


def grab():
    ao = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    bones = {b.name: (b.parent.name if b.parent else "", np.array(b.head_local)) for b in ao.data.bones}
    sizes = {o.name: (len(o.data.polygons), (lambda v: np.array([v.min(0), v.max(0)]))(np.array([v.co[:] for v in o.data.vertices]))) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(Q.ARM)}
    return ao, bones, sizes


a0, b0, m0 = grab()
fbx_scale = [round(v, 5) for v in a0.scale]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
ao, b1, m1 = grab()
ok, R = {}, {}
ok["same 20 bones, parents and joint positions as your FBX (unscaled)"] = b0.keys() == b1.keys() and all(b0[k][0] == b1[k][0] and np.abs(b0[k][1] - b1[k][1]).max() < 1e-4 for k in b0)
ok["same 8 meshes, same triangle counts and size as your FBX"] = m0.keys() == m1.keys() and len(m1) == 8 and all(m0[k][0] == m1[k][0] and np.abs(m0[k][1] - m1[k][1]).max() < 1e-3 for k in m0)
ok["the FBX itself is at scale 1; 1.238 is applied once, on the object"] = fbx_scale == [1, 1, 1] and all(abs(v - 1.238) < 1e-6 for v in ao.scale) and all(tuple(o.scale) == (1, 1, 1) for o in ao.children)
g = lambda n: np.array(ao.matrix_world @ ao.data.bones[n].head_local)
R["shoulder joints above Root"], R["eyes above Root"] = round(float((g("LeftUpperArm") + g("RightUpperArm"))[2] / 2), 3), round(float((g("LeftEye") + g("RightEye"))[2] / 2), 3)
ok["shoulders 7.8 and eyes 9.5 studs above Root, within 0.05"] = abs(R["shoulder joints above Root"] - 7.8) < .05 and abs(R["eyes above Root"] - 9.5) < .05
F = {}
for n in sys.argv[5:]:
    F.update({int(k): v for k, v in json.load(open(n)).items()})
HIT, SPLIT, GRIP, RELEASE, OPEN, SLIP, SHUT, END, ZERO = (int(round(2 * t)) for t in (B.CATCH, B.SPLIT, B.GRIP, B.RELEASE, B.OPEN, B.SLIP, B.SHUT, B.LAST, B.STRIKE))      # frames of 1/60 s; ZERO: his first movement
HOLD = GRIP if end == "fail" else SLIP                                   # the end of the one-handed push
sec = lambda f: round((f - ZERO) / 60, 2)
assert sorted(F) == list(range(END + 1))
E = np.array([max(B.edge(f / 2, end), C.CLOSED) for f in range(END + 1)])               # the same as in the scene (checked below), unrounded
J = {n: np.array([F[f]["joints"][n] for f in range(END + 1)]) for n in F[0]["joints"]}
hand = lambda f, s: F[f]["hand"][s]
sh = bpy.data.objects["REF_Shutter"]
good = []
for f in range(0, END + 1, 5):
    sc.frame_set(f)
    good.append(np.abs(np.array(sh.matrix_world.translation) - [0, -3, E[f] + 5.15]).max() < .001)
ok["the shutter is 9.25 x 10.3 x 1.1, 3 studs ahead of Root, and never above 8.1"] = all(good) and np.abs(np.array(sh.dimensions) - [9.25, 1.1, 10.3]).max() < 1e-4 and E.max() <= 8.1
ok["every frame: nothing goes into the shutter, the block, the walls or the floor"] = not any(F[f]["clip"] for f in F)
moved = {n: np.linalg.norm(X - X[0], axis=1) for n, X in J.items()}
START = min(f for f in range(HIT) if max(m[f + 1] for m in moved.values()) > .02)
R["CATCH: seconds from his first movement to the hit"] = round((HIT - START) / 60, 3)
ok["catch: no preparation: until 0.05 s before the hit no part of him has moved (0.02 studs), arms hanging"] = HIT - START <= 3 and hand(START, "Right")["lowest"] < 3
first = min(f for f in F if hand(f, "Right")["under"] > 0)
ok["catch: his hand is not under the shutter in any frame before the hit"] = first == HIT
R["CATCH: how much of his right arm the player sees, %, frame by frame (1/60 s) up to the hit"] = [F[f]["arm_seen"] for f in range(HIT - 8, HIT + 1)]
R["CATCH: height, and speed of the shutter at the hit (studs/s)"] = [round(float(E[HIT]), 2), round(float(E[HIT - 1] - E[HIT]) * 60, 1)]
R["CATCH: hand joint's fastest, studs/s"] = round(float(np.linalg.norm(np.diff(J["RightHand"][:HIT + 1], axis=0), axis=1).max() * 60), 1)
ok["catch: at 2 studs (within 0.1), with the shutter still at full speed"] = abs(E[HIT] - 2) < .1 and E[HIT - 1] - E[HIT] >= .95 * -np.diff(E[:HIT + 1]).min()
low = HIT + int(E[HIT:HIT + 12].argmin())
R["CATCH: it still sinks by, studs, before he has it"] = round(float(E[HIT] - E[low]), 2)
ok["catch: he stops it within 0.15 studs of where his hand meets it"] = E[HIT] - E[low] <= .15
push = np.diff(E[low + 4:HOLD + 1]) * 60                                 # studs/s, the one-handed push
R["PUSH: from .. to, seconds"], R["PUSH: the shutter's edge from .. to"] = [sec(low), sec(HOLD)], [round(float(E[low]), 2), round(float(E[HOLD]), 2)]
R["PUSH: the shutter's slowest, typical and fastest speed, studs/s"] = [round(float(v), 2) for v in (push.min(), np.median(push), push.max())]
ok["push: the shutter only ever rises: it never stops and never sinks, not in one frame"] = push.min() > 0
ok["push: slow and steady: 1 to 1.5 studs in all, never faster than 2 studs/s"] = 1 <= E[HOLD] - E[low] <= 1.5 and push.max() <= 2
slow, fast, rise = {}, {}, {}
for n, X in J.items():                                                   # the calmest 1/10 s of the push, its fastest frame, and how far it comes up
    d = np.linalg.norm(np.diff(X, axis=0), axis=1) * 60
    slow[n] = round(float(min(d[f:f + 6].mean() for f in range(low + 6, HOLD - 6))), 2)
    fast[n], rise[n] = round(float(d[low + 6:HOLD - 1].max()), 1), round(float(X[SPLIT, 2] - X[low, 2]), 2)
R["PUSH: slowest 1/10 s of each part, studs/s"], R["PUSH: fastest frame of each part, studs/s"], R["PUSH: how far each part has come up by the split, studs"] = slow, fast, rise
ok["push: no part of him stops, not even for 1/10 s"] = min(slow.values()) >= .3
ok["push: his whole body goes up with it: hips 0.4 studs or more, chest 0.4, working shoulder 0.8, by the time the endings part"] = rise["LowerTorso"] >= .4 and rise["UpperTorso"] >= .4 and rise["RightUpperArm"] >= .8
ok["push: restrained: hips, chest and working shoulder never faster than 6.5 studs/s"] = max(fast[n] for n in ("LowerTorso", "UpperTorso", "RightUpperArm")) <= 6.5
gap = lambda s, a, b: max(abs(hand(f, s)["gap"]) if hand(f, s)["gap"] is not None else 9 for f in range(a, b + 1))
gone = min(f for f in F if F[f]["head_seen"] == 0)
S, H = J["RightUpperArm"][:, 2], J["LowerTorso"][:, 2]
if end == "fail":
    R["TIMING, seconds from his first movement: hit / second hand grips and throw starts / shutter leaves his hands / fully open / both eyes seen / end"] = [sec(f) for f in (HIT, GRIP, RELEASE, OPEN, min(f for f in range(OPEN, END + 1) if F[f]["eyes_seen"] == 2), END)]
    ok["timing: grip at 1.7 s, fully open by 2.05 s, his face by 2.35 s, end at 2.5 s"] = sec(GRIP) == 1.7 and sec(OPEN) <= 2.05 and F[ZERO + 141]["eyes_seen"] == 2 and sec(END) == 2.5
    ok["one hand holds it alone until the second is there: the left hand is not under the shutter before 1.6 s"] = all(hand(f, "Left")["under"] == 0 for f in range(HIT, ZERO + 96))
    T = np.diff(E[GRIP:OPEN + 1]) * 60
    R["THROW: seconds, and the shutter's fastest speed, studs/s"], R["THROW: that is so many times its fastest speed in the push"] = [round((OPEN - GRIP) / 60, 2), round(float(T.max()), 1)], round(float(T.max() / push.max()), 1)
    ok["throw: starts on the very next frame after the grip, gets faster and faster, and is open within 0.35 s"] = bool((np.diff(T) > 0).all()) and T[0] > 0 and OPEN - GRIP <= 21
    ok["throw: at least 15 times as fast as anything in the push"] = T.max() >= 15 * push.max()
    R["palm to the edge at worst: right from the hit, left from the grip, to the release"] = [gap("Right", HIT, RELEASE), gap("Left", GRIP, RELEASE)]
    ok["the right palm never leaves the edge from the hit to the release, nor the left from its grip (within 0.05 studs)"] = max(R["palm to the edge at worst: right from the hit, left from the grip, to the release"]) < .05
    R["THROW: hips, shoulders and hands rise by, studs"] = [round(float(X[GRIP:END + 1].max() - X[GRIP]), 2) for X in (H, (S + J["LeftUpperArm"][:, 2]) / 2, (J["RightHand"][:, 2] + J["LeftHand"][:, 2]) / 2)]
    ok["throw: the whole body drives it: hips rise 0.9 studs or more, shoulders 1.9 or more"] = min(np.array(R["THROW: hips, shoulders and hands rise by, studs"])[:2] - [.9, 1.9]) >= 0
    wrist = min(J["RightHand"][ZERO + 124:ZERO + 134, 2].max(), J["LeftHand"][ZERO + 124:ZERO + 134, 2].max())
    R["THROW: both wrists get as high as, studs (eyes 10.2)"] = round(float(wrist), 2)
    ok["throw: both hands finish overhead, wrists 10.5 studs up or more"] = wrist >= 10.5
    seen = min(f for f in range(gone, END + 1) if F[f]["head_seen"] > 0)
    R["HEAD: nothing of it seen from .. to, seconds"] = [sec(gone), sec(seen - 1)]
    ok["the player sees nothing of his head from before the catch until 1/60 s before the shutter is fully open"] = gone < ZERO and seen >= OPEN - 1
else:
    R["TIMING, seconds from his first movement: hit / the hand slips off / slammed shut / end"] = [sec(f) for f in (HIT, SLIP, SHUT, END)]
    ok["the second hand never touches the shutter"] = all(hand(f, "Left")["under"] == 0 for f in range(END + 1))
    R["palm to the edge at worst, from the hit to the slip"] = gap("Right", HIT, SLIP)
    ok["the palm never leaves the edge from the hit to the slip (within 0.05 studs)"] = R["palm to the edge at worst, from the hit to the slip"] < .05
    R["SLIP: the hand is out from under the shutter after, seconds"] = round((min(f for f in range(SLIP, END) if hand(f, "Right")["under"] == 0) - SLIP) / 60, 2)
    D = -np.diff(E[SLIP:SHUT + 1]) * 60
    R["SLIP: the shutter falls for, seconds, and hits the floor at, studs/s"] = [round((SHUT - SLIP) / 60, 2), round(float(D[-1]), 1)]
    ok["slip: the shutter drops from the very next frame, faster and faster, and is shut within 0.25 s"] = bool((np.diff(D[:-1]) > 0).all()) and D[0] > 0 and SHUT - SLIP <= 15 and E[SHUT] == C.CLOSED
    ok["it stays shut"] = bool((E[SHUT:] == C.CLOSED).all())
    ok["the player never sees his head from before the catch on"] = gone < ZERO and all(F[f]["head_seen"] == 0 for f in range(gone, END + 1))
if end == "fail":                                                        # the approved jumpscare, as the game script places it
    over = 0.0
    for f in range(END + 1, sc.frame_end + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for o in ao.children:
            e = o.evaluated_get(dg)
            v = np.array([e.matrix_world @ x.co for x in e.to_mesh().vertices])
            e.to_mesh_clear()
            v = v[np.abs(v[:, 1] + C.SHUTTER_AHEAD) < C.WALL_T / 2]
            over = max(over, float((v[:, 2] - C.OPENING).max()) if len(v) else 0)
    R["JUMPSCARE: frames, and how far any of him goes into the block above the door"] = [sc.frame_end - END, round(over, 3)]
    ok["jumpscare: from its first frame on he is clear of the block above the door"] = over == 0 and sc.frame_end - END == 47
low = min(F, key=lambda f: F[f]["hips"])
R["lowest hips (standing 5.0), at"] = [F[low]["hips"], sec(low)]
ok["he never squats (hips at 3.6 studs or higher; the rejected poses had 2.3 to 2.9)"] = F[low]["hips"] >= 3.6
for k, v in ok.items():
    print("PASS" if v else "FAIL", k)
for k, v in R.items():
    print("R", k, json.dumps(v))
json.dump({"checks": {k: bool(v) for k, v in ok.items()}, "measured": R}, open(out, "w"), indent=1)

"""Checks the rough motion frame by frame, on the meshes Blender itself deforms, and that rig and model are the V17 originals.

    python check.py <reference scene .blend> <GreenStalkerV17.fbx> <out.json> <json files written by visible.py ...>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, addon_utils
import scene as C, poses as Q, blocking as B
blend, fbx, out = sys.argv[1:4]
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
for n in sys.argv[4:]:
    F.update({int(k): v for k, v in json.load(open(n)).items()})
HIT, GRIP, OPEN, END = (int(2 * t) for t in (B.CATCH, B.GRIP, 54.5, B.LAST))      # frames of 1/60 s
assert sorted(F) == list(range(END + 1))
E = np.array([F[f]["edge"] for f in range(END + 1)])
J = {n: np.array([F[f]["joints"][n] for f in range(END + 1)]) for n in F[0]["joints"]}
hand = lambda f, s: F[f]["hand"][s]
sh = bpy.data.objects["REF_Shutter"]
good = []
for f in range(0, END + 1, 5):
    sc.frame_set(f)
    good.append(np.abs(np.array(sh.matrix_world.translation) - [0, -3, F[f]["edge"] + 5.15]).max() < .006)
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
down = E[HIT:HIT + 9].min()
i1 = 40 + int(E[40:60].argmax())
i2 = i1 + int(E[i1:72].argmin())
i3 = i2 + int(E[i2:GRIP].argmax())
R["FIGHT: driven down to / he forces it up to / it pushes him down to / he gains to / he has lost to, as the second hand grips"] = [round(float(v), 2) for v in (down, E[i1], E[i2], E[i3], E[GRIP])]
R["FIGHT: the same, seconds"] = [round(f / 60, 2) for f in (HIT + int(E[HIT:HIT + 9].argmin()), i1, i2, i3, GRIP)]
ok["fight: weight drives him down, he forces it up, it pushes him down, he gains ground, he loses some"] = E[HIT] - down > .25 and E[i1] - down > .6 and E[i1] - E[i2] > .35 and E[i3] - E[i2] > 1.2 and E[i3] - E[GRIP] > .25
S = J["RightUpperArm"][:, 2]
R["FIGHT: his right shoulder's height at the hit and at those five moments"] = [round(float(S[f]), 2) for f in (HIT, HIT + 5, i1, i2, i3, GRIP)]
slow, fast = {}, {}
for n, X in dict(J, shutter=np.c_[0 * E, 0 * E, E]).items():             # the calmest 1/15 s between the hit and the second hand's grip, and the fastest frame
    v = np.linalg.norm(np.diff(X, axis=0), axis=1) * 60
    slow[n] = round(float(min(v[f:f + 4].mean() for f in range(HIT, GRIP - 3))), 1)
    fast[n] = [round(float(np.median(v[HIT + 5:GRIP])), 1), round(float(v[HIT + 5:GRIP].max()), 1)]
R["FIGHT: slowest 1/15 s of each part, studs/s"], R["FIGHT: typical and fastest speed of each part, studs/s"] = slow, fast
ok["fight: no part of him and not the shutter comes to rest, not even for 1/15 s (1 stud/s or more)"] = min(slow.values()) >= 1
ok["fight: restrained: hips, chest and working shoulder never faster than 12 studs/s (last preview: 18, 17 and 26)"] = max(fast[n][1] for n in ("LowerTorso", "UpperTorso", "RightUpperArm")) <= 12
gap = lambda s, a, b: max(abs(hand(f, s)["gap"]) if hand(f, s)["gap"] is not None else 9 for f in range(a, b))
R["palm to the edge at worst: right from the hit, left from the grip"] = [gap("Right", HIT, OPEN), gap("Left", GRIP, OPEN)]
ok["the right palm never leaves the edge from the hit to the throw, nor the left from its grip (within 0.05 studs)"] = max(R["palm to the edge at worst: right from the hit, left from the grip"]) < .05
ok["throw: starts on the very next frame after the grip, never stops, and is open within 0.2 s"] = bool((np.diff(E[GRIP:OPEN + 1]) > 0).all()) and OPEN - GRIP <= 12
R["THROW: seconds, and fastest studs/s"] = [round((OPEN - GRIP) / 60, 2), round(float(np.diff(E[GRIP:OPEN + 1]).max() * 60), 1)]
half = min(f for f in range(GRIP, OPEN + 1) if E[f] > (E[GRIP] + C.OPENING) / 2)
H = J["LowerTorso"][:, 2]
R["THROW: when the shutter is half way, his legs have done this share of their lift"] = round(float((H[half] - H[GRIP]) / (H[GRIP:OPEN + 1].max() - H[GRIP])), 2)
R["THROW: hips and shoulders rise by, studs"] = [round(float(X[GRIP:OPEN + 1].max() - X[GRIP]), 2) for X in (H, (S + J["LeftUpperArm"][:, 2]) / 2)]
ok["throw: legs and back drive it: hips rise 0.9 studs or more, shoulders 1.5 or more"] = min(np.array(R["THROW: hips and shoulders rise by, studs"]) - [.9, 1.5]) >= 0
gone = min(f for f in F if F[f]["head_seen"] == 0)
R["HEAD: nothing of it seen from .. to, seconds"] = [round(gone / 60, 2), round((OPEN - 1) / 60, 2)]
ok["the player sees nothing of his head from 0.35 s until the shutter is fully open, then both eyes"] = gone <= 21 and all(F[f]["head_seen"] == 0 for f in range(gone, OPEN)) and F[END]["eyes_seen"] == 2
low = min(F, key=lambda f: F[f]["hips"])
R["lowest hips (standing 5.0), at"] = [F[low]["hips"], round(low / 60, 2)]
ok["he never squats (hips at 3.6 studs or higher; the rejected poses had 2.3 to 2.9)"] = F[low]["hips"] >= 3.6
for k, v in ok.items():
    print("PASS" if v else "FAIL", k)
for k, v in R.items():
    print("R", k, json.dumps(v))
json.dump({"checks": {k: bool(v) for k, v in ok.items()}, "measured": R}, open(out, "w"), indent=1)

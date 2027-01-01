"""python check.py <jumpscare .blend> <movement .blend> <out.json>      measures the clip on the real mesh, every frame"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import jumpscare as J
import moves as Mv
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import Body, ARM, SIDES
RAYS = [Vector(v).normalized() for v in ((1, .1, .2), (-1, .2, .1), (.1, 1, .2), (.2, -1, .1), (.1, .2, 1), (.2, .1, -1), (1, 1, 1))]
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
sc, ao = bpy.context.scene, bpy.data.objects[ARM]
B = Body(ao)
ms = {o.name.split("_")[-1]: o for o in ao.children if o.type == "MESH"}
N = round(J.T * J.FPS)
tri, dom = {}, {}
for k, o in ms.items():
    o.data.calc_loop_triangles()
    tri[k] = [tuple(t.vertices) for t in o.data.loop_triangles]
    dom[k] = np.array([o.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in o.data.vertices])
names = [p.name for p in ao.pose.bones]
V, X, hit = {k: [] for k in ms}, [], {}


def deep(v, tree):
    worst = 0
    for p in v.tolist():
        q = tree.find_nearest(p, .8)
        if q[0] is None or (np.array(p) - q[0]) @ np.array(q[1]) >= 0 or q[3] <= worst:
            continue
        if sum(h[0] is not None and h[1].dot(r) > 0 for r in RAYS for h in [tree.ray_cast(p, r)]) >= 6:
            worst = q[3]
    return worst


for i in range(N + 1):
    sc.frame_set(i)
    X.append([np.array(p.matrix) for p in ao.pose.bones])
    dg = bpy.context.evaluated_depsgraph_get()
    for k, o in ms.items():
        e = o.evaluated_get(dg); me = e.to_mesh(); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); e.to_mesh_clear(); V[k].append(co.reshape(-1, 3))
    if i % 2:
        continue
    for s in SIDES:
        o = "Right" if s == "Left" else "Left"
        for what, part, bones, against in (("forearm+claws", s + "Arm", ("LowerArm", "Hand", "Claw"), ("Torso", "Head", "Jaw", s + "Leg", o + "Arm", o + "Leg")), ("shin+foot", s + "Leg", ("LowerLeg", "Foot"), (o + "Leg",))):
            v = V[part][-1][np.isin(dom[part], [s + b for b in bones])][::6]
            for a in against:
                d = deep(v, BVHTree.FromPolygons(V[a][-1].tolist(), tri[a]))
                if d > hit.get(f"{s} {what} in {a}", (0,))[0]:
                    hit[f"{s} {what} in {a}"] = (round(d, 3), i)
X, V = np.array(X), {k: np.array(v) for k, v in V.items()}
R = {"frames": N, "seconds": round(N / J.FPS, 4), "model travels (studs, size 1), camera in front of Root at the start and at the end": [round(J.TRAVEL, 4), round(J.START, 4), J.CAM_END]}
R["arm or leg inside something else, studs, frame"] = hit
R["lowest point, studs"] = round(float(min(v[:, :, 2].min() for v in V.values())), 3)
Y = np.array([J.pose(i / J.FPS, B)[1:] for i in range(N + 1)])
R["legs most stretched, most bent"] = [round(max(y[0][s] for y in Y for s in SIDES), 3), round(min(y[0][s] for y in Y for s in SIDES), 3)]
# what is in the picture, and how near
near, face = [], []
for i in range(N + 1):
    t = i / J.FPS
    c, tan = J.camera(t), np.tan(np.radians(J.FOV[0] + (J.FOV[1] - J.FOV[0]) * J.share(t)) / 2)
    n = {}
    for k, v in V.items():
        p = v[i] - c
        d = p[:, 1]
        seen = (d > .02) & (np.abs(p[:, 2]) < d * tan) & (np.abs(p[:, 0]) < d * tan * 16 / 9)
        n[k] = float(d[seen].min()) if seen.any() else 99
    near.append(min(n.items(), key=lambda q: q[1]))
    h = np.concatenate([V["Head"][i], V["Jaw"][i]]) - c
    face.append([h[:, 1].min(), (h[:, 2] / h[:, 1]).max() / tan, (h[:, 2] / h[:, 1]).min() / tan, (h[:, 0] / h[:, 1]).min() / tan, (h[:, 0] / h[:, 1]).max() / tan])
face = np.array(face)
R["nearest thing in the picture, studs size 1 (Roblox cuts off below 0.39), frame"] = [[round(d, 2), k, i] for i, (k, d) in enumerate(near) if d == min(q[1] for q in near)]
R["face: nearest point to the camera per frame"] = [round(float(v), 2) for v in face[:, 0]]
R["face never draws back by more than, studs"] = round(float(np.maximum.accumulate(-face[:, 0]).max() * 0 + (face[:, 0] - np.minimum.accumulate(face[:, 0])).max()), 3)
R["face in the picture from 0.35 s on: top, bottom (1 = the edge), left, right"] = [[round(float(a), 2) for a in (face[21:, j].min(), face[21:, j].max())] for j in (1, 2, 3, 4)]
hd = X[:, names.index("Head"), :3, 3]
R["head sideways, studs, whole clip"] = [round(float(hd[:, 0].min()), 3), round(float(hd[:, 0].max()), 3)]
U = X[:, :, :3, :3]
dw = np.einsum("fbji,fbjk->fbik", U[:-1], U[1:])
ang = np.degrees(np.arccos(np.clip((np.einsum("fbii->fb", dw) - 1) / 2, -1, 1)))
R["biggest turn in one frame, degrees, bone, frame"] = [[round(float(ang[a, b]), 1), names[b], int(a) + 1] for a, b in np.dstack(np.unravel_index(np.argsort(-ang, axis=None)[:6], ang.shape))[0]]
# the first frame is his sprint
bpy.ops.wm.open_mainfile(filepath=sys.argv[2])
ao = bpy.data.objects[ARM]
ao.animation_data.action = bpy.data.actions["AggressiveSprint"]; ao.animation_data.action_slot = ao.animation_data.action.slots[0]
bpy.context.scene.frame_set(int(J.CLOCK * 60), subframe=J.CLOCK * 60 % 1)
S0 = np.array([np.array(p.matrix) for p in ao.pose.bones])
R["first frame against the sprint at %.2f s: largest difference, studs" % J.CLOCK] = round(float(np.abs(S0[:, :3, 3] - X[0][:, :3, 3]).max()), 4)
for k, v in R.items():
    print("R", k, json.dumps(v))
json.dump(R, open(sys.argv[3], "w"), indent=1)

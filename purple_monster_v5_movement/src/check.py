"""python check.py <blend> <clip> [out.json]      measures one clip on the real mesh, every frame"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import moves as Mv
import bpy
from mathutils.bvhtree import BVHTree
from body import Body, ARM, SIDES
blend, clip = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=blend)
sc, ao = bpy.context.scene, bpy.data.objects[ARM]
act = bpy.data.actions[clip]
ao.animation_data.action, ao.animation_data.action_slot = act, act.slots[0]
N = int(act.frame_range[1])
f, rootf = {"BlindWalk": (Mv.walk, lambda t: Mv.WALK_V * t), "AggressiveSprint": (Mv.sprint, lambda t: Mv.RUN_V * t), "FlashLaunch_LeftFoot": (Mv.launchL, Mv.root), "FlashLaunch_RightFoot": (Mv.launchR, Mv.root)}[clip]
loops = clip in ("BlindWalk", "AggressiveSprint")
B = Body(ao)
ms = {o.name.split("_")[-1]: o for o in ao.children if o.type == "MESH"}
tri, dom, V = {}, {}, {k: [] for k in ms}
for k, o in ms.items():
    o.data.calc_loop_triangles()
    tri[k] = [tuple(t.vertices) for t in o.data.loop_triangles]
    dom[k] = np.array([o.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in o.data.vertices])
from mathutils import Vector
RAYS = [Vector(v).normalized() for v in ((1, .1, .2), (-1, .2, .1), (.1, 1, .2), (.2, -1, .1), (.1, .2, 1), (.2, .1, -1), (1, 1, 1))]
X, hit = [], {}
names = [p.name for p in ao.pose.bones]
step = 4 if clip == "BlindWalk" else 1
for i in range(N + 1):
    sc.frame_set(i)
    X.append([np.array(p.matrix) for p in ao.pose.bones])
    dg = bpy.context.evaluated_depsgraph_get()
    for k, o in ms.items():
        e = o.evaluated_get(dg); me = e.to_mesh(); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); e.to_mesh_clear(); V[k].append(co.reshape(-1, 3))
    if i % step:
        continue
    T = {k: BVHTree.FromPolygons(V[k][-1].tolist(), tri[k]) for k in ("Torso", "LeftLeg", "RightLeg", "Head")}

    def deep(part, bones, against):
        v = V[part][-1][np.isin(dom[part], bones)][::5]
        worst = 0
        for p in v.tolist():
            q = T[against].find_nearest(p, 1.0)
            if q[0] is None or (np.array(p) - q[0]) @ np.array(q[1]) >= 0 or q[3] <= worst:
                continue
            back = 0                                                     # really inside: whichever way one looks, the nearest wall is seen from behind
            for r in RAYS:
                h = T[against].ray_cast(p, r)
                back += h[0] is not None and h[1].dot(r) > 0
            if back >= 6:
                worst = q[3]
        return worst
    for s in SIDES:
        arm = [s + "LowerArm", s + "Hand", s + "Claw"]
        o = "Right" if s == "Left" else "Left"
        for key, a in ((f"{s} forearm+claws in torso", (s + "Arm", arm, "Torso")), (f"{s} forearm+claws in left leg", (s + "Arm", arm, "LeftLeg")), (f"{s} forearm+claws in right leg", (s + "Arm", arm, "RightLeg")), (f"{s} forearm+claws in head", (s + "Arm", arm, "Head")),
                       (f"{s} shin+foot in other leg", (s + "Leg", [s + "LowerLeg", s + "Foot"], o + "Leg")), (f"{s} leg in torso (shin+foot)", (s + "Leg", [s + "LowerLeg", s + "Foot"], "Torso"))):
            d = deep(*a)
            if d > hit.get(key, (0, 0))[0]:
                hit[key] = (round(d, 3), i)
X = np.array(X); V = {k: np.array(v) for k, v in V.items()}
R = {"clip": clip, "frames": N, "seconds": N / 60}
R["studs of arm/leg inside something else, and the frame (worst)"] = hit
R["lowest point, studs, and who"] = sorted([(round(float(v[:, :, 2].min()), 3), k, int(v[:, :, 2].min(1).argmin())) for k, v in V.items()])[:5]
# feet
t = np.arange(N + 1) / 60
go = np.array([rootf(x) for x in t])
for s in SIDES:
    k = s + "Leg"
    F = V[k][:, dom[k] == s + "Foot"].copy()
    F[:, :, 1] -= go[:, None]
    sole = F[:, F[0, :, 2].argsort()][:, :]
    low = F[:, :, 2].min(1)
    d = np.linalg.norm(F[1:, :, :2] - F[:-1, :, :2], axis=2)
    touch = (F[1:, :, 2] < .06) & (F[:-1, :, 2] < .06)
    sl = np.array([np.median(d[j][touch[j]]) * 60 if touch[j].sum() > 3 else 0 for j in range(N)])
    R[s + " foot: on the ground (frames), fastest slide of what touches the ground (studs/s), frame"] = [int((low < .06).sum()), round(float(sl.max()), 3), int(sl.argmax())]
st = np.array([[B.pose(f(x, B))[1][s] for s in SIDES] for x in t])
R["legs: most stretched, most bent (1 = straight)"] = [round(float(st.max()), 3), round(float(st.min()), 3)]
# smoothness: turning speed of each bone and jumps in it
U = X[:, :, :3, :3]
loc = np.array([[B.basis(dict(zip(names, x)))[n][:3, :3] for n in names] for x in X]) if False else U
dw = np.einsum("fbji,fbjk->fbik", U[:-1], U[1:])
w = np.degrees(np.stack([dw[:, :, 2, 1] - dw[:, :, 1, 2], dw[:, :, 0, 2] - dw[:, :, 2, 0], dw[:, :, 1, 0] - dw[:, :, 0, 1]], -1) / 2) * 60
W = np.einsum("fbij,fbj->fbi", U[:-1], w)
if loops:
    W = np.concatenate([W, W[:1]])
    R["loop: largest difference between the first and the last frame, studs"] = round(float(max(np.abs(v[0] - v[-1]).max() for v in V.values())), 5)
J = np.linalg.norm(np.diff(W, axis=0), axis=2)
R["fastest turn of each bone, degrees/s"] = {n: int(np.linalg.norm(W[:, i], axis=1).max()) for i, n in enumerate(names)}
o = np.dstack(np.unravel_index(np.argsort(-J, axis=None)[:8], J.shape))[0]
R["biggest jump in turning speed from one frame to the next (degrees/s), bone, frame"] = [(int(J[a, b]), names[b], int(a) + 1) for a, b in o]
h = X[:, names.index("LowerTorso"), :3, 3]
R["hips: height range, side range, ahead range"] = [[round(float(h[:, 2].min()), 2), round(float(h[:, 2].max()), 2)], [round(float(h[:, 0].min()), 2), round(float(h[:, 0].max()), 2)], [round(float(-h[:, 1].max()), 2), round(float(-h[:, 1].min()), 2)]]
for k, v in R.items():
    print("R", k, json.dumps(v))
if len(sys.argv) > 3:
    json.dump(R, open(sys.argv[3], "w"), indent=1)

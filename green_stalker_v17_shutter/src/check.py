"""Checks the preview poses on the meshes Blender itself deforms, and that rig and model are the V17 originals.

    python check.py <reference scene .blend> <GreenStalkerV17.fbx> <out.json>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, addon_utils
import scene as C, poses as Q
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
sh, cam = bpy.data.objects["REF_Shutter"], bpy.data.objects["REF_PlayerCamera"]
for n, p in Q.POSES.items():
    sc.frame_set(p["frame"])
    dg = bpy.context.evaluated_depsgraph_get()
    P = {}
    for o in ao.children:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        M = np.array(e.matrix_world)
        P[o.name[len(Q.ARM) + 1:]] = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        e.to_mesh_clear()
    A = np.concatenate(list(P.values()))
    c, d = np.array(sh.matrix_world.translation), np.array(sh.dimensions)
    lo, hi = c - np.array([C.SHUTTER_W, C.SHUTTER_T, C.SHUTTER_H]) / 2, c + np.array([C.SHUTTER_W, C.SHUTTER_T, C.SHUTTER_H]) / 2
    into = np.minimum(A - lo, hi - A).min(1).max()
    wall = np.minimum.reduce([A[:, 2] - C.OPENING, C.WALL_T / 2 - np.abs(A[:, 1] + C.SHUTTER_AHEAD)]).max()
    side = np.minimum.reduce([np.abs(A[:, 0]) - C.SHUTTER_W / 2, C.WALL_T / 2 - np.abs(A[:, 1] + C.SHUTTER_AHEAD)]).max()
    r = R[n] = {"shutter bottom": round(float(lo[2]), 3), "into the shutter": round(float(into), 3), "into the floor": round(float(-A[:, 2].min()), 3), "top of him": round(float(A[:, 2].max()), 2)}
    ok[f"{n}: shutter at {p['edge']}, its centre 5.15 higher and 3 studs ahead of Root"] = np.abs(c - [0, -3, p["edge"] + 5.15]).max() < 1e-5
    ok[f"{n}: nothing in the shutter, floor, block or side walls (within 0.05 studs)"] = into < .05 and -A[:, 2].min() < .05 and wall < 0 and side < 0
    for s in p["palm"]:
        n2 = {"R": "Right", "L": "Left"}[s]
        V = P[n2 + "Arm"]
        u = V[(V[:, 1] > lo[1]) & (V[:, 1] < hi[1])]
        r[n2 + " palm to the edge"], r[n2 + " hand reaches under"] = round(float(lo[2] - u[:, 2].max()), 3), round(float(hi[1] - V[:, 1].min()), 2)
        ok[f"{n}: {n2.lower()} palm touches the bottom edge (within 0.02 studs)"] = abs(lo[2] - u[:, 2].max()) < .02
    F = np.concatenate([P["Head"], P["Jaw"]])
    r["face to the shutter's near face"] = round(float(F[:, 1].min() - hi[1]), 2)
    eye = [np.array((ao.matrix_world @ ao.pose.bones[e].matrix).translation) for e in ("LeftEye", "RightEye")]
    k = np.array(cam.location)
    vis = []
    for q in eye:                                                       # straight line from the camera to the eye: blocked by the shutter?
        t = np.linspace(0, 1, 4000)[:, None]
        L = k + (q - k) * t
        vis.append(not bool(((L > lo) & (L < hi)).all(1).any()))
    r["eyes"], r["player's line of sight to the eyes clear of the shutter"] = [q.round(2).tolist() for q in eye], vis
    a = lo[2]                                                           # the highest thing the player sees at Root's distance and at the face
    r["highest the player can see, 1 stud ahead of Root"] = round(float(k[2] + (a - k[2]) * ((7.0) / (4.45 if a < k[2] else 5.55))), 2)
for k, v in ok.items():
    print("PASS" if v else "FAIL", k)
for k, v in R.items():
    print("R", k, json.dumps(v))
json.dump({"checks": {k: bool(v) for k, v in ok.items()}, "measured": R}, open(out, "w"), indent=1)

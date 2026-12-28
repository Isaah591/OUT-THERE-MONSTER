"""Last check of the download, from the finished FBX files alone: each one is put on YOUR GreenStalkerV17.fbx, enlarged 1.238 times as in the game,
and compared with the approved motion and with the shutter heights the game script uses.

    python final_check.py <GreenStalkerV17.fbx> <A|B> <clip.fbx> <approved ReferenceScene .blend> <finished .blend> <out.json>        (exit code 1 if anything fails)
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy, addon_utils
import scene as C
import lupa.lua51 as lua

char, end, clip, approved, project, out = sys.argv[1:7]
CLIP, LAST, FPS, S = {"A": "ShutterA_PlayerWins", "B": "ShutterB_MonsterWins"}[end], 178, 60, C.SCALE
ARM = "GreenStalkerV17"
HIT, SLIP, GRIP, RELEASE = 31, 127, 130, 144
unit = lambda m: m[..., :3, :3] / np.linalg.norm(m[..., :3, :3], axis=-2, keepdims=True)


def verts(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    M = np.array(e.matrix_world)
    e.to_mesh_clear()
    return co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


def meshes(ao):
    return sorted((o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() is ao), key=lambda o: o.name)


def every_frame(ao):
    return {o.name: v for o, v in zip(meshes(ao), map(np.array, zip(*[[verts(o) for o in meshes(ao)] for f in range(LAST + 1) if bpy.context.scene.frame_set(f) is None])))}


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_scene_fbx")
    bpy.context.scene.render.fps = FPS


def read(path, how):
    old = set(bpy.data.objects)
    if how == "first reader":
        bpy.ops.import_scene.fbx(filepath=path, anim_offset=0.0)
    else:
        bpy.ops.wm.fbx_import(filepath=path, anim_offset=0.0)                  # its default puts everything one frame late
    return [o for o in bpy.data.objects if o not in old]


R, ok = {}, {}
# what was approved
bpy.ops.wm.open_mainfile(filepath=approved)
ao = bpy.data.objects[ARM]
want = every_frame(ao)
R["approved scene: the monster's size, and Root on every frame up to the end"] = [round(ao.scale[0], 4), [round(v, 4) for v in ao.location]]
part = {o.name: [o.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in o.data.vertices] for o in meshes(ao)}

for how in ("first reader", "second reader"):
    fresh()
    body = next(o for o in read(char, how) if o.type == "ARMATURE")
    still = len(bpy.data.actions)
    rest = {b.name: (b.parent.name if b.parent else None, np.array(body.matrix_world @ b.matrix_local)) for b in body.data.bones}
    new = read(clip, how)
    acts = [a for a in bpy.data.actions]
    rig = [o for o in new if o.type == "ARMATURE"]
    if how == "first reader":
        ok["nothing but the skeleton and its movement in the file: no shutter, doorway, block, camera, light or mesh"] = len(new) == 1 and len(rig) == 1 and not any(i.source == "FILE" and "Stalker" not in i.name for i in bpy.data.images)
        ok["exactly one animation in it"] = still == 0 and len(acts) == 1
        have = {b.name: (b.parent.name if b.parent else None, np.array(rig[0].matrix_world @ b.matrix_local)) for b in rig[0].data.bones}
        ok["same 20 bones, names, parents and rest pose as your monster"] = len(rest) == 20 and rest.keys() == have.keys() and all(rest[k][0] == have[k][0] and np.abs(rest[k][1][:3, 3] - have[k][1][:3, 3]).max() < 1e-4 and np.abs(unit(rest[k][1]) - unit(have[k][1])).max() < 1e-4 for k in rest)
        R["frames"] = [round(float(v), 3) for v in acts[0].frame_range]
        ok["frames 0 to 178 at 60 a second: 2.967 seconds"] = R["frames"] == [0, LAST]
        move, turn = {}, {}
        X = np.array([[np.array(rig[0].matrix_world @ p.matrix) for p in rig[0].pose.bones] for f in range(LAST + 1) if bpy.context.scene.frame_set(f) is None])
        for i, p in enumerate(rig[0].pose.bones):
            move[p.name] = round(float(np.linalg.norm(X[:, i, :3, 3] - X[0, i, :3, 3], axis=1).max()), 3)
            turn[p.name] = round(float(np.degrees(np.arccos(np.clip((np.einsum("fji,ji->f", unit(X[:, i]), unit(X[0, i])) - 1) / 2, -1, 1))).max()), 1)
        R["how far each joint moves (studs, FBX size) and turns (degrees)"] = {n: [move[n], turn[n]] for n in move}
        keyed = {fc.data_path.split('"')[1] for l in acts[0].layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves if '"' in fc.data_path and np.ptp([k.co.y for k in fc.keyframe_points]) > 1e-5}
        ok["every bone is animated except Root, which stays for the game"] = keyed == set(have) - {"Root"} and np.abs(X[:, [p.name for p in rig[0].pose.bones].index("Root")] - have["Root"][1]).max() < 1e-4
        ok["the file is in your FBX's own size: 1.238 is not baked in"] = abs(np.linalg.norm(have["RightUpperArm"][1][:3, 3] - have["LeftUpperArm"][1][:3, 3]) - 3) < 1e-3 and all(abs(v - 1) < 1e-5 for v in rig[0].scale)
    body.animation_data_create()
    body.animation_data.action = acts[0]
    body.animation_data.action_slot = acts[0].slots[0]
    got = every_frame(body)
    match = {n: next(k for k in want if n.startswith(k)) for n in got}
    ok[f"{how}: 8 meshes, same vertices"] = len(got) == 8 and all(got[n].shape == want[k].shape for n, k in match.items())
    worst = max(float(np.linalg.norm(got[n] * S - want[k], axis=2).max()) for n, k in match.items())
    R[f"{how}: furthest any point of the monster is from the approved motion, studs, all 179 frames"] = round(worst, 6)
    ok[f"{how}: every point of the monster, on every frame, is where it was approved (within 0.001 studs)"] = worst < 1e-3
    if how == "first reader":
        L = lua.LuaRuntime()
        L.execute("math.clamp=function(x,a,b) return math.max(a,math.min(b,x)) end table.clone=function(t) local r={} for k,v in pairs(t) do r[k]=v end return r end")
        H = L.execute(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../scripts/ShutterHeights.lua")).read())
        edge = np.array([H["at"](end == "A", f / FPS) for f in range(LAST + 1)])
        V = np.concatenate([got[n] * S for n in got], axis=1)
        P = np.array(sum((part[match[n]] for n in got), []))
        w = C.SHUTTER_W / 2
        inside, over = 0, 0
        palms = {}
        for f in range(LAST + 1):
            v = V[f]
            strip = (np.abs(v[:, 0]) < w) & (v[:, 1] < -C.OUTER) & (v[:, 1] > -C.INNER)
            z = v[strip][:, 2]
            above = z[(z > edge[f]) & (z < edge[f] + C.SHUTTER_H)]
            inside = max(inside, float((above - edge[f]).max()) if len(above) else 0)
            block = (v[:, 1] < -C.SHUTTER_AHEAD + C.WALL_T / 2) & (v[:, 1] > -C.SHUTTER_AHEAD - C.WALL_T / 2) & (v[:, 2] > C.OPENING)
            over = max(over, float((v[block][:, 2] - C.OPENING).max()) if block.any() else 0)
            for s in ("Right", "Left"):
                h = v[strip & (P == s + "Hand")][:, 2]
                palms.setdefault(s, []).append(edge[f] - h.max() if len(h) else None)
        R["furthest any point goes into the shutter / into the block above the door, studs"] = [round(inside, 3), round(over, 3)]
        ok["with the game script's shutter: nothing goes into the shutter, the block or the floor"] = inside < .02 and over == 0 and V[:, :, 2].min() > -.01
        R["lowest point of him, studs"] = round(float(V[:, :, 2].min()), 4)
        ok["nothing of him is under the shutter before the hit"] = all(p is None for s in palms for p in palms[s][:HIT])
        gap = lambda s, a, b: max(9 if g is None else abs(g) for g in palms[s][a:b + 1])
        if end == "A":
            R["palm to the shutter at worst, from the hit to the slip, studs"] = round(gap("Right", HIT, SLIP), 3)
            ok["the right palm is on the shutter in every frame from the hit to the slip, and the left hand never is"] = gap("Right", HIT, SLIP) < .06 and all(g is None for g in palms["Left"])
        else:
            R["palms to the shutter at worst, studs: right from the hit, left from the grip, to the release"] = [round(gap("Right", HIT, RELEASE), 3), round(gap("Left", GRIP, RELEASE), 3)]
            ok["the right palm is on the shutter in every frame from the hit, the left from its grip, until they let go"] = gap("Right", HIT, RELEASE) < .06 and gap("Left", GRIP, RELEASE) < .06
        g = {n: np.array(body.matrix_world @ body.data.bones[n].head_local)[2] * S for n in ("LeftUpperArm", "LeftEye")}
        R["in the game's size: shoulders and eyes above Root, studs"] = [round(float(v), 2) for v in g.values()]
        ok["enlarged 1.238 times: shoulders 7.8, eyes 9.5 studs above Root"] = abs(g["LeftUpperArm"] - 7.8) < .05 and abs(g["LeftEye"] - 9.5) < .05

bpy.ops.wm.open_mainfile(filepath=project)
ao, sc = bpy.data.objects[ARM], bpy.context.scene
ok["Blender project: only the monster (8 meshes, 20 bones, textures inside) and the two clips, 60 a second"] = sorted(o.name for o in bpy.data.objects) == sorted([ARM] + [o.name for o in meshes(ao)]) and len(meshes(ao)) == 8 and len(ao.data.bones) == 20 \
    and sorted(a.name for a in bpy.data.actions) == ["ShutterA_PlayerWins", "ShutterB_MonsterWins"] and all(i.packed_file for i in bpy.data.images if i.source == "FILE") and (sc.frame_start, sc.frame_end, sc.render.fps) == (0, LAST, FPS) and tuple(ao.scale) == (1, 1, 1)
for k, v in ok.items():
    print("PASS" if v else "FAIL", k)
for k, v in R.items():
    print("R", k, json.dumps(v))
json.dump({"checks": {k: bool(v) for k, v in ok.items()}, "measured": R}, open(out, "w"), indent=1)
sys.exit(0 if all(ok.values()) else 1)

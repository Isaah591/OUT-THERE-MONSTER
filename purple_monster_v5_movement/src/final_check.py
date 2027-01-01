"""Last check, from the finished FBX file alone: the clip is put on YOUR PurpleMonsterV5.fbx and every point of him is compared with the Blender project.

    python final_check.py <PurpleMonsterV5.fbx> <clip name> <clip.fbx> <project.blend> <out.json>        (exit code 1 if anything fails)
"""
import json, os, sys
import numpy as np
import bpy, addon_utils
char, CLIP, clip, project, out = sys.argv[1:6]
LAST = {"BlindWalk": 360, "FlashLaunch_LeftFoot": 57, "FlashLaunch_RightFoot": 57, "AggressiveSprint": 72}[CLIP]
ARM, FPS = "PurpleMonsterV5", 60
unit = lambda m: m[..., :3, :3] / np.linalg.norm(m[..., :3, :3], axis=-2, keepdims=True)
parts = lambda ao: sorted((o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() is ao), key=lambda o: o.name)


def frame(ao, f):
    bpy.context.scene.frame_set(f)
    dg, r = bpy.context.evaluated_depsgraph_get(), []
    for o in parts(ao):
        e = o.evaluated_get(dg); me = e.to_mesh(); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); M = np.array(e.matrix_world, np.float32); e.to_mesh_clear()
        r.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    return r


def read(path, how):
    old = set(bpy.data.objects)
    (bpy.ops.import_scene.fbx if how == "first reader" else bpy.ops.wm.fbx_import)(filepath=path, anim_offset=0.0)
    return [o for o in bpy.data.objects if o not in old]


R, ok = {}, {}
bpy.ops.wm.open_mainfile(filepath=project)
ao, sc = bpy.data.objects[ARM], bpy.context.scene
ok["Blender project: only the monster (7 meshes, 20 bones, textures inside) and the four clips, 60 a second"] = len(bpy.data.objects) == 8 and len(parts(ao)) == 7 and len(ao.data.bones) == 20 and sorted(a.name for a in bpy.data.actions) == ["AggressiveSprint", "BlindWalk", "FlashLaunch_LeftFoot", "FlashLaunch_RightFoot"] \
    and all(i.packed_file for i in bpy.data.images if i.source == "FILE") and sc.render.fps == FPS and tuple(ao.scale) == (1, 1, 1)
ao.animation_data.action = bpy.data.actions[CLIP]
ao.animation_data.action_slot = bpy.data.actions[CLIP].slots[0]
want = [frame(ao, f) for f in range(LAST + 1)]
for how in ("first reader", "second reader"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_scene_fbx")
    bpy.context.scene.render.fps = FPS
    body = next(o for o in read(char, how) if o.type == "ARMATURE")
    still = len(bpy.data.actions)
    rest = {b.name: (b.parent.name if b.parent else None, np.array(body.matrix_world @ b.matrix_local)) for b in body.data.bones}
    new = read(clip, how)
    acts, rig = list(bpy.data.actions), [o for o in new if o.type == "ARMATURE"]
    if how == "first reader":
        ok["nothing but the skeleton and one movement in the file"] = len(new) == 1 and len(rig) == 1 and still == 0 and len(acts) == 1
        have = {b.name: (b.parent.name if b.parent else None, np.array(rig[0].matrix_world @ b.matrix_local)) for b in rig[0].data.bones}
        ok["the same 20 bones, names, parents and rest pose as your monster"] = len(rest) == 20 and rest.keys() == have.keys() and all(rest[k][0] == have[k][0] and np.abs(rest[k][1][:3, 3] - have[k][1][:3, 3]).max() < 1e-4 and np.abs(unit(rest[k][1]) - unit(have[k][1])).max() < 1e-4 for k in rest)
        R["frames"] = [round(float(v), 3) for v in acts[0].frame_range]
        R["seconds"] = round(LAST / FPS, 3)
        ok["the right length, 60 frames a second"] = R["frames"] == [0, LAST]
        keyed = {fc.data_path.split('"')[1] for l in acts[0].layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves if '"' in fc.data_path and np.ptp([k.co.y for k in fc.keyframe_points]) > 1e-5}
        ok["every bone moves except Root, which stays for the game"] = keyed == set(have) - {"Root"}
        ok["in your FBX's own size: 1.271 is not baked in"] = all(abs(v - 1) < 1e-5 for v in rig[0].scale) and abs(np.linalg.norm(have["LeftUpperLeg"][1][:3, 3] - have["RightUpperLeg"][1][:3, 3]) - 1.5004) < 1e-3
    body.animation_data_create()
    body.animation_data.action = acts[0]
    body.animation_data.action_slot = acts[0].slots[0]
    worst, low, ends = 0, 9, []
    for f in range(LAST + 1):
        got = frame(body, f)
        assert [len(g) for g in got] == [len(w) for w in want[f]]
        worst = max([worst] + [float(np.linalg.norm(g - w, axis=1).max()) for g, w in zip(got, want[f])])
        low = min([low] + [float(g[:, 2].min()) for g in got])
        if f in (0, LAST):
            ends.append(got)
    R[f"{how}: furthest any point is from the Blender project, studs, all {LAST + 1} frames"] = round(worst, 6)
    ok[f"{how}: every point of him is where it should be, on every frame (within 0.001 studs)"] = worst < 1e-3
    ok[f"{how}: nothing goes into the floor"] = low > -.005
    if CLIP in ("BlindWalk", "AggressiveSprint"):
        ok[f"{how}: the last frame is the first frame, so the loop has no seam"] = max(float(np.abs(a - b).max()) for a, b in zip(*ends)) < 1e-3
for k, v in ok.items():
    print("PASS" if v else "FAIL", k)
for k, v in R.items():
    print("R", k, json.dumps(v))
json.dump({"checks": {k: bool(v) for k, v in ok.items()}, "measured": R}, open(out, "w"), indent=1)
sys.exit(0 if all(ok.values()) else 1)

"""Last check of the download, from the FBX alone: a real animation, on the right rig, one-shot, ending in the approved pose.

    python final_check.py <GreenStalkerV17.fbx> <clip.fbx> <approved.blend> [out.json]        (exit code 1 if anything fails)
"""
import json, sys
import numpy as np
import bpy, addon_utils

char, clip, blend = sys.argv[1:4]
CLIP, FRAMES = "JumpscareV6", 30
unit = lambda m: m[..., :3, :3] / np.linalg.norm(m[..., :3, :3], axis=-2, keepdims=True)


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_scene_fbx")
    bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.fbx(filepath=path, anim_offset=0.0)
    ao = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    M = np.array(ao.matrix_world)
    rest = {b.name: (b.parent.name if b.parent else None, M @ np.array(b.matrix_local)) for b in ao.data.bones}
    return ao, rest, [o.name for o in bpy.data.objects if o.type == "MESH"], [i.name for i in bpy.data.images if i.source == "FILE"]


def poses(ao, names):
    out = []
    for f in range(FRAMES + 1):
        bpy.context.scene.frame_set(f)
        W = np.array(ao.matrix_world)
        W[:3, 3] = 0                                     # the monster's own movement, without where the model is put
        out.append([W @ np.array(ao.pose.bones[n].matrix) for n in names])
    return np.array(out)


R, ok = {}, {}
_, want, meshes, _ = load(char)
R["animations in the static monster file, for comparison"] = len(bpy.data.actions)
ao, have, extra, imgs = load(clip)
names = sorted(have)
ok["same 20 bones, same names, same parents"] = len(want) == 20 and {k: v[0] for k, v in want.items()} == {k: v[0] for k, v in have.items()}
R["rest: joint position error studs"] = max(float(np.abs(want[b][1][:3, 3] - have[b][1][:3, 3]).max()) for b in names)
R["rest: rotation error"] = max(float(np.abs(unit(want[b][1]) - unit(have[b][1])).max()) for b in names)
ok["same rest pose"] = R["rest: joint position error studs"] < 1e-4 and R["rest: rotation error"] < 1e-4
ok["skeleton and movement only: no mesh or texture that could replace the monster's"] = not extra and not imgs and len(meshes) == 8

acts = list(bpy.data.actions)
ok["it contains exactly one animation"] = len(acts) == 1 and ao.animation_data and ao.animation_data.action == acts[0]
R["frames"] = [round(float(v), 3) for v in acts[0].frame_range]
ok["frames 0 to 30: exactly 1.0 second"] = R["frames"] == [0, FRAMES]
got = poses(ao, names)
R["how far each bone turns, degrees"] = {n: round(float(np.degrees(np.arccos(np.clip((np.einsum("fji,ji->f", unit(got[:, i]), unit(got[0, i])) - 1) / 2, -1, 1))).max()), 1)
                                         for i, n in enumerate(names)}
R["how far each joint moves, studs"] = {n: round(float(np.linalg.norm(got[:, i, :3, 3] - got[0, i, :3, 3], axis=1).max()), 2) for i, n in enumerate(names)}
moving = [n for n in names if R["how far each joint moves, studs"][n] > .05 or R["how far each bone turns, degrees"][n] > 1]
R["bones that move"] = len(moving)
ok["it is a real animation: 19 bones move, Root stays for the game"] = sorted(set(names) - set(moving)) == ["Root"]
step = np.abs(np.diff(got, axis=0)).max((2, 3))                    # per frame and bone
leg = [names.index(n) for n in ("RightUpperLeg", "RightLowerLeg", "RightFoot")]      # the back leg pushes off just before frame 4
R["largest change per frame: standing, take-off (back leg / all else), attack"] = [round(float(v), 4) for v in
    (step[:3].max(), step[3, leg].max(), np.delete(step[3], leg).max(), step[4:10].max())]
ok["stands still, the back leg pushes off at frame 3, everything attacks from frame 4"] = bool(
    step[:3].max() < .01 and np.delete(step[3], leg).max() < .01 and step[4:7].max(1).min() > .2)
ok["it keeps moving to the last frame"] = bool((step[10:].max(1) > 1e-3).all())
R["last frame from the first, studs"] = float(np.linalg.norm(got[-1, :, :3, 3] - got[0, :, :3, 3], axis=1).max())
ok["one-shot: it does not return to its first pose"] = R["last frame from the first, studs"] > 1

bpy.ops.wm.open_mainfile(filepath=blend)
src = bpy.data.objects["GreenStalkerV17"]
ok["Blender project: only this animation, 0 to 30 at 30 fps, ready to play"] = [a.name for a in bpy.data.actions] == [CLIP] and src.animation_data.action.name == CLIP \
    and (bpy.context.scene.frame_start, bpy.context.scene.frame_end, bpy.context.scene.render.fps) == (0, FRAMES, 30)
ok["Blender project: monster (8 meshes), rig and textures inside the file"] = sum(o.type == "MESH" for o in bpy.data.objects) == 8 and len(src.data.bones) == 20 \
    and all(i.packed_file for i in bpy.data.images if i.source == "FILE")
app = poses(src, names)
R["against the approved animation: joints studs"] = float(np.abs(got[..., :3, 3] - app[..., :3, 3]).max())
R["against the approved animation: rotation"] = float(np.abs(unit(got) - unit(app)).max())
R["final pose against the approved one: joints studs"] = float(np.abs(got[-1, :, :3, 3] - app[-1, :, :3, 3]).max())
ok["all 31 frames, final pose included, match the approved animation"] = R["against the approved animation: joints studs"] < 1e-3 and R["against the approved animation: rotation"] < 1e-3
for k, v in ok.items():
    print("PASS" if v else "FAIL", k)
print(json.dumps(R))
if len(sys.argv) > 4:
    json.dump({"checks": {k: bool(v) for k, v in ok.items()}, "measured": R}, open(sys.argv[4], "w"), indent=1)
sys.exit(0 if all(ok.values()) else 1)

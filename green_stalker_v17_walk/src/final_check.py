"""Last check of the download, from the animation FBX alone: rig, loop, in place, which parts move.

    python final_check.py <GreenStalkerV17.fbx> <clip.fbx> [out.json]        (exit code 1 if anything fails)
"""
import json, sys
import numpy as np
import bpy, addon_utils

addon_utils.enable("io_scene_fbx")
char, clip = sys.argv[1:3]
PARTS = {"left leg": ["LeftUpperLeg", "LeftLowerLeg", "LeftFoot"], "right leg": ["RightUpperLeg", "RightLowerLeg", "RightFoot"],
         "hips": ["LowerTorso"], "torso": ["UpperTorso"], "left arm": ["LeftUpperArm", "LeftLowerArm", "LeftHand"],
         "right arm": ["RightUpperArm", "RightLowerArm", "RightHand"], "head": ["Neck", "Head"]}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_scene_fbx")
    bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.fbx(filepath=path, anim_offset=0.0)
    ao = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    M = np.array(ao.matrix_world)
    rest = {b.name: (b.parent.name if b.parent else None, M @ np.array(b.matrix_local)) for b in ao.data.bones}
    return ao, rest, [o.name for o in bpy.data.objects if o.type == "MESH"], [i.name for i in bpy.data.images if i.source == "FILE"]


R, ok = {}, {}
_, want, meshes, _ = load(char)
ao, have, extra, imgs = load(clip)
ok["same 20 bones, same names, same parents"] = len(want) == 20 and {k: v[0] for k, v in want.items()} == {k: v[0] for k, v in have.items()}
R["joint position error studs"] = max(float(np.abs(want[b][1][:3, 3] - have[b][1][:3, 3]).max()) for b in want if b in have)
unit = lambda m: m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
R["rest rotation error"] = max(float(np.abs(unit(want[b][1]) - unit(have[b][1])).max()) for b in want if b in have)
ok["same rest pose"] = R["joint position error studs"] < 1e-4 and R["rest rotation error"] < 1e-4
ok["skeleton and movement only: no mesh or texture that could replace the monster's"] = not extra and not imgs and len(meshes) == 8

sc, act = bpy.context.scene, ao.animation_data.action
a, b = (int(round(v)) for v in act.frame_range)
R["frames"], R["seconds"] = [a, b], (b - a) / 30
ok["one clip, 3.2 seconds"] = len(bpy.data.actions) == 1 and (a, b) == (0, 96)
names = list(have)
pose, local = [], []
for f in range(a, b + 1):
    sc.frame_set(f)
    W = np.array(ao.matrix_world)
    pose.append([W @ np.array(ao.pose.bones[n].matrix) for n in names])
    local.append([[*ao.pose.bones[n].matrix_basis.to_quaternion()] for n in names])
pose, local = np.array(pose), np.array(local)
N = len(pose) - 1
R["last frame from first: studs"] = float(np.abs(pose[-1, :, :3, 3] - pose[0, :, :3, 3]).max())
R["last frame from first: rotation"] = float(np.abs(pose[-1, :, :3, :3] - pose[0, :, :3, :3]).max())
ok["loop: the last frame is the first"] = R["last frame from first: studs"] < 1e-4 and R["last frame from first: rotation"] < 1e-4
ends = pose[:, :, :3, 3] + pose[:, :, :3, 1] / np.linalg.norm(pose[:, :, :3, 1], axis=2)[..., None]      # a point 1 stud along each bone
into, out_ = ends[-1] - ends[-2], ends[1] - ends[0]
step = np.linalg.norm(np.diff(ends, axis=0), axis=2)
change = np.linalg.norm(np.diff(ends, n=2, axis=0), axis=2).max(0)                                       # inside the clip, per bone
seam = np.linalg.norm(out_ - into, axis=1)
R["change of movement across the loop, studs per frame"], R["largest inside the clip"] = float(seam.max()), float(change.max())
ok["loop: movement carries on smoothly over the join"] = bool(R["last frame from first: studs"] < 1e-4 and (seam <= change + 1e-5).all())
root, hip = names.index("Root"), names.index("LowerTorso")
R["Root moves studs"] = float(np.ptp(pose[:, root, :3, 3], axis=0).max())
R["hips travel over one loop studs"] = float(np.linalg.norm(pose[-1, hip, :3, 3] - pose[0, hip, :3, 3]))
R["hips sway inside the loop studs (side, ahead, up)"] = [round(float(v), 3) for v in np.ptp(pose[:, hip, :3, 3], axis=0)]
ok["in place: Root never moves, and the body ends where it began"] = R["Root moves studs"] < 1e-5 and R["hips travel over one loop studs"] < 1e-4


def turn(n):
    q = local[:, names.index(n)]
    return float(np.degrees(2 * np.arccos(np.clip(np.abs(q @ q.T), 0, 1))).max())


R["movement in degrees"] = {p: {n: round(turn(n), 1) for n in ns} for p, ns in PARTS.items()}
ok["both legs, hips, torso, both arms and head all move"] = all(v > 1 for p in R["movement in degrees"].values() for v in p.values())
for k, v in ok.items():
    print("PASS" if v else "FAIL", k)
print(json.dumps(R))
if len(sys.argv) > 3:
    json.dump({"checks": {k: bool(v) for k, v in ok.items()}, "measured": R}, open(sys.argv[3], "w"), indent=1)
sys.exit(0 if all(ok.values()) else 1)

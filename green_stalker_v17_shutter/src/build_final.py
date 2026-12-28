"""The final Blender project: monster, rig, textures and both approved clips, nothing else (no shutter, doorway or camera).

    python build_final.py <jumpscare V6 .blend, for the packed monster; only read> <rough B .blend> <rough A .blend> <out.blend>

The clips are the approved motion key for key.  They are in the FBX's own size: the 1.238 belongs to the model in the game, never to a clip.
Frame 0 is the moment the shutter starts to fall; 60 frames a second, 0 to 178.
"""
import os, sys
import bpy

ARM, LAST, FPS = "GreenStalkerV17", 178, 60


def curves(act):
    return [(cb, fc) for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]


def main(char, b, a, out):
    bpy.ops.wm.open_mainfile(filepath=char)
    sc, ao = bpy.context.scene, bpy.data.objects[ARM]
    ao.animation_data_clear()
    for x in list(bpy.data.actions):
        bpy.data.actions.remove(x)
    for o in [o for o in bpy.data.objects if o is not ao and o.find_armature() is not ao]:
        bpy.data.objects.remove(o)
    ao.location, ao.scale = (0, 0, 0), (1, 1, 1)
    for p in ao.pose.bones:
        p.rotation_mode, p.rotation_quaternion, p.location, p.scale = "QUATERNION", (1, 0, 0, 0), (0, 0, 0), (1, 1, 1)
    sc.timeline_markers.clear()
    for name, path in dict(ShutterA_PlayerWins=a, ShutterB_MonsterWins=b).items():
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.actions = list(src.actions)
        act = dst.actions[0]
        act.name, act.use_fake_user = name, True
        for cb, fc in curves(act):
            if fc.data_path == "location" or fc.data_path == 'pose.bones["Root"].rotation_quaternion':      # where the model stands is up to the game
                cb.fcurves.remove(fc)
                continue
            for i in reversed(range(len(fc.keyframe_points))):
                if fc.keyframe_points[i].co.x > LAST:                    # the jumpscare is its own, approved clip
                    fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
            fc.update()
        act.use_frame_range, act.frame_start, act.frame_end = False, 0, LAST
    ao.animation_data_create()
    ao.animation_data.action = bpy.data.actions["ShutterB_MonsterWins"]
    ao.animation_data.action_slot = ao.animation_data.action.slots[0]
    sc.render.fps, sc.render.fps_base, sc.frame_start, sc.frame_end = FPS, 1, 0, LAST
    sc.name = "Scene"
    sc.frame_set(0)
    for k in list(sc.keys()):
        if k == "shots":
            del sc[k]
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True)
    print("[build_final]", [(a.name, tuple(a.frame_range), len(curves(a))) for a in bpy.data.actions], [o.name for o in bpy.data.objects], os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:5])

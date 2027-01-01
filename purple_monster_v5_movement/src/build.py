"""python build.py <PurpleMonsterV5.fbx> <out.blend>      puts the four clips on the untouched model, 60 frames a second"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import moves as Mv
import bpy
from mathutils import Matrix, Quaternion
from body import Body, ARM

FPS = 60
CLIPS = {"BlindWalk": (Mv.walk, Mv.WALK_T), "FlashLaunch_LeftFoot": (Mv.launchL, Mv.LAUNCH_T), "FlashLaunch_RightFoot": (Mv.launchR, Mv.LAUNCH_T), "AggressiveSprint": (Mv.sprint, 2 * Mv.RUN_T)}


def main(src, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(src), anim_offset=0.0)
    sc, ao = bpy.context.scene, bpy.data.objects[ARM]
    sc.render.fps = FPS
    B = Body(ao)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    ao.animation_data_create()
    for p in ao.pose.bones:
        p.rotation_mode = "QUATERNION"
    for name, (f, T) in CLIPS.items():
        n = round(T * FPS)
        assert abs(n - T * FPS) < 1e-6
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        ao.animation_data.action = act
        last = {}
        for i in range(n + 1):
            M, _ = B.pose(f(i / FPS, B))
            for b, m in B.basis(M).items():
                q = Matrix(m[:3, :3].tolist()).to_quaternion()
                if b in last and q.dot(last[b]) < 0:
                    q.negate()
                last[b] = q
                p = ao.pose.bones[b]
                p.rotation_quaternion = q
                p.keyframe_insert("rotation_quaternion", frame=i, group=b)
                if b == "LowerTorso":
                    p.location = m[:3, 3]
                    p.keyframe_insert("location", frame=i, group=b)
        for l in act.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points:
                            k.interpolation = "LINEAR"                   # as Roblox plays it
        act.use_frame_range, act.frame_start, act.frame_end = True, 0, n
        act.use_cyclic = name in ("BlindWalk", "AggressiveSprint")
    act = bpy.data.actions["BlindWalk"]
    ao.animation_data.action, ao.animation_data.action_slot = act, act.slots[0]
    sc.frame_start, sc.frame_end = 0, round(Mv.WALK_T * FPS)
    sc.frame_set(0)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True)
    print("[build]", [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])


if __name__ == "__main__":
    main(*sys.argv[1:3])

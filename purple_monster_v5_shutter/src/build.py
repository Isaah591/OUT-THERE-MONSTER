"""python build.py <PurpleMonsterV5.fbx> <out.blend>      puts both endings on the untouched model, 60 frames a second"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import closecall as K
import bpy
from mathutils import Matrix
from body import Body, ARM

CLIPS = {"ShutterA_PlayerWins": "safe", "ShutterB_MonsterWins": "fail"}


def skin_of(ao, names):
    """{part: (vertices, weights in the order of names, None)}"""
    out = {}
    for o in ao.children:
        g = [x.name for x in o.vertex_groups]
        V, W = np.array([v.co[:] for v in o.data.vertices]), np.zeros((len(o.data.vertices), len(names)))
        for i, v in enumerate(o.data.vertices):
            for q in v.groups:
                W[i, names.index(g[q.group])] = q.weight
        out[o.name.split("_")[-1]] = (V, W / W.sum(1, keepdims=True), None)
    return out


def main(src, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(src), anim_offset=0.0)
    sc, ao = bpy.context.scene, bpy.data.objects[ARM]
    sc.render.fps = K.FPS
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    B = Body(ao)
    hooks = K.make_hooks(B, skin_of(ao, B.names))
    ao.animation_data_create()
    for p in ao.pose.bones:
        p.rotation_mode = "QUATERNION"
    shared = {}
    for name, e in CLIPS.items():
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        ao.animation_data.action = act
        last = {}
        for f in range(K.LAST + 1):
            if f <= K.SPLIT:                                             # the same frames in both, not just the same movement
                if f not in shared:
                    shared[f] = B.basis(K.pose(f, "safe", B, hooks)[0])
                T = shared[f]
            else:
                T = B.basis(K.pose(f, e, B, hooks)[0])
            for b, m in T.items():
                q = Matrix(m[:3, :3].tolist()).to_quaternion()
                if b in last and q.dot(last[b]) < 0:
                    q.negate()
                last[b] = q
                p = ao.pose.bones[b]
                p.rotation_quaternion = q
                p.keyframe_insert("rotation_quaternion", frame=f, group=b)
                if b == "LowerTorso":
                    p.location = m[:3, 3]
                    p.keyframe_insert("location", frame=f, group=b)
        for l in act.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points:
                            k.interpolation = "LINEAR"
        act.use_frame_range, act.frame_start, act.frame_end, act.use_cyclic = True, 0, K.LAST, False
        print("[build]", act.name, tuple(act.frame_range))
    sc.frame_start, sc.frame_end = 0, K.LAST
    sc.frame_set(0)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])

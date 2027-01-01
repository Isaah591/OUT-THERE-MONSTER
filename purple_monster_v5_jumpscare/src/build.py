"""python build.py <PurpleMonsterV5.fbx> <out.blend>      puts the jumpscare on the untouched model, 60 frames a second"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumpscare as J
import bpy
from mathutils import Matrix
from body import Body, ARM

src, out = sys.argv[1:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.abspath(src), anim_offset=0.0)
sc, ao = bpy.context.scene, bpy.data.objects[ARM]
sc.render.fps = J.FPS
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
B = Body(ao)
act = bpy.data.actions.new(J.NAME)
act.use_fake_user = True
ao.animation_data_create().action = act
last, n = {}, round(J.T * J.FPS)
for i in range(n + 1):
    M, _, _ = J.pose(i / J.FPS, B)
    for b, m in B.basis(M).items():
        q = Matrix(m[:3, :3].tolist()).to_quaternion()
        if b in last and q.dot(last[b]) < 0:
            q.negate()
        last[b] = q
        p = ao.pose.bones[b]
        p.rotation_mode, p.rotation_quaternion = "QUATERNION", q
        p.keyframe_insert("rotation_quaternion", frame=i, group=b)
        if b == "LowerTorso":
            p.location = m[:3, 3]
            p.keyframe_insert("location", frame=i, group=b)
for l in act.layers:
    for st in l.strips:
        for cb in st.channelbags:
            for fc in cb.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"
act.use_frame_range, act.frame_start, act.frame_end, act.use_cyclic = True, 0, n, False
sc.frame_start, sc.frame_end = 0, n
sc.frame_set(0)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True)
print("[build]", act.name, tuple(act.frame_range))

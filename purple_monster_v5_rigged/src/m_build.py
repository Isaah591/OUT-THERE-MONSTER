"""Purple Monster V5, rigged: a copy of the approved rig with the three clips as actions.    python m_build.py -> model/purple_monster_v5_rigged.blend

The model, skeleton and weights are the ones of ../purple_monster_v5_r5_rig, untouched (checked at the end against that file); the textures are read from R5's own folder
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m_clips as C  # noqa: E402
import k_build as B, k_mesh as M  # noqa: E402
import bpy  # noqa: E402
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); OUT = f'{ROOT}/model/purple_monster_v5_rigged.blend'


def weights(): return {p: [[(g.group, g.weight) for g in v.groups] for v in bpy.data.objects[f'{M.NAME}_{p}'].data.vertices] for p in M.PARTS}, {b.name: np.array(b.matrix_local) for b in bpy.data.objects[M.NAME].data.bones}


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=B.OUT); bpy.context.preferences.filepaths.save_version = 0; s0, (w0, b0) = B.stamp(), weights(); ao = bpy.data.objects[M.NAME]; sc = bpy.context.scene; sc.render.fps = C.FPS; ao.animation_data_create()
    for n in C.SECONDS:
        c, _ = C.clip(n); act = bpy.data.actions.new(n); act.use_fake_user = True; ao.animation_data.action = act; last = {}
        for f, (p, mv) in enumerate(c):
            B.pose(ao, p, mv)
            for b in ao.pose.bones:
                if b.name in last and b.rotation_quaternion.dot(last[b.name]) < 0: b.rotation_quaternion.negate()
                last[b.name] = b.rotation_quaternion.copy(); b.keyframe_insert('rotation_quaternion', frame=f); b.keyframe_insert('location', frame=f)
        from bpy_extras import anim_utils
        for sl in act.slots:
            for fc in anim_utils.action_get_channelbag_for_slot(act, sl).fcurves:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        act.frame_range = (0, len(c) - 1); act.use_frame_range = True; act.use_cyclic = C.LOOP[n]; print(n, len(c), 'frames')
    ao.animation_data.action = None; B.pose(ao, {}); sc.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True); bpy.ops.wm.open_mainfile(filepath=OUT); w1, b1 = weights(); assert B.stamp() == s0 and w1 == w0 and all((b1[k] == b0[k]).all() for k in b0), 'the model changed'; bad = [i.name for i in bpy.data.images if i.filepath and not os.path.exists(bpy.path.abspath(i.filepath))]; assert not bad, bad
    print('model, weights and skeleton exactly as approved; textures', sum(1 for i in bpy.data.images if i.filepath), next(i.filepath for i in bpy.data.images if i.filepath), round(os.path.getsize(OUT) / 1e6, 1), 'MB')

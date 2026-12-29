"""Purple Monster V5 final, stage 3: the Roblox file, written with exactly the settings used for ASTRA R08 and Green Stalker V17.

    python pmf_export.py          -> export/PurpleMonsterV5_R2_Static.fbx      seven MeshParts, 28 maps embedded, no skeleton yet

"Static" because this file is for checking size, facing and look in Studio. The rigged file, PurpleMonsterV5.fbx, comes after the corrected face is approved.
"""
import os
import numpy as np, scipy.spatial  # noqa
import bpy
import pmf_shape as S
# Roblox's Blender export guide, and the two earlier monsters (gs17f_export.py)
COMMON = dict(check_existing=False, use_selection=True, global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_space_transform=True, bake_space_transform=False, use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=True, use_triangles=True, use_custom_props=False,
              add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', use_armature_deform_only=False, armature_nodetype='NULL', axis_forward='Z', axis_up='Y', use_metadata=True, colors_type='NONE')
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=os.path.join(S.ROOT, 'model', 'purple_monster_v5_r2_game.blend')); obs = [bpy.data.objects[f'{S.NAME}_{p}'] for p in S.PARTS]
    for o in bpy.data.objects: o.select_set(o in obs)
    bpy.context.view_layer.objects.active = obs[0]; p = os.path.abspath(os.path.join(S.ROOT, 'export', 'PurpleMonsterV5_R2_Static.fbx')); bpy.ops.export_scene.fbx(filepath=p, object_types={'MESH'}, bake_anim=False, path_mode='COPY', embed_textures=True, **COMMON); print('wrote', p, round(os.path.getsize(p) / 1e6, 1), 'MB')

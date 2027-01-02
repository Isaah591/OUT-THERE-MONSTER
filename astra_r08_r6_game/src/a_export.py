"""ASTRA R08, Roblox model from the approved sixth round: step 7, the Roblox file, written with exactly the settings used for the original ASTRA R08, Green Stalker V17 and the Purple Monster.

    python a_export.py          -> export/AstraR08_R6_Static.fbx      ten MeshParts, their maps embedded, no skeleton yet

"Static" because this file is for checking size, facing and look in Studio.  The rigged file comes after this look is confirmed there."""
import os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
COMMON = dict(check_existing=False, use_selection=True, global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_space_transform=True, bake_space_transform=False, use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=True, use_triangles=True, use_custom_props=False,
              add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', use_armature_deform_only=False, armature_nodetype='NULL', axis_forward='Z', axis_up='Y', use_metadata=True, colors_type='NONE')
FBX = ROOT + '/export/AstraR08_R6_Static.fbx'
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/model/astra_r08_r6_game.blend'); obs = [bpy.data.objects[f'{NAME}_{p}'] for p in PARTS]; os.makedirs(ROOT + '/export', exist_ok=True)
    for o in bpy.data.objects: o.select_set(o in obs)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.export_scene.fbx(filepath=FBX, object_types={'MESH'}, bake_anim=False, path_mode='COPY', embed_textures=True, **COMMON); print('wrote', FBX, round(os.path.getsize(FBX) / 1e6, 1), 'MB')

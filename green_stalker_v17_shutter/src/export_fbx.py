"""Exports one shutter clip (skeleton + animation, no mesh, no reference objects) for Roblox Studio's Animation Editor.

    python export_fbx.py <file.blend> <clip> <out.fbx>

Same settings as the other Green Stalker V17 clips (green_stalker_v17_final/src/gs17f_export.py): Z forward, Y up, FBX unit
scale, no leaf bones, true rest pose written as every bone's default.  Every bone but Root is keyed on every frame, 60 a second, so
nothing of the catch and the throw is simplified away and nothing of the walk can show through.
"""
import os, sys
import numpy as np
import bpy, addon_utils

addon_utils.enable("io_scene_fbx")
from io_scene_fbx import export_fbx_bin as EFB, fbx_utils as FU      # noqa: E402

_rest, BONES = [False], []
_tx0, _obj0 = FU.ObjectWrapper.fbx_object_tx, EFB.fbx_data_object_elements


def _tx(self, scene_data, rest=False, rot_euler_compat=None):
    return _tx0(self, scene_data, rest=rest or (_rest[0] and self._tag == "BO"), rot_euler_compat=rot_euler_compat)


def _obj(root, ob_obj, scene_data):
    _rest[0] = True
    try:
        return _obj0(root, ob_obj, scene_data)
    finally:
        _rest[0] = False


def _simplify(self, fac, step, force_keep=False):
    """All keys of every bone's rotation and of whatever moves (more than float noise)."""
    v = self._frame_values_array
    turn = self.fbx_gname[0] == "R" and "Root" not in str(self.elem_keys[0]) and any(b in str(self.elem_keys[0]) for b in BONES)
    self._frame_write_mask_array = np.full(v.shape, turn or bool((np.ptp(v, axis=1) > 1e-3).any()))


FU.ObjectWrapper.fbx_object_tx, EFB.fbx_data_object_elements = _tx, _obj
FU.AnimationCurveNodeWrapper.simplify = _simplify


def main(blend, CLIP, out):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc, ao = bpy.context.scene, bpy.data.objects["GreenStalkerV17"]
    act = bpy.data.actions[CLIP]
    BONES[:] = [b.name for b in ao.data.bones if b.name != "Root"]
    ao.animation_data.action = act
    ao.animation_data.action_slot = act.slots[0]
    sc.frame_start, sc.frame_end = (int(v) for v in act.frame_range)
    sc.frame_set(sc.frame_start)
    sc.name = CLIP                      # the exporter names the one animation take after the scene
    for o in sc.objects:
        o.select_set(o is ao)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.export_scene.fbx(
        filepath=os.path.abspath(out), check_existing=False, use_selection=True, object_types={"ARMATURE"}, global_scale=1.0,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", use_space_transform=True, bake_space_transform=False,
        use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True, use_triangles=True, use_custom_props=False,
        add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X", use_armature_deform_only=False,
        armature_nodetype="NULL", axis_forward="Z", axis_up="Y", use_metadata=True, colors_type="NONE",
        bake_anim=True, bake_anim_use_all_bones=False, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=1.0,
        path_mode="AUTO", embed_textures=False)
    print(f"[export_fbx] {out}  {os.path.getsize(out) / 1024:.0f} KB")


if __name__ == "__main__":
    main(*sys.argv[1:4])

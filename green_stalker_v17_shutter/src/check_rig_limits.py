"""Runs the original V17 rig audit (green_stalker_v17_final/src/gs17f_audit.py, unchanged) on frames of the shutter preview poses.

    python check_rig_limits.py <green_stalker_v17_final folder> <the shutter preview poses .blend> <out.json> <frames, e.g. 1,2,3>

Needs that folder's model/ and src/ (branch claude/stoic-cori-ek3skf).  Same limits as the rig's own 33 test poses.
"""
import json, os, sys
root, blend, out, fr = sys.argv[1:5]
sys.path.insert(0, os.path.join(os.path.abspath(root), "src"))
import scipy.spatial                # noqa: E402,F401  (before bpy)
import bpy                          # noqa: E402
import gs17f_audit as A             # noqa: E402

A.CM.GAME = os.path.abspath(blend)
M = A.Model()
M.rest_contact = M.contact(M.rest, A.LIMBS)
ao, act = M.ao, bpy.data.actions["ShutterPosePreview"]


def at(f):
    def fn(g):
        ao.animation_data.action = act
        if ao.animation_data.action_slot is None:
            ao.animation_data.action_slot = act.slots[0]
        bpy.context.scene.frame_set(f)
        q = {p.name: p.rotation_quaternion.copy() for p in ao.pose.bones}
        ao.animation_data.action = None
        for p in ao.pose.bones:
            p.rotation_quaternion = q[p.name]
    return fn


A.GA.POSES = [(f"frame {f}", "ShutterPosePreview", at(int(f)), "clip") for f in fr.split(",")]
A.GA.POSE = {p[0]: p for p in A.GA.POSES}
json.dump(A.poses(M), open(out, "w"), indent=1)

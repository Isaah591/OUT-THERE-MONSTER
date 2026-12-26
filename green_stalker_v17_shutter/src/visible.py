"""What the player can see of the head, how high he stands and whether anything clips, frame by frame.

    python visible.py <poses or rough motion .blend with the reference objects saved in> <first> <last> [out.json]

Rays go from every corner of the head, jaw and eyes to the player's camera; only the shutter, the walls, the block and the floor can hide them.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
import scene as C


def corners(o, dg):
    e = o.evaluated_get(dg)
    m = np.array(e.matrix_world)
    return np.array([v.co[:] for v in e.data.vertices]) @ m[:3, :3].T + m[:3, 3]


def main(blend, a, b, out=None):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc, ao = bpy.context.scene, next(o for o in bpy.data.objects if o.type == "ARMATURE")
    head = [o for o in ao.children if o.name.split("_")[-1] in ("Head", "Jaw", "Eyes", "LeftEye", "RightEye", "Teeth", "Mouth")]
    solid = [o for o in bpy.data.objects if o.name.startswith(("REF_Shutter", "REF_Wall", "REF_Overhead", "REF_Floor"))]
    R = {}
    for f in range(int(a), int(b) + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        V, F = [], []
        for o in solid:
            n = len(V)
            V += [tuple(p) for p in corners(o, dg)]
            F += [tuple(i + n for i in q.vertices) for q in o.data.polygons]
        T = BVHTree.FromPolygons(V, F)
        cam = np.array(sc.camera.matrix_world.translation)
        P = np.concatenate([corners(o, dg) for o in head])[::3]
        eyes = 0
        for b in ("LeftEye", "RightEye"):                                # the eyeballs themselves
            p = np.array((ao.matrix_world @ ao.pose.bones[b].matrix).translation)
            d = cam - p
            eyes += T.ray_cast(tuple(p), tuple(d / np.linalg.norm(d)), float(np.linalg.norm(d)) - .01)[0] is None

        def in_view(P):
            n = 0
            for p in P:
                d = cam - p
                l = float(np.linalg.norm(d))
                n += T.ray_cast(tuple(p), tuple(d / l), l - .01)[0] is None
            return round(100 * n / len(P), 1)
        W = {n: np.array((ao.matrix_world @ ao.pose.bones[n].matrix).translation) for n in ("LowerTorso", "Head", "RightHand", "LeftHand", "RightUpperArm", "LeftUpperArm", "UpperTorso")}
        part = {o.name.split("_")[-1]: corners(o, dg) for o in ao.children}
        A = np.concatenate(list(part.values()))
        edge = sc.objects["REF_Shutter"].location.z - C.SHUTTER_H / 2
        y = np.abs(A[:, 1] + C.SHUTTER_AHEAD)
        clip = {"shutter": np.minimum(A[:, 2] - edge, C.SHUTTER_T / 2 - y).max(), "block": np.minimum(A[:, 2] - C.OPENING, C.WALL_T / 2 - y).max(), "floor": -A[:, 2].min(),
                "side walls": np.minimum(np.abs(A[:, 0]) - C.SHUTTER_W / 2, C.WALL_T / 2 - y).max()}
        hand = {}
        for n in ("Right", "Left"):                                      # each arm: how far under the shutter it reaches, the gap between palm and edge, its lowest point
            V = part[n + "Arm"]
            u = V[np.abs(V[:, 1] + C.SHUTTER_AHEAD) < C.SHUTTER_T / 2]
            hand[n] = dict(under=round(max(float(-V[:, 1].min()) - C.OUTER, 0), 2), gap=round(float(edge - u[:, 2].max()), 3) if len(u) else None, lowest=round(float(V[:, 2].min()), 2))
        R[f] = dict(hand=hand, clip={k: round(max(float(v), 0), 3) for k, v in clip.items() if v > .02}, eyes_seen=eyes, head_seen=in_view(P), arm_seen=in_view(part["RightArm"][::3]), hips=round(float(W["LowerTorso"][2]), 2), head=round(float(W["Head"][2]), 2), edge=round(float(sc.objects["REF_Shutter"].location.z - C.SHUTTER_H / 2), 2),
                    joints={n: w.round(3).tolist() for n, w in W.items()})
    if out:
        json.dump(R, open(out, "w"))
    return R, [o.name for o in head]


if __name__ == "__main__":
    R, names = main(*sys.argv[1:5])
    print("[seen]", names)
    for f, r in R.items():
        print("[seen]", f, {k: v for k, v in r.items() if k != "joints"})

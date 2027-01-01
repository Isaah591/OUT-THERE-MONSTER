"""python check_flash.py <blend>      the flash at 60 different moments of the walk: does anything snap, sink or slide?"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import moves as Mv, play
import bpy
from body import Body, ARM, SIDES, SOLE, R
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
ao = bpy.data.objects[ARM]
B = Body(ao)
foot_pts = {}
for s in SIDES:
    o = next(x for x in ao.children if x.name.endswith(s + "Leg")); g = o.vertex_groups[s + "Foot"].index
    v = np.array([x.co[:] for x in o.data.vertices if any(q.group == g and q.weight > .9 for q in x.groups)])
    foot_pts[s] = v[v[:, 2] < .3][::3]
rows = []
for p in np.arange(0, Mv.WALK_T, .1):
    foot, catch = Mv.take_off(p)
    P, H, low, A = [], [], 9, []
    for i in range(-3, 64):
        b, came = play.scene(B, .05 + i / 60, .05, p - .05)
        M = play.world(B, b)
        go = np.array([0, -came, 0])
        for s in SIDES:
            q = (M[s + "Foot"] @ np.linalg.inv(B.rest[s + "Foot"]))
            z = (foot_pts[s] @ q[:3, :3].T + q[:3, 3])[:, 2].min()
            low = min(low, z)
        A.append(M[foot + "Foot"][:3, 3] + go)
        H.append([M[n][:3, 3] + go for n in ("LowerTorso", "Head", "LeftHand", "RightHand")])
    A, H = np.array(A), np.array(H)
    v = np.diff(H, axis=0) * 60
    slide = np.abs(A[3:12, :2] - A[3, :2]).max(0)                        # to 0.15 s: he still stands on that foot
    rows.append((round(float(p), 2), foot, round(catch, 2), round(float(slide[1]), 2), round(float(slide[0]), 2), round(float(low), 3), round(float(-v[:, 0, 1].max()), 1), round(float(-v[:, 1, 1].max()), 1), round(float(np.linalg.norm(np.diff(v, axis=0), axis=2)[:, 0].max()), 1)))
print("moment, foot, catch | the foot slides ahead, sideways | lowest point | slowest forward speed of hips, head (negative = back) | biggest change of hip speed in a frame")
for r in rows:
    print(*r)

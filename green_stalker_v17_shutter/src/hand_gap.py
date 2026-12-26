"""The lowest shutter the right hand fits under without touching the floor.   python hand_gap.py <V17 game .blend>

The hand alone, tipped by any angle, its end between the shutter's outer face + `under` studs; everything in in-game studs."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
import poses as Q
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
R = Q.Rig(bpy.data.objects[Q.ARM])
V = (R.P[R.part == "RightHand"] @ np.linalg.inv(R.rest["RightHand"]).T)[:, :3] * Q.S     # y along the hand, -z the palm
for under in (.5, .8, 1.1):
    best = min((float(z[y > y.max() - under].max() - z.min()), a) for a in range(-35, 36)
               for t in [np.radians(a)] for y, z in [(V[:, 1] * np.cos(t) - -V[:, 2] * np.sin(t), V[:, 1] * np.sin(t) + -V[:, 2] * np.cos(t))])
    flat = V[V[:, 1] > V[:, 1].max() - under][:, 2]
    print(f"[gap] hand {under} studs under the shutter: needs {best[0]:.2f} studs (tipped {best[1]} deg); palm flat: {(V[:, 2].max() - flat.min()):.2f}")

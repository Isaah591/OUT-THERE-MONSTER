"""is the approved part of a sculpt (head and pincers) still in exactly the same place, and how much of the new hide lies open?     python check_parts.py BASELINE.npz SCULPT.npz ...      BASELINE: purple_monster_v5_face/model/work/s_x_face.npz"""
import os, sys
import numpy as np
o = np.load(sys.argv[1]); ov = o['v']; oc = o['c']
for p in sys.argv[2:]:
    z = np.load(p); s = z['src']; k = s >= 0; d = np.linalg.norm(z['v'][k].astype(float) - ov[s[k]], axis=1); head = ov[s[k]][:, 2] > 1.95; c = np.abs(z['c'][k] - oc[s[k]]).max(1)
    f = z['f']; v = z['v'].astype(float); t = v[f]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; new = (s[f] < 0).all(1) & ~((t[:, :, 1].mean(1) < -.30) & (t[:, :, 2].mean(1) > 1.75)); raw = 1 - z['k'][f].mean(1)
    print(f"{os.path.basename(p)}: approved points {k.sum()}, moved {(d > 1e-7).sum()} (furthest {d.max() * 1000:.2f} mm), of these on the upper head {(d[head] > 1e-7).sum()}; colour differs on {(c > 1e-4).sum()}; new hide {a[new].sum():.2f} m2, open {(a * raw)[new].sum() / a[new].sum() * 100:.1f} %")

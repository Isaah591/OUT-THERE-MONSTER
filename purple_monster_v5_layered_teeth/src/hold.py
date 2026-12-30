"""keeps the outer row exactly where it was. join.py sets every tooth into the pose of the gum round its root; with more teeth near by that pose comes out slightly different (up to 1.3 mm), so each outer tooth is moved back as a whole.   python hold.py OUTER.npz SCULPT.npz ..."""
import sys, numpy as np; from scipy.spatial import cKDTree as KD
o = dict(np.load(sys.argv[1])); a = o['zone'] == 4; ov, T = o['v'][a], KD(o['grid'][a].astype(float)); n = o['tooth'].max() + 1
for p in sys.argv[2:]:
    s = dict(np.load(p)); far = 0
    for k in range(n):
        i = np.flatnonzero(s['tooth'] == k); e, j = T.query(s['grid'][i].astype(float)); m = e < 1e-6; d = np.median(ov[j[m]].astype(float) - s['v'][i[m]], 0); far = max(far, np.linalg.norm(d) * 1000); v = s['v'][i] + d; v[m] = ov[j[m]]; s['v'][i] = v
        assert m.mean() > .9, (p, k, m.mean())
    np.savez(p, **s); b = s['v'][(s['tooth'] >= 0) & (s['tooth'] < n)]; print(p, 'outer teeth', n, 'moved back by up to mm', round(far, 2), '| furthest point from the shown row now mm', round(KD(b).query(ov, workers=2)[0].max() * 1000, 4))

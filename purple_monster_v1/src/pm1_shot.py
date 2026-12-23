"""python pm1_shot.py MESH.npz OUT_PREFIX HEIGHT view,view [--clay] [--gain G] [--samples N]: quick pictures of a sculpt."""
import argparse, os, sys
import numpy as np, scipy.spatial  # noqa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pm1_view as V
import pm1_color as C

ap = argparse.ArgumentParser()
ap.add_argument('npz'); ap.add_argument('out'); ap.add_argument('height', type=int); ap.add_argument('views')
ap.add_argument('--clay', action='store_true'); ap.add_argument('--gain', type=float, default=.19)
ap.add_argument('--samples', type=int, default=24); ap.add_argument('--voxel', type=float, default=.005)
a = ap.parse_args()
d = np.load(a.npz)
at = {k[2:]: d[k] for k in d.files if k.startswith('a_')}
V.reset(a.samples)
ob = V.mesh_from(d['v'], d['f'])
if a.clay:
    V.world((.05, .05, .055)); V.clay(ob); a.gain = 1
else:
    V.world((.0011, .0011, .0013))
    c, r, n, dark = C.colours(d['v'], d['f'], at, a.voxel)
    V.tissue(ob, c, r)
for v in a.views.split(','):
    V.shoot(v, f'{a.out}_{v}.png', a.height, a.gain)

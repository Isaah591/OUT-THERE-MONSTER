"""python pm2_night.py SKIN.npz OUT_PREFIX HEIGHT moon,torch,watch [--samples N]: the creature in a dark wood"""
import argparse
import numpy as np, scipy.spatial  # noqa
import pm2_view as V
ap = argparse.ArgumentParser(); ap.add_argument('npz'); ap.add_argument('out'); ap.add_argument('height', type=int); ap.add_argument('shots'); ap.add_argument('--samples', type=int, default=32); a = ap.parse_args()
SHOTS = dict(moon=((-2.0, -6.8, 1.25), (.10, .1, 1.08), 2.9, 1.5, .16, 1.1), torch=((-.9, -5.0, 1.55), (.0, -.1, 1.02), 2.35, 1.5, 1.0, .55), watch=((1.3, -9.5, 1.5), (-.2, 0, 1.25), 4.2, 1.6, 0, .75))
d = np.load(a.npz); V.scene(a.samples); V.hide(V.mesh_from(d['v'], d['f'], 'Livid'), d['c'], d['r'], d['micro'], d['eye']); V.forest()
for s in a.shots.split(','):
    cam, t, h, asp, torch, moon = SHOTS[s]; V.night(cam, t, h, asp, f'{a.out}_{s}.png', a.height, torch, moon)

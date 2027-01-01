"""ASTRA R08, feral rework, sixth round: the neck where it meets the head.  What one sees of it stays as it was.  Two things only:
the stub that was hidden inside the head is pushed back behind the new throat wall, so that the mouth is free;
the muscles that run from the chest to the lower jaw go with the jaw at their front end (wj), so that no gap opens under the chin.
    python g_neck.py      -> work/neck.npz (i: numbers of the body's points concerned, V: where they are, wj: how far they go with the jaw; s, sw: the same for the sinews)"""
import os, pickle, sys
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import heads as HD  # noqa: E402
import g_head as G  # noqa: E402
import jaw as JW  # noqa: E402


def low(p): return R.step(.030, -.030, p[:, 2] - (-.265 + .20 * (p[:, 1] + .10)))          # 1 in the lower bundle (to the jaw), 0 in the upper one (to the skull); they are parted by a cleft


def weight(p, jaw, iron=None):
    d = np.full(len(p), 9.); k = (np.abs(p) < .9).all(1); d[k] = jaw.query(p[k], workers=-1, distance_upper_bound=.4)[0]; w = R.step(.235, .020, np.minimum(d, 9)) * low(p)
    if iron is not None: w = w * R.step(.008, .085, np.minimum(iron.query(p, workers=-1, distance_upper_bound=.2)[0], 1.))          # a bar holds the flesh it is driven through
    return w


def run():
    S = HD.design('C'); pl = G.Place(S); z = np.load(W + 'skin_body.npz'); V = z['V']; p = pl.local(V.astype(float)); jaw = cKDTree(pl.local(np.load(W + 'skin_head_L.npz')['V'].astype(float))[::2]); near = np.flatnonzero((np.abs(p[:, 0]) < .55) & (p[:, 1] > -.75) & (p[:, 2] < .25) & (p[:, 2] > -.95)); q = p[near]
    back = np.interp(-q[:, 2], [0, .10, .22, .33, .445, .480, .500], [-.215, -.215, -.235, -.215, -.172, -.120, .100]) - .030 + .05 * np.abs(q[:, 0]); over = q[:, 1] - back; m = R.step(.212, .176, np.abs(q[:, 0])) * (q[:, 2] < .02); s = .030; g = np.where(over > s, over - s * .5, np.where(over > 0, over ** 2 / (2 * s), 0)); n = q.copy(); n[:, 1] -= g * m          # a soft limit: nothing reaches further forward than the middle of the throat wall
    for _ in range(3):                                                           # nothing of the neck touches a root of the lower teeth that stands in the back of the jaw
        for t in HD.teeth():
            if t['jaw'] != 'lower': continue
            for c, r in JW.paths(t): d, i = cKDTree(c).query(n, workers=-1, distance_upper_bound=.09); b = np.flatnonzero(np.isfinite(d)); b = b[d[b] < r[i[b]] + .010]; v = n[b] - c[i[b]]; n[b] = c[i[b]] + v / np.maximum(d[b], 1e-6)[:, None] * (r[i[b]] + .010)[:, None]
    shift = np.linalg.norm(n - q, axis=1); iron = cKDTree(pl.local(np.load(W + 'rods.npz')['V'].astype(float))); wj = weight(q, jaw, iron); k = (shift > 1e-5) | (wj > .002); o = dict(i=near[k].astype(np.int32), V=pl.world(n[k]).astype(np.float32), wj=wj[k].astype(np.float32)); s_ = np.load(W + 'sinew.npz')['V'].astype(float); o['sw'] = weight(pl.local(s_), jaw).astype(np.float32); r = np.load(W + 'rods.npz')['V'].astype(float); rw = weight(pl.local(r), jaw); np.savez(W + 'neck.npz', **o)
    print('neck: points pushed back', int((shift > 1e-4).sum()), 'most mm', round(float(shift.max()) * 900), '; points that go with the jaw', int((wj > .002).sum()), '; sinew points', int((o['sw'] > .002).sum()), '; rods near the jaw', int((rw > .002).sum()))


if __name__ == '__main__': run()

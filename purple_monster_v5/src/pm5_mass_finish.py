"""Heavier body, second half: colour and posture. Same steps as pm5_body_finish.py, on the heavier sculpt.

    python pm5_mass_finish.py SCULPT.npz SKIN.npz OUT.npz
The head is the approved one, point by point, colours included; it is only carried to where the neck ends, by the same distance as before.
"""
import sys, time
import numpy as np
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
import pm5_build as B
import pm5_dread_finish as F
import pm5_body_finish as BF
from pm5_shape import step
CALM = ((.226, .012, 1.496), (.050, .110, .036), 40)     # outer end of the lowest rib on the left: thin folds that looked like a row of teeth


def calm(v, f, at, size, turns):
    """Smooths one small place of the mesh; full strength in the middle, none at the edge. Points outside do not move."""
    e = np.sqrt((((v - at) / size) ** 2).sum(1)); w = 1 - step(e, .55, 1.); near = np.nonzero(e < 1.2)[0]; new = np.full(len(v), -1); new[near] = np.arange(len(near)); g = new[f]; g = g[(g >= 0).all(1)]
    a = np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]); a = np.concatenate([a, a[:, ::-1]]); n = len(near); m = coo_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), shape=(n, n)).tocsr(); count = np.maximum(np.asarray(m.sum(1)).ravel(), 1)[:, None]; p = v[near].copy(); k = w[near][:, None]
    for _ in range(turns): p += .6 * k * (m @ p / count - p)
    o = v.copy(); o[near] = p; far = np.linalg.norm(o - v, axis=1); print('calmed', int((far > 1e-6).sum()), 'points, at most', (far.max() * 1000).round(1), 'mm'); return o


if __name__ == '__main__':
    t0 = time.time(); src, skin, out = sys.argv[1:4]; d = dict(np.load(src)); d['field'] = src.replace('.npz', '_field.npy'); s = dict(np.load(skin)); v, f, x = s['v'].astype(float), s['f'], d['v'].astype(float); v = calm(v, f, *CALM); near = BF.approved(x); w, i, j, g, same = near; print('points of the head and neck', len(i), 'of them exactly the approved ones', int((same & (w[i] >= 1)).sum()), flush=True)
    c, r, micro, _ = F.colour(d, s); b = np.load(BF.W + '/s_dread.npz'); mixin = lambda new, old: new[i] + (w[i] if new.ndim == 1 else w[i, None]) * ((old[j].astype(float) * (g if new.ndim == 1 else g[:, :, None])).sum(1) - new[i]); c[i], r[i], micro[i] = mixin(c, b['c']), mixin(r, b['r']), mixin(micro, b['micro'])
    q = d['bones']; e, k = cKDTree(q[:, :3]).query(x, workers=4, distance_upper_bound=.06); bone = step(-(np.minimum(e, 1) - q[np.minimum(k, len(q) - 1), 3]), -.007, .001) * step(-d['m'], .002, .010) * (x[:, 2] < 1.9) * (d['claw'] < .02); c = F.mix(c, F.lin((44, 30, 30)), .55 * bone); print('coloured', f'{time.time() - t0:.0f} s', flush=True)
    o, _ = BF.stand(d, v, f, float(d['voxel']), x, near); print('height', np.ptp(o[:, 2]).round(3), ' lowest', o[:, 2].min().round(3), ' front', o[:, 1].min().round(2), ' width', np.ptp(o[:, 0]).round(2))
    np.savez(out, v=o.astype(np.float32), f=f, n=B.normals(o, f).astype(np.float32), c=c.astype(np.float32), r=np.asarray(r, np.float32), micro=np.asarray(micro, np.float32), eye=s['eye'], k=s['k']); print('done', f'{time.time() - t0:.0f} s')

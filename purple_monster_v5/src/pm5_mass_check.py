"""Checks of the heavier body:   python pm5_mass_check.py PART          PART: head, claws, mesh, stand, size, volume (independent, so they can run side by side)"""
import os, sys
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix, csgraph
from scipy.spatial import cKDTree
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); L = lambda n: np.load(f'{W}/{n}.npz'); part = sys.argv[1]
a, b, d, o = L('q_dread'), L('s_dread'), L('q_mass'), L('s_mass'); u, q, f = b['v'].astype(float), o['v'].astype(float), o['f']
if part == 'head':
    import pm5_body_finish as BF, pm5_body as Y
    k = Y.kin()['head']; low = a['v'][:, 2] < 2.02; t, i = cKDTree(q).query(u[k] + BF.HEAD, workers=4); t *= 1000; edge = cKDTree(a['v'][~k & (a['part'] == 0)]).query(a['v'][k])[0] < .012
    print('points of the approved head:', int(k.sum()), f' at their exact place (under .001 mm): {(t < .001).mean():.2%}'); r = a['v'][k]; m = (r[:, 1] < -.20) & (r[:, 2] > 1.86); print(f'   face, jaw and teeth: {m.sum()} points, farthest off {t[m].max():.2f} mm'); [print(f'   {n}: farthest from its approved place {t[m].max():.4f} mm; colour differs by at most {np.abs(o["c"][i][m] - b["c"][k][m]).max():.5f}, roughness by {np.abs(o["r"][i][m] - b["r"][k][m]).max():.5f}  ({m.sum()} points)') for n, m in (('whole head', np.ones(k.sum(), bool)), ('without the last 12 mm at the neck', ~edge))]
if part == 'claws':
    for n, s in (('right', -1), ('left', 1)):
        x, y = a['claw'] > .9, d['claw'] > .9; x, y = x & (a['v'][:, 0] * s > 0), y & (d['v'][:, 0] * s > 0); g = cKDTree(d['v'][y]).query(a['v'][x])[0] * 1000; print(f'{n} pincer, sculpt against the approved one, mm: middle {np.median(g):.2f}  95 % {np.quantile(g, .95):.2f}  most {g.max():.1f}'); v0 = L('sk_mass')['v'][y].astype(float); p, r = v0 - v0.mean(0), q[y] - q[y].mean(0); U, _, Vt = np.linalg.svd(p.T @ r); R = (U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt).T; e = np.linalg.norm(p @ R.T - r, axis=1) * 1000; print(f'   posture only moves and turns it: shape off by {np.median(e):.2f} mm in the middle, {np.quantile(e, .99):.2f} mm at 99 %')
if part == 'mesh':
    print('separate pieces:', csgraph.connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(q),) * 2), directed=False)[0], ' triangles', len(f)); e = np.sort(np.c_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]].reshape(-1, 2), 1); n = np.unique(e[:, 0].astype(np.int64) * len(q) + e[:, 1], return_counts=True)[1]; print('open edges', int((n == 1).sum()), ' edges shared by more than two faces', int((n > 2).sum()))
    v = L('sk_mass')['v'].astype(float); k = f[::3]; l = lambda x: np.linalg.norm(x[k[:, 0]] - x[k[:, 1]], axis=1); r = l(q) / np.maximum(l(v), 1e-6); print('the bend stretches the mesh by', np.quantile(r, [.001, .01, .5, .99, .999]).round(2), '(0.1, 1, 50, 99, 99.9 %)')
if part == 'stand':
    import pm5_body as Y, pm5_shape as S
    F = np.load(W + '/mass_grid.npz')['D']; v = L('sk_mass')['v'].astype(float); S._G.update(D=F); x = S.look(v) * 1000; k = (d['claw'] < .05) & (d['part'] != 5) & ~((v[:, 2] < 1.12) & (v[:, 2] > .4) & (np.abs(v[:, 0]) > .40)) & (v[:, 2] > .03); print(f'surface stands off the anatomy, mm: 99 % {np.quantile(x[k], .99):.0f}  99.9 % {np.quantile(x[k], .999):.0f}  most {x[k].max():.0f}  points over 25 mm {(x[k] > 25).sum()}')
if part == 'size':
    def ext(v, k, z, h=.012): k = k & (np.abs(v[:, 2] - z) < h); return (np.quantile(v[k], .003, 0), np.quantile(v[k], .997, 0)) if k.sum() > 30 else (np.full(3, np.nan),) * 2
    R = {}; sets = [(n, L('sk_' + k)['v'].astype(float), L('q_' + k), L('s_' + k)['v'].astype(float)) for n, k in (('heavy', 'dread'), ('slim', 'body'), ('new', 'mass'))]
    for n, v, w, s in sets:
        no = w['claw'] < .05; tr, body = np.isin(w['part'], (0,)) & no, np.isin(w['part'], (0, 3, 4)) & no; split = lambda z: (lambda x: np.diff(np.sort(x)).max() > .02)(v[body & (np.abs(v[:, 2] - z) < .008), 0]); cr = max(z for z in np.arange(.9, 1.25, .005) if split(z)); zs = np.arange(cr + .05, 1.7, .01); W_ = [np.subtract(*ext(v, body, z)[::-1])[0] for z in zs]; back = [ext(v, body, z)[1][1] for z in zs]; dep = [np.subtract(*ext(v, body, z)[::-1])[1] for z in zs]; hip = zs < cr + .25; wa = (zs > cr + .20) & (zs < 1.56)
        arm = lambda p, z0, z1: np.median([np.sqrt(max(0, np.prod(np.subtract(*ext(v, (w['part'] == p) & no, z)[::-1])[:2]))) for z in np.arange(z0, z1, .03)]); sh = np.isin(w['part'], (0, 1, 2)) & no & (v[:, 2] > 1.8)
        R[n] = dict(crotch_height=cr, hips_width=max(np.array(W_)[hip]), waist_width=min(np.array(W_)[wa]), glutes_back=max(np.array(back)[hip]), waist_back=min(np.array(back)[wa]), hips_depth=max(np.array(dep)[hip]), chest_width=np.subtract(*ext(v, tr, 1.80)[::-1])[0], upper_arm=arm(1, 1.56, 1.80), forearm=arm(1, 1.16, 1.28))
        k = np.isin(w['part'], (0, 1, 2)) & no; top = s[k & (v[:, 2] > 1.84)]; R[n].update(shoulders=np.ptp(np.quantile(top[:, 0], [.001, .999])), height=np.ptp(s[:, 2]), span=np.ptp(s[:, 0]))
    print(' ' * 14, 'heavy   slim    new      new against heavy')
    for k in R['heavy']: x, m, y = [R[n][k] * 100 for n in R]; print(f'{k:13s} {x:6.1f} {m:6.1f} {y:6.1f} cm   {y / x - 1:+.0%}')
    print('glutes stand behind the waist by', *(f"{n} {(R[n]['glutes_back'] - R[n]['waist_back']) * 100:.1f} cm" for n in R)); print('hips : waist', *(f"{n} {R[n]['hips_width'] / R[n]['waist_width']:.2f}" for n in R))
if part == 'volume':
    def vol(x, f): p, r, s = x[f[:, 0]], x[f[:, 1]], x[f[:, 2]]; return abs(np.einsum('ij,ij->i', p, np.cross(r, s)).sum()) / 6 * 1000
    V = {n: vol(L('sk_' + k)['v'].astype(float), L('sk_' + k)['f']) for n, k in (('heavy', 'dread'), ('slim', 'body'), ('new', 'mass'))}; [print(f'{n:6s} {x:6.1f} litres  {x / V["heavy"]:.0%} of the heavy body') for n, x in V.items()]

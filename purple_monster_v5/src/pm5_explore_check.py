"""Checks of the four approaches against the original heavy body:   python pm5_explore_check.py PART KIND        PART: head, mesh, size, volume (independent, so they can run side by side)"""
import os, sys
import numpy as np
from scipy.sparse import coo_matrix, csgraph
from scipy.spatial import cKDTree
import pm5_shape as S
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); L = lambda n: np.load(f'{W}/{n}.npz'); part, kind = sys.argv[1:3]; o = L('s_x_' + kind); q, f = o['v'].astype(float), o['f']
if part == 'head':
    import pm5_body as Y
    a, b = L('q_dread'), L('s_dread'); u = b['v'].astype(float); k = Y.kin()['head']; edge = cKDTree(a['v'][~k & (a['part'] == 0)]).query(a['v'][k])[0] < .012; t, i = cKDTree(q).query(u[k], workers=2); t *= 1000; r = a['v'][k]; m = (r[:, 1] < -.20) & (r[:, 2] > 1.86)
    print(f'{kind}: head points {k.sum()}, at their exact place (under .001 mm) {(t < .001).mean():.2%}; face, jaw and teeth farthest off {t[m].max():.3f} mm; without the last 12 mm at the neck {t[~edge].max():.3f} mm; colour there differs by at most {np.abs(o["c"][i][~edge] - b["c"][k][~edge]).max():.5f}')
    for n, s in (('right', -1), ('left', 1)): x = (a['claw'] > .9) & (a['v'][:, 0] * s > 0); g = cKDTree(q).query(u[x], workers=2)[0] * 1000; print(f'{kind}: {n} pincer off its place by {np.median(g):.2f} mm in the middle, {np.quantile(g, .95):.2f} at 95 %, {g.max():.1f} at most')
if part == 'mesh':
    n = csgraph.connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(q),) * 2), directed=False)[0]; e = np.sort(np.c_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]].reshape(-1, 2), 1); c = np.unique(e[:, 0].astype(np.int64) * len(q) + e[:, 1], return_counts=True)[1]; print(f'{kind}: separate pieces {n}, open edges {(c == 1).sum()}, edges shared by more than two faces {(c > 2).sum()}, triangles {len(f)}')
if part == 'size':
    # thickness of every part of the body, slice by slice, against the same slice of the original
    from scipy import ndimage
    b = L('explore_base'); D0, p0 = b['D'], b['part']; D = L(f'q_x_{kind}_form')['D']; z = S.LO[2] + S.STEP * np.arange(D.shape[2]); near = p0[tuple(ndimage.distance_transform_edt(D0 > 0, return_distances=False, return_indices=True))]          # what lies outside the original belongs to the part next to it
    for n, ids, lo, hi in (('chest', (0,), 1.60, 1.95), ('waist', (0,), 1.36, 1.56), ('hips', (0, 3, 4), 1.06, 1.34), ('right thigh', (3,), .72, 1.02), ('left thigh', (4,), .72, 1.02), ('right shin', (3,), .30, .68), ('left shin', (4,), .30, .68), ('right upper arm', (1,), 1.50, 1.90), ('left upper arm', (2,), 1.46, 1.86), ('right forearm', (1,), 1.12, 1.34), ('left forearm', (2,), 1.10, 1.32)):
        s = (z > lo) & (z < hi); R = []
        for d, ids_at in ((D0, p0), (D, near)):
            k = np.isin(ids_at, ids) & (d < 0)
            x, y = k.any(1)[:, s], k.any(0)[:, s]; ext = lambda m: np.where(m.any(0), m.shape[0] - m.argmax(0) - m[::-1].argmax(0), 0) * S.STEP * 100; R.append((ext(x), ext(y), k.sum((0, 1))[s] * S.STEP ** 2 * 1e4))
        (w0, t0, a0), (w1, t1, a1) = R; print(f'{kind:6s} {n:16s} width {np.median(w0):5.1f} -> {np.median(w1):5.1f} cm  depth {np.median(t0):5.1f} -> {np.median(t1):5.1f} cm  cross-section {np.median(a1 / a0) - 1:+5.0%} (thinnest slice {np.min(a1 / a0) - 1:+.0%})')
if part == 'volume':
    vol = lambda x, f: abs(np.einsum('ij,ij->i', x[f[:, 0]], np.cross(x[f[:, 1]], x[f[:, 2]])).sum()) / 6 * 1000; d = L('sk_dread'); s = L('sk_x_' + kind); a, b = vol(d['v'].astype(float), d['f']), vol(s['v'].astype(float), s['f']); u = L('s_dread')['v']; print(f'{kind}: {b:.1f} litres against {a:.1f} of the original ({b / a - 1:+.0%}); height {np.ptp(q[:, 2]):.3f} m (original {np.ptp(u[:, 2]):.3f}), span {np.ptp(q[:, 0]):.3f} m ({np.ptp(u[:, 0]):.3f})')

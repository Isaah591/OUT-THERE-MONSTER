"""Body refinement, second half: colour and posture.

    python pm5_body_finish.py SCULPT.npz SKIN.npz OUT.npz
The head keeps the approved shape, colours and tilt point by point (s_dread.npz) and is only carried to where the new neck ends. The pincers move as rigid pieces.
"""
import os, sys, time
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import pm5_build as B
import pm5_dread as D
import pm5_dread_finish as F
from pm5_shape import step
W = D.WORK
#        bone: parent, joint, turn in degrees (x: + tips what lies above forwards, - brings a hanging limb forwards; y: + leans to its left), shift in metres
POSE = dict(hips=(None, (0, .04, 1.10), (3, 0, 0), (.0, .045, -.040)), belly=('hips', (0, .04, 1.32), (6, 1, 0), (0, 0, 0)), chest=('belly', (0, .08, 1.60), (14, 1, -3), (0, 0, 0)), neck=('chest', (.01, .06, 1.98), (4, 0, 0), (0, -.010, -.005)),
            armr=('chest', (-.460, .045, 1.95), (-16, 9, 0), (.0, -.010, .020)), forer=('armr', (-.575, .145, 1.33), (-30, 0, 3), (0, 0, 0)), handr=('forer', (-.622, -.060, 1.04), (14, 0, 0), (0, 0, 0)),
            arml=('chest', (.418, .025, 1.92), (-38, -10, 0), (.0, -.020, .010)), forel=('arml', (.503, -.125, 1.35), (-14, 0, -2), (0, 0, 0)), handl=('forel', (.565, -.310, 1.07), (18, 0, 0), (0, 0, 0)))
LEGS = dict(r=((-.135, .03, 1.12), (-.265, -.01, .69), (-.40, -.02, .18), (0, -.130, 0)), l=((.105, .03, 1.11), (.235, .0, .67), (.30, .08, .20), (0, .075, 0)))          # hip, knee, ankle, where the foot is put
HEAD = (0, -.085, -.065)                      # how far the approved, posed head is carried: moved only, not turned


def bones(): F.POSE, F.LEGS = POSE, LEGS; return F.bones()


def weights(d, v, f, h):
    """which bone moves which point; `h` is the size of the mesh's triangles, so that a coarse trial bends like the fine model"""
    x, y, z = v.T; p, claw = d['part'], d['claw']; hand = claw > .02; arm = np.isin(p, (1, 2)) | hand; leg = np.isin(p, (3, 4)) & ~hand; A = B.laplace(f, len(v)); it = lambda n: max(4, int(n * (.0035 / h) ** 2))
    L = np.stack([arm & (x < 0), arm & (x > 0), leg & (x < -.02), leg & (x > -.02)], 1).astype(np.float32)
    for _ in range(it(420)): L[:, :2] = .15 * L[:, :2] + .85 * (A @ L[:, :2])
    for _ in range(it(260)): L[:, 2:] = .15 * L[:, 2:] + .85 * (A @ L[:, 2:])
    solid = hand.astype(np.float32)
    for _ in range(it(90)): solid = np.maximum(hand, .15 * solid + .85 * (A @ solid))
    ar, al, lr, ll = L.T.astype(float); own = np.where(solid > .985, 1, np.clip(solid, 0, 1)); ar, al = np.where(x < 0, np.maximum(ar, own), ar), np.where(x > 0, np.maximum(al, own), al); lr, ll = lr * (1 - own), ll * (1 - own); low = (1 - step(z, 1.02, 1.26)) * (1 - (1 - step(np.abs(x + .013), .01, .10)) * step(z, .92, .99)); lr, ll = lr * low, ll * low          # between the legs the hide belongs to the hips
    tr = np.clip(1 - ar - al - lr - ll, 0, 1); nk = step(z, 1.92, 2.08) * (1 - step(np.abs(x), .12, .28)); ch, be = step(z, 1.44, 1.70), step(z, 1.17, 1.45); W_ = dict(neck=tr * nk, chest=tr * (1 - nk) * ch, belly=tr * (1 - nk) * (1 - ch) * be, hips=tr * (1 - nk) * (1 - ch) * (1 - be))
    for a, u, fo, ha, (e0, e1), (w0, w1) in ((ar, 'armr', 'forer', 'handr', (1.21, 1.45), (.99, 1.13)), (al, 'arml', 'forel', 'handl', (1.23, 1.47), (1.02, 1.15))): up, wr = step(z, e0, e1) * (1 - own), np.maximum(1 - step(z, w0, w1), own); W_[u] = a * up; W_[ha] = a * (1 - up) * wr; W_[fo] = a * (1 - up) * (1 - wr)
    for a, s in ((lr, 'r'), (ll, 'l')): kn, an = step(z, .56, .78), 1 - step(z, .13, .31); W_['thigh' + s] = a * kn; W_['foot' + s] = a * (1 - kn) * an; W_['shin' + s] = a * (1 - kn) * (1 - an)
    t = sum(W_.values()); return {k: w / np.maximum(t, 1e-6) for k, w in W_.items()}


def approved(x, f=None):
    """for points of the new sculpt near the head: how much they belong to it, and the approved points around them (index, share)"""
    import pm5_body as Y
    a = np.load(W + '/q_dread.npz'); near = (np.abs(x[:, 0]) < .34) & (x[:, 2] > 1.75); w = np.zeros(len(x)); w[near] = Y.share(x[near]); i = np.flatnonzero(w > 0); H = Y.kin()['head']; ok = np.flatnonzero(H | ((np.abs(a['v'][:, 0]) < .3) & (a['v'][:, 2] > 1.8) & (a['part'] == 0))); e, j = cKDTree(a['v'][ok]).query(x[i], k=8, workers=4); g = 1 / (e + 1e-7) ** 2; g /= g.sum(1)[:, None]; same = e[:, 0] < 2e-6; g[same] = np.eye(8)[0]; return w, i, ok[j], g, same


def stand(d, v, f, h, x=None, near=None):
    """posture of body and arms; then the head, exactly as approved, and the neck led over between the two.  x: the points before the skin gave them its relief"""
    x = v if x is None else x; M = bones(); o = np.zeros_like(v)
    for k, w in weights(d, x, f, h).items(): o += w[:, None] * (v @ M[k][:3, :3].T + M[k][:3, 3])
    o[:, 2] -= np.quantile(o[x[:, 2] < .1][:, 2], .002); w, i, j, g, same = near or approved(x); import pm5_body as Y; H = Y.kin()['head']; a, b, sk = np.load(W + '/q_dread.npz'), np.load(W + '/s_dread.npz')['v'].astype(float), np.load(W + '/sk_dread.npz')['v'].astype(float)
    k = same & (w[i] >= 1) & H[j[:, 0]]; head = np.zeros(len(v), bool); head[i[k] if k.any() else i[(w[i] >= 1) & H[j[:, 0]]]] = True; o[i[k]] = b[j[k, 0]] + HEAD
    if not k.any(): l = head[i]; o[i[l]] = v[i[l]] + ((b - sk)[j[l]] * g[l][:, :, None]).sum(1) + HEAD          # coarse trials
    # how far along the surface every point of neck and shoulders is from the head
    near = np.flatnonzero((np.abs(v[:, 0]) < .45) & (v[:, 2] > 1.60)); at = np.full(len(v), -1); at[near] = np.arange(len(near)); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = at[e]; e = e[(e >= 0).all(1)]; q = v[near]; G_ = coo_matrix((np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) + 1e-6, (e[:, 0], e[:, 1])), (len(near),) * 2).tocsr(); G_ = G_.maximum(G_.T); src = np.flatnonzero(head[near]); far = dijkstra(G_, directed=False, indices=src[:: max(1, len(src) // 6000)], min_only=True, limit=.30); far[src] = 0; t = (1 - step(np.minimum(far, .3), .0, .17)) * np.maximum(step(q[:, 2], 1.87, 1.98), step(q[:, 1], -.06, .06))          # the chest stays with the ribs, though the chin nearly touches it before the bend
    low = H & (a['v'][:, 2] < 2.20) & (a['v'][:, 1] > -.16); p0, p1 = sk[low], b[low] + HEAD; c0, c1 = p0.mean(0), p1.mean(0); U, _, Vt = np.linalg.svd((p0 - c0).T @ (p1 - c1)); R = (U @ Vt).T          # how the back of the approved head lies in space; the neck follows it
    go = np.flatnonzero((t > 0) & ~head[near]); l = near[go]; o[l] += t[go, None] * ((v[l] - c0) @ R.T + c1 - o[l]); m = o[near] - v[near]; A = B.laplace(f, len(v))[near][:, near]; part_ = np.flatnonzero((far < .22) & (t > 0) & ~head[near]); A = A[part_]
    for _ in range(max(20, int(500 * (.0035 / h) ** 2))): m[part_] = .1 * m[part_] + .9 * (A @ m)
    o[near[part_]] = v[near[part_]] + m[part_]; return o, w


if __name__ == '__main__':
    t0 = time.time(); src, skin, out = sys.argv[1:4]; d = dict(np.load(src)); d['field'] = src.replace('.npz', '_field.npy'); s = dict(np.load(skin)); v, f, x = s['v'].astype(float), s['f'], d['v'].astype(float); near = approved(x); w, i, j, g, same = near; print('points of the head and neck', len(i), 'of them exactly the approved ones', int((same & (w[i] >= 1)).sum()), flush=True)
    c, r, micro, _ = F.colour(d, s); b = np.load(W + '/s_dread.npz'); mixin = lambda new, old: new[i] + (w[i] if new.ndim == 1 else w[i, None]) * ((old[j].astype(float) * (g if new.ndim == 1 else g[:, :, None])).sum(1) - new[i]); c[i], r[i], micro[i] = mixin(c, b['c']), mixin(r, b['r']), mixin(micro, b['micro'])
    q = d['bones']; e, k = cKDTree(q[:, :3]).query(x, workers=4, distance_upper_bound=.06); bone = step(-(np.minimum(e, 1) - q[np.minimum(k, len(q) - 1), 3]), -.007, .001) * step(-d['m'], .002, .010) * (x[:, 2] < 1.9) * (d['claw'] < .02); c = F.mix(c, F.lin((44, 30, 30)), .55 * bone); print('coloured', f'{time.time() - t0:.0f} s', flush=True)
    o, _ = stand(d, v, f, float(d['voxel']), x, near); print('height', np.ptp(o[:, 2]).round(3), ' lowest', o[:, 2].min().round(3), ' front', o[:, 1].min().round(2), ' width', np.ptp(o[:, 0]).round(2))
    np.savez(out, v=o.astype(np.float32), f=f, n=B.normals(o, f).astype(np.float32), c=c.astype(np.float32), r=np.asarray(r, np.float32), micro=np.asarray(micro, np.float32), eye=s['eye'], k=s['k']); print('done', f'{time.time() - t0:.0f} s')

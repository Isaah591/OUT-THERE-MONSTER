"""ASTRA R08, skeleton for the Roblox model of round 6: how much every point follows each bone.    python s_rig.py -> work/rig.npz

His hide is torn iron lying over muscle, with gaps between.  If every sheet were weighted along its own surface, iron and muscle would drift through one another.  So the weights are a field in space: the body is filled with small cells, every
cell far from a joint belongs to one bone, and across each joint the share runs over as heat does through a solid (harmonic).  A plate and the muscle beneath it read the same field, hence move together.  An arm that hangs beside the body does not
touch its field: what belongs to which limb comes from the muscles he was built on.
Skull, jaw, teeth, eye, claws, stump stay stiff.  The jaw's share of throat and chewing muscles is the one of the approved jaw test, unchanged.  Rods and bare bones move as one piece with the flesh they stick in.
At most 4 bones per point, sum 1, nothing on Root; points that two MeshParts share get the same weights."""
import os, sys, time
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_mesh as M, s_bones as R          # noqa
J, B, unit = R.J, R.B, R.unit
H = .016          # size of a cell (m)
# how far from the joint the flesh takes part: on the side of the trunk, on the side of the limb; for shoulder and hip also how far into the trunk
BAND = dict(Spine=(.13, .13), Chest=(.14, .14), Neck=(.26, .18), Head=(.28, -.02), RightUpperArm=(.20, .19), LeftUpperArm=(.21, .19), RightLowerArm=(.22, .22), LeftLowerArm=(.18, .21), RightWrist=(.11, .11), RightHand=(.09, .08), RightUpperLeg=(.20, .19), LeftUpperLeg=(.17, .17), RightLowerLeg=(.19, .19), LeftLowerLeg=(.21, .22), RightFoot=(.09, .09), LeftFoot=(.09, .09), RightToes=(.07, .06), LeftToes=(.07, .06))
REACH = dict(RightUpperArm=.32, LeftUpperArm=.36, RightUpperLeg=.36, LeftUpperLeg=.30, Neck=.55)
CLAV, HIP = (.75, .36, .24), (.60, .25, .18)          # share, reach, run-out of the shoulder and hip bones in the chest and the pelvis


def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def plane(n):
    """the plane that halves a joint: where it lies, which way it looks (away from the trunk)"""
    i = B[n]; h, t = R.BONES[i][2:]; p = R.PARENT[n]; p = R.PARENT[p] if p.endswith('Hip') else p; q = R.BONES[B[p]]; return h, unit(unit(h - q[2]) + unit(t - h))


PLANE = {n: plane(n) for n in BAND}
LIMB = dict(armR=('RightUpperArm', 'RightLowerArm', 'RightWrist', 'RightHand'), armL=('LeftUpperArm', 'LeftLowerArm'), legR=('RightUpperLeg', 'RightLowerLeg', 'RightFoot', 'RightToes'), legL=('LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot', 'LeftToes')); TRUNK = ('Pelvis', 'Spine', 'Chest'); NECK = ('Neck', 'Head')
GROUPS = ('trunk', 'neck', 'armR', 'armL', 'legR', 'legL', 'deltR', 'deltL')


def groups(X):
    """which muscle group a place belongs to: that of the muscle it lies nearest to, from the muscle's own surface"""
    sys.path.insert(0, M.REPO + '/astra_r08_feral_r6/src'); import g_plan as G; best = np.full(len(X), 9., np.float32); lab = np.zeros(len(X), np.int8)
    for m in G.M:
        p = m['part']; g = {'neck': 1, 'armR': 2, 'foreR': 2, 'armL': 3, 'foreL': 3, 'legR': 4, 'legL': 5, 'foot': 4 if m['P'][0][0] < .1 else 5, 'shoulder': 6 if m['n'].endswith('R') else 7}.get(p, 0)
        for a, b, r, s in zip(m['P'][:-1], m['P'][1:], m['R'][:-1], m['R'][1:]): d = b - a; t = np.clip((X - a) @ d / (d @ d), 0, 1); q = np.linalg.norm(X - a - t[:, None] * d, axis=1) - (r + (s - r) * t); k = q < best; best[k] = q[k]; lab[k] = g
    return lab


def side(n, X): h, d = PLANE[n]; return (X - h) @ d


def regions(X, g):
    """the bone a place belongs to if it is clear of every joint, and whether it is (False: it lies in the bend of one)"""
    bone = np.full(len(X), B['Chest']); free = np.zeros(len(X), bool)
    def chain(k, first, names):
        bone[k] = B[first]
        for n in names:
            t = side(n, X[k]); a, b = BAND[n]; on = t > (b - a) / 2; idx = np.flatnonzero(k); prev = bone[idx] == (B[first] if n == names[0] else B[names[names.index(n) - 1]]); bone[idx[on & prev]] = B[n]; free[idx[(t > -a) & (t < b)]] = True
    trunk = np.isin(g, (0, 6, 7)); chain(trunk, 'Pelvis', ('Spine', 'Chest')); neck = g == 1; chain(neck, 'Chest', NECK)
    for l, q in (('armR', 6), ('armL', 7), ('legR', None), ('legL', None)):
        k = (g == GROUPS.index(l)) | ((g == q) if q else False)
        if q: k &= (g == GROUPS.index(l)) | (side(LIMB[l][0], X) > -BAND[LIMB[l][0]][0])
        chain(k, 'Chest' if 'arm' in l else 'Pelvis', LIMB[l]); n = LIMB[l][0]; free |= trunk & (side(n, X) > -BAND[n][0]) & (np.linalg.norm(X - PLANE[n][0], axis=1) < REACH[n])
    free |= trunk & (side('Neck', X) > -BAND['Neck'][0]) & (np.linalg.norm(X - PLANE['Neck'][0], axis=1) < REACH['Neck']); free |= (g == 1) & (side('Chest', X) < BAND['Chest'][1]) & (side('Chest', X) > -BAND['Chest'][0]); return bone, free


def field():
    """the cells of the body and their weights"""
    sys.path.insert(0, M.GAME + '/src'); import a_solid as S; t0 = time.time(); m = M.load(); z = np.load(M.GAME + '/work/solid_skin_body.npz'); v, f = z['v'].astype(float), z['f']; o = m['v'].min(0) - 4 * H; n = tuple(int(x) for x in np.ceil((m['v'].max(0) + 4 * H - o) / H).astype(int) + 1); D = S.inside(v, f, o, H, n)
    c = np.round((v - o) / H).astype(int); D[tuple(c.T)] = True; b = m['part'] >= 4; c = np.round((m['v'][b] - o) / H).astype(int); D[tuple(c.T)] = True; D = ndimage.binary_dilation(D, iterations=1); l, k = ndimage.label(D); D = l == np.bincount(l[D]).argmax(); ij = np.argwhere(D); X = ij * H + o; g = groups(X); bone, free = regions(X, g); N = len(X); idx = np.full(n, -1); idx[D] = np.arange(N); print(f'{N} cells, {free.sum()} of them in a bend, {time.time() - t0:.0f} s', flush=True)
    W = np.zeros((N, len(B)), np.float32); W[np.arange(N), bone] = 1; I, K = [], []
    for a in range(3): p = idx[tuple(slice(0, -1) if i == a else slice(None) for i in range(3))]; q = idx[tuple(slice(1, None) if i == a else slice(None) for i in range(3))]; e = (p >= 0) & (q >= 0); I += [p[e], q[e]]; K += [q[e], p[e]]
    I, K = np.concatenate(I), np.concatenate(K); foreign = np.isin(g, (2, 3, 4, 5)); near = np.zeros(N, bool)
    for nme in REACH: near |= np.linalg.norm(X - PLANE[nme][0], axis=1) < REACH[nme] + 2 * H
    touch = (g[I] != g[K]) & (foreign[I] | foreign[K]) & ~(near[I] & near[K]); I, K = I[~touch], K[~touch]          # an arm and the flank it hangs against are not one piece of flesh
    G = coo_matrix((np.ones(len(I)), (I, K)), shape=(N, N)).tocsr(); u = np.flatnonzero(free); from scipy.sparse.csgraph import connected_components; lab = connected_components(G[u][:, u], directed=False)[1]
    for c in range(lab.max() + 1):
        k = u[lab == c]; A = G[k]; deg = np.asarray(A.sum(1)).ravel(); rest = np.ones(N, bool); rest[k] = False; rhs = A[:, rest] @ W[rest]
        if np.abs(rhs).sum() == 0 or len(k) < 2: continue
        W[k] = cg(diags(deg) - A[:, k], np.asarray(rhs), W[k])
    print(f'  solved, {time.time() - t0:.0f} s', flush=True); W = np.clip(W, 0, 1); S_ = ss(W); W = np.where(free[:, None], S_ / np.maximum(S_.sum(1, keepdims=True), 1e-9), W); return dict(X=X, W=W, g=g, free=free, near=near, o=o, idx=idx, bone=bone)


def cg(A, b, x):
    """several right sides at once, conjugate gradients with the diagonal as first guess"""
    A = A.tocsr(); d = 1 / np.maximum(A.diagonal(), 1e-9); j = np.flatnonzero(np.abs(b).sum(0) > 0); y = x[:, j].astype(float) * 0; r = b[:, j].astype(float).copy(); z = r * d[:, None]; p = z.copy(); rz = (r * z).sum(0); r0 = np.linalg.norm(r, axis=0) + 1e-20
    for _ in range(3000):
        q = A @ p; a = rz / np.maximum((p * q).sum(0), 1e-30); y += a * p; r -= a * q
        if (np.linalg.norm(r, axis=0) / r0).max() < 1e-5: break
        z = r * d[:, None]; n = (r * z).sum(0); p = z + n / np.maximum(rz, 1e-30) * p; rz = n
    out = np.zeros_like(x); out[:, j] = y; return out


def sample(F, P, g=None):
    """the field at any place, from the cells round it; cells of a limb that merely hangs close by do not count"""
    g = groups(P) if g is None else g; t = cKDTree(F['X']); d, i = t.query(P, k=27, distance_upper_bound=2.2 * H, workers=4); ok = np.isfinite(d); i = np.where(ok, i, 0); d = np.where(ok, d, 9.); w = np.clip(1 - d / (2.2 * H), 0, 1) ** 2; limb = lambda q: np.select([(q == 2), (q == 3), (q == 4), (q == 5)], [1, 2, 3, 4], 0); a, b = limb(g)[:, None], limb(F['g'])[i]; w *= (a == b) | F['free'][i] | (F['near'][i] & ((a == 0) | (b == 0)) & ~((a == 0) & (b > 0))); bad = w.sum(1) < 1e-9
    if bad.any(): w[bad] = 0; w[bad, 0] = 1; j = t.query(P[bad], workers=4)[1]; i[bad, 0] = j
    w /= w.sum(1, keepdims=True); return np.einsum('ij,ijk->ik', w, F['W'][i])


def weights():
    m = M.load(); v, f, part, kind, piece, weld = (m[k] for k in ('v', 'f', 'part', 'kind', 'piece', 'weld')); n = weld.max() + 1; c = np.zeros((n, 3)); c[weld] = v; P = M.PARTS.index; body = part >= 4; on = np.zeros(n, bool); on[weld[body]] = True; F = field(); W = np.zeros((n, len(B))); u = np.flatnonzero(on); W[u] = sample(F, c[u])
    # shoulder and hip bones take a share of the chest and the pelvis round their joints
    for s in ('Right', 'Left'):
        for b, p, e, (q, far, run) in ((s + 'Shoulder', 'Chest', s + 'UpperArm', CLAV), (s + 'Hip', 'Pelvis', s + 'UpperLeg', HIP)): d = np.linalg.norm(c - J[e], axis=1); k = q * ss((far - d) / run); W[:, B[b]] = W[:, B[p]] * k; W[:, B[p]] *= 1 - k
    for p, b in (('Head', 'Head'), ('Jaw', 'Jaw'), ('Eyes', 'Head')): W[weld[part == P(p)]] = np.eye(len(B))[B[b]]
    # one-piece things
    note = {}; tree = cKDTree(F['X'])
    for p in M.PARTS[4:]:
        for kd in (2, 3, 4, 5):
            t = (part[f[:, 0]] == P(p)) & (kind == kd)
            for i in np.unique(piece[t]):
                k = np.unique(weld[f[t & (piece == i)]]); q = c[k]
                if kd == 5: W[k] = np.eye(len(B))[B['LeftLowerArm']]; continue
                deep = tree.query(q)[0] < H; s = W[k][deep].mean(0) if deep.any() else W[k].mean(0)
                if kd == 4: a = np.linalg.svd(q - q.mean(0), full_matrices=False)[2][0]; r = (q - q.mean(0)) @ a; r = (r - r.min()) / np.ptp(r); W[k] = np.outer(1 - r, W[k][r < .15].mean(0)) + np.outer(r, W[k][r > .85].mean(0)); continue          # a strap spans from one end to the other
                hit = [x for x, y in R.CLAWS.items() if y == i and p == 'RightArm' and kd == 3]
                if hit: s = np.eye(len(B))[B[f'RightClaw{hit[0]}']]
                elif p in ('RightArm', 'LeftArm', 'RightLeg', 'LeftLeg'): s = np.eye(len(B))[s.argmax()]
                W[k] = s / s.sum(); note[f'{p} {("rod", "bone")[kd - 2]} {i}'] = {R.NAMES[j]: round(float(s[j]), 2) for j in np.argsort(-s)[:3] if s[j] > .02}
    # the jaw's share of throat and cheeks, as tested and approved (rods and bones are stiff and take none)
    sys.path.insert(0, M.GAME + '/src'); import a_jaw as Q; wj = np.zeros(n)
    for p in ('Neck', 'Torso'): k = part == P(p); wj[weld[k]] = Q.weights(p, v[k])
    wj[weld[f[np.isin(kind, (2, 3))]]] = 0; wj[wj < 4e-3] = 0; k = wj > 0; W[k] = limit(W[k], 3) * (1 - wj[k, None]); W[k, B['Jaw']] += wj[k]; x = part == P('Muscles'); q = Q.weights('Muscles', v[x]); y = np.zeros((x.sum(), len(B))); y[:, B['Head']] = 1 - q; y[:, B['Jaw']] = q; W[weld[x]] = y
    return limit(W)[weld], note, F


def limit(W, k=4): W = np.clip(W, 0, None); W[W < 4e-3] = 0; i = np.argsort(-W, axis=1)[:, k:]; np.put_along_axis(W, i, 0, axis=1); return W / W.sum(1, keepdims=True)


if __name__ == '__main__':
    W, note, F = weights(); assert np.isfinite(W).all(); np.savez_compressed(M.WORK + '/rig.npz', w=W.astype(np.float32), names=np.array(R.NAMES)); print('bones per point at most', (W > 0).sum(1).max()); [print(f'{b:15s} points {int((W[:, i] > 0).sum()):6d}  whole {int((W[:, i] > .999).sum()):6d}  strongest {W[:, i].max():.2f}') for i, b in enumerate(R.NAMES)]; [print('  ', k, x) for k, x in note.items() if 'rod' in k]

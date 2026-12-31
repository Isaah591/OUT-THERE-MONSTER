"""Purple Monster V5 R5, rig: the skeleton and the skin weights.    python k_rig.py -> model/work/rig.npz

    Root                                  on the floor at the origin, moves nothing by itself
    └ LowerTorso                          the pelvis
      ├ UpperTorso                        the chest (the waist between them)
      │ ├ Neck > Head > Jaw
      │ ├ LeftUpperArm > LeftLowerArm > LeftHand > LeftClaw
      │ └ RightUpperArm > RightLowerArm > RightHand > RightClaw
      ├ LeftUpperLeg > LeftLowerLeg > LeftFoot
      └ RightUpperLeg > RightLowerLeg > RightFoot

The names, the order and the bone axes are the Green Stalker's (no eye bones: the sockets are empty), and one more bone in each hand: Claw, the small claw, so that the pincers can open and close. metres, Z up, the creature faces -Y, its left is +X. Each joint sits in the middle of the limb as measured on R5; the two sides differ
because the creature does. Local Y runs along the bone, local X points to the creature's left: -X swings an arm or a leg forward, the elbow bends with -X, the knee with +X; +X bends the torso, neck and head forward, +Y turns them to the
creature's left, +Z tilts them to its right; +X opens the jaw; -Z closes the left small claw, +Z the right one.

Weights. The hide is one continuous skin, so it bends smoothly. Every weight is worked out on the seven parts joined into one surface: points that two MeshParts share get exactly the same weights, so no pose can open a gap between them. A
weight runs from 0 to 1 over a band of skin around its joint as a heat flow does (harmonic). Skull, jaw bone and pincers stay rigid; every tooth follows the skull or the jaw whole. At most 4 bones per point, sum 1, nothing on Root.
"""
import os, sys
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.sparse.linalg import splu
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k_mesh as M  # noqa: E402
A = lambda *p: np.array(p, float)
J = dict(Pelvis=A(-.005, .11, 1.27), Waist=A(-.012, .07, 1.50), Neck=A(-.01, -.03, 2.03), Head=A(.01, -.17, 2.11), HeadEnd=A(.02, -.30, 2.41), Jaw=A(.03, -.215, 1.985), JawEnd=A(.06, -.41, 1.83),
         LeftUpperArm=A(.340, -.015, 2.05), LeftLowerArm=A(.500, -.235, 1.48), LeftHand=A(.588, -.485, 1.165), LeftHandEnd=A(.64, -.74, .84), RightUpperArm=A(-.415, -.005, 2.04), RightLowerArm=A(-.592, -.05, 1.46), RightHand=A(-.656, -.31, 1.21), RightHandEnd=A(-.665, -.72, .93),
         LeftClaw=A(.500, -.650, 1.000), LeftClawEnd=A(.467, -.693, .84), RightClaw=A(-.530, -.600, 1.090), RightClawEnd=A(-.481, -.692, .94), LeftUpperLeg=A(.195, .115, 1.27), LeftLowerLeg=A(.24, .05, .70), LeftFoot=A(.29, .125, .30), LeftFootEnd=A(.33, .15, .03), RightUpperLeg=A(-.225, .115, 1.26), RightLowerLeg=A(-.285, -.015, .70), RightFoot=A(-.38, -.07, .30), RightFootEnd=A(-.41, -.14, .03))
# the bands of skin that bend, metres: how far from the cut (or the joint) the skin takes part, on the trunk's side and on the limb's side; `under` = extra beneath the arm, which has to stretch most
PAR = dict(arm_t=.18, arm_l=.13, arm_ut=.17, arm_ul=.15, leg_t=.13, leg_l=.17, elbow=dict(Left=(.13, .13), Right=(.16, .16)), wrist=(.06, .06), knee=dict(Left=(.17, .17), Right=(.20, .20)), ankle=dict(Left=(.11, .10), Right=(.14, .12)), collar=.31, neck=.55, top=.30, throat=(.45, .50), claw=(.15, .27))


def bones():
    L = [('Root', None, A(0, 0, 0), A(0, 0, .3)), ('LowerTorso', 'Root', J['Pelvis'], J['Waist']), ('UpperTorso', 'LowerTorso', J['Waist'], J['Neck']), ('Neck', 'UpperTorso', J['Neck'], J['Head']), ('Head', 'Neck', J['Head'], J['HeadEnd']), ('Jaw', 'Head', J['Jaw'], J['JawEnd'])]
    for s in ('Left', 'Right'): L += [(s + 'UpperArm', 'UpperTorso', J[s + 'UpperArm'], J[s + 'LowerArm']), (s + 'LowerArm', s + 'UpperArm', J[s + 'LowerArm'], J[s + 'Hand']), (s + 'Hand', s + 'LowerArm', J[s + 'Hand'], J[s + 'HandEnd']), (s + 'Claw', s + 'Hand', J[s + 'Claw'], J[s + 'ClawEnd'])]
    for s in ('Left', 'Right'): L += [(s + 'UpperLeg', 'LowerTorso', J[s + 'UpperLeg'], J[s + 'LowerLeg']), (s + 'LowerLeg', s + 'UpperLeg', J[s + 'LowerLeg'], J[s + 'Foot']), (s + 'Foot', s + 'LowerLeg', J[s + 'Foot'], J[s + 'FootEnd'])]
    return L


BONES = bones()
B = {b[0]: i for i, b in enumerate(BONES)}


def unit(v): return np.asarray(v, float) / np.linalg.norm(v)


def rest():
    """each bone's rest frame (4 x 4): Y along the bone, X to the creature's left, as gs17f_rig.build_armature"""
    out = {}
    for n, _, h, t in BONES: y = unit(t - h); X = A(1, 0, 0); x = unit(X - (X @ y) * y); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, np.cross(x, y), h; out[n] = m
    return out


def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


class Skin:
    """the seven parts joined into one surface (one point per place)"""
    def __init__(s):
        m = M.load(); s.v0, s.f0, s.part0, s.cap, s.weld = m['v'], m['f'], m['part'], m['cap'], m['weld']; s.n = s.weld.max() + 1; s.v = np.zeros((s.n, 3)); s.v[s.weld] = s.v0; s.f = s.weld[s.f0]; s.on = np.zeros((s.n, 7), bool); s.on[s.weld, s.part0] = True; f = s.f[~s.cap]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; s.skin = np.zeros(s.n, bool); s.skin[f] = True
        i, j, w = [], [], []
        for a in range(3): o, p, q = f[:, a], f[:, (a + 1) % 3], f[:, (a + 2) % 3]; e, g = s.v[p] - s.v[o], s.v[q] - s.v[o]; c = np.clip((e * g).sum(1) / np.maximum(np.linalg.norm(np.cross(e, g), axis=1), 1e-12), .05, 4); i += [p, q]; j += [q, p]; w += [c, c]
        i, j, w = map(np.concatenate, (i, j, w)); s.G = coo_matrix((w, (i, j)), shape=(s.n, s.n)).tocsr(); s.L = coo_matrix((np.linalg.norm(s.v[i] - s.v[j], axis=1) + 1e-9, (i, j)), shape=(s.n, s.n)).tocsr(); s.L.data[:] = np.linalg.norm(s.v[np.repeat(np.arange(s.n), np.diff(s.L.indptr))] - s.v[s.L.indices], axis=1) + 1e-9; s.piece = connected_components(coo_matrix((np.ones(3 * len(s.f)), (s.f.ravel(), np.roll(s.f, 1, 1).ravel())), shape=(s.n, s.n)), directed=False)[1]; s.main = s.piece == np.argmax(np.bincount(s.piece))

    def far(s, src, only=None):
        """distance along the skin from the points src; only: may pass through these points alone"""
        L = s.L
        if only is not None: d = diags(only.astype(float)); L = (d @ s.L @ d).tocsr(); L.eliminate_zeros()
        return dijkstra(L, indices=np.flatnonzero(src), min_only=True)

    def flow(s, zero, one):
        """0 on the points `zero`, 1 on the points `one`, a harmonic run between them along the skin"""
        x = one.astype(float); free = s.skin & s.main & ~zero & ~one; lab = connected_components(s.G[free][:, free], directed=False)[1]; k = np.flatnonzero(free); touch = np.asarray(s.G[k][:, np.flatnonzero(zero | one)].sum(1)).ravel() > 0; k = k[np.bincount(lab, touch)[lab] > 0]; D = diags(np.asarray(s.G[k].sum(1)).ravel()); x[k] = splu((D - s.G[k][:, k]).tocsc()).solve(s.G[k] @ x); return x

    def smooth(s, w, n=10):
        P = diags(1 / np.maximum(np.asarray(s.G.sum(1)).ravel(), 1e-12)) @ s.G; o = s.skin & s.main
        for _ in range(n): w = np.where(o, .5 * w + .5 * (P @ w), w)
        return w


def weights(s):
    v = s.v; W = np.zeros((s.n, len(BONES))); head, jaw, torso = s.on[:, 0], s.on[:, 1], s.on[:, 2]; main = s.main & s.skin
    # how far each point belongs to each limb: 0 on the trunk, 1 on the limb, the band around the cut wider on the side that has to stretch
    limb = {}
    for p, nm in ((3, 'LeftArm'), (4, 'RightArm'), (5, 'LeftLeg'), (6, 'RightLeg')):
        on = s.on[:, p] & main; cut = on & torso; d_in, d_out = s.far(cut, on), s.far(cut, main & ~(on & ~cut)); jn = J[nm.replace('Arm', 'UpperArm').replace('Leg', 'UpperLeg')]
        if p < 5: under = ss((jn[2] - v[:, 2]) / .22); a, b = PAR['arm_t'] + PAR['arm_ut'] * under, PAR['arm_l'] + PAR['arm_ul'] * under
        else: a, b = PAR['leg_t'], PAR['leg_l']
        limb[nm] = np.where(s.on[:, p] & ~s.skin, 1, ss(s.flow(main & ~on & (d_out > a), on & (d_in > b))))
    # along each limb: elbow and wrist, knee and ankle, across the plane that halves the joint
    seg = {}
    for sd in ('Left', 'Right'):
        for ch, (a, b, c), (h1, h2) in (('Arm', ('UpperArm', 'LowerArm', 'Hand'), (PAR['elbow'][sd], PAR['wrist'])), ('Leg', ('UpperLeg', 'LowerLeg', 'Foot'), (PAR['knee'][sd], PAR['ankle'][sd]))):
            q = [J[sd + x] for x in (a, b, c, c + 'End')]; n1, n2 = unit(unit(q[1] - q[0]) + unit(q[2] - q[1])), unit(unit(q[2] - q[1]) + unit(q[3] - q[2])); t1, t2 = (v - q[1]) @ n1, (v - q[2]) @ n2; w1, w2 = ss((t1 + h1[0]) / sum(h1)), ss((t2 + h2[0]) / sum(h2)); seg[sd + ch] = [1 - w1, w1 * (1 - w2), w1 * w2]
    # the trunk: pelvis to chest across the waist, chest to neck to skull, skull to jaw
    up = ss((v[:, 2] - 1.37) / (1.64 - 1.37)); hd = head & main; ring = hd & torso; skull = hd & ~ring; dn = s.far(ring | (jaw & torso & main), torso & main | jaw & torso); arm = np.maximum(limb['LeftArm'], limb['RightArm']); lo = s.flow(main & torso & (dn > PAR['collar']), skull | (jaw & main)); lo[~s.skin | ~s.main] = 0
    neck, top = ss(lo / PAR['neck']), ss((lo - PAR['top']) / (.96 - PAR['top'])); t = {'LowerTorso': 1 - up, 'UpperTorso': up * (1 - neck), 'Neck': up * neck * (1 - top), 'Head': up * neck * top}
    # the jaw: 1 on the bone, 0 on the skull, the cheeks and the throat between them, measured as the angle around the hinge
    h = J['Jaw']; ang = np.degrees(np.arctan2(-(v[:, 2] - h[2]), -(v[:, 1] - h[1]))); reach = np.hypot(v[:, 1] - h[1], v[:, 2] - h[2]); up_ = -3 - 7 * ss((v[:, 1] + .455) / .05); t_ = np.clip((ang - up_) / (33 - up_), 0, 1); jw = (.45 * t_ + .55 * ss(t_)) * ss((reach - .02) / .07) * ss((-.16 - v[:, 1]) / .10); jw[skull & (ang < up_)] = 0; away = torso & ~head & ~jaw; jw[away] *= ss((lo[away] - PAR['throat'][0]) / PAR['throat'][1])
    jw = np.where(s.main, s.smooth(jw, 12), jw)
    for k, x in t.items(): W[:, B[k]] = x
    W[:, B['Jaw']] = jw * (W[:, B['Neck']] + W[:, B['Head']] + W[:, B['UpperTorso']]); keep = 1 - jw; W[:, B['Neck']] *= keep; W[:, B['Head']] *= keep; W[:, B['UpperTorso']] *= keep
    for nm, x in limb.items():
        W *= (1 - x)[:, None]; sd = nm[:4] if nm[0] == 'L' else nm[:5]; sg = seg[nm]
        for k, b in enumerate(('UpperArm', 'LowerArm', 'Hand') if 'Arm' in nm else ('UpperLeg', 'LowerLeg', 'Foot')): W[:, B[sd + b]] += x * sg[k]
    # the small claw of each pincer: whole from its knuckle to its tip
    for sd, p in (('Left', 3), ('Right', 4)):
        on = s.on[:, p] & main; tip = on & (np.linalg.norm(v - J[sd + 'ClawEnd'], axis=1) < .035); d = s.far(tip, on); x = ss(s.flow(on & (d > PAR['claw'][1]) | main & ~on, on & (d < PAR['claw'][0]))) * W[:, B[sd + 'Hand']]; W[:, B[sd + 'Claw']] = x; W[:, B[sd + 'Hand']] -= x
    # the teeth, whole
    for q in np.unique(s.piece[~s.main]): k = s.piece == q; W[k] = 0; W[k, B['Head' if (s.on[k, 0]).all() else 'Jaw']] = 1
    # the hidden closing pieces: their inner points take an even mix from the rim around them
    inner = ~s.skin
    if inner.any():
        f = s.f[s.cap]; i = np.concatenate([f[:, [0, 1, 2]].ravel(), f[:, [1, 2, 0]].ravel()]); j = np.concatenate([f[:, [1, 2, 0]].ravel(), f[:, [0, 1, 2]].ravel()]); G = coo_matrix((np.ones(len(i)), (i, j)), shape=(s.n, s.n)).tocsr(); k = np.flatnonzero(inner); D = diags(np.asarray(G[k].sum(1)).ravel()); W[inner] = 0; W[k] = splu((D - G[k][:, k]).tocsc()).solve(G[k] @ W)
    return limit(W)


def limit(W, k=4):
    W = np.clip(W, 0, None); W[W < 2e-3] = 0; i = np.argsort(-W, axis=1)[:, k:]; np.put_along_axis(W, i, 0, axis=1); return W / W.sum(1, keepdims=True)


if __name__ == '__main__':
    s = Skin(); W = weights(s); assert np.isfinite(W).all(); np.savez_compressed(f'{M.WORK}/rig.npz', w=W[s.weld].astype(np.float32), names=np.array([b[0] for b in BONES])); print('points', s.n, 'closing points inside', (~s.skin).sum(), 'bones per point', (W > 0).sum(1).max()); [print(f'{b[0]:15s} points {int((W[:, i] > 0).sum()):6d}  whole {int((W[:, i] > .999).sum()):6d}') for i, b in enumerate(BONES)]

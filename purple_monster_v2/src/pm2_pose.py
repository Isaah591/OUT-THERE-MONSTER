"""Livid (Purple Monster V2): does the body work? A throw-away skeleton on the game model (nothing of it is delivered as a rig).

The creature moves like someone on crutches: both fists are thrown forward, the body vaults over them, the single leg lands and drives
the next throw. Four moments are posed, measured (stretching, gaps between the MeshParts, balance) and rendered.

    python pm2_pose.py check                       -> analysis/pose_test.json
    python pm2_pose.py render POSE VIEW OUT.png H  (POSE: reach vault listen strike)
"""
import json, os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm2_shape as S
import pm2_view as V
from pm2_build import undrift
J = {k: np.array(v, float) for k, v in S.J.items()}; STUD = .28
c0 = lambda p: np.array(p, float) * (0, 1, 1)


def bones():
    B = dict(Hips=(J['pelvis'], J['loin'], None), Spine=(J['loin'], J['chest'], 'Hips'), Chest=(J['chest'], J['withers'], 'Spine'), Neck=(np.array([0, -.22, 1.70]), J['neck2'], 'Chest'),
             Head=(np.array([0, -.62, 1.44]), S.H((0, -.02, -.34)), 'Neck'), Jaw=(S.H((0, .045, .120)), S.H((0, -.22, .22)), 'Head'),
             Thigh=(c0(J['hip']), c0(J['knee']), 'Hips'), Shin=(c0(J['knee']), c0(J['hock']), 'Thigh'), Foot=(c0(J['hock']), np.array([0, .80, .05]), 'Shin'))
    for s, n in ((1, 'L'), (-1, 'R')):
        m = lambda k: J[k] * (s, 1, 1)
        B['UpperArm' + n] = (m('shoulder'), m('elbow'), 'Chest'); B['Forearm' + n] = (m('elbow'), m('wrist'), 'UpperArm' + n); B['Fist' + n] = (m('wrist'), np.array([.525 * s, -.17, .05]), 'Forearm' + n)
    return B


RAD = dict(Hips=.17, Spine=.20, Chest=.25, Neck=.18, Head=.18, Jaw=.1, UpperArm=.13, Forearm=.09, Fist=.085, Thigh=.19, Shin=.12, Foot=.14)
ALLOW = dict(Head=('Neck', 'Head', 'Jaw', 'Chest'), Torso=('Hips', 'Spine', 'Chest', 'Neck', 'UpperArmL', 'UpperArmR', 'Thigh'), LeftArm=('Chest', 'UpperArmL', 'ForearmL', 'FistL'), RightArm=('Chest', 'UpperArmR', 'ForearmR', 'FistR'), Leg=('Hips', 'Thigh', 'Shin', 'Foot'))
kind = lambda n: n[:-1] if n[-1] in 'LR' and n[:-1] in RAD else n


def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def weights(P, B, parts):
    names = list(B); may = np.array([[all(n in ALLOW[q] for q in ps) for n in names] for ps in parts]); D = []
    for n in names:
        a, b, _ = B[n]; ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); D.append(np.linalg.norm(P - a - t[:, None] * ab, axis=1) / RAD[kind(n)])
    D = np.stack(D, 1); ji = names.index('Jaw'); D[:, ji] = 1e3
    W = 1 / (np.where(may, D, 1e3) ** 6 + 1e-6); W /= W.sum(1)[:, None]
    q = S.HL(undrift(P)); t = np.clip(np.arctan2(q[:, 0], .06 - q[:, 1]) / 2.0, -1, 1); bite = S.tooth_line(t)[:, 2]                     # the lower jaw is what lies above the line of the bite
    j = step(q[:, 2] - bite, -.003, .003) * step(-q[:, 1], -.055, .045) * step(-q[:, 2], -.40, -.27) * may[:, ji]; W = W * (1 - j)[:, None]; W[:, ji] = j
    np.put_along_axis(W, np.argsort(-W, 1)[:, 4:], 0, 1); W[W < .02] = 0; return W / W.sum(1)[:, None], names


def rot(axis, deg):
    a = np.radians(deg); k = np.array(axis, float); k /= np.linalg.norm(k); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


X = (1, 0, 0)     # a positive turn about X swings a hanging limb back and tips the front of the body down
POSES = dict(
    reach=dict(Spine=(X, 7), Chest=(X, 5), Neck=(X, -16), Head=(X, -8), UpperArmL=((1, .10, 0), -44), UpperArmR=((1, -.10, 0), -38), ForearmL=(X, 6), ForearmR=(X, 4), FistL=(X, 22), FistR=(X, 20), Thigh=(X, 44), Shin=(X, -40), Foot=(X, 24)),
    vault=dict(Spine=(X, -8), Chest=(X, -6), Neck=(X, 2), Head=(X, -6), UpperArmL=((1, -.05, 0), 20), UpperArmR=((1, .05, 0), 15), ForearmL=(X, 6), ForearmR=(X, 6), FistL=(X, -20), FistR=(X, -16), Thigh=(X, -20), Shin=(X, -14), Foot=(X, 32)),
    listen=dict(Chest=((.6, 0, 1), 5), Neck=((.3, .5, 1), 14), Head=((-.2, .9, 1), 24), UpperArmL=((1, .1, 0), -26), ForearmL=(X, -34), FistL=(X, 10), UpperArmR=(X, 4), Thigh=(X, 4), Shin=(X, -4)),
    strike=dict(Hips=(X, -22), Spine=(X, -9), Chest=((1, 0, .25), -8), Neck=(X, 4), Head=(X, 20), Jaw=(X, -26), UpperArmL=((1, .55, -.25), -58), UpperArmR=((1, -.35, .2), -20), ForearmL=(X, -26), ForearmR=(X, -58), FistL=(X, 12), FistR=(X, 6), Thigh=(X, 20), Shin=(X, -14), Foot=(X, 16)))


def load():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(HERE, '..', 'model', 'livid_game.blend'))); obs = sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name); own = {}; Ps = []
    for o in obs:
        P = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float) * STUD; Ps.append(P)
        for p in P: own.setdefault(tuple(np.round(p, 5)), set()).add(o.name.split('_')[1])
    B = bones(); Ws = [weights(P, B, [own[tuple(np.round(p, 5))] for p in P]) for P in Ps]; return obs, Ps, B, Ws


def pose(Ps, B, Ws, name):
    M = {}; ps = POSES[name]; Qs = []
    for n, (a, _, par) in B.items():
        R0, t0 = M[par] if par else (np.eye(3), np.zeros(3)); R = rot(*ps[n]) if n in ps else np.eye(3); M[n] = (R0 @ R, R0 @ (a - R @ a) + t0)
    for P, (W, names) in zip(Ps, Ws): Qs.append(sum(W[:, i:i + 1] * (P @ M[n][0].T + M[n][1]) for i, n in enumerate(names)))
    if name in ('reach', 'vault', 'listen'):                    # stand it on its fists and its foot
        fist, foot = [np.concatenate([Q[(W[:, [names.index(k) for k in ks]].sum(1) > .6)] for Q, (W, names) in zip(Qs, Ws)]) for ks in ((('FistR',) if name == 'listen' else ('FistL', 'FistR')), ('Foot',))]
        for _ in range(6):
            a, b = fist[fist[:, 2].argmin()], foot[foot[:, 2].argmin()]; R = rot(X, -np.degrees(np.arctan((b[2] - a[2]) / (b[1] - a[1])))); fist, foot = fist @ R.T, foot @ R.T; Qs = [Q @ R.T for Q in Qs]
    A = np.concatenate(Qs); f = (A[:, 2].min(), (A[:, 1].min() + A[:, 1].max()) / 2 - .06); return [Q - (0, f[1], f[0]) for Q in Qs]


def check():
    obs, Ps, B, Ws = load(); rep = {}
    for name in POSES:
        Qs = pose(Ps, B, Ws, name); bd = {}; r = {}
        for o, P, Q, (W, _) in zip(obs, Ps, Qs, Ws):
            for p, q in zip(P, Q): bd.setdefault(tuple(np.round(p, 5)), []).append(q)
            e = np.zeros(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); l0, l1 = [np.linalg.norm(K[e[:, 0]] - K[e[:, 1]], axis=1) for K in (P, Q)]; k = l0 > .004; s = l1[k] / l0[k]
            r[o.name] = dict(stretched_over_2=round(float((s > 2).mean()), 5), p99=round(float(np.percentile(s, 99)), 3), max_influences=int((W > 0).sum(1).max()))
        g = [np.ptp(np.array(q), 0).max() for q in bd.values() if len(q) > 1]; A = np.concatenate(Qs)
        fist = np.concatenate([Q[W[:, [n.index('FistL'), n.index('FistR')]].sum(1) > .6] for Q, (W, n) in zip(Qs, Ws)])[:, 2].min(); foot = np.concatenate([Q[W[:, n.index('Foot')] > .6] for Q, (W, n) in zip(Qs, Ws)])[:, 2].min()
        r.update(shared_border_vertices=len(g), largest_border_gap_mm=round(float(max(g)) * 1000, 4), fists_above_floor_mm=round(float(fist) * 1000, 1), foot_above_floor_mm=round(float(foot) * 1000, 1), height_m=round(float(A[:, 2].max()), 2), length_m=round(float(np.ptp(A[:, 1])), 2)); rep[name] = r
        print(name, {k: v for k, v in r.items() if not isinstance(v, dict)}, 'worst stretch share', max(v['stretched_over_2'] for v in r.values() if isinstance(v, dict)), flush=True)
    json.dump(rep, open(os.path.join(HERE, '..', 'analysis', 'pose_test.json'), 'w'), indent=1)


def render(name, view, out, h):
    obs, Ps, B, Ws = load(); Qs = pose(Ps, B, Ws, name)
    for o, Q in zip(obs, Qs): o.data.vertices.foreach_set('co', Q.astype(np.float32).ravel()); o.data.normals_split_custom_set([(0, 0, 0)] * len(o.data.loops)); o.data.update()
    V.setup(20); V.world((.006, .006, .007)); hgt = max(Q[:, 2].max() for Q in Qs) * (1.12 if name == 'strike' else 1.24); top = hgt * (.47 if name == 'strike' else .43); V.VIEWS.update(side=(90, 2, (0, 0, top), hgt, 1.32), q34=(38, 4, (0, 0, top), hgt, 1.16), front=(8, 1, (.12 if name == 'strike' else 0, 0, top), hgt, 1.05)); V.shoot(view, out, h)


if __name__ == '__main__':
    check() if sys.argv[1] == 'check' else render(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))

"""Purple Monster V3: does the body work? A throw-away skeleton on the game model (nothing of it is delivered as a rig).

An upright walker on two legs. Three moments are posed, measured (stretching, gaps between the MeshParts, feet on the floor) and rendered.

    python pm3_pose.py check                       -> analysis/pose_test.json
    python pm3_pose.py render POSE VIEW OUT.png H  (POSE: stalk grab roar)
"""
import json, os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm3_shape as S
import pm3_view as V
from pm3_build import near, step, undrift
J = {k: np.array(v, float) for k, v in S.J.items()}; STUD = .28


def bones():
    B = dict(Hips=(J['pelvis'], J['waist'], None), Spine=(J['waist'], J['chest'], 'Hips'), Chest=(J['chest'], np.array([0, .03, 1.95]), 'Spine'), Head=(np.array([0, -.04, 2.00]), S.H((0, -.02, .10)), 'Chest'), Jaw=(S.H((0, .045, -.080)), S.H((0, -.13, -.30)), 'Head'))
    for s, n in ((1, 'L'), (-1, 'R')):
        m = lambda k: (J[k] if isinstance(k, str) else np.array(k)) * (s, 1, 1)
        B['UpperArm' + n] = (m('shoulder'), m('elbow'), 'Chest'); B['Forearm' + n] = (m('elbow'), m('wrist'), 'UpperArm' + n); B['Hand' + n] = (m('wrist'), m((.60, -.29, .62)), 'Forearm' + n)
        B['Thigh' + n] = (m('hip'), m('knee'), 'Hips'); B['Shin' + n] = (m('knee'), m('ankle'), 'Thigh' + n); B['Foot' + n] = (m('ankle'), m((.352, -.22, .05)), 'Shin' + n)
    return B


RAD = dict(Hips=.17, Spine=.18, Chest=.24, Head=.17, Jaw=.1, UpperArm=.115, Forearm=.100, Hand=.09, Thigh=.135, Shin=.105, Foot=.12)
ALLOW = dict(Head=('Head', 'Jaw', 'Chest'), Torso=('Hips', 'Spine', 'Chest', 'Head', 'UpperArmL', 'UpperArmR', 'ThighL', 'ThighR'), LeftArm=('Chest', 'UpperArmL', 'ForearmL', 'HandL'), RightArm=('Chest', 'UpperArmR', 'ForearmR', 'HandR'),
             LeftLeg=('Hips', 'ThighL', 'ShinL', 'FootL'), RightLeg=('Hips', 'ThighR', 'ShinR', 'FootR'))
kind = lambda n: n[:-1] if n[-1] in 'LR' and n[:-1] in RAD else n


def weights(P, B, parts):
    """a border vertex follows only bones that every part it belongs to knows; at most four bones each (Roblox's limit)"""
    names = list(B); may = np.array([[all(n in ALLOW[q] for q in ps) for n in names] for ps in parts]); D = []
    for n in names:
        a, b, _ = B[n]; ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); d = np.linalg.norm(P - a - t[:, None] * ab, axis=1) / RAD[kind(n)]
        if kind(n) != n: d = np.where(P[:, 0] * (1 if n[-1] == 'L' else -1) < -.02, 1e3, d)
        D.append(d)
    D = np.stack(D, 1); ji = names.index('Jaw'); D[:, ji] = 1e3
    W = 1 / (np.where(may, D, 1e3) ** 6 + 1e-6); W /= W.sum(1)[:, None]
    u = undrift(P); q = S.HL(u); T = S.teeth(); a, b = [near([f for k, f in T if k == r], u.astype(np.float32), .03) for r in ('upper', 'lower')]
    j = step(-q[:, 2], .150, .235) * step(-q[:, 1], -.060, .000) * step(q[:, 2], -.41, -.37) * (np.abs(q[:, 0]) < .17); j = np.where((a < .004) & (a < b), 0, np.where((b < .004) & (b <= a), 1, j)) * may[:, ji]; W = W * (1 - j)[:, None]; W[:, ji] = j
    np.put_along_axis(W, np.argsort(-W, 1)[:, 4:], 0, 1); W[W < .02] = 0; return W / W.sum(1)[:, None], names


def rot(axis, deg):
    a = np.radians(deg); k = np.array(axis, float); k /= np.linalg.norm(k); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


X = (1, 0, 0)     # a positive turn about X swings a hanging limb back and tips the body forwards
POSES = dict(
    stalk=dict(Spine=(X, 8), Chest=((.9, 0, .30), 7), Head=((1, .1, -.5), -13), UpperArmL=((1, .2, 0), -26), ForearmL=((1, 0, .2), -24), HandL=(X, -8), UpperArmR=((1, .15, 0), 20), ForearmR=(X, -22), ThighL=(X, 20), ShinL=(X, 22), FootL=(X, -14), ThighR=(X, -26), ShinR=(X, 20), FootR=(X, 4)),
    grab=dict(Hips=(X, 6), Spine=(X, 8), Chest=((.7, 0, -.7), 12), Head=((1, 0, .5), -20), Jaw=(X, 9), UpperArmL=((1, .10, .10), -66), ForearmL=(X, -12), HandL=(X, -16), UpperArmR=((1, .1, 0), -20), ForearmR=(X, -48), HandR=(X, -6), ThighR=(X, 16), ShinR=(X, 18), FootR=(X, -30), ThighL=(X, -40), ShinL=(X, 32), FootL=(X, 2)),
    roar=dict(Spine=(X, -8), Chest=(X, -10), Head=(X, -8), Jaw=(X, 12), UpperArmL=((-.30, -1, 0), 34), UpperArmR=((-.30, 1, 0), 34), ForearmL=((1, -.25, 0), -40), ForearmR=((1, .25, 0), -34), HandL=(X, -10), HandR=(X, -10), ThighL=((-.4, -1, 0), 5), ThighR=((-.4, 1, 0), 5), ShinL=(X, 5), ShinR=(X, 5), FootL=((-.6, .9, 0), 5), FootR=((-.6, -.9, 0), 5)))


def load():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(HERE, '..', 'model', 'purple_monster_v3_game.blend'))); obs = sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name); own = {}; Ps = []
    for o in obs:
        P = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float) * STUD; Ps.append(P)
        for p in P: own.setdefault(tuple(np.round(p, 5)), set()).add(o.name.split('_')[1])
    B = bones(); return obs, Ps, B, [weights(P, B, [own[tuple(np.round(p, 5))] for p in P]) for P in Ps]


def feet(Qs, Ws): return [np.concatenate([Q[W[:, n.index('Foot' + s)] > .6] for Q, (W, n) in zip(Qs, Ws)]) for s in 'LR']


def pose(Ps, B, Ws, name):
    """bend the body, then set both feet flat on the floor (the ankles and the length of the stride take up what is left)"""
    ps = {k: list(v) for k, v in POSES[name].items()}
    for it in range(14):
        M = {}; Qs = []
        for n, (a, _, par) in B.items():
            R0, t0 = M[par] if par else (np.eye(3), np.zeros(3)); R = rot(*ps[n]) if n in ps else np.eye(3); M[n] = (R0 @ R, R0 @ (a - R @ a) + t0)
        for P, (W, names) in zip(Ps, Ws): Qs.append(sum(W[:, i:i + 1] * (P @ M[n][0].T + M[n][1]) for i, n in enumerate(names)))
        L, R = feet(Qs, Ws); d = L[:, 2].min() - R[:, 2].min()
        if abs(d) < .002: break
        hi = 'L' if d > 0 else 'R'; lo = 'R' if d > 0 else 'L'                                     # the higher foot's knee straightens, the lower one's bends
        for s, g in ((hi, -1), (lo, 1)):
            for b, k in (('Thigh', -.5), ('Shin', 1.0), ('Foot', -.5)):
                q = ps.setdefault(b + s, [X, 0]); q[1] = q[1] + g * k * min(abs(d) * 60, 6) if tuple(q[0]) == X else q[1]
    z = min(Q[:, 2].min() for Q in Qs); A = np.concatenate(Qs); y = (A[:, 1].min() + A[:, 1].max()) / 2; return [Q - (0, y, z) for Q in Qs]


def check():
    obs, Ps, B, Ws = load(); rep = {}
    for name in POSES:
        Qs = pose(Ps, B, Ws, name); bd = {}; r = {}
        for o, P, Q, (W, _) in zip(obs, Ps, Qs, Ws):
            for p, q in zip(P, Q): bd.setdefault(tuple(np.round(p, 5)), []).append(q)
            e = np.zeros(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); l0, l1 = [np.linalg.norm(K[e[:, 0]] - K[e[:, 1]], axis=1) for K in (P, Q)]; k = l0 > .004; s = l1[k] / l0[k]
            r[o.name] = dict(stretched_over_2=round(float((s > 2).mean()), 5), p99=round(float(np.percentile(s, 99)), 3), max_influences=int((W > 0).sum(1).max()))
        g = [np.ptp(np.array(q), 0).max() for q in bd.values() if len(q) > 1]; A = np.concatenate(Qs); L, R = feet(Qs, Ws)
        r.update(shared_border_vertices=len(g), largest_border_gap_mm=round(float(max(g)) * 1000, 4), left_foot_above_floor_mm=round(float(L[:, 2].min()) * 1000, 1), right_foot_above_floor_mm=round(float(R[:, 2].min()) * 1000, 1), height_m=round(float(A[:, 2].max()), 2)); rep[name] = r
        print(name, {k: v for k, v in r.items() if not isinstance(v, dict)}, 'worst stretch share', max(v['stretched_over_2'] for v in r.values() if isinstance(v, dict)), flush=True)
    json.dump(rep, open(os.path.join(HERE, '..', 'analysis', 'pose_test.json'), 'w'), indent=1)


def render(name, view, out, h, samples=20):
    obs, Ps, B, Ws = load(); Qs = pose(Ps, B, Ws, name)
    for o, Q in zip(obs, Qs): o.data.vertices.foreach_set('co', Q.astype(np.float32).ravel()); o.data.normals_split_custom_set([(0, 0, 0)] * len(o.data.loops)); o.data.update()
    V.setup(samples); V.world((.006, .006, .007)); hgt = 2.78; t = (0, 0, 1.19); V.VIEWS.update(side=(90, 2, t, hgt, .86), q34=(38, 4, t, hgt, .92), q34l=(-38, 4, t, hgt, .92), front=(8, 1, t, hgt, .92)); V.shoot(view, out, h)


if __name__ == '__main__':
    check() if sys.argv[1] == 'check' else render(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))

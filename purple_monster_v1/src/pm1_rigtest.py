"""Purple Monster V1: can it be rigged and posed? A throw-away skeleton on the game mesh (nothing of it is delivered as a rig).

Bones run between the joints of pm1_shape; weights fall off smoothly with the distance along each bone, at most four per
vertex (Roblox's limit). The model is then bent into a stalking stride with the jaw open, rendered, and measured: how far do
triangles stretch, and do the borders between the MeshParts stay closed?

    python pm1_rigtest.py OUT_PREFIX [view,view]
"""
import json, os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm1_shape as S
import pm1_view as V

J = S.J; STUD = .28


def m(k, s): return S.side(J[k], s)


def bones():
    hd = np.array([0, -.10, 2.00]); jaw = S.head_world([0, .02, -.105])
    B = {'Hips': (J['pelvis'], J['waist'], None), 'Spine': (J['waist'], J['chest'], 'Hips'),
         'Chest': (J['chest'], J['neck'], 'Spine'), 'Head': (hd, S.head_world([0, 0, .16]), 'Chest'),
         'Jaw': (jaw, S.head_world([0, -.13, -.29]), 'Head')}
    for s, n in ((1, 'L'), (-1, 'R')):
        B['UpperArm' + n] = (m('shoulder', s), m('elbow', s), 'Chest'); B['Forearm' + n] = (m('elbow', s), m('wrist', s), 'UpperArm' + n)
        B['Hand' + n] = (m('wrist', s), S.side((.59, -.27, .60), s), 'Forearm' + n)
        B['Thigh' + n] = (m('hip', s), m('knee', s), 'Hips'); B['Shin' + n] = (m('knee', s), m('ankle', s), 'Thigh' + n)
        B['Foot' + n] = (m('ankle', s), S.side((.35, -.22, .04), s), 'Shin' + n)
    return B


RAD = dict(Hips=.17, Spine=.17, Chest=.24, Head=.17, Jaw=.055, UpperArm=.10, Forearm=.085, Hand=.09, Thigh=.13, Shin=.09, Foot=.13)


ALLOW = dict(Head=('Head', 'Jaw', 'Chest'), Torso=('Hips', 'Spine', 'Chest', 'Head', 'UpperArmL', 'UpperArmR', 'ThighL', 'ThighR'),
             LeftArm=('Chest', 'UpperArmL', 'ForearmL', 'HandL'), RightArm=('Chest', 'UpperArmR', 'ForearmR', 'HandR'),
             LeftLeg=('Hips', 'ThighL', 'ShinL', 'FootL'), RightLeg=('Hips', 'ThighR', 'ShinR', 'FootR'))


def weights(P, B, parts):
    """parts: the MeshParts every vertex belongs to; a border vertex only follows bones that all of its parts know"""
    names = list(B); D = []
    may = np.array([[all(n in ALLOW[q] for q in ps) for n in names] for ps in parts])
    for n in names:
        a, b, _ = B[n]; ab = np.array(b) - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        D.append(np.linalg.norm(P - a - t[:, None] * ab, axis=1) / RAD[n.rstrip('LR') if n not in ('Hips',) else n])
    D = np.stack(D, 1)
    hq = S.head_local(P)                                     # the jaw: only what hangs from it
    j = np.clip((-hq[:, 2] - .165) / .07, 0, 1) * (np.abs(hq[:, 0]) < .16) * (hq[:, 1] < .03) * (hq[:, 1] > -.24) * (hq[:, 2] > -.40)
    D[:, names.index('Jaw')] = 1e3
    for i, n in enumerate(names):                            # left limbs never pull the right side
        if n[-1] == 'L' and n != 'Hips': D[P[:, 0] < -.02, i] = 1e3
        if n[-1] == 'R': D[P[:, 0] > .02, i] = 1e3
    W = 1 / (np.where(may, D, 1e3) ** 6 + 1e-6)
    W /= W.sum(1)[:, None]
    ji = names.index('Jaw'); j = j * may[:, ji]; W = W * (1 - j)[:, None]; W[:, ji] = j
    o = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, o, 0, 1); W[W < .02] = 0
    return W / W.sum(1)[:, None], names


def rot(axis, deg):
    a = np.radians(deg); k = np.array(axis, float); k /= np.linalg.norm(k)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


#          axis (world, at rest), degrees. The creature faces -Y: a positive turn about +X tips forwards
POSE = {'Spine': ((1, 0, 0), 9), 'Chest': ((.9, 0, .35), 8), 'Head': ((1, .1, -.5), -14), 'Jaw': ((1, 0, 0), -9),
        'UpperArmL': ((1, .25, 0), -34), 'ForearmL': ((1, 0, .2), -38), 'HandL': ((1, 0, 0), -12),
        'UpperArmR': ((1, .15, 0), 26), 'ForearmR': ((1, 0, 0), -26),
        'ThighL': ((1, 0, 0), 24), 'ShinL': ((1, 0, 0), 32), 'FootL': ((1, 0, 0), -22),
        'ThighR': ((1, 0, 0), -30), 'ShinR': ((1, 0, 0), 24), 'FootR': ((1, 0, 0), 4)}


def skin(P, W, names, B, pose):
    M = {}
    for n in names:
        a, _, par = B[n]; R0, t0 = M[par] if par else (np.eye(3), np.zeros(3))
        R = rot(*pose[n]) if n in pose else np.eye(3)
        p = np.array(a); M[n] = (R0 @ R, R0 @ (p - R @ p) + t0)
    out = np.zeros_like(P)
    for i, n in enumerate(names):
        R, t = M[n]; out += W[:, i:i + 1] * (P @ R.T + t)
    return out


def main():
    out = sys.argv[1]; views = (sys.argv[2] if len(sys.argv) > 2 else 'front,q34,side').split(',')
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(HERE, '..', 'model', 'purple_monster_v1_game.blend')))
    B = bones(); rep = {}; border = {}
    low = 1e9; res = []; owner = {}
    for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
        P = np.zeros(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float) * STUD
        for p in P: owner.setdefault(tuple(np.round(p, 5)), set()).add(ob.name.split('_')[1])
    for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
        me = ob.data; P = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float) * STUD
        W, names = weights(P, B, [owner[tuple(np.round(p, 5))] for p in P]); Q = skin(P, W, names, B, POSE); low = min(low, Q[:, 2].min()); res.append((ob, P, Q, W))
        for p, q in zip(P, Q): border.setdefault(tuple(np.round(p, 5)), []).append(q)
    gaps = [np.ptp(np.array(q), 0).max() for q in border.values() if len(q) > 1]
    for ob, P, Q, W in res:
        me = ob.data
        e = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
        l0 = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1); l1 = np.linalg.norm(Q[e[:, 0]] - Q[e[:, 1]], axis=1); k = l0 > .004
        s = l1[k] / l0[k]
        rep[ob.name] = dict(edges=int(k.sum()), stretched_over_1_5=round(float((s > 1.5).mean()), 5), stretched_over_2=round(float((s > 2).mean()), 5),
                            p99=round(float(np.percentile(s, 99)), 3), max_influences=int((W > 0).sum(1).max()))
        Q[:, 2] -= low
        me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.normals_split_custom_set([(0, 0, 0)] * len(me.loops)); me.update()
    rep['shared_border_vertices'] = len(gaps); rep['largest_border_gap_mm'] = round(float(max(gaps)) * 1000, 4)
    print(json.dumps(rep, indent=1))
    json.dump(rep, open(os.path.join(HERE, '..', 'analysis', 'pose_test.json'), 'w'), indent=1)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
    V.world((.0011, .0011, .0013))
    V.VIEWS.update(front=((-.02, -7.2, 1.30), (0, -.1, 1.14), 2.5, .80), q34=((-4.6, -5.4, 1.55), (0, -.1, 1.14), 2.5, .86),
                   side=((-7.2, -.10, 1.30), (0, -.2, 1.14), 2.5, .92))
    for v in views: V.shoot(v, f'{out}_{v}.png', 1000, .45)


if __name__ == '__main__':
    main()

"""ASTRA R08, Roblox model from the approved sixth round: reads the exported file back and checks it.

    python a_check.py file       structure, size, facing, textures; every part closed and facing outwards; parts meet point for point; every tooth whole and on its own jaw; distance to the sculpt; the four monsters side by side
    python a_check.py around     (needs embreex) see-through spots: 60 directions at each of thirteen places, half a millimetre a pixel, mouth shut, half open, as modelled and wide open
    python a_check.py seen       (needs embreex) whether the hidden surfaces that close the cuts between two parts can be seen
Results: analysis/check_file.json, analysis/part_boxes.json, analysis/check_around.json"""
import json, os, sys
import numpy as np, scipy.spatial          # noqa
import bpy
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.abspath(HERE + '/../../purple_monster_v5_r4/src')]
from a_plan import *          # noqa
import r4_check as C          # noqa
FILE = ROOT + '/export/AstraR08_R6_Static.fbx'; REPO = os.path.abspath(ROOT + '/..'); R = C.R; check = C.check


def file():
    from a_mesh import pieces
    r = C.raw(FILE); names = [f'{NAME}_{p}' for p in PARTS]; check('binary FBX 7.4', r['version'] == 7400, version=r['version'], megabytes=round(os.path.getsize(FILE) / 1e6, 1)); check('ten MeshParts with the planned names, nothing else', sorted(names) == sorted(r['models']) and len(r['meshes']) == 10, names=sorted(r['models'])); check('no skeleton in this file yet', not any('Limb' in k[1] or k[0] == 'Deformer' for k in r['kinds']))
    want = {'Color': (8, 2), 'Normal': (8, 2), 'Roughness': (8, 0), 'Metalness': (8, 0)}; bad = [p for p in r['pictures'] if p[1:3] != ((512, 512) if 'Eyes' in p[0] else (1024, 1024)) or not any(k in p[0] and p[3:] == w for k, w in want.items())]; check('40 maps embedded, 1024 x 1024 (the eye 512), colour and normal 24-bit, roughness and metalness 8-bit grey', len(r['pictures']) == 40 and not bad, found=len(r['pictures']), wrong=bad)
    Q = C.load(FILE); Z = np.load(W + 'parts_jaw.npz'); V, F, part, n0 = [], [], [], 0; teeth = {}
    for i, p in enumerate(PARTS):
        v, f, uv, nm, nu = Q[f'{NAME}_{p}']; o, m, d = C.edges(f); t = v[f]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; l = pieces(len(v), f)[f[:, 0]]; c = t.mean((0, 1)); vol = np.bincount(l, (np.cross(t[:, 0] - c, t[:, 1] - c) * (t[:, 2] - c)).sum(1)); n_in = int((vol[np.unique(l)] < 0).sum())
        check(f'{p}: under 20,000 triangles, closed, every piece facing outwards, one material, one texture layout inside 0 to 1, no collapsed triangle', len(f) < 20000 and o == m == d == n_in == 0 and nm == nu == 1 and uv.min() >= 0 and uv.max() <= 1 and ar.min() > 0, triangles=len(f), points=len(v), pieces=len(np.unique(l)), open_edges=o, edges_with_more_than_two=m, facing_inwards=n_in, smallest_area_studs2=float(ar.min())); V.append(v); F.append(f + n0); part.append(np.full(len(v), i)); n0 += len(v)
        if p in ('Head', 'Jaw'): k = Z[p + '_kind'] == 1; teeth[p] = (len(np.unique(l[:len(k)][k])), len(np.unique(Z[p + '_piece'][k])))
    V, F, part = np.concatenate(V), np.concatenate(F), np.concatenate(part); check('all triangles together', len(F) < 140000, triangles=len(F), purple_monster_v5=112000); X = V * STUD; D = {f: np.load(SC + f + '.npz')['V'] for f in ('skin_body', 'skin_stump', 'skin_head_U', 'skin_head_L', 'skin_head_S', 'teeth_C', 'eyes_C', 'hrods_C', 'claws', 'rods', 'sinew')}; n = np.load(SC + 'neck.npz'); D['skin_body'] = D['skin_body'].copy(); D['skin_body'][n['i']] = n['V']; all_ = np.concatenate(list(D.values())); rod = np.zeros(len(X), bool); n0 = 0
    for p in PARTS: k = Z[p + '_kind'] == 2; rod[n0 + np.unique(Q[f'{NAME}_{p}'][1][:len(k)][k])] = True; n0 += len(Q[f'{NAME}_{p}'][0])
    ends = lambda x: np.r_[x.min(0), x.max(0)]; flesh = np.concatenate([v for k, v in D.items() if k not in ('rods', 'hrods_C')]); a, b = ends(X[~rod]), ends(flesh); c, d = ends(X), ends(all_)
    check('size: everything but the rods ends where it does in the sculpt (divided by 0.28 m per stud), on all six sides', np.abs(a - b).max() < .004, largest_difference_mm=round(float(np.abs(a - b).max()) * 1000, 1), metres=(a[3:] - a[:3]).round(3).tolist()); check('the rods stand out as far as in the sculpt; only the sharp corners of their cut ends are rounder', np.abs(c - d).max() < .015, largest_difference_mm=round(float(np.abs(c - d).max()) * 1000, 1), studs=((c[3:] - c[:3]) / STUD).round(3).tolist())
    check('stands on the floor', abs(V[:, 2].min()) < .03, lowest_studs=round(float(V[:, 2].min()), 4)); check('file axes: Y up; the same as in the earlier monsters', r['axes']['UpAxis'] == 1, **r['axes']); mid = {p: X[part == i].mean(0) for i, p in enumerate(PARTS)}
    check('faces the front', mid['Head'][1] < mid['Torso'][1] - .2, head_ahead_of_torso_m=round(float(mid['Torso'][1] - mid['Head'][1]), 3)); check('not mirrored: his long arm is his right, the stump his left', mid['RightArm'][0] < 0 < mid['LeftArm'][0] and X[part == PARTS.index('RightArm')][:, 2].min() < .1 < .8 < X[part == PARTS.index('LeftArm')][:, 2].min(), lowest_point_right_m=round(float(X[part == PARTS.index('RightArm')][:, 2].min()), 3), lowest_point_left_m=round(float(X[part == PARTS.index('LeftArm')][:, 2].min()), 3))
    key = np.unique(np.round(X / 2e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); own = [set(key[part == i].tolist()) for i in range(len(PARTS))]; seams = {f'{PARTS[j]}-{PARTS[i]}': len(own[i] & own[j]) for i in range(len(PARTS)) for j in range(i) if own[i] & own[j]}; lone = 0
    for i, p in enumerate(PARTS[4:], 4):
        f = Z[p + '_f']; e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); rim = Z[p + '_v'][np.unique(u[c == 1])]; T = scipy.spatial.cKDTree(X[(part != i)]); lone += int((T.query(rim)[0] > 3e-5).sum())
    check('the parts of the body meet point for point, no gaps', lone == 0, border_points_without_a_partner=lone, shared=seams); check('every tooth is whole and belongs to one jaw (three forked teeth are two pieces each)', sum(t[0] for t in teeth.values()) == 40 and sum(t[1] for t in teeth.values()) == 37, pieces_and_teeth=teeth)
    T = scipy.spatial.cKDTree(all_); rng = np.random.default_rng(1); res = {}
    for i, p in enumerate(PARTS):
        f = Z[p + '_f']; t = Z[p + '_v'][f]; w = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); k = rng.choice(len(f), 20000, p=w / w.sum()); x = (rng.dirichlet((1, 1, 1), 20000)[:, :, None] * t[k]).sum(1); d = T.query(x, workers=4)[0] * 1000; res[p] = dict(median_mm=round(float(np.median(d)), 1), p95_mm=round(float(np.quantile(d, .95)), 1))
    check('the head follows the sculpt closely; the body bridges cracks up to about 2 cm deep', max(res[p]['p95_mm'] for p in ('Head', 'Jaw', 'Eyes')) < 5, **res); json.dump({p: dict(size=np.ptp(V[part == i], 0).round(4).tolist(), centre=((V[part == i].min(0) + V[part == i].max(0)) / 2).round(4).tolist()) for i, p in enumerate(PARTS)}, open(ROOT + '/analysis/part_boxes.json', 'w'), indent=1); out = {}
    for n, p in (('ASTRA R08, in the game now', 'experimental_02/export/ASTRA_R08.fbx'), ('Green Stalker V17', 'green_stalker_v17_final/export/GreenStalkerV17.fbx'), ('Purple Monster V5', 'purple_monster_v5_r5/export/PurpleMonsterV5_R5_Static.fbx'), ('ASTRA R08, round 6', 'astra_r08_r6_game/export/AstraR08_R6_Static.fbx')): q = C.raw(f'{REPO}/{p}'); w = np.concatenate([x[0] for x in C.load(f'{REPO}/{p}').values()]); out[n] = dict(axes=q['axes'], height_studs=round(float(np.ptp(w[:, 2])), 2), width_studs=round(float(np.ptp(w[:, 0])), 2), depth_studs=round(float(np.ptp(w[:, 1])), 2), triangles=sum(x[2] for x in q['meshes'].values()))
    check('same axes and units in the files of all monsters', len({json.dumps(o['axes'], sort_keys=True) for o in out.values()}) == 1, **{n: {k: v for k, v in o.items() if k != 'axes'} for n, o in out.items()})


def around():
    import r4_around as A, a_jaw as J
    A.S.PARTS = PARTS; A.PLACES = dict(mouth=(-.05, -1.30, 2.20), face=(-.03, -1.35, 2.45), joint_right=(-.24, -1.10, 2.20), joint_left=(.13, -1.05, 2.22), throat=(-.03, -1.00, 2.00), nape=(-.03, -.85, 2.50), shoulder_right=(-.50, -.70, 2.10), shoulder_left=(.50, -.68, 2.15), belly=(.02, -.35, 1.65), hips=(.04, .0, 1.38), elbow_right=(-.97, -.78, 1.45), stump=(.69, -1.02, 1.20), knees=(.06, -.25, .90)); A.SIZE = dict(hips=.60, knees=.90, belly=.60, mouth=.42); Q = C.load(FILE); out = {}; K = np.concatenate([np.arange(len(Q[f'{NAME}_{p}'][1])) >= len(np.load(W + 'parts_jaw.npz')[p + '_f']) for p in PARTS]); P = np.concatenate([np.full(len(Q[f'{NAME}_{p}'][1]), i) for i, p in enumerate(PARTS)]); angles = [float(a) for a in sys.argv[2:]] or [34.]
    for a in angles:
        V, F, n = [], [], 0
        for p in PARTS: v, f = Q[f'{NAME}_{p}'][:2]; v = v * STUD; V.append(J.turn(v, J.weights(p, v), a)); F.append(f + n); n += len(v)
        if a != 34: A.PLACES = {k: v for k, v in A.PLACES.items() if k in ('mouth', 'face', 'joint_right', 'joint_left', 'throat')}
        o, spots, front = A.look(np.concatenate(V), np.concatenate(F), P, K); out[f'{a:g} degrees'] = dict(places=o, spots=spots, closing_pieces_in_front=front); print(f'{a:g} degrees'); [print('  ', k, v) for k, v in o.items()]; [print('     ', *q.values()) for q in spots[:12]]
    json.dump(out, open(f'{ROOT}/analysis/check_around' + ('' if angles == [34.] else '_jaw') + '.json', 'w'), indent=1)


def seen():
    """are the surfaces that close the cuts between two parts ever in view?  60 directions round each of the six cuts; drawn: only fronts, as in Roblox"""
    import math
    from embreex import rtcore_scene as E
    from embreex.mesh_construction import TriangleMesh
    Q = C.load(FILE); Z = np.load(W + 'parts_jaw.npz'); V, F, K, n = [], [], [], 0
    for p in PARTS:
        v, f = Q[f'{NAME}_{p}'][:2]; V.append(v * STUD); F.append(f + n); n += len(v); m = len(Z[p + '_f']); K.append(np.r_[np.zeros(m, int), np.where(np.load(f'{W}cap_{p}.npz')['skin'] < 0, 2, 1) if p in PARTS[4:] else np.zeros(0, int)])
    V, F, K = np.concatenate(V), np.concatenate(F), np.concatenate(K); assert len(K) == len(F); t = V[F]; N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); out = {}
    for name, c, size in (('neck', (-.03, -.80, 2.25), .9), ('shoulder_right', (-.50, -.55, 2.0), .7), ('shoulder_left', (.45, -.55, 2.0), .7), ('hips', (.03, 0, 1.38), .8)):
        worst = [0, 0]; total = [0, 0]; many = 0
        for az, el in [(a + 9 * k, e) for k, e in enumerate((-50, -25, -5, 15, 35)) for a in range(0, 360, 30)]:
            a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); x = np.array([math.cos(a), math.sin(a), 0]); y = np.cross(d, x); q = np.flatnonzero(N @ d > 0); s = E.EmbreeScene(); TriangleMesh(s, t[q].astype(np.float32)); g = ((np.arange(700) + .5) / 700 - .5) * size; X, Y = np.meshgrid(g, g); o = np.array(c) + d * 5 + X.reshape(-1, 1) * x + Y.reshape(-1, 1) * y; r = s.run(o.astype(np.float32), np.tile(-d, (len(o), 1)).astype(np.float32)); k = K[q[r[r >= 0]]]; px = (size / 700 * 1000) ** 2; many += 1
            for i in (1, 2): w = float((k == i).sum() * px); worst[i - 1] = max(worst[i - 1], w); total[i - 1] += w
        out[name] = dict(in_the_colour_of_the_skin_beside_it_mm2=dict(average=round(total[0] / many, 1), worst=round(worst[0], 1)), dark_mm2=dict(average=round(total[1] / many, 1), worst=round(worst[1], 1)))
    print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + '/analysis/check_seen.json', 'w'), indent=1)


if __name__ == '__main__':
    k = sys.argv[1]; dict(file=file, around=around, seen=seen)[k]()
    if R: json.dump(R, open(f'{ROOT}/analysis/check_{k}.json', 'w'), indent=1, default=str); bad = [r['check'] for r in R if not r.get('ok', True)]; print(sum(bool(r.get('ok')) for r in R), 'passed,', len(bad), 'failed', bad)

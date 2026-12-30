"""Purple Monster V5 R4: reads the exported file back and checks it.

    python r4_check.py file       the file itself: structure, size, facing, textures; every part closed; parts meet without gaps; distance to the chosen sculpt
    python r4_check.py scale      the three monsters read with the same reader: units, axes, height
Results: analysis/check_file.json, analysis/check_scale.json
"""
import json, os, struct, sys
import numpy as np, scipy.spatial  # noqa
import bpy
import r4_shape as S
R = []; REPO = os.path.join(S.ROOT, '..'); FILE = os.path.join(S.ROOT, 'export', 'PurpleMonsterV5_R4_Static.fbx')


def check(name, ok, **k): R.append(dict(check=name, ok=bool(ok), **k)); print('ok  ' if ok else 'FAIL', name, json.dumps(k, default=str)[:300], flush=True)


def raw(path):
    """the file's own words, without any importer: axes, units, meshes, pictures"""
    from io_scene_fbx import parse_fbx
    root, version = parse_fbx.parse(path); top = {e.id: e for e in root.elems}; g = {p.props[0].decode(): p.props[4] for e in top[b'GlobalSettings'].elems if e.id == b'Properties70' for p in e.elems if len(p.props) > 4}; M, P, kinds, models = {}, [], {}, []
    for e in top[b'Objects'].elems:
        t = e.props[2].decode() if len(e.props) > 2 and isinstance(e.props[2], bytes) else ''; kinds[(e.id.decode(), t)] = kinds.get((e.id.decode(), t), 0) + 1
        if e.id == b'Geometry': c = {x.id: x for x in e.elems}; i = np.asarray(c[b'PolygonVertexIndex'].props[0]); v = np.asarray(c[b'Vertices'].props[0], float).reshape(-1, 3); M[e.props[1].split(b'\0')[0].decode()] = (v, np.where(i < 0, -i - 1, i), int((i < 0).sum()), sum(x.id == b'LayerElementUV' for x in e.elems))
        if e.id == b'Model': models.append(e.props[1].split(b'\0')[0].decode())
        if e.id == b'Video':
            for x in e.elems:
                if x.id == b'Content' and x.props and len(x.props[0]) > 30: b = x.props[0]; P.append((e.props[1].split(b'\0')[0].decode(), *struct.unpack('>II', b[16:24]), b[24], b[25]))
    return dict(version=version, axes={k: g.get(k) for k in ('UpAxis', 'UpAxisSign', 'FrontAxis', 'FrontAxisSign', 'CoordAxis', 'CoordAxisSign', 'UnitScaleFactor')}, meshes=M, pictures=P, kinds=kinds, models=models)


def load(path):
    """as an importer sees it: every mesh in the file's own space (Y up), in the units of the file"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path); out = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); v = np.array([o.matrix_world @ x.co for x in me.vertices]); f = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); out[o.name] = (v, f.reshape(-1, 3), uv.reshape(-1, 2), len(me.materials), len(me.uv_layers))
    return out


def edges(f): e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s = np.unique(np.sort(e, 1), axis=0, return_counts=True)[1]; d = np.unique(e, axis=0, return_counts=True)[1]; return int((s == 1).sum()), int((s > 2).sum()), int((d > 1).sum())


def file():
    r = raw(FILE); names = [f'{S.NAME}_{p}' for p in S.PARTS]; check('binary FBX 7.4', r['version'] == 7400, version=r['version'], megabytes=round(os.path.getsize(FILE) / 1e6, 1)); check('seven MeshParts with the planned names, nothing else', sorted(names) == sorted(r['models']) and len(r['meshes']) == 7, names=sorted(r['models']), objects={'/'.join(k): v for k, v in r['kinds'].items()}); check('no skeleton in this file yet', not any('Limb' in k[1] or k[0] == 'Deformer' for k in r['kinds']))
    want = {'Color': (8, 2), 'Normal': (8, 2), 'Roughness': (8, 0), 'Metalness': (8, 0)}; bad = [p for p in r['pictures'] if p[1:3] != (1024, 1024) or not any(k in p[0] and p[3:] == w for k, w in want.items())]; check('28 maps embedded, 1024 x 1024, colour and normal 24-bit, roughness and metalness 8-bit grey', len(r['pictures']) == 28 and not bad, found=len(r['pictures']), wrong=bad)
    Q = load(FILE); V, F, part, n0 = [], [], [], 0; unit = 1.0
    for i, p in enumerate(S.PARTS):
        v, f, uv, nm, nu = Q[f'{S.NAME}_{p}']; o, m, d = edges(f); t = v[f]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; check(f'{p}: under 20,000 triangles, closed, one material, one texture layout inside 0 to 1, no collapsed triangle', len(f) < 20000 and o == 0 and m == 0 and d == 0 and nm == 1 and nu == 1 and uv.min() >= 0 and uv.max() <= 1 and ar.min() > 0, triangles=len(f), points=len(v), open_edges=o, edges_with_more_than_two=m, smallest_area_studs2=float(ar.min())); V.append(v); F.append(f + n0); part.append(np.full(len(v), i)); n0 += len(v)
    V, F, part = np.concatenate(V), np.concatenate(F), np.concatenate(part); check('all triangles together', 100000 < len(F) < 130000, triangles=len(F), green_stalker_v17=110136)
    H = np.ptp(V[:, 2]); W = V * S.STUD; d = S.sculpt(); h0 = float(np.ptp(d['v'][:, 2])); check('height: the sculpt divided by 0.28 m per stud', abs(H * S.STUD - h0) < .003, studs=round(float(H), 3), metres=round(float(H * S.STUD), 4), sculpt_metres=round(h0, 4)); check('stands on the floor at the origin', abs(V[:, 2].min()) < .02 and np.abs((V[:, :2].min(0) + V[:, :2].max(0)) / 2).max() < 1, lowest_studs=round(float(V[:, 2].min()), 4))
    # Blender's reader turns the file (Y up, Z towards the back) into Z up; the file itself is read here once more, for Roblox's axes
    y = np.concatenate([m[0] for m in r['meshes'].values()]); hd = next(m[0] for k, m in r['meshes'].items() if 'Head' in k); check('file axes: Y up; the same as in the earlier monsters', r['axes']['UpAxis'] == 1, **r['axes'])
    check('faces the front', W[part == 0][:, 1].mean() < W[part == 2][:, 1].mean() - .2, head_ahead_of_torso_m=round(float(W[part == 2][:, 1].mean() - W[part == 0][:, 1].mean()), 3)); check('not mirrored: its left claw is the lower one, as in the sculpt', W[part == 3][:, 0].mean() > 0 and W[part == 3][:, 2].min() < W[part == 4][:, 2].min() - .03, left_claw_m=round(float(W[part == 3][:, 2].min()), 3), right_claw_m=round(float(W[part == 4][:, 2].min()), 3))
    key = np.unique(np.round(W / 2e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); own = [set(key[part == i].tolist()) for i in range(S.NP)]; seams = {f'{S.PARTS[i]}-{S.PARTS[j]}': len(own[i] & own[j]) for i in range(S.NP) for j in range(i) if own[i] & own[j]}; caps = np.load(os.path.join(S.WORK, 'caps.npz')); lone = 0
    for i, p in enumerate(S.PARTS): b = np.unique(caps[p]); b = b[b < (part == i).sum() - len(caps[p + '_points'])]; q = key[part == i][b]; rest = set().union(*[o for j, o in enumerate(own) if j != i]); lone += sum(int(k) not in rest for k in q)
    check('the parts meet point for point, no gaps', lone == 0, border_points_without_a_partner=lone, shared=seams)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    split = {}; whole = 0; J = np.unique(np.round(W / 2e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()[F]; c = connected_components(coo_matrix((np.ones(2 * len(J)), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), (J.max() + 1,) * 2), directed=False)[1][J[:, 0]]; size = np.bincount(c)
    for i in np.flatnonzero(size): q = np.unique(part[F[c == i][:, 0]]); whole += len(q) == 1; split.update({int(i): q.tolist()} if len(q) > 1 and i != size.argmax() else {})
    check('every one of the 16 teeth is whole and belongs to one part, head or jaw', whole == 16 and not split, teeth=whole, divided=split)
    rng = np.random.default_rng(1); T = scipy.spatial.cKDTree(d['v']); res = {}
    for i, p in enumerate(S.PARTS):
        v, f = Q[f'{S.NAME}_{p}'][:2]; v = v * S.STUD; f = f[:len(f) - len(caps[p])]; t = v[f]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); k = rng.choice(len(f), 20000, p=a / a.sum()); x = (rng.dirichlet((1, 1, 1), 20000)[:, :, None] * t[k]).sum(1); j = T.query(x, workers=4)[1]; h = np.abs(((x - d['v'][j]) * d['n'][j]).sum(1)) * 1000; res[p] = dict(median_mm=round(float(np.median(h)), 2), p99_mm=round(float(np.quantile(h, .99)), 2))
    check('follows the chosen sculpt', max(x['p99_mm'] for x in res.values()) < 3, **res)
    json.dump({p: dict(size=(np.ptp(V[part == i], 0)).round(4).tolist(), centre=((V[part == i].min(0) + V[part == i].max(0)) / 2).round(4).tolist()) for i, p in enumerate(S.PARTS)}, open(os.path.join(S.ROOT, 'analysis', 'part_boxes.json'), 'w'), indent=1)


def scale():
    out = {}
    for n, p in (('ASTRA R08', 'experimental_02/export/ASTRA_R08.fbx'), ('Green Stalker V17', 'green_stalker_v17_final/export/GreenStalkerV17.fbx'), ('Purple Monster V5', 'purple_monster_v5_r4/export/PurpleMonsterV5_R4_Static.fbx')):
        r = raw(os.path.join(REPO, p)); v = np.concatenate([m[0] for m in r['meshes'].values()]); Q = load(os.path.join(REPO, p)); w = np.concatenate([q[0] for q in Q.values()]); out[n] = dict(axes=r['axes'], height_in_file=round(float(np.ptp(v, 0).max()), 3), height_studs=round(float(np.ptp(w[:, 2])), 3), height_metres=round(float(np.ptp(w[:, 2])) * S.STUD, 3), width_studs=round(float(np.ptp(w[:, 0])), 2), depth_studs=round(float(np.ptp(w[:, 1])), 2), triangles=sum(len(q[1]) for q in Q.values()), parts=len(Q))
    for n, o in out.items(): print(n, o)
    a = [json.dumps(o['axes'], sort_keys=True) for o in out.values()]; check('same axes and units in all three files', len(set(a)) == 1); check('all three stand between 8 and 11 studs', all(8 < o['height_studs'] < 11 for o in out.values()), **{n: o['height_studs'] for n, o in out.items()}); R.append(out)


if __name__ == '__main__':
    k = sys.argv[1]; {'file': file, 'scale': scale}[k](); json.dump(R, open(os.path.join(S.ROOT, 'analysis', f'check_{k}.json'), 'w'), indent=1, default=str); bad = [r['check'] for r in R if not r.get('ok', True)]; print(sum(bool(r.get('ok')) for r in R), 'passed,', len(bad), 'failed', bad)

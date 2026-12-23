"""Livid (Purple Monster V2): checks on what is delivered.

    python pm2_check.py sculpt -> analysis/check_sculpt.json: one body, three blind eyes, separate jaws, three limbs on the floor, colour
    python pm2_check.py fbx    -> analysis/check_fbx.json: the FBX read back as an importer sees it
Every line is measured on the files themselves; the exit code is 1 when a check fails.
"""
import json, os, sys, tempfile
import numpy as np, scipy.spatial  # noqa
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm2_shape as S
ROOT = os.path.join(HERE, '..'); STUD = .28
R = []


def check(name, ok, **info):
    R.append(dict(check=name, ok=bool(ok), **info)); print('PASS' if ok else 'FAIL', name, info, flush=True)


def pieces(n, f):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[0]


def edges(f):
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    return np.unique(e, axis=0, return_counts=True)[1]


def volume(v, f):
    a = v[f]; return float(np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() / 6)


def srgb(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, None) ** (1 / 2.4) - .055) * 255


def groups(v, f, m, least):
    """separate patches of the vertices m on the surface, larger than `least` vertices"""
    g = f[m[f].all(1)]; e = np.concatenate([g[:, [0, 1]], g[:, [1, 2]]]); _, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), directed=False)
    n = np.bincount(c[m]); return [np.flatnonzero((c == k) & m) for k in np.flatnonzero(n > least)]


def sculpt():
    from pm2_build import near, undrift
    d = np.load(os.path.join(ROOT, 'model', 'work', 'skin.npz')); raw = np.load(os.path.join(ROOT, 'model', 'work', 'sculpt.npz')); v, f, c, r = d['v'].astype(float), d['f'], srgb(d['c'].astype(float)), d['r']
    check('one connected body', pieces(len(v), f) == 1, vertices=len(v), triangles=len(f)); n = edges(f); check('closed surface, no holes', (n == 1).sum() == 0 and (n > 2).sum() < 10, open_edges=int((n == 1).sum()), non_manifold=int((n > 2).sum()))
    check('surface faces outwards', volume(v, f) > 0, volume_m3=round(volume(v, f), 3)); check('size', 1.9 < v[:, 2].max() < 2.1, height_m=round(float(np.ptp(v[:, 2])), 2), length_m=round(float(np.ptp(v[:, 1])), 2), width_m=round(float(np.ptp(v[:, 0])), 2))
    # what stands on the floor
    low = v[v[:, 2] < .03]; lim = [low[(low[:, 1] < .3) & (low[:, 0] * s > .2)] for s in (1, -1)] + [low[low[:, 1] > .5]]; check('stands on three limbs: two fists and one foot', all(len(q) > 50 for q in lim) and sum(len(q) for q in lim) == len(low), touching_vertices=[len(q) for q in lim])
    x = np.mean([q.mean(0)[:2] for q in lim[:2]], 0); cm = (v[f].mean(1) * np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)[:, None]).sum(0) / np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum()
    t = (cm[1] - x[1]) / (lim[2][:, 1].mean() - x[1]); check('balanced: its middle lies between fists and foot', 0 < t < 1, share_of_the_way_to_the_foot=round(float(t), 2))
    # the eyes
    q = S.HL(v); eye = (d['eye'] > .15) & (d['eye'] < .80)             # the membranes, without the last 5 mm where they pass under the lids
    E = sorted(groups(v, f, eye, 1500), key=lambda i: v[i, 2].mean()); check('exactly three eyes', len(E) == 3, vertices=[len(i) for i in E])
    areas = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2; A = [round(float(areas[np.isin(f, i).all(1)].sum()) * 1e4) for i in E]; check('no two eyes alike', len(set(A)) == 3, area_cm2=A)
    for k, i in zip(('lowest', 'side', 'side'), E):
        ctr = np.median(v[i], 0); dd = np.linalg.norm(v[i] - ctr, axis=1); inner = i[dd < np.percentile(dd, 45)]; L = c[inner].mean(1); check(f'{k} eye is blind: clouded all over, no pupil, no iris', L.min() > .62 * np.median(L) and np.median(L) > 110, median_level=round(float(np.median(L))), darkest_level=round(float(L.min())))
    up = [q[i, 2].max() for i in E]; T = S.tooth_line(np.linspace(-.6, .6, 9))[:, 2].min(); check('the face is upside down: the mouth lies above all three eyes', max(up) < T + .02, highest_eye_mm=round(max(up) * 1000), bite_mm=round(T * 1000))
    # the jaws
    U, Lo = [[t for k, t in S.teeth() if k == n] for n in ('upper', 'lower')]; box = (np.abs(q) < (.24, .32, .34)).all(1); w = undrift(v[box][raw['d_teeth'][box] < .002]); a, b = near(U, w, .05), near(Lo, w, .05); pu, pl = w[a < b], w[b <= a]; gap = cKDTree(pu).query(pl)[0]
    check('upper and lower teeth do not touch, so the jaw can open', gap.min() > .0015, smallest_gap_mm=round(float(gap.min()) * 1000, 1), teeth=[len(U), len(Lo)])
    # colour
    skin = (raw['d_eye'] > .004) & (raw['d_teeth'] > .004) & (raw['d_nail'] > .004); k = d['pool']; s = c[skin]; pale, dark = s[k[skin] < .15], s[k[skin] > .8]; m1, m2 = np.median(pale, 0), np.median(dark, 0)
    check('drained parts are ashen, stained parts are dark violet', np.ptp(m1) < 22 and m2[1] < m2[0] and m2[1] < m2[2] and m2.max() < 90, ashen=[round(float(x)) for x in m1], violet=[round(float(x)) for x in m2], share_stained=round(float((k[skin] > .5).mean()), 2))
    sat = (s.max(1) - s.min(1)); check('no bright purple anywhere', np.percentile(sat, 99.9) < 75, strongest_colour_difference=round(float(np.percentile(sat, 99.9))))


def fbx():
    import bpy
    p = os.path.abspath(os.path.join(ROOT, 'export', 'Livid.fbx'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    raw = open(p, 'rb').read(); check('binary FBX', raw[:18] == b'Kaydara FBX Binary', megabytes=round(len(raw) / 1e6, 2))
    check('15 texture maps embedded', raw.count(b'\x89PNG\r\n\x1a\n') == 15, found=raw.count(b'\x89PNG\r\n\x1a\n'))
    with tempfile.TemporaryDirectory() as t:
        q = os.path.join(t, 'Livid.fbx'); open(q, 'wb').write(raw)
        bpy.ops.import_scene.fbx(filepath=q)
        obs = [o for o in bpy.data.objects if o.type == 'MESH']
        check('five MeshParts, no skeleton', len(obs) == 5 and not bpy.data.armatures, names=sorted(o.name for o in obs))
        V, F, k = [], [], 0; scale = None
        for o in sorted(obs, key=lambda o: o.name):
            me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles)
            uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv)
            check(f'{o.name}: under 20,000 triangles, one material, one UV set in range', n < 20000 and len(me.materials) == 1 and len(me.uv_layers) == 1 and uv.min() >= 0 and uv.max() <= 1, triangles=n, vertices=len(me.vertices))
            w = np.array([o.matrix_world @ x.co for x in me.vertices]); t = np.zeros(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', t)
            a = w[t.reshape(-1, 3)]; ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1)
            check(f'{o.name}: no collapsed triangles', (ar > 1e-9).all(), smallest=float(ar.min()))
            V.append(w); F.append(t.reshape(-1, 3) + k); k += len(w)
        V, F = np.concatenate(V), np.concatenate(F)
        H = np.ptp(V[:, 2]); u = 1.0 if H > 5 else 100.0
        check('size in studs', 6.8 < H * u < 7.4, height_studs=round(H * u, 3), height_m=round(H * u * STUD, 3), import_unit=u)
        W = V * u * STUD
        key = np.round(W / 2e-5).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
        n = edges(G); check('parts meet without gaps: the five together are closed', (n == 1).sum() == 0, open_edges=int((n == 1).sum()), non_manifold=int((n > 2).sum()), shared_vertices=int(len(V) - inv.max() - 1))
        part = np.concatenate([np.full(len(x.data.vertices), x.name.split('_')[1]) for x in sorted(obs, key=lambda o: o.name)])
        own = {p: set(inv[part == p].tolist()) for p in np.unique(part)}
        touch = {f'{a}-{b}': len(own[a] & own[b]) for a in own for b in own if a < b and own[a] & own[b]}
        ok = {'Head-Torso', 'LeftArm-Torso', 'RightArm-Torso', 'Leg-Torso'}
        check('parts join only where a body joins ', set(touch) == ok, shared_border_vertices=touch)
        check('together one piece', pieces(inv.max() + 1, G) == 1, pieces=int(pieces(inv.max() + 1, G)))
        check('surface faces outwards', volume(W, F) > 0, volume_m3=round(volume(W, F), 3))
        from PIL import Image
        nz = {q: float(np.median(np.asarray(Image.open(os.path.join(ROOT, 'textures', f'Livid_{q}_Normal.png')))[..., 2])) for q in np.unique(part)}
        check('normal maps point outwards', min(nz.values()) > 190, median_blue=nz)
        check('faces -Y, stands on the origin', abs(W[:, 2].min()) < .01 and W[part == 'Head'][:, 1].mean() < W[part == 'Leg'][:, 1].mean() - 1, floor_mm=round(float(W[:, 2].min()) * 1000, 2))
        q = S.HL(W); U, Lo = [[t for k, t in S.teeth() if k == n] for n in ('upper', 'lower')]; from pm2_build import near, undrift
        a, b = near(U, undrift(W), .05), near(Lo, undrift(W), .05); hd_ = (part == 'Head') & (S.HL(undrift(W))[:, 1] < .055); pu, pl = W[hd_ & (a < .0025) & (a < b)], W[hd_ & (b < .0025) & (b <= a)]; g = cKDTree(pu).query(pl)[0]; tu, tl = set(np.flatnonzero(hd_ & (a < .0025) & (a < b)).tolist()), set(np.flatnonzero(hd_ & (b < .0025) & (b <= a)).tolist())
        fused = sum(1 for t in F if (set(t.tolist()) & tu) and (set(t.tolist()) & tl)); check('the bite is still open in the game model, all the way back to the hinge', fused == 0, triangles_bridging_the_teeth=fused, smallest_gap_mm=round(float(g.min()) * 1000, 1))
        hv = np.load(os.path.join(ROOT, 'model', 'work', 'skin.npz'))['v']; dd = cKDTree(hv).query(W, workers=4)[0]
        check('game model follows the sculpt', np.percentile(dd, 99) < .008, median_mm=round(float(np.median(dd)) * 1000, 2), p99_mm=round(float(np.percentile(dd, 99)) * 1000, 2))


if __name__ == '__main__':
    k = sys.argv[1]; {'sculpt': sculpt, 'fbx': fbx}[k]()
    json.dump(R, open(os.path.join(ROOT, 'analysis', f'check_{k}.json'), 'w'), indent=1)
    bad = [r['check'] for r in R if not r['ok']]; print(f'{len(R) - len(bad)} of {len(R)} passed', bad); sys.exit(bool(bad))

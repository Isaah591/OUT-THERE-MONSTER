"""Purple Monster V4: checks on what is delivered.

    python pm4_check.py sculpt -> analysis/check_sculpt.json: one body, upright on two legs, head above the torso, three blind eyes, teeth, colour
    python pm4_check.py fbx    -> analysis/check_fbx.json: the FBX read back as an importer sees it
Every line is measured on the files themselves; the exit code is 1 when a check fails.
"""
import json, os, sys, tempfile
import numpy as np, scipy.spatial  # noqa
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm4_shape as S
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
    from pm4_build import near, undrift
    d = np.load(os.path.join(ROOT, 'model', 'work', 'skin.npz')); raw = np.load(os.path.join(ROOT, 'model', 'work', 'sculpt.npz')); v, f, c, r = d['v'].astype(float), d['f'], srgb(d['c'].astype(float)), d['r']
    check('one connected body', pieces(len(v), f) == 1, vertices=len(v), triangles=len(f)); n = edges(f); check('closed surface, no holes', (n == 1).sum() == 0 and (n > 2).sum() < 10, open_edges=int((n == 1).sum()), non_manifold=int((n > 2).sum()))
    ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2
    check('surface faces outwards', volume(v, f) > 0, volume_m3=round(volume(v, f), 3)); check('size', 2.3 < np.ptp(v[:, 2]) < 2.5, height_m=round(float(np.ptp(v[:, 2])), 2), length_m=round(float(np.ptp(v[:, 1])), 2), width_m=round(float(np.ptp(v[:, 0])), 2))
    # upright on two legs
    low = v[v[:, 2] < .03]; L, Q = low[low[:, 0] > 0], low[low[:, 0] < 0]; check('stands on two feet and nothing else', min(len(L), len(Q)) > 50 and np.abs(low[:, 0]).min() > .15, touching_vertices=[len(L), len(Q)])
    cm = (v[f].mean(1) * ar[:, None]).sum(0) / ar.sum(); y = np.r_[L, Q][:, 1]; check('balanced: its middle lies over the feet', y.min() < cm[1] < y.max(), middle_y_mm=round(float(cm[1]) * 1000), feet_y_mm=[round(float(y.min()) * 1000), round(float(y.max()) * 1000)])
    ax = np.abs(v[:, 0]); hand = v[(raw['d_claw'] < .002) & (v[:, 2] > .3)]; check('long arms: the claws hang to the knees, well clear of the floor', .40 < hand[:, 2].min() < .62, fingertips_m=round(float(hand[:, 2].min()), 2), knee_m=S.J['knee'][2])
    q = S.HL(undrift(v)); hd = (np.linalg.norm(q, axis=1) < .19); ch = (np.abs(v[:, 2] - 1.70) < .12) & (ax < .2); check('the head sits above the torso and ahead of it', v[hd, 2].min() > v[ch, 2].max() and v[hd, 1].mean() < v[ch, 1].mean() - .10 and np.linalg.norm(q[v[:, 2].argmax()]) < .36, head_from_m=round(float(v[hd, 2].min()), 2), chest_up_to_m=round(float(v[ch, 2].max()), 2), head_ahead_mm=round(float(v[ch, 1].mean() - v[hd, 1].mean()) * 1000))
    def width(z, lim=9): m = (np.abs(v[:, 2] - z) < .02) & (ax < lim); return float(np.ptp(v[m, 0]))
    sh, wa = width(1.86), width(1.40, .30); check('broad shoulders over a narrow waist: imposing, not a tank', sh > 2.0 * wa, shoulders_m=round(sh, 2), waist_m=round(wa, 2))
    # the eyes
    S.ready()
    eye = d['eyem'] > .8; E = groups(v, f, eye, 300); check('exactly three eyes', len(E) == 3, vertices=[len(i) for i in E])
    for i in E:
        ctr = q[i].mean(0); k = min(S.EYES, key=lambda k: np.linalg.norm(np.array(S.EYES[k][0]) - ctr)); p, nn, w, l, _ = S.EYES[k]; nn = np.array(nn, float) / np.linalg.norm(nn); g = q[i] - np.array(p); rr = np.sqrt((g[:, 0] / w) ** 2 + (g[:, 2] / l) ** 2); m = c[i].mean(1); inner, ring = m[rr < .30], m[(rr > .30) & (rr < .60)]
        check(f'{k} eye is blind: no pupil, no iris, no light, deep in a dark socket', np.median(inner) > .80 * np.median(ring) and m.max() < 125 and (g @ nn).max() < -.012 and np.median(g[rr < .5] @ nn) < -.025 and np.ptp(np.median(c[i][rr < .5], 0)) < 14, middle=round(float(np.median(inner))), around_it=round(float(np.median(ring))), brightest=round(float(m.max())), depth_mm=round(float(-np.median(g[rr < .5] @ nn)) * 1000))
    # the jaws
    U, Lo = [[t for k, t in S.teeth() if k == n] for n in ('upper', 'lower')]; w = undrift(v[raw['d_teeth'] < .002]).astype(np.float32); a, b = near(U, w, .05), near(Lo, w, .05); gap = cKDTree(w[a < b]).query(w[b <= a])[0]
    ln = [round(float(np.linalg.norm(t.q[-1, :3] - t.q[0, :3])) * 1000) for t in U + Lo]; check('upper and lower teeth do not touch, so the jaw can move', gap.min() > .004, smallest_gap_mm=round(float(gap.min()) * 1000, 1)); check('irregular teeth: long, short and broken', max(ln) > 2.2 * min(ln), teeth=[len(U), len(Lo)], shortest_mm=min(ln), longest_mm=max(ln), broken=sum(t[-1] for t in S.UPPER + S.LOWER))
    # colour and material
    hide, core = c[d['hide'] > .9], c[d['core'] > .9]; m1, m2 = np.median(hide, 0), np.median(core, 0); check('dark, withered purple hide over nearly black tissue', m1[1] < m1[0] and m1[1] < m1[2] and m1.max() < 100 and m2.max() < 45, hide=[round(float(x)) for x in m1], tissue=[round(float(x)) for x in m2], share_of_the_surface_torn_open=round(float(ar[(d['core'] > .5)[f].all(1)].sum() / ar.sum()), 2))
    sat = c.max(1) - c.min(1); sk = raw['d_teeth'] > .004; check('no bright purple anywhere', np.percentile(sat[sk], 99.9) < 60, strongest_colour_difference=round(float(np.percentile(sat[sk], 99.9))))


def fbx():
    import bpy
    p = os.path.abspath(os.path.join(ROOT, 'export', 'PurpleMonsterV4.fbx'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    raw = open(p, 'rb').read(); check('binary FBX', raw[:18] == b'Kaydara FBX Binary', megabytes=round(len(raw) / 1e6, 2))
    check('18 texture maps embedded', raw.count(b'\x89PNG\r\n\x1a\n') == 18, found=raw.count(b'\x89PNG\r\n\x1a\n'))
    with tempfile.TemporaryDirectory() as t:
        q = os.path.join(t, 'PurpleMonsterV4.fbx'); open(q, 'wb').write(raw)
        bpy.ops.import_scene.fbx(filepath=q)
        obs = [o for o in bpy.data.objects if o.type == 'MESH']
        check('six MeshParts, no skeleton', len(obs) == 6 and not bpy.data.armatures, names=sorted(o.name for o in obs))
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
        check('size in studs', 8.1 < H * u < 9.0, height_studs=round(H * u, 3), height_m=round(H * u * STUD, 3), import_unit=u)
        W = V * u * STUD
        key = np.round(W / 2e-5).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
        n = edges(G); check('parts meet without gaps: the six together are closed', (n == 1).sum() == 0, open_edges=int((n == 1).sum()), non_manifold=int((n > 2).sum()), shared_vertices=int(len(V) - inv.max() - 1))
        part = np.concatenate([np.full(len(x.data.vertices), x.name.split('_')[1]) for x in sorted(obs, key=lambda o: o.name)])
        own = {p: set(inv[part == p].tolist()) for p in np.unique(part)}
        touch = {f'{a}-{b}': len(own[a] & own[b]) for a in own for b in own if a < b and own[a] & own[b]}
        ok = {'Head-Torso', 'LeftArm-Torso', 'RightArm-Torso', 'LeftLeg-Torso', 'RightLeg-Torso'}
        check('parts join only where a body joins ', ok <= set(touch) <= ok | {'LeftLeg-RightLeg'}, shared_border_vertices=touch)
        check('together one piece', pieces(inv.max() + 1, G) == 1, pieces=int(pieces(inv.max() + 1, G)))
        check('surface faces outwards', volume(W, F) > 0, volume_m3=round(volume(W, F), 3))
        from PIL import Image
        nz = {q: float(np.median(np.asarray(Image.open(os.path.join(ROOT, 'textures', f'PurpleMonsterV4_{q}_Normal.png')))[..., 2])) for q in np.unique(part)}
        check('normal maps point outwards', min(nz.values()) > 190, median_blue=nz)
        check('faces -Y, stands on the origin', abs(W[:, 2].min()) < .01 and W[part == 'Head'][:, 1].mean() < W[part == 'Torso'][:, 1].mean() - .1, floor_mm=round(float(W[:, 2].min()) * 1000, 2))
        U, Lo = [[t for k, t in S.teeth() if k == n] for n in ('upper', 'lower')]; from pm4_build import near, undrift
        w = undrift(W).astype(np.float32); a, b = near(U, w, .05), near(Lo, w, .05); hd = part == 'Head'; tu, tl = hd & (a < .0025) & (a < b), hd & (b < .0025) & (b <= a); g = cKDTree(W[tu]).query(W[tl])[0]
        fused = int((tu[F].any(1) & tl[F].any(1)).sum()); check('the mouth is still open in the game model', fused == 0, triangles_bridging_the_teeth=fused, smallest_gap_mm=round(float(g.min()) * 1000, 1))
        hv = np.load(os.path.join(ROOT, 'model', 'work', 'skin.npz'))['v']; dd = cKDTree(hv).query(W, workers=4)[0]
        check('game model follows the sculpt', np.percentile(dd, 99) < .008, median_mm=round(float(np.median(dd)) * 1000, 2), p99_mm=round(float(np.percentile(dd, 99)) * 1000, 2))


if __name__ == '__main__':
    k = sys.argv[1]; {'sculpt': sculpt, 'fbx': fbx}[k]()
    json.dump(R, open(os.path.join(ROOT, 'analysis', f'check_{k}.json'), 'w'), indent=1)
    bad = [r['check'] for r in R if not r['ok']]; print(f'{len(R) - len(bad)} of {len(R)} passed', bad); sys.exit(bool(bad))

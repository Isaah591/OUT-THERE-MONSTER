"""Purple Monster V1: checks on what is delivered.

    python pm1_check.py sculpt -> analysis/check_sculpt.json: one connected organism, proportions, empty eye sockets
    python pm1_check.py fbx    -> analysis/check_fbx.json: the FBX read back as an importer sees it
Every line is measured on the files themselves; the exit code is 1 when a check fails.
"""
import json, os, sys, tempfile
import numpy as np, scipy.spatial  # noqa
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm1_shape as S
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


def sockets(v, f, what):
    """rays from in front of the face into every socket: how deep is it, and is anything standing inside?"""
    import bpy  # noqa  (mathutils comes with it)
    from mathutils.bvhtree import BVHTree
    q = S.head_local(v); m = (np.abs(q) < (.20, .24, .22)).all(1); g = f[m[f].all(1)]; new = np.cumsum(m) - 1
    bvh = BVHTree.FromPolygons([tuple(map(float, x)) for x in q[m]], [tuple(map(int, t)) for t in new[g]])
    for name, (c, r) in zip(('upper central', "lower, creature's right", "lower, creature's left"), S.SOCKETS):
        rim = [];
        for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            h = bvh.ray_cast((c[0] + np.cos(a) * r[0] * 1.45, -.40, c[2] + np.sin(a) * r[2] * 1.45), (0, 1, 0))
            if h[0]: rim.append(h[0][1])
        rim = float(np.median(rim)); deep = []
        for i in np.linspace(-.6, .6, 7):
            for j in np.linspace(-.6, .6, 7):
                if i * i + j * j > .4: continue
                h = bvh.ray_cast((c[0] + i * r[0], -.40, c[2] + j * r[2]), (0, 1, 0))
                deep.append((h[0][1] if h[0] else .2) - rim)
        deep = np.array(deep)
        check(f'{what}: {name} socket is hollow, nothing inside', deep.min() > .05, shallowest_mm=round(deep.min() * 1000), median_mm=round(float(np.median(deep)) * 1000), rays=len(deep))


def sculpt():
    d = np.load(os.path.join(ROOT, 'model', 'work', 'sculpt.npz')); v, f = d['v'].astype(float), d['f']
    c = np.load(os.path.join(ROOT, 'model', 'work', 'sculpt_colour.npz'))
    check('one connected organism', pieces(len(v), f) == 1, vertices=len(v), triangles=len(f))
    n = edges(f); check('closed surface, no holes', (n == 1).sum() == 0 and (n > 2).sum() < 10, open_edges=int((n == 1).sum()), non_manifold=int((n > 2).sum()))
    check('surface faces outwards', volume(v, f) > 0, volume_m3=round(volume(v, f), 3))
    H = np.ptp(v[:, 2]); check('stands on the floor, about 2.4 m tall', abs(v[:, 2].min()) < .003 and 2.3 < H < 2.5, height_m=round(H, 3))
    seg, _, _, _ = S.segment(v); kind = np.array([m.split('_')[0] for m in S.SEGN])[seg]
    hand = v[kind == 'hand']; knee = S.J['knee'][2]
    check('fingertips hang by the knees, as measured in the concept', .50 < hand[:, 2].min() < .60, fingertips_m=round(hand[:, 2].min(), 3), knee_m=float(knee))
    def width(z, lo=2, hi=98, k=None):
        m = np.abs(v[:, 2] - z) < .02
        if k is not None: m &= np.isin(kind, k)
        return float(np.ptp(np.percentile(v[m, 0], [lo, hi])))
    sh, wa = width(1.86), width(1.36, k=['torso', 'pelvis']); check('shoulders broader than the narrow trunk', sh > 1.5 * wa, shoulders_m=round(sh, 3), waist_m=round(wa, 3))
    hd = v[kind == 'head']; pel = S.J['pelvis']
    check('leans forward: the head hangs in front of the hips', hd[:, 1].mean() < pel[1] - .12, head_ahead_mm=round((pel[1] - hd[:, 1].mean()) * 1000))
    sockets(v, f, 'sculpt')
    q = S.head_local(v); inside = np.zeros(len(v), bool)
    for ctr, r in S.SOCKETS:
        inside |= (((q[:, 0] - ctr[0]) / r[0]) ** 2 + ((q[:, 2] - ctr[2]) / r[2]) ** 2 < .8) & (q[:, 1] > -.09) & (q[:, 1] < .12)
    check('sockets are black inside (linear albedo)', c['c'][inside].max() < .02, brightest=round(float(c['c'][inside].max()), 4), vertices=int(inside.sum()))
    x = c['c']; mx, mn = x.max(1), x.min(1); body = d['a_part'] <= 3
    sat = np.median(((mx - mn) / (mx + 1e-6))[body]); srgb = np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, None) ** (1 / 2.4) - .055)
    med = np.median(srgb[body], 0) * 255
    check('dark, withered purple: no bright colour', np.percentile(srgb[body].max(1), 99.5) * 255 < 150 and med[1] < med[0] and med[1] < med[2], median_srgb=[round(float(a)) for a in med], p995_channel=round(float(np.percentile(srgb[body].max(1), 99.5) * 255)))


def fbx():
    import bpy
    p = os.path.abspath(os.path.join(ROOT, 'export', 'PurpleMonsterV1.fbx'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    raw = open(p, 'rb').read(); check('binary FBX', raw[:18] == b'Kaydara FBX Binary', megabytes=round(len(raw) / 1e6, 2))
    check('18 texture maps embedded', raw.count(b'\x89PNG\r\n\x1a\n') == 18, found=raw.count(b'\x89PNG\r\n\x1a\n'))
    with tempfile.TemporaryDirectory() as t:
        q = os.path.join(t, 'PurpleMonsterV1.fbx'); open(q, 'wb').write(raw)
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
        ok = {'Head-Torso', 'LeftArm-Torso', 'RightArm-Torso', 'LeftLeg-Torso', 'RightLeg-Torso', 'LeftLeg-RightLeg'}
        check('parts join only where a body joins (no arm stuck to a leg)', set(touch) <= ok and len(touch) >= 5, shared_border_vertices=touch)
        check('together one piece', pieces(inv.max() + 1, G) == 1, pieces=int(pieces(inv.max() + 1, G)))
        check('surface faces outwards', volume(W, F) > 0, volume_m3=round(volume(W, F), 3))
        from PIL import Image
        nz = {q: float(np.median(np.asarray(Image.open(os.path.join(ROOT, 'textures', f'PurpleMonsterV1_{q}_Normal.png')))[..., 2])) for q in np.unique(part)}
        check('normal maps point outwards', min(nz.values()) > 190, median_blue=nz)
        check('faces -Y, stands on the origin', abs(W[:, 2].min()) < .01 and W[W[:, 2] > 1.95][:, 1].mean() < -.1, floor_mm=round(float(W[:, 2].min()) * 1000, 2))
        sockets(W, F, 'game model')
        hv = np.load(os.path.join(ROOT, 'model', 'work', 'sculpt.npz'))['v']; dd = cKDTree(hv).query(W, workers=4)[0]
        check('game model follows the sculpt', np.percentile(dd, 99) < .008, median_mm=round(float(np.median(dd)) * 1000, 2), p99_mm=round(float(np.percentile(dd, 99)) * 1000, 2))


if __name__ == '__main__':
    k = sys.argv[1]; {'sculpt': sculpt, 'fbx': fbx}[k]()
    json.dump(R, open(os.path.join(ROOT, 'analysis', f'check_{k}.json'), 'w'), indent=1)
    bad = [r['check'] for r in R if not r['ok']]; print(f'{len(R) - len(bad)} of {len(R)} passed', bad); sys.exit(bool(bad))

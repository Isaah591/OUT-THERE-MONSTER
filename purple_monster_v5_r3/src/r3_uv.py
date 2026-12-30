"""Purple Monster V5 R3 (V4's tool, packed tighter): texture layout of a crumpled surface.

Automatic projection breaks a folded hide into thousands of scraps. Here charts are grown over the surface instead (compact,
turning as little as possible), flattened with Blender's angle-based unwrap, and tested: a chart that folds over itself
or is stretched too far is divided again.
"""
import heapq, math
import numpy as np
import bpy
from scipy.sparse import coo_matrix


def neighbours(f):
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); t = np.tile(np.arange(len(f)), 3)
    o = np.lexsort((e[:, 1], e[:, 0])); e, t = e[o], t[o]; same = (e[1:] == e[:-1]).all(1)
    return np.c_[t[:-1][same], t[1:][same]], e[:-1][same]


def grow(sel, C, N, adj, k, rng, rounds=4):
    """divide the faces `sel` into about k compact charts"""
    ins = np.zeros(len(C), bool); ins[sel] = True
    pts = C[sel]; seeds = [int(sel[rng.integers(len(sel))])]; d = np.linalg.norm(pts - C[seeds[0]], axis=1)
    for _ in range(min(k, len(sel)) - 1):
        i = int(d.argmax()); seeds.append(int(sel[i])); d = np.minimum(d, np.linalg.norm(pts - pts[i], axis=1))
    size = math.sqrt(max(np.ptp(pts, 0).max(), 1e-6) * .05) ; lab = None
    for r in range(rounds):
        lab = {}; axis = [N[s] for s in seeds]; h = [(0., i, s) for i, s in enumerate(seeds)]; heapq.heapify(h)
        while h:
            c, i, x = heapq.heappop(h)
            if x in lab: continue
            lab[x] = i
            for y in adj[x]:
                if ins[y] and y not in lab:
                    heapq.heappush(h, (c + float(np.linalg.norm(C[y] - C[x])) * (1 + 5 * max(0., 1 - float(N[y] @ axis[i])) ** 1.5), i, y))
        ids = np.fromiter(lab.keys(), int); l = np.fromiter(lab.values(), int)
        if r < rounds - 1:
            new = []
            for i in range(len(seeds)):
                m = ids[l == i]
                if len(m) == 0: continue
                a = N[m].mean(0); a /= np.linalg.norm(a) + 1e-9; c = C[m].mean(0)
                new.append(int(m[(np.linalg.norm(C[m] - c, axis=1) + .02 * (1 - N[m] @ a)).argmin()]))
            seeds = new
    out = np.full(len(C), -1); out[ids] = l
    rest = sel[out[sel] < 0]                                  # loose bits that no seed reached
    if len(rest):
        nx = len(seeds)
        for x in rest:
            if out[x] >= 0: continue
            st = [x]; out[x] = nx
            while st:
                y = st.pop()
                for z in adj[y]:
                    if ins[z] and out[z] < 0: out[z] = nx; st.append(z)
            nx += 1
    return out[sel]


def flatten(o, lab, pr, ed):
    me = o.data
    key = {}
    ev = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ev); ev = np.sort(ev.reshape(-1, 2), 1)
    n = len(me.vertices); code = ev[:, 0].astype(np.int64) * n + ev[:, 1]; s = np.argsort(code)
    cut = ed[lab[pr[:, 0]] != lab[pr[:, 1]]]; j = s[np.searchsorted(code[s], cut[:, 0].astype(np.int64) * n + cut[:, 1])]
    seam = np.zeros(len(ev), bool); seam[j] = True; me.edges.foreach_set('use_seam', seam); me.update()
    for x in bpy.data.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=True, margin=0.001)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv)
    return uv.reshape(-1, 3, 2).astype(float)


def judge(uv, area3, lab, res=96):
    """share of each chart that lies on top of itself, and how uneven its scale is"""
    bad = np.zeros(lab.max() + 1); a = np.cross(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]) / 2
    for c in range(lab.max() + 1):
        m = np.flatnonzero(lab == c)
        if len(m) < 3: continue
        t = uv[m]; aa = a[m]; sg = np.sign(np.median(aa)); flip = np.abs(aa[aa * sg < 0]).sum() / (np.abs(aa).sum() + 1e-12)
        lo = t.min((0, 1)); ext = np.ptp(t, (0, 1)).max() + 1e-12; q = (t - lo) / ext * res; cov = np.zeros((res + 1, res + 1), np.int16)
        for tri in q:
            x0, y0 = np.floor(tri.min(0)).astype(int); x1, y1 = np.ceil(tri.max(0)).astype(int)
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5, indexing='ij')
            d = (tri[1, 0] - tri[0, 0]) * (tri[2, 1] - tri[0, 1]) - (tri[2, 0] - tri[0, 0]) * (tri[1, 1] - tri[0, 1])
            if abs(d) < 1e-12: continue
            u = ((X - tri[0, 0]) * (tri[2, 1] - tri[0, 1]) - (tri[2, 0] - tri[0, 0]) * (Y - tri[0, 1])) / d
            w = ((tri[1, 0] - tri[0, 0]) * (Y - tri[0, 1]) - (X - tri[0, 0]) * (tri[1, 1] - tri[0, 1])) / d
            k = (u > 1e-6) & (w > 1e-6) & (u + w < 1 - 1e-6); X, Y = np.floor(X[k]).astype(int), np.floor(Y[k]).astype(int)
            np.add.at(cov, (np.clip(X, 0, res), np.clip(Y, 0, res)), 1)
        over = (cov > 1).sum() / max(1, (cov > 0).sum())
        r = np.abs(aa) / (area3[m] + 1e-12); r /= np.average(r, weights=area3[m]) + 1e-12
        small = area3[m][r < .16].sum() / area3[m].sum()      # squeezed below 40 % of the length it should have
        bad[c] = max(over, flip) + .7 * small
    return bad


def layout(o, finer=1.7, start=70, limit=.03, rounds=7, margin=.0016, seed=3):
    me = o.data; rng = np.random.default_rng(seed)
    v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float)
    f = np.zeros(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', f); f = f.reshape(-1, 3)
    pr, ed = neighbours(f); adj = [[] for _ in f]
    for a, b in pr: adj[a].append(int(b)); adj[b].append(int(a))
    C = v[f].mean(1); N = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); area = np.linalg.norm(N, axis=1) / 2
    n = len(f); A = coo_matrix((np.ones(len(pr) * 2), (np.r_[pr[:, 0], pr[:, 1]], np.r_[pr[:, 1], pr[:, 0]])), (n, n)).tocsr()
    for _ in range(3): N = N + A @ N                          # the direction of the surface rather than of its creases
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    # every piece that hangs together is cut by itself: the head and jaw carry teeth that are closed shapes of their own, which need cuts too before they can be flattened
    from scipy.sparse.csgraph import connected_components
    _, piece = connected_components(A, directed=False); size = np.bincount(piece); lab = np.zeros(n, int); nx = 0; small = piece != size.argmax()
    for i in np.argsort(-size): m = np.flatnonzero(piece == i); l = grow(m, C, N, adj, max(4, round(start * area[m].sum() / area.sum())) if i != size.argmax() else start, rng); lab[m] = nx + l; nx += l.max() + 1
    lab = np.unique(lab, return_inverse=True)[1].ravel()
    for r in range(rounds):
        uv = flatten(o, lab, pr, ed); bad = judge(uv, area, lab); w = np.bincount(lab, weights=area)
        worst = np.flatnonzero(bad > limit)
        if r == rounds - 1 or len(worst) == 0: break
        nx = lab.max() + 1
        for c in worst:
            m = np.flatnonzero(lab == c)
            if len(m) < 6: continue
            l = grow(m, C, N, adj, 2 if bad[c] < .25 else 3, rng); lab[m] = np.where(l == 0, c, nx + l - 1); nx += l.max()
        lab = np.unique(lab, return_inverse=True)[1].ravel()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    if small.any():          # the teeth are looked at closely: `finer` times as many texels along every edge
        bpy.ops.object.mode_set(mode='OBJECT'); uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); uv[small] *= finer; me.uv_layers[0].data.foreach_set('uv', uv.ravel()); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=margin, margin_method='ADD', rotate=True, rotate_method='ANY', shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2)
    used = np.abs(np.cross(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]) / 2).sum()
    return dict(pieces=len(size), charts=int(lab.max() + 1), uv_area_used=round(float(used), 3), folded_area=round(float((bad * w).sum() / w.sum()), 4))

"""ASTRA R08, Roblox model from the approved sixth round: step 2, the surfaces simplified and sorted into MeshParts.

    python a_mesh.py body      work/solid_skin_body.npz -> work/low_body.npz     (the slow step)
    python a_mesh.py parts     everything -> work/parts.npz                     PART_{v,f,kind,piece}

Every tooth, claw, rod and strap stays whole and in one part, with a share of triangles of its own.  Neighbouring parts of the body share the points of their border."""
import os, pickle, sys, time
import numpy as np, scipy.spatial          # noqa  (scipy before bpy)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import bpy
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.abspath(HERE + '/../../purple_monster_v5_r4/src')]
from a_plan import *          # noqa
KIND = dict(skin=0, teeth=1, rods=2, claws=3, sinew=4, stump=5, eyes=6)


def obj(v, f, name='low'):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(len(f) * 3); me.loops.foreach_set('vertex_index', np.asarray(f, np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32) * 3); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def less(v, f, goal, hold=None):
    """simplified to about `goal` triangles; the points `hold` do not move"""
    if goal >= len(f): return np.asarray(v, float), np.asarray(f)
    o = obj(v, f); kw = {}
    if hold is not None and hold.any(): g = o.vertex_groups.new(name='free'); g.add(np.flatnonzero(~hold).tolist(), 1., 'REPLACE'); kw = dict(vertex_group='free', vertex_group_factor=1000.)
    m = o.modifiers.new('m', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = goal / len(f); m.use_collapse_triangulate = True; [setattr(m, k, x) for k, x in kw.items()]
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); p = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', p); e.to_mesh_clear(); d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d); p, t = p.reshape(-1, 3).astype(float), t.reshape(-1, 3); u, j = np.unique(t, return_inverse=True); return p[u], j.reshape(-1, 3)


def tri(Q): T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); return T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]


def pieces(n, f): return connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)), directed=False)[1]


def outward(v, f):
    """Blender shows both sides of a surface, Roblox only the front: the sculpt's teeth, eye and head face inwards"""
    c = v.mean(0); return f if (np.cross(v[f[:, 0]] - c, v[f[:, 1]] - c) * (v[f[:, 2]] - c)).sum() > 0 else f[:, ::-1]


def clean(v, f):
    """points on one spot joined (the poles of the teeth and claws), every piece facing outwards"""
    _, i, j = np.unique(np.round(v, 7), axis=0, return_index=True, return_inverse=True); f = j.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; v = v[i]; l = pieces(len(v), f)[f[:, 0]]; f = f.copy()
    for k in np.unique(l): f[l == k] = outward(v, f[l == k])
    return v, f


def full(a, f, V):
    """a rod with few sides lies inside the round one it was made from: its points go outwards until, on average, it is as thick as the sculpt's (V: the sculpt's points)"""
    a = a.copy(); T = BVHTree.FromPolygons(a.tolist(), f.tolist(), all_triangles=True)
    for _ in range(3): N = np.zeros_like(a); n = np.cross(a[f[:, 1]] - a[f[:, 0]], a[f[:, 2]] - a[f[:, 0]]); [np.add.at(N, f[:, i], n) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20; h = [T.find_nearest(p) for p in V[::max(1, len(V) // 4000)].tolist()]; d = np.mean([(np.array(p) - np.array(q[0])) @ np.array(q[1]) for p, q in zip(V[::max(1, len(V) // 4000)].tolist(), h)]); a += N * d; T = BVHTree.FromPolygons(a.tolist(), f.tolist(), all_triangles=True)
    return a, f


def body():
    t0 = time.time(); z = np.load(W + 'solid_skin_body.npz'); v, f = less(z['v'], z['f'], 170000); print(f'body: {len(z["f"])} -> {len(f)} triangles, {time.time() - t0:.0f} s', flush=True); np.savez(W + 'low_body.npz', v=v, f=f)


def split(out):
    """the body cut into its parts"""
    import r4_game as R; z = np.load(W + 'low_body.npz'); v, f = z['v'], z['f']; lab = labels(v[f].mean(1)) - PARTS.index('Neck'); R.NP = 6; lab = R.untie(v, f, R.clean_labels(f, lab)) + PARTS.index('Neck'); own = np.zeros((len(v), len(PARTS)), bool)
    for p in range(len(PARTS)): own[f[lab == p].ravel(), p] = True
    border = own.sum(1) > 1
    for name in PARTS[4:]:
        g = f[lab == PARTS.index(name)]; u, j = np.unique(g, return_inverse=True); a, t = less(v[u], j.reshape(-1, 3), SKIN[name], border[u]); held = {tuple(x) for x in v[u][border[u]].astype(np.float32)}; print(f'  {name}: skin {len(g)} -> {len(t)}, points of the border kept {sum(tuple(x) in held for x in a.astype(np.float32))} of {len(held)}', flush=True); out[name].append((a, t, KIND['skin'], 0))


def parts():
    t0 = time.time(); out = {p: [] for p in PARTS}; split(out); n0 = np.load(SC + 'neck.npz')
    import a_jaw as J; t = np.load(SC + 'teeth_C.npz'); rec = pickle.load(open(SC + 'teeth_C.pkl', 'rb')); up = np.array([r['row'] == 'upper' for r in rec])[t['id'].astype(int)]; mid = {}
    for p, s in (('Head', 'U'), ('Jaw', 'L'), ('Muscles', 'S')): z = np.load(f'{W}solid_skin_head_{s}.npz'); mid[p] = less(z['v'], z['f'], 60000)
    things = dict(upper=(t['V'][up], 0.), lower=(t['V'][~up], 1.), Jaw=(mid['Jaw'][0], 1.), Head=(mid['Head'][0], 0.))          # where something passes close by, the points stay: a large triangle would cut the corner
    for p, others in dict(Head=('lower', 'Jaw'), Jaw=('upper', 'Head'), Muscles=('upper', 'lower')).items():
        v, f = mid[p]; w = J.weights(p, v); gap = np.full(len(v), 9.)
        for a in range(0, 44, 3):
            x = J.turn(v, w, a)
            for o in others: q, k = things[o]; gap = np.minimum(gap, scipy.spatial.cKDTree(J.turn(q.astype(float), np.full(len(q), k), a)).query(x, distance_upper_bound=.01, workers=4)[0])
        hold = gap < .006; a, g = less(v, f, SKIN[p], hold); print(f'  {p}: {int(hold.sum())} points of {len(v)} kept where something passes within 6 mm', flush=True); out[p].append((a, g, KIND['skin'], 0))
    z = np.load(W + 'solid_skin_stump.npz'); out['LeftArm'].append((*less(z['v'], z['f'], STUMP), KIND['stump'], 0))
    z = np.load(SC + 'teeth_C.npz'); rec = pickle.load(open(SC + 'teeth_C.pkl', 'rb')); T = tri(z['Q'])
    for p, row in (('Head', 'upper'), ('Jaw', 'lower')):
        ids = [i for i, r in enumerate(rec) if (r['row'] == 'upper') == (row == 'upper')]; V = z['V'].astype(float); size = {}
        for i in ids: f = T[z['id'][T[:, 0]].astype(int) == i]; size[i] = np.linalg.norm(np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]), axis=1).sum() ** .5
        k = TOOTH * len(ids) / sum(size.values())
        for i in ids: f = T[z['id'][T[:, 0]].astype(int) == i]; u, j = np.unique(f, return_inverse=True); out[p].append((*less(*clean(V[u], j.reshape(-1, 3)), int(size[i] * k)), KIND['teeth'], i))
    z = np.load(SC + 'hrods_C.npz'); T = tri(z['Q'])
    for i in np.unique(z['id']): f = T[z['id'][T[:, 0]] == i]; u, j = np.unique(f, return_inverse=True); q = clean(z['V'][u].astype(float), j.reshape(-1, 3)); out['Head'].append((*full(*less(*q, HROD), q[0]), KIND['rods'], int(i)))
    z = np.load(SC + 'eyes_C.npz'); T = tri(z['Q'])
    for i in np.unique(z['id']): f = T[z['id'][T[:, 0]] == i]; u, j = np.unique(f, return_inverse=True); out['Eyes'].append((*less(*clean(z['V'][u].astype(float), j.reshape(-1, 3)), 500), KIND['eyes'], int(i)))
    for kind, share in (('claws', 3200), ('rods', 1600), ('sinew', 260)):
        z = np.load(SC + kind + '.npz'); V = z['V'].astype(float); T = tri(z['Q']); l = pieces(len(V), T); l = np.unique(l[T[:, 0]], return_inverse=True)[1].ravel()
        for i in range(l.max() + 1):
            f = T[l == i]; u, j = np.unique(f, return_inverse=True); q = V[u]; j = j.reshape(-1, 3); best = np.full(len(q), 9.); who = np.zeros(len(q), int)
            for p, a, b, r, s in bones(): d = b - a; t = np.clip((q - a) @ d / (d @ d), 0, 1); e = np.linalg.norm(q - a - t[:, None] * d, axis=1) - (r + (s - r) * t); k = e < best; best[k] = e[k]; who[k] = p
            part = PARTS[who[best.argmin()]] if kind != 'claws' else PARTS[np.bincount(who).argmax()]; ar = np.linalg.norm(np.cross(q[j[:, 1]] - q[j[:, 0]], q[j[:, 2]] - q[j[:, 0]]), axis=1).sum() / 2; q = clean(q, j); g = less(*q, int(max(dict(claws=90, rods=110, sinew=16)[kind], share * ar))); out[part].append((*(full(*g, q[0]) if kind == 'rods' else g), KIND[kind], i))
    save = {}; tot = 0
    for p, L in out.items():
        at = np.cumsum([0] + [len(x[0]) for x in L]); save[p + '_v'] = np.concatenate([x[0] for x in L]); save[p + '_f'] = np.concatenate([x[1] + a for x, a in zip(L, at)]).astype(np.int32); save[p + '_kind'] = np.concatenate([np.full(len(x[1]), x[2]) for x in L]); save[p + '_piece'] = np.concatenate([np.full(len(x[1]), x[3]) for x in L]); k = np.bincount(save[p + '_kind'], minlength=7); tot += k.sum(); print(f'{p}: {k.sum()} triangles', {n: int(k[i]) for n, i in KIND.items() if k[i]}, f'{time.time() - t0:.0f} s', flush=True)
    print('together', tot); np.savez(W + 'parts.npz', **save)


if __name__ == '__main__': bpy.ops.wm.read_factory_settings(use_empty=True); dict(body=body, parts=parts)[sys.argv[1]]()

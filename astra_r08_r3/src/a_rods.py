"""ASTRA R08, third round: how far each rod sticks out of the body, original against refined.    python a_rods.py -> analysis/rods.json"""
import json, os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True


def tris(V, Q): return V[np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])]


def original():
    """every surface of the high-detail original except the rods and the teeth"""
    import bpy, a_view as A
    f = W + 'orig_skin.npz'
    if not os.path.exists(f):
        sc = A.load('high'); dg = bpy.context.evaluated_depsgraph_get(); T = []
        for o in sc.objects:
            if o.type != 'MESH' or o.hide_render: continue
            print('object', o.name, len(o.data.polygons), [m.name for m in o.data.materials if m])
            m = o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); n = len(m.loop_triangles); t = np.empty(n * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); k = np.empty(n, np.int32); m.loop_triangles.foreach_get('material_index', k); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; nm = np.array([(q.name if q else '') for q in o.data.materials] or ['']); skip = np.array([any(w in (o.name + ' ' + x).lower() for w in ('rod', 'rebar', 'spike', 'pipe')) for x in nm]); T.append(v[t.reshape(-1, 3)][~skip[np.minimum(k, len(nm) - 1)]])
        np.savez(f, T=np.concatenate(T).astype(np.float32))
    return np.load(f)['T']


def visible(T, rods):
    """median over the rod's thickness of the free length from the tip back to the first surface"""
    from embreex import rtcore_scene as S; from embreex.mesh_construction import TriangleMesh
    sc = S.EmbreeScene(); TriangleMesh(sc, T.astype(np.float32)); out = []
    for r in rods:
        d = r['dir'] / np.linalg.norm(r['dir']); a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); w = np.linspace(0, 2 * np.pi, 16, endpoint=False); q = [r['r'] * 1.25, r['r'] + .012, r['r'] + .024, r['r'] + .036]; h = np.min([np.minimum(sc.run((r['base'] + d * r['L'] + (np.cos(w)[:, None] * a + np.sin(w)[:, None] * b) * k).astype(np.float32), np.tile(-d, (16, 1)).astype(np.float32), query='DISTANCE'), r['L'] * 1.3) for k in q], 0); out.append(float(np.median(h)))          # the first surface within a finger's width of the bar, so a burst hole does not count as extra length
    return np.array(out)


if __name__ == '__main__':
    I = pickle.load(open(W + 'info.pkl', 'rb')); R = I['rods']; N = np.concatenate([tris(z['V'], z['Q']) for z in (np.load(f'{W}skin_{k}.npz') for k in ('body', 'head'))]); z = np.load(W + 'rods.npz'); import a_check as K; n, l = K.pieces(z['V'], z['Q']); tip = np.array([np.percentile((z['V'][l == k] - r['base']) @ (r['dir'] / np.linalg.norm(r['dir'])), 98) - r['L'] for k, r in enumerate(R)]); a, b = visible(original(), R), visible(N, R) + tip; o = []
    for i, (r, x, y) in enumerate(zip(R, a, b)): o.append(dict(rod=i, base=[round(float(q), 2) for q in r['base']], length_mm=round(r['L'] * 1000), out_original_mm=round(x * 1000), out_refined_mm=round(y * 1000), share=round(y / max(x, 1e-6), 2))); print(o[-1])
    json.dump(o, open(ROOT + '/analysis/rods.json', 'w'), indent=1)

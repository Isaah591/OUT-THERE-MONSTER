"""ASTRA R08, Roblox model from the approved sixth round: step 4, texture layout and hidden caps.

    python a_uv.py uv PART     work/parts_jaw.npz -> work/uv_PART.npz      (charts grown over the surface, tool of ../purple_monster_v5_r4)
    python a_uv.py caps PART   -> work/cap_PART.npz                        skins inside the body that close every part where it was cut from its neighbour"""
import json, os, sys, time
import numpy as np, scipy.spatial          # noqa
import bpy
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.abspath(HERE + '/../../purple_monster_v5_r4/src')]
from a_plan import *          # noqa
from a_mesh import obj, KIND          # noqa
CUT = PARTS[4:]


def uv(p):
    import r4_uv; t0 = time.time(); z = np.load(W + 'parts_jaw.npz'); o = obj(z[p + '_v'], z[p + '_f'], p); o.data.uv_layers.new(name='UVMap'); rep = r4_uv.layout(o, **dict(Head=dict(finer=1.5, start=80), Jaw=dict(finer=1.35, start=50), Eyes=dict(finer=1., start=4), Muscles=dict(start=40)).get(p, dict(finer=1.)), rounds=6); u = np.zeros(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u); f = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', f); assert (f.reshape(-1, 3) == z[p + '_f']).all(); np.savez(f'{W}uv_{p}.npz', uv=u.reshape(-1, 3, 2), report=json.dumps(rep)); print(p, rep, f'{time.time() - t0:.0f} s', flush=True)


def caps(p):
    import r4_caps as C; t0 = time.time(); z = np.load(W + 'parts_jaw.npz'); sel = lambda q: z[q + '_f'][z[q + '_kind'] == 0]; VS, FS, n = [], [], 0
    for q in CUT: VS.append(z[q + '_v'].astype(np.float32)); FS.append(sel(q) + n); n += len(VS[-1])
    w, inv = np.unique(np.concatenate(VS), axis=0, return_inverse=True); G = inv.ravel()[np.concatenate(FS)]; w = w.astype(float); nn = np.cross(w[G[:, 1]] - w[G[:, 0]], w[G[:, 2]] - w[G[:, 0]]); N = np.zeros_like(w); [np.add.at(N, G[:, i], nn) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20; c = w[G].mean(1); fn = nn / (np.linalg.norm(nn, axis=1)[:, None] + 1e-20); P = np.concatenate([w, c]); body = (scipy.spatial.cKDTree(P), P, np.concatenate([N, fn])); B = C.Body(w, G); v, f = z[p + '_v'].astype(float), sel(p); room = 19990 - len(z[p + '_f']); best = None
    for strict in (1, 6): t, info = C.caps(v, f, body, strict); h = C.outside(w, G, v[t], 6)[2]; cost = sum(s * (1 + 1000 * e) for e, s in h if e > 5e-5); best = (cost, t, info) if best is None or cost < best[0] else best
    print(f'  {p}: {len(best[2])} borders {[i[0] for i in best[2]]}, {len(best[1])} cap triangles, room for {room}, {time.time() - t0:.0f} s', flush=True); x, t = C.polish(v, f, best[1], np.zeros((0, 3)), B, min(room, len(best[1]) + 500), seconds=60); _, far, hits = C.outside(w, G, np.concatenate([v, x])[t]); show = 1e6 * sum(a for e, a in hits if e > .0003); _, _, out, where = C.bury(np.concatenate([v, x]), t, B, 0, 0); skin = np.where(out > 2e-5, scipy.spatial.cKDTree(v[z[p + '_f']].mean(1)).query(where)[1], -1)
    rep = dict(borders=[i[0] for i in best[2]], triangles=len(t), outside_mm2=round(show, 1), outside_mm=round(far * 1000, 2)); np.savez(f'{W}cap_{p}.npz', x=x, t=t, skin=skin, report=json.dumps(rep)); print('  ', p, rep, f'{time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for p in sys.argv[2:]: dict(uv=uv, caps=caps)[sys.argv[1]](p)

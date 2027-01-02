"""ASTRA R08, Roblox model from the approved sixth round: what can be seen of the sculpt that the game mesh lacks?

    python a_missing.py [STAGE]      (needs embreex)   STAGE: final (parts_jaw.npz) or solid (the clean skins of step 1)     -> analysis/missing.json for final
a_check.py measures from the game mesh to the sculpt, which cannot notice something that is gone.  This looks at both from 26 directions, 3 mm a pixel: wherever the sculpt is seen and the game mesh is not there at all, or lies more than 12 mm further back, a spot is counted.  Spots over 1 cm2 are listed, grouped by place.  Cracks and pits that step 1 closes on purpose work the other way round and are counted separately."""
import json, math, os, sys
import numpy as np, scipy.ndimage as nd
from embreex import rtcore_scene as E
from embreex.mesh_construction import TriangleMesh
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
ALL = ('skin_body', 'skin_stump', 'skin_head_U', 'skin_head_L', 'skin_head_S', 'teeth_C', 'eyes_C', 'hrods_C', 'claws', 'rods', 'sinew')


def sculpt():
    out = []
    for f in ALL:
        z = np.load(SC + f + '.npz'); V = z['V'].astype(np.float32)
        if f == 'skin_body': n = np.load(SC + 'neck.npz'); V[n['i']] = n['V']
        Q = z['Q'] if 'Q' in z else z['T']; out.append(V[np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]) if Q.shape[1] == 4 else Q])
    return np.concatenate(out)


def mesh(stage):
    if stage == 'final': z = np.load(W + 'parts_jaw.npz'); return np.concatenate([z[p + '_v'][z[p + '_f']] for p in PARTS]).astype(np.float32)
    out = [(lambda z: z['v'][z['f']])(np.load(f'{W}solid_{n}.npz')) for n in ALL[:5]]
    for f in ALL[5:]: z = np.load(SC + f + '.npz'); V = z['V'].astype(np.float32); Q = z['Q'] if 'Q' in z else z['T']; out.append(V[np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]) if Q.shape[1] == 4 else Q])
    return np.concatenate(out).astype(np.float32)


if __name__ == '__main__':
    stage = (sys.argv[1:] or ['final'])[0]; A, B = E.EmbreeScene(), E.EmbreeScene(); TriangleMesh(A, sculpt()); TriangleMesh(B, mesh(stage)); res, size = 1000, 3.0; px = size / res; c = np.array([-.27, -.5, 1.4]); g = ((np.arange(res) + .5) / res - .5) * size; X, Y = np.meshgrid(g, g); spots = []; outline = []; filled = []
    for az, el in [(a, 0) for a in range(0, 360, 30)] + [(a, 40) for a in range(0, 360, 45)] + [(a, -35) for a in range(0, 360, 60)]:
        a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); x = np.array([math.cos(a), math.sin(a), 0]); y = np.cross(d, x); o = (c + d * 5 + X.reshape(-1, 1) * x + Y.reshape(-1, 1) * y).astype(np.float32); D = np.tile(-d, (len(o), 1)).astype(np.float32); t = []
        for s in (A, B): r = s.run(o, D, query='INTERSECT', output=True); t.append(np.where(r['primID'] >= 0, r['tfar'], 99.).reshape(res, res))
        gone = (t[0] < 90) & (t[1] - t[0] > .012); l, n = nd.label(nd.binary_opening(gone)); outline.append([float(((t[0] < 90) & (t[1] > 90)).sum() / (t[0] < 90).sum()), float(((t[1] < 90) & (t[0] > 90)).sum() / (t[0] < 90).sum())]); filled.append(float(((t[1] < 90) & (t[0] - t[1] > .012)).sum() / (t[0] < 90).sum()))
        for i, sl in enumerate(nd.find_objects(l), 1):
            m = l[sl] == i; mm2 = m.sum() * (px * 1000) ** 2
            if mm2 < 100: continue
            r_, s_ = np.nonzero(l == i); dep = t[0][r_, s_]; back = t[1][r_, s_] - dep; p = (o.reshape(res, res, 3)[r_, s_] - d * dep[:, None]).mean(0); spots.append(dict(mm2=round(float(mm2)), sticks_out_mm=round(float(np.quantile(np.minimum(back, 9), .9)) * 1000) if np.median(back) < 9 else 'against the sky', at=p.round(3).tolist(), view=[az, el]))
    spots.sort(key=lambda s: -s['mm2']); groups = []
    for s in spots:
        for q in groups:
            if np.linalg.norm(np.array(s['at']) - q['at']) < .06: q['views'] += 1; break
        else: groups.append(dict(s, views=1))
    o = np.array(outline); out = dict(stage=stage, directions=len(outline), outline_missing=dict(average=round(float(o[:, 0].mean()), 5), worst=round(float(o[:, 0].max()), 5)), outline_added=dict(average=round(float(o[:, 1].mean()), 5), worst=round(float(o[:, 1].max()), 5)), cracks_closed_share_of_view=round(float(np.mean(filled)), 4), places=len(groups), list=groups); print({k: v for k, v in out.items() if k != 'list'}); [print('  ', *q.values()) for q in groups[:25]]
    if stage == 'final': json.dump(out, open(ROOT + '/analysis/missing.json', 'w'), indent=1)

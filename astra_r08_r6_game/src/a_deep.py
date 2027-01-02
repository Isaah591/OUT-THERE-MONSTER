"""ASTRA R08, Roblox model from the approved sixth round: step 5b, the cracks that the game mesh closes stay black.

    python a_deep.py      (after a_bake.py; needs embreex)      -> textures/*_Color.png of the six parts of the body, analysis/deep.json
In the sculpt a tear is a dark slot because light hardly gets in.  The game mesh runs straight across it, and the bake puts the bottom of the slot, evenly lit, on its surface.  Here every texel of the skin measures how
far below the surface the sculpt really lies there; the colour is darkened from 6 mm on and reaches a fifth at 22 mm.  Always worked out from the untouched large map in textures/source, so it can be repeated."""
import json, os, sys
import numpy as np
from embreex import rtcore_scene as E
from embreex.mesh_construction import TriangleMesh
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
FROM, TO, LEAST, E0 = .006, .022, .2, .010


def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, None) ** (1 / 2.4) - .055)


def normals(z):
    V = np.concatenate([z[p + '_v'] for p in PARTS]); at = np.cumsum([0] + [len(z[p + '_v']) for p in PARTS]); F = np.concatenate([z[p + '_f'] + a for p, a in zip(PARTS, at)]); j = np.unique(V.astype(np.float32), axis=0, return_inverse=True)[1].ravel(); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros((j.max() + 1, 3)); [np.add.at(N, j[F[:, i]], n) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20; return {p: N[j[a:b]] for p, a, b in zip(PARTS, at[:-1], at[1:])}


def texels(uv, n):
    """which triangle every texel belongs to, and where in it"""
    who = np.full((n, n), -1); bar = np.zeros((n, n, 3), np.float32)
    for t, q in enumerate(np.stack([uv[..., 0] * n, (1 - uv[..., 1]) * n], -1)):
        lo = np.maximum(np.floor(q.min(0) - .5).astype(int), 0); hi = np.minimum(np.ceil(q.max(0) + .5).astype(int), n); X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])
        if abs(d) < 1e-12 or not X.size: continue
        b = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (Y - q[0, 1]) * (q[2, 0] - q[0, 0])) / d; c = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (q[1, 1] - q[0, 1]) * (X - q[0, 0])) / d; m = (b >= -1e-6) & (c >= -1e-6) & (b + c <= 1 + 1e-6); r, s = np.nonzero(m); who[r + lo[1], s + lo[0]] = t; bar[r + lo[1], s + lo[0]] = np.stack([1 - b - c, b, c], -1)[m]
    return who, bar


if __name__ == '__main__':
    z = np.load(W + 'parts_jaw.npz'); T = []
    for f in ('skin_body', 'skin_stump', 'sinew', 'claws', 'rods'):
        s = np.load(SC + f + '.npz'); V = s['V'].astype(np.float32); Q = s['Q']
        if f == 'skin_body': n = np.load(SC + 'neck.npz'); V[n['i']] = n['V']
        T.append(V[np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])])
    S = E.EmbreeScene(); TriangleMesh(S, np.concatenate(T)); VN = normals(z); out = {}
    for p in ('Neck', 'Torso', 'RightArm', 'LeftArm', 'RightLeg', 'LeftLeg'):
        v, f, kind = z[p + '_v'], z[p + '_f'], z[p + '_kind']; who, bar = texels(np.load(f'{W}uv_{p}.npz')['uv'], RES); ok = (who >= 0) & np.isin(kind[who], [0]); t = f[who[ok]]; b = bar[ok][..., None]; P = (v[t] * b).sum(1); N = (VN[p][t] * b).sum(1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20
        r = S.run((P + N * E0).astype(np.float32), (-N).astype(np.float32), query='INTERSECT', output=True); d = np.where(r['primID'] >= 0, r['tfar'] - E0, np.nan); D = np.full((RES, RES), np.nan); D[ok] = d; good = ~np.isnan(D); ij = distance_transform_edt(~good, return_distances=False, return_indices=True); D = np.clip(D[ij[0], ij[1]], 0, .2)
        k = np.clip((D - FROM) / (TO - FROM), 0, 1); k = k * k * (3 - 2 * k); k[(who >= 0) & ~ok] = 0; w = gaussian_filter((who >= 0).astype(float), .7); k = np.where(who >= 0, gaussian_filter(np.where(who >= 0, k, 0), .7) / np.maximum(w, 1e-6), k); m = Image.open(f'{TEX}/source/{NAME}_{p}_Color_{RES * 2}.png'); a = lin(np.asarray(m, float) / 255).reshape(RES, 2, RES, 2, 3).mean((1, 3)) * (1 - (1 - LEAST) * k)[..., None]
        Image.fromarray((np.clip(srgb(a), 0, 1) * 255 + .5).astype(np.uint8), 'RGB').save(f'{TEX}/{NAME}_{p}_Color.png', optimize=True); out[p] = dict(skin_deeper_than_6mm=round(float((d > FROM).sum() / len(d)), 4), skin_deeper_than_22mm=round(float((d > TO).sum() / len(d)), 4)); print(p, out[p], flush=True)
    json.dump(out, open(ROOT + '/analysis/deep.json', 'w'), indent=1)

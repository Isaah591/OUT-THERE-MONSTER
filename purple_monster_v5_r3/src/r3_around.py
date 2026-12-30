"""Purple Monster V5 R3: see-through spots, looked for all round and close up.

    python r3_around.py FILE.fbx [FILE.fbx ...]      -> analysis/check_around.json        (needs: pip install embreex)

r3_holes.py looks from few directions with a wide view; this looks from 60 directions at each of nine places (mouth, eyes, both jaw hinges, neck, both shoulders, hips) with .5 mm a pixel.
A spot counts when the nearest surface shows its back (Roblox leaves it out) and what the player sees instead lies more than 3 mm deeper. Every spot is reported with its size, its place and the part it belongs to.
"""
import json, math, os, sys
import numpy as np, scipy.ndimage as nd
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
import r3_shape as S
import r3_check as C
PLACES = dict(mouth=(.037, -.50, 1.93), eyes=(.02, -.50, 2.10), hinge_left=(.13, -.30, 1.97), hinge_right=(-.10, -.30, 1.99), neck_front=(.02, -.30, 1.80), neck_back=(0, -.05, 1.95), shoulder_left=(.36, -.05, 1.70), shoulder_right=(-.36, -.05, 1.70), hips=(0, 0, 1.10)); SIZE = {'hips': .55}
WAYS = [(z + 9 * k, e) for k, e in enumerate((-50, -25, -5, 15, 35)) for z in range(0, 360, 30)]


def look(V, F, P, size=.36, res=720):
    s = R.EmbreeScene(); t = V[F]; TriangleMesh(s, t.astype(np.float32)); N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); total = {}; found = {}
    def cast(o, d, s): q = s.run(o.astype(np.float32), np.tile(-d, (len(o), 1)).astype(np.float32), query='INTERSECT', output=True); return q['primID'], q['tfar'].astype(float)
    for az, el in WAYS:
        a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); x = np.array([math.cos(a), math.sin(a), 0]); y = np.cross(d, x); side = N @ d; drawn = R.EmbreeScene(); TriangleMesh(drawn, t[side > 0].astype(np.float32))          # only what Roblox draws from here
        for name, c in PLACES.items():
            z = SIZE.get(name, size); g = (np.arange(res) + .5) / res * z - z / 2; X, Y = np.meshgrid(g, g); px = (z / res * 1000) ** 2; o = np.array(c) + d * 5 + X.reshape(-1, 1) * x + Y.reshape(-1, 1) * y; p, u = cast(o, d, s); deep = np.zeros(len(o)); left = np.flatnonzero((p >= 0) & (side[np.maximum(p, 0)] < 0))
            if len(left): q, w = cast(o[left], d, drawn); deep[left] = np.where(q >= 0, w, 9) - u[left]
            op = (deep > .003).reshape(res, res); total.setdefault(name, []).append(op.sum() * px); l, m = nd.label(op); n = np.bincount(l.ravel()); n[0] = 0
            for i in np.flatnonzero(n * px > 4): k = np.flatnonzero(l.ravel() == i); at = (o[k] - d * u[k][:, None]).mean(0); found.setdefault((name, S.PARTS[np.bincount(P[p[k]]).argmax()]) + tuple(np.round(at / .03).astype(int)), []).append((round(float(n[i] * px), 1), round(float(deep[k].max() * 1000), 1), at.round(3).tolist(), [az, el]))
    top = sorted(((max(v)[0], len(v), k[0], k[1], max(v)[1:]) for k, v in found.items()), reverse=True)
    return {k: dict(average_mm2=round(float(np.mean(v)), 1), worst_mm2=round(float(max(v)), 1)) for k, v in total.items()}, [dict(mm2=a, seen_from=n, place=pl, part=pa, deeper_mm=w[0], at=w[1], view=w[2]) for a, n, pl, pa, w in top[:25]]


def fbx(path):
    Q = C.load(path); V, F, P, n = [], [], [], 0
    for i, p in enumerate(S.PARTS): v, f = Q[f'{S.NAME}_{p}'][:2]; V.append(v * S.STUD); F.append(f + n); P.append(np.full(len(f), i)); n += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(P)


def draft(caps):
    """the game mesh of the work folder with these closing pieces, before anything is exported"""
    import bpy, r3_game as G
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(S.WORK, 'game_mesh.blend'))); c = np.load(caps); V, F, P, n = [], [], [], 0
    for i, p in enumerate(S.PARTS): v, f = G.points(bpy.data.objects[f'{S.NAME}_{p}']); V += [v, c[p + '_points']]; F.append(np.concatenate([f, c[p]]) + n); P.append(np.full(len(F[-1]), i)); n += len(v) + len(c[p + '_points'])
    return np.concatenate(V).astype(float), np.concatenate(F), np.concatenate(P)


if __name__ == '__main__':
    r = {}
    for a in sys.argv[1:]:
        o, spots = look(*(draft(a) if a.endswith('.npz') else fbx(a))); r[os.path.basename(a)] = dict(places=o, spots=spots); print(os.path.basename(a)); [print('  ', k, v) for k, v in o.items()]; [print('     ', *q.values()) for q in spots[:12]]
    if all(a.endswith('.fbx') for a in sys.argv[1:]): json.dump(r, open(os.path.join(S.ROOT, 'analysis', 'check_around.json'), 'w'), indent=1)

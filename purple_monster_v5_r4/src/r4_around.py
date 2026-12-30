"""Purple Monster V5 R4: see-through spots, looked for all round and close up.

    python r4_around.py FILE.fbx [FILE.fbx ...]      -> analysis/check_around.json        (needs: pip install embreex)

r4_holes.py looks from few directions with a wide view; this looks from 60 directions at each of nine places (mouth, eyes, both jaw hinges, neck, both shoulders, hips) with .5 mm a pixel.
A spot counts when the skin shows its back (Roblox leaves it out) and what the player sees instead lies more than 3 mm deeper; the back of a hidden closing piece in front of the skin does not count, because the skin behind it is what should be seen. Every spot is reported with its size, its place and the part it belongs to.
The second figure is the area where a closing piece lies more than .3 mm in front of the skin, from whichever side: Roblox does not draw its back, but it can throw a shadow on the skin below.
"""
import json, math, os, sys
import numpy as np, scipy.ndimage as nd
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
import r4_shape as S
import r4_check as C
import r4_holes as H
PLACES = dict(mouth=(.037, -.50, 1.93), eyes=(.02, -.50, 2.10), hinge_left=(.13, -.30, 1.97), hinge_right=(-.10, -.30, 1.99), neck_front=(.02, -.30, 1.80), neck_back=(0, -.05, 1.95), shoulder_left=(.36, -.05, 1.70), shoulder_right=(-.36, -.05, 1.70), hips=(0, 0, 1.10)); SIZE = {'hips': .55}
WAYS = [(z + 9 * k, e) for k, e in enumerate((-50, -25, -5, 15, 35)) for z in range(0, 360, 30)]


def some(V, F, P, K, ways, size=.36, res=720):
    """what shows from these directions"""
    t = V[F]; N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); total = {}; found = {}; over = {}; where = {}; whole = R.EmbreeScene(); TriangleMesh(whole, t.astype(np.float32)); bare = R.EmbreeScene(); TriangleMesh(bare, t[~K].astype(np.float32))
    def cast(o, d, s): q = s.run(o.astype(np.float32), np.tile(-d, (len(o), 1)).astype(np.float32), query='INTERSECT', output=True); return q['primID'], q['tfar'].astype(float)
    for az, el in ways:
        a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); x = np.array([math.cos(a), math.sin(a), 0]); y = np.cross(d, x); side = N @ d; drawn = R.EmbreeScene(); TriangleMesh(drawn, t[side > 0].astype(np.float32)); keep = np.flatnonzero(~K | (side > 0)); s = R.EmbreeScene(); TriangleMesh(s, t[keep].astype(np.float32))          # drawn: only what Roblox draws from here; s: that and the back of the skin
        for name, c in PLACES.items():
            z = SIZE.get(name, size); g = (np.arange(res) + .5) / res * z - z / 2; X, Y = np.meshgrid(g, g); px = (z / res * 1000) ** 2; o = np.array(c) + d * 5 + X.reshape(-1, 1) * x + Y.reshape(-1, 1) * y; p, u = cast(o, d, s); p = np.where(p >= 0, keep[np.maximum(p, 0)], -1); deep = np.zeros(len(o)); left = np.flatnonzero((p >= 0) & (side[np.maximum(p, 0)] < 0))
            if len(left): q, w = cast(o[left], d, drawn); deep[left] = np.where(q >= 0, w, 9) - u[left]
            a_, b_ = cast(o, d, whole); c_, e_ = cast(o, d, bare); cover = (a_ >= 0) & K[np.maximum(a_, 0)] & (c_ >= 0) & (e_ - b_ > .0003); over.setdefault(name, []).append(cover.sum() * px); g_ = np.flatnonzero(cover); n_, at_, many = np.unique(a_[g_], return_inverse=True, return_counts=True); far_ = np.zeros(len(n_)); np.maximum.at(far_, at_, (e_ - b_)[g_]); w_ = o[g_] - d * b_[g_][:, None]; mid_ = np.stack([np.bincount(at_, w_[:, z], len(n_)) for z in range(3)], 1) / np.maximum(many, 1)[:, None]
            for i, m, far, mid in zip(n_, many, far_, mid_): where.setdefault((S.PARTS[P[i]], int(i)), []).append((int(m * px), round(float(far) * 1000, 1), mid.round(3).tolist(), [az, el]))
            op = (deep > .003).reshape(res, res); total.setdefault(name, []).append(op.sum() * px); l, m = nd.label(op); n = np.bincount(l.ravel()); n[0] = 0
            for i in np.flatnonzero(n * px > 4): k = np.flatnonzero(l.ravel() == i); at = (o[k] - d * u[k][:, None]).mean(0); found.setdefault((name, S.PARTS[np.bincount(P[p[k]]).argmax()]) + tuple(np.round(at / .03).astype(int)), []).append((round(float(n[i] * px), 1), round(float(deep[k].max() * 1000), 1), at.round(3).tolist(), [az, el]))
    return total, found, over, where


def look(V, F, P, K):
    """all directions, shared out over the processor's cores"""
    from multiprocessing import get_context
    n = int(os.environ.get('JOBS', 4)); total, found, over, where = {}, {}, {}, {}
    with get_context('fork').Pool(n) as pool:
        for part in pool.starmap(some, [(V, F, P, K, WAYS[i::4 * n]) for i in range(4 * n)], 1):
            for whole, piece in zip((total, found, over, where), part): [whole.setdefault(k, []).extend(v) for k, v in piece.items()]
    top = sorted(((max(v)[0], len(v), k[0], k[1], max(v)[1:]) for k, v in found.items()), reverse=True)
    return {k: dict(average_mm2=round(float(np.mean(v)), 1), worst_mm2=round(float(max(v)), 1), closing_piece_in_front_average_mm2=round(float(np.mean(over[k])), 1), closing_piece_in_front_worst_mm2=round(float(max(over[k])), 1)) for k, v in total.items()}, [dict(mm2=a, seen_from=n, place=pl, part=pa, deeper_mm=w[0], at=w[1], view=w[2]) for a, n, pl, pa, w in top[:25]], [dict(part=k[0], triangle=k[1], mm2=max(v)[0], in_front_mm=max(v)[1], at=max(v)[2], view=max(v)[3]) for k, v in sorted(where.items(), key=lambda q: -max(q[1])[0])[:15]]


def fbx(path):
    Q = C.load(path); V, F, P, K, n = [], [], [], [], 0; c = H.closing(path)
    for i, p in enumerate(S.PARTS): v, f = Q[f'{S.NAME}_{p}'][:2]; V.append(v * S.STUD); F.append(f + n); P.append(np.full(len(f), i)); n += len(v); K.append(np.arange(len(f)) >= len(f) - c[p])
    return np.concatenate(V), np.concatenate(F), np.concatenate(P), np.concatenate(K)


def draft(caps):
    """the game mesh of the work folder with these closing pieces (.npz), before anything is exported"""
    import bpy, r4_game as G
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(S.WORK, 'game_mesh.blend'))); c = np.load(caps); V, F, P, K, n = [], [], [], [], 0
    for i, p in enumerate(S.PARTS): v, f = G.points(bpy.data.objects[f'{S.NAME}_{p}']); V += [v, c[p + '_points']]; F.append(np.concatenate([f, c[p]]) + n); P.append(np.full(len(F[-1]), i)); K.append(np.arange(len(F[-1])) >= len(f)); n += len(v) + len(c[p + '_points'])
    return np.concatenate(V).astype(float), np.concatenate(F), np.concatenate(P), np.concatenate(K)


if __name__ == '__main__':
    r = {}
    for a in sys.argv[1:]:
        o, spots, front = look(*(draft(a) if a.endswith('.npz') else fbx(a))); r[os.path.basename(a)] = dict(places=o, spots=spots, closing_pieces_in_front=front); print(os.path.basename(a)); [print('  ', k, v) for k, v in o.items()]; [print('     ', *q.values()) for q in spots[:12]]; print('   closing pieces in front of the skin'); [print('     ', *q.values()) for q in front[:12]]
    if all(a.endswith('.fbx') for a in sys.argv[1:]): json.dump(r, open(os.path.join(S.ROOT, 'analysis', 'check_around.json'), 'w'), indent=1)

"""Purple Monster V5 R4: can anything be seen that Roblox would leave out or show as a hole?

    python r4_holes.py OLD.fbx NEW.fbx      -> analysis/check_holes.json        (needs: pip install embreex)

Roblox draws only the front of a surface. Where the back of one faces the viewer, the player sees straight through it.
  behind    how much of what is visible is a surface seen from behind, from 15 directions round the mouth, 15 round the eyes and 36 round the body
  opens     the part of it that really opens a hole: the skin itself is seen from behind there, and what the player sees instead lies more than 5 mm deeper. The back of a hidden closing piece that bridges a crease in front of the skin does not count: it is not drawn, and the skin behind it is what should be seen
  daylight  sky seen through the head itself: background wholly enclosed by the head, from both sides (gaps between teeth count too)
"""
import json, math, os, sys
import numpy as np, scipy.ndimage as nd  # noqa
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
import r4_shape as S
import r4_check as C
ZONES = (('mouth', (.02, -.60, 1.88), .30, [(a, e) for a in (-60, -30, 0, 30, 60) for e in (-35, -10, 15)]), ('eyes', (.02, -.60, 2.09), .30, [(a, e) for a in (-60, -30, 0, 30, 60) for e in (-20, 5, 30)]), ('body', (0, 0, 1.2), 2.6, [(a, e) for a in range(0, 360, 30) for e in (-15, 10, 35)]))


def shoot(v, f, centre, size, az, el, res=700, cap=None):
    """per pixel: is the creature there, is its nearest surface seen from behind, and does that open a hole"""
    s = R.EmbreeScene(); TriangleMesh(s, v[f].astype(np.float32)); a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); x = np.array([math.cos(a), math.sin(a), 0]); y = np.cross(d, x); t = v[f]; side = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ d
    g = (np.arange(res) + .5) / res - .5; X, Y = np.meshgrid(g * size, g * size); o = np.array(centre) + d * 5 + X.reshape(-1, 1) * x + Y.reshape(-1, 1) * y; cast = lambda o: (lambda r: (r['primID'], r['tfar']))(s.run(o.astype(np.float32), np.tile(-d, (len(o), 1)).astype(np.float32), query='INTERSECT', output=True))
    p, r = cast(o); back = (p >= 0) & (side[np.maximum(p, 0)] < 0); deeper = np.zeros(len(o)); start = r.astype(float); lies = back & cap[np.maximum(p, 0)] if cap is not None else np.zeros(len(o), bool)
    for _ in range(12):          # through the backs of closing pieces to the skin itself (or to a surface that is drawn)
        q = np.flatnonzero(lies)
        if not len(q): break
        n, u = cast(o[q] - d * (start[q] + 1e-5)[:, None]); start[q] += 1e-5 + np.where(n >= 0, u, 9); drawn = (n >= 0) & (side[np.maximum(n, 0)] >= 0); lies[q] = (n >= 0) & ~drawn & cap[np.maximum(n, 0)]; back[q[drawn]] = False
    left = np.flatnonzero(back); r = start; far = r[left].astype(float)          # follow the ray through every surface seen from behind to the first one that is drawn
    for _ in range(24):
        if not len(left): break
        q, u = cast(o[left] - d * (far + 1e-5)[:, None]); far = far + 1e-5 + np.where(q >= 0, u, 9); done = (q < 0) | (side[np.maximum(q, 0)] >= 0); deeper[left[done]] = far[done] - r[left[done]]; left, far = left[~done], far[~done]
    return (p >= 0).reshape(res, res), back.reshape(res, res), (deeper > .005).reshape(res, res), (size / res * 1000) ** 2


def closing(path):
    """how many triangles at the end of every part are hidden closing pieces"""
    c = np.load(os.path.join(os.path.dirname(os.path.abspath(path)), '..', 'model', 'work', 'caps.npz')); return {p: len(c[p]) for p in S.PARTS}


def measure(path):
    Q = C.load(path); V = []; F = []; P = []; n = 0; K = []; c = closing(path)
    for i, p in enumerate(S.PARTS): v, f = Q[f'{S.NAME}_{p}'][:2]; V.append(v * S.STUD); F.append(f + n); P.append(np.full(len(f), i)); n += len(v); K.append(np.arange(len(f)) >= len(f) - c[p])
    K = np.concatenate(K); V, F, P = np.concatenate(V), np.concatenate(F), np.concatenate(P); out = {}
    for name, c, size, dirs in ZONES:
        q = [shoot(V, F, c, size, *d, cap=K) for d in dirs]; mm = [b.sum() * k for _, b, _, k in q]; op = [c_.sum() * k for _, _, c_, k in q]; out[name] = dict(seen_from_behind_mm2_average=round(float(np.mean(mm)), 1), worst=round(float(max(mm)), 1), opens_a_hole_mm2_average=round(float(np.mean(op)), 1), opens_worst=round(float(max(op)), 1))
    head = F[P <= 1]
    for az in (-90, -75, -60, 60, 75, 90):
        h, _, _, k = shoot(V, head, (.02, -.45, 1.95), .70, az, 0, 1400); l, m = nd.label(~h); edge = np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]); inside = ~h & ~np.isin(l, edge); out.setdefault('daylight_through_head_mm2', {})[az] = round(float(inside.sum() * k), 1)
    return out


if __name__ == '__main__':
    r = {k: measure(p) for k, p in zip(('R3', 'R4'), sys.argv[1:3])}; json.dump(r, open(os.path.join(S.ROOT, 'analysis', 'check_holes.json'), 'w'), indent=1); print(json.dumps(r, indent=1))

"""how much of the open mouth the teeth cover, seen by the three close-up cameras.   python cover.py OUTER.npz BARE.npz SCULPT.npz ...     (needs embreex)
OUTER: the sculpt with only the outer row; BARE: the same mouth without teeth (from purple_monster_v5_teeth/src/check_gum.py). The opening: every point of the picture that shows the inside of the toothless mouth, or a tooth"""
import sys, math, numpy as np
from embreex import rtcore_scene as R; from embreex.mesh_construction import TriangleMesh; from scipy.spatial import cKDTree as KD
N = 520; TORCH = np.array((-1.35, -4.5, 1.8)); C = np.array((.037, -.45, 1.93)); VIEWS = dict(front=(0, -4), left=(38, 0), right=(-38, 0))          # the cameras of purple_monster_v5_teeth/src/look_teeth.py


def load(p):
    z = np.load(p); v = z['v']; f = z['f']; k = (v[:, 2] > 1.6) & (v[:, 1] < .1); f = f[k[f].any(1)]; s = R.EmbreeScene(); TriangleMesh(s, v[f].astype(np.float32)); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; n = np.cross(b - a, c - a)
    return s, f, n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12), z['zone'] if 'zone' in z else np.zeros(len(v), int)


def rays(az, el):
    a, e = math.radians(az), math.radians(el); d = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); r = np.cross(-d, (0, 0, 1.)); r /= np.linalg.norm(r); u = np.cross(r, -d); t = (np.arange(N) + .5) / N - .5; X, Y = np.meshgrid(t, -t); D = (-d + (X[..., None] * r + Y[..., None] * u) * 36 / 60).reshape(-1, 3)
    return C + d * .27 * 60 / 36, D / np.linalg.norm(D, axis=1)[:, None]


def shoot(m, o, D):
    s, f, n, zone = m; r = s.run(np.tile(o, (len(D), 1)).astype(np.float32), D.astype(np.float32), query='INTERSECT', output=True); i = r['primID']; h = i >= 0; P = o + D * np.where(h, r['tfar'], 9)[:, None]; L = TORCH - P; L /= np.linalg.norm(L, axis=1)[:, None]
    q = s.run((P + n[i] * .0008 + L * .0006).astype(np.float32), L.astype(np.float32), query='INTERSECT', output=True); return h, P, h & (q['primID'] < 0) & ((n[i] * L).sum(1) > 0), h & (zone[f[i]] == 4).any(1)


if __name__ == '__main__':
    z = np.load(sys.argv[1]); outer = KD(z['v'][z['zone'] == 4]); bare = load(sys.argv[2]); W = {k: rays(*q) for k, q in VIEWS.items()}; M = {}
    for k, (o, D) in W.items(): h, P, _, _ = shoot(bare, o, D); M[k] = h & (P[:, 1] > -.445) & (np.abs(P[:, 0] - .045) < .075) & (P[:, 2] > 1.83) & (P[:, 2] < 2.045)
    for p in sys.argv[3:]:
        m = load(p); out = []
        for k, (o, D) in W.items():
            h, P, lit, t = shoot(m, o, D); back = t.copy(); back[t] = outer.query(P[t], distance_upper_bound=.0009)[0] > .0009; A = M[k] | t; n = A.sum() / 100
            out.append(f'{k}: teeth {t.sum() / n:.0f} % (back rows {back.sum() / n:.0f}), torchlit flesh {(A & ~t & lit).sum() / n:.0f}, black {(A & ~t & ~lit).sum() / n:.0f}')
        print(p, ' | '.join(out), flush=True)

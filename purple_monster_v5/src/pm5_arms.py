"""The approved refined body with a little more mass in the upper arms (and nothing else touched).

    python pm5_arms.py          s_x_refine -> s_x_arms: the same points, tears, plates and colours

Only points between shoulder and elbow move, straight outwards from the middle line of the arm. All other points keep share 0 and stay exactly where they are: head, torso, hips, legs, the shoulder's outline, the elbow, forearm and pincers.
GOAL says how thick the arm should be, in cm2 square to the arm, at so many cm below the top of the shoulder; the tool finds the shift that gives it. The mass sits in front (biceps) and behind (triceps), at different heights and different on the two arms.
"""
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import pm5_refine_base as R
from pm5_shape import step
bell = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
ARM = {1: (-1, (-.45, .0, 2.0)), 2: (1, (.45, .0, 2.0))}
# cm below the shoulder: wished growth in cm2
GOAL = {1: ((9, 0), (12, 10), (16, 46), (20, 100), (24, 136), (28, 150), (32, 142), (36, 120), (40, 88), (44, 60), (48, 32), (51, 12), (54, 0)),
        2: ((11, 0), (14, 5), (18, 18), (22, 38), (26, 62), (30, 76), (34, 79), (38, 74), (42, 66), (46, 54), (50, 34), (53, 14), (56, 0))}


def cut(v, f, p, d, r=.22):
    """area (cm2) and middle of the section through p square to d"""
    t = f[np.linalg.norm(v[f[:, 0]] - p, axis=1) < r]; P = v[t]; h = (P - p) @ d; k = (h.min(1) < 0) & (h.max(1) >= 0); P, h = P[k], h[k]; s = h >= 0; a = np.cross(d, [0, 1., 0]); a /= np.linalg.norm(a); b = np.cross(d, a); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); lone = np.where((s.sum(1) == 1)[:, None], s, ~s).argmax(1); i = np.arange(len(P))
    def g(e): j = (lone + e) % 3; return P[i, lone] + (P[i, j] - P[i, lone]) * (h[i, lone] / (h[i, lone] - h[i, j]))[:, None] - p
    x, y = g(1), g(2); s = np.sign(((y - x) * np.cross(d, n)).sum(1)); X, Y = np.c_[x @ a, x @ b], np.c_[y @ a, y @ b]; c = s * (X[:, 0] * Y[:, 1] - X[:, 1] * Y[:, 0]); A = c.sum() / 2; m = ((X + Y) * c[:, None]).sum(0) / (6 * A); return A * 1e4, p + m[0] * a + m[1] * b


class Arm:
    """one arm with its middle line, walked from the shoulder down"""
    def __init__(s, v, f, part, i):
        s.i, (s.sd, p) = i, ARM[i]; s.f = f[(part[f] == i).all(1)]; d = np.array([0, -.1, -1.]); d /= np.linalg.norm(d); p = np.array(p); C, D = [], []
        for n in range(48):
            A, c = cut(v, s.f, p, d); C.append(c); D.append(d.copy())
            if len(C) > 3: e = C[-1] - C[-4]; d = .75 * d + .25 * e / np.linalg.norm(e); d /= np.linalg.norm(d)
            p = c + d * .02
        C = np.array(C); u = np.arange(len(C)); K = np.exp(-.5 * ((u[:, None] - u) / 1.6) ** 2); s.c = (K / K.sum(1)[:, None]) @ C; s.d = np.gradient(s.c, axis=0); s.d /= np.linalg.norm(s.d, axis=1)[:, None]; s.t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.c, axis=0), axis=1))] * 100
    def areas(s, v): return np.array([cut(v, s.f, c, d)[0] for c, d in zip(s.c, s.d)])
    def place(s, x):
        """place along the arm (cm), direction out of it, and how far that points to the front and to the outside (-1 to 1)"""
        t = np.linspace(0, s.t[-1], 900); c = np.stack([np.interp(t, s.t, s.c[:, k]) for k in range(3)], 1); d = np.stack([np.interp(t, s.t, s.d[:, k]) for k in range(3)], 1); j = cKDTree(c).query(x, workers=4)[1]; r = x - c[j]; r -= (r * d[j]).sum(1)[:, None] * d[j]; r /= np.linalg.norm(r, axis=1)[:, None] + 1e-9; o = np.array([s.sd, 0, 0]) - d[j] * (d[j] @ np.array([s.sd, 0, 0]))[:, None]; o /= np.linalg.norm(o, axis=1)[:, None]; e = np.cross(d[j], o) * s.sd; e *= np.sign((e @ np.array([0, -1., 0])).mean()); return t[j], r, (r * e).sum(1), (r * o).sum(1)


def spread(i, t, front, out):
    """where round the arm the mass goes: front and back more than the sides, little towards the ribs; the two arms differ"""
    a, b, w = ((31, 24, 9.5) if i == 1 else (33, 27, 10.5)); g = .62 + .62 * bell(t, a, w) * step(front - .25 * out, -.1, .95) + .60 * bell(t, b, w + 1.5) * step(-front + .30 * out, -.1, .95) + .16 * step(out, .2, 1)
    return g * (1 - .45 * step(-out, .35, 1) * bell(t, 12, 12))


def build():
    b = R.base(); f, part, free = b['f'], b['part'], b['free']; o = dict(np.load(f'{R.W}/s_x_refine.npz')); v = o['v'].astype(float); new = v.copy(); trunk = cKDTree(v[part == 0]); log = {}
    for i in (1, 2):
        A = Arm(v, f, part, i); k = np.flatnonzero((part == i) & (free > 0)); t, r, fr, out = A.place(v[k]); G = np.array(GOAL[i], float); goal = PchipInterpolator(G[:, 0], G[:, 1]); want = np.where((A.t > G[0, 0]) & (A.t < G[-1, 0]), goal(np.clip(A.t, G[0, 0], G[-1, 0])), 0); a0 = A.areas(v); near = trunk.query(v[k], workers=4, distance_upper_bound=.05)[0]; sh = spread(i, t, fr, out) * step(np.minimum(near, .05), .004, .045); inside = (t > G[0, 0]) & (t < G[-1, 0]); h = want / (2 * np.sqrt(np.pi * np.maximum(a0, 1))) * .01
        for n in range(5):
            m = np.where(inside, np.interp(t, A.t, h), 0) * sh; new[k] = v[k] + m[:, None] * r; got = A.areas(new) - a0; q = np.where(want > 2, np.clip(want / np.maximum(got, 1), .5, 2), 1); h = h * np.convolve(np.pad(q, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid')
        m = np.where(inside, np.interp(t, A.t, h), 0) * sh; new[k] = v[k] + m[:, None] * r; log[i] = (A, a0, A.areas(new), want)
    x = new.astype(np.float32); still = np.abs(new - v).max(1) < 1e-7; x[still] = o['v'][still]; n = R.normals(x.astype(float), f).astype(np.float32); edge = np.zeros(len(x), bool); edge[f[(~still)[f].any(1)]] = True; n[~edge] = o['n'][~edge]; o.update(v=x, n=n); np.savez(f'{R.W}/s_x_arms.npz', **o); return log, ~still


if __name__ == '__main__':
    log, moved = build()
    for i, (A, a, b, w) in log.items(): print({1: 'right', 2: 'left'}[i], 'cm below the shoulder: before > after (cm2)\n ', '  '.join(f'{t:.0f}: {p:.0f}>{q:.0f}' for t, p, q in list(zip(A.t, a, b))[4:33:2]))
    print(f'points moved {moved.sum():,} of {len(moved):,}')

"""ASTRA R08, third round: teeth (same places, lengths, bends), rods (same places, directions, lengths, thickness), the sinews that still span his wounds, the spine in the rent of his back.
    python f_parts.py -> work/teeth.npz, rods.npz, sinew.npz, spine.npz"""
import os, pickle, sys, time
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path[:0] = [HERE, f'{REPO}/experimental_02/src']; sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import head as HD  # noqa: E402
W = f'{ROOT}/work/'; save = lambda n, b, **k: (lambda V, Q, A: (np.savez(f'{W}{n}.npz', V=V, Q=Q, **A, **k), print(n, len(V), len(Q))))(*b.get())


def teeth(I):
    """the original's own tooth sections, turned into worn, grooved, cracked ivory; roots, tips and lengths stay where they are"""
    B = R.Bag(); rg = np.random.default_rng(12); dev = []
    for k, s in enumerate(I['teeth']):
        V, n = s['V'], s['sides']; G = V[:9 * n].reshape(9, n, 3); tip = V[9 * n]; c = G.mean(1); c = np.concatenate([c, tip[None]]); rel = np.concatenate([G, np.repeat(tip[None, None], n, 1)]) - c[:, None]; t0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t0 /= t0[-1]; m, sd = 84, 40; t = 1 - (1 - np.linspace(0, 1, m)) ** 1.25; from scipy.interpolate import PchipInterpolator as PI
        C = PI(t0, c)(t); Rr = PI(t0, rel)(t); a = np.arange(sd) / sd * n; i = a.astype(int); f = (a - i)[None, :, None]; lin = Rr[:, i] * (1 - f) + Rr[:, (i + 1) % n] * f; rad = np.linalg.norm(lin, axis=2, keepdims=True); mean = np.linalg.norm(Rr, axis=2).mean(1)[:, None, None]; dr = lin / np.maximum(rad, 1e-9); r = (.50 * rad + .50 * mean * (np.linalg.norm(lin, axis=2) / np.maximum(np.linalg.norm(lin, axis=2).mean(1, keepdims=True), 1e-9))[..., None] ** .5)
        A, T = np.meshgrid(np.arange(sd) * 2 * np.pi / sd, t); ph = rg.uniform(0, 6.28, 4); w = R.noise(np.stack([np.cos(A) * 1.4 + k * 3.1, np.sin(A) * 1.4, T * 5], -1), 1, 501); fl = np.abs(np.sin(A * rg.integers(4, 7) / 1.0 + ph[0] + .8 * w)) ** .5; q = np.stack([np.cos(A) + k * 7.7, np.sin(A), T * s['L'] / s['r'] * .42], -1); g = R.fbm(q, (3.2, 3.2, .8), 3, 502); chip = R.step(.42, .62, R.noise(q, (1.5, 1.5, 2.1), 503)) * R.step(.12, .3, T); crack = np.exp(-(np.abs(R.noise(q, (2.1, 2.1, .30), 504)) / .035) ** 2) * R.step(.15, .6, R.noise(q, .8, 505) + .5); rings = .5 + .5 * np.sin(T * s['L'] * 420 + 2 * w); env = R.step(1.0, .86, T)
        d = r[..., 0] * (1 + env * (-.10 * (1 - fl) * (1 - .55 * T) + .035 * g - .16 * chip * (.6 + .4 * w) - .07 * crack - .010 * rings * (1 - T))); P = C[:, None] + dr * d[..., None]; P[-1] = C[-1]; idx = np.arange(m - 1)[:, None] * sd; j = np.arange(sd)[None]; j1 = (j + 1) % sd; Q = np.stack([idx + j, idx + j1, idx + sd + j1, idx + sd + j], -1).reshape(-1, 4); P = P.reshape(-1, 3); e = np.linalg.norm(P - (C[:, None] + lin).reshape(-1, 3), axis=1); dev.append(e.max()); B.add(P, Q, t=T.ravel(), tone=rg.random(), crack=np.maximum(crack, .0).ravel(), chip=chip.ravel(), groove=(1 - fl).ravel())
    save('teeth', B); print('teeth', len(I['teeth']), 'surface at most', round(max(dev) * 1000, 1), 'mm from the original facets')


def rods(I):
    """corroded reinforcing bar and two pieces of pipe: the same bars, now with ribs, eaten necks, scale and torn ends"""
    import a_rods; B = R.Bag(); rg = np.random.default_rng(4); L0 = I['rods']; new = np.concatenate([a_rods.tris(z['V'], z['Q']) for z in (np.load(f'{W}skin_{k}.npz') for k in ('body', 'head'))]); ex = np.maximum(a_rods.visible(a_rods.original(), L0) - a_rods.visible(new, L0), 0) + .014; print('rods pushed out by mm', (ex * 1000).round().astype(int))          # the plates are thicker now: every bar keeps the free length it had
    for k, q in enumerate(L0):
        d, L, r = R.unit(q['dir']), q['L'] + ex[k], q['r']; m = int((L + .09) / .0026); s = np.linspace(-.09, L, m); h = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); bx = R.unit(np.cross(d, h)); by = np.cross(d, bx); an = rg.uniform(0, 6.28); bend = .035 * L * np.clip(s / L, 0, 1) ** 2; P = q['base'] + np.outer(s, d) + np.outer(bend, bx * np.cos(an) + by * np.sin(an)); sd = 56; pipe = k in (5, 8); f = np.clip(s / L, 0, 1); seed = 600 + 7 * k; pit = rg.uniform(.012, .015)
        A, S = np.meshgrid(np.arange(sd) * 2 * np.pi / sd, s); p3 = np.stack([np.cos(A) * r + k, np.sin(A) * r, S], -1); g = R.fbm(p3, 34, 3, seed); fine = R.noise(p3, 130, seed + 1); hel = np.abs(np.sin(np.pi * S / pit + np.where(np.sin(A) > 0, 1, -1) * A * .8)); rib = R.step(.80, .93, hel) * R.step(.12, .3, np.abs(np.sin(A))); lon = R.step(.965, .985, np.abs(np.cos(A))); worn = R.step(-.25, .35, R.fbm(p3, 13, 2, seed + 2)); rr = r * (.96 + .13 * np.maximum(rib, lon) * worn * (not pipe) + .10 * g + .035 * fine) + .10 * r * pipe; neck = np.exp(-((f[:, None] - rg.uniform(.45, .75)) / .07) ** 2) * R.step(-.2, .6, R.noise(p3, 22, seed + 3)); rr *= 1 - .24 * neck; scab = R.step(.32, .6, R.noise(p3, 25, seed + 4)); rr += .0035 * scab
        ragged = (.010 + .012 * R.noise(p3[-1:], 45, seed + 5))[0]; cut = np.clip((S - (L - ragged[None])) / .004, 0, 1); T, X, Y = R.frames(P, bx); V = P[:, None] + (X[:, None] * np.cos(A)[..., None] + Y[:, None] * np.sin(A)[..., None]) * rr[..., None]; V = V - cut[..., None] * ((S - (L - ragged[None]))[..., None] * d); idx = np.arange(m - 1)[:, None] * sd; j = np.arange(sd)[None]; j1 = (j + 1) % sd; Q = [np.stack([idx + j, idx + j1, idx + sd + j1, idx + sd + j], -1).reshape(-1, 4)]; n = m * sd; V = [V.reshape(-1, 3)]; ed = [np.maximum(rib * worn, cut * .8).ravel() * (not pipe) + (cut * .8).ravel() * pipe]; dk = [neck.ravel()]; sv = [S.ravel()]
        e = V[0][-sd:]; c = e.mean(0)
        for w, dz in ([(.80, -.002), (.45, .003), (.12, .001)] if not pipe else [(.74, -.001), (.70, -.03), (.66, -.09), (.02, -.092)]): x = c + (e - c) * w + d * dz * (1 if pipe else 1 + .8 * R.noise(e, 60, seed + 6)[:, None]) + (0 if pipe else d * .004 * R.noise(e, 110, seed + 7)[:, None]); V.append(x); Q.append(np.stack([n - sd + j[0], n - sd + j1[0], n + j1[0], n + j[0]], 1)); n += sd; ed.append(np.full(sd, .7 if dz > -.02 else 0)); dk.append(np.full(sd, 0 if dz > -.02 else 1.)); sv.append(np.full(sd, L))
        V = np.concatenate(V); B.add(V, np.concatenate(Q), edge=np.concatenate(ed), dark=np.concatenate(dk), along=np.concatenate(sv), tone=rg.random(), scab=np.r_[scab.ravel(), np.zeros(len(V) - m * sd)])
    save('rods', B)


class Surf:
    def __init__(s, name): z = np.load(f'{W}skin_{name}.npz'); s.V, s.N, s.rim, s.fl, s.deep = z['V'], z['N'], z['rim'], z['flesh'], z['deep']; s.U = cKDTree(s.V); s.base = lambda P: s.U.query(P, workers=-1)[1]


HOLD = {}


def hold(P, both=True):
    """ties the end(s) of a sinew or cable into the nearest skin or gum, so nothing hangs in the air"""
    P = np.array(P, float); V, N, T = HOLD['V'], HOLD['N'], HOLD['T']
    for e, d in ((0, 1), (-1, -1))[:2 if both else 1]:
        g, i = T.query(P[e])
        if g > .004: q = V[i] - N[i] * .0105; P[e + d] = P[e + d] + (q - P[e]) * .45; P[e] = q
    return P


def strand(B, P, r, rg, sides=9, step=.004, fibre=.18, **a):
    """a sinew: drawn thin in the middle, flared where it holds on, ridged along its length"""
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = max(8, int(L / step)); P = R.spline(P, n); t = np.linspace(0, 1, n); sd = rg.integers(0, 40); w = R.noise(np.stack([t * L * 26, np.full(n, sd * 3.3), np.zeros(n)], 1), 1, 700 + sd); rr = r * (.62 + .55 * np.abs(2 * t - 1) ** 2.2 + .22 * w); ph = rg.uniform(0, 6.28); k = rg.integers(3, 6); tw = rg.uniform(-9, 9)
    V, Q, tt, aa = R.sweep(P, rr, sides, (.3, .2, 1), lambda T, A: 1 + fibre * np.abs(np.sin(k * .5 * (A + ph) + tw * T * L * 3)) - .1); B.add(V, Q, tone=rg.random(), t=tt, **a); return P


def spine(I, S, B):
    """eight corroded vertebrae, no two alike, half sunk in the muscle of the rent in his back"""
    out = R.Bag(); rg = np.random.default_rng(88); ax, bk = I['ax'], I['bk']; X = np.array([1., 0, 0]); w = I['rent']; t_ = np.linspace(-.84, .82, 8) * w['L']; q_ = w['c'] + np.outer(t_, w['a']) + np.outer(.012 * np.sin(np.arange(len(t_)) * 2.3), np.cross(w['n'], w['a'])) - .030 * w['n']; C = S.V[S.base(q_)] * .55 + q_ * .45; ends = []
    for i, c in enumerate(C):
        T_ = .5 * np.linalg.norm(C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]) * (1 if 0 < i < len(C) - 1 else 2); n = R.unit(bk + .10 * rg.normal(0, 1, 3)); T = R.unit((C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)])); u = R.unit(np.cross(T, n) + rg.normal(0, .13, 3)); n = np.cross(u, T); n = n if n @ bk > 0 else -n; T = np.cross(n, u); T = T if T @ ax > 0 else -T; k = rg.uniform(1.02, 1.26); M = np.array([u, T, n]); G = R.Grid(np.full(3, -.17), np.full(3, .17), .0040, .05); P = G.pts(G.box(np.full(3, -1), np.full(3, 1))) / k; tl = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); f = R.fbm(P + i * 3.3, 26, 3, 820) * .0050 + .004 * np.abs(R.noise(P + i, 60, 821))
        el = lambda c_, r_: (np.linalg.norm((P - np.float32(c_)) / np.float32(r_), axis=-1) - 1) * min(r_); st = T_ / k; G.D = R.smin(el((0, 0, -.020), (.044, .56 * st, .036)), np.minimum(el((0, -.34 * st, -.022), (.048, .16 * st, .038)), el((0, .34 * st, -.022), (.048, .16 * st, .038))), .010)          # a waisted body with two worn rims
        h_ = rg.uniform(.030, .050); an_ = -rg.uniform(.65, 1.05); G.D = R.smin(G.D, R.obox(P, (.005 * rg.normal(), -.30 * st, .012), np.array([[1, 0, 0], [0, np.cos(an_), -np.sin(an_)], [0, np.sin(an_), np.cos(an_)]]), (.0075 + .003 * rg.random(), .016 + .006 * rg.random(), h_), .003), .010)          # a flat, broken blade that lies over the next one
        for sd in (-1, 1): q_ = rg.uniform(-.35, .25) * st; G.D = R.smin(G.D, R.capsule(P, (sd * .026, 0, -.014), (sd * rg.uniform(.058, .082), q_, -.006 + .010 * rg.normal()), .013, .0075), .010)
        G.D = np.minimum(G.D, R.capsule(P, (0, -.060, -.032), (0, .060, -.032), .017)); G.D = ((G.D + f) * k).astype(np.float32); V, Q = R.nets(G.D, G.lo, .0040); V, Q, _ = R.largest(V, Q); out.add(c + n * .004 + V @ M, Q, tone=rg.random()); ends.append((c, u, n, T, k))
    for i, (c, u, n, T, k) in enumerate(ends):
        for sd in (-1, 1): a = c + u * sd * .060 * k - n * .010; b = c + u * sd * rg.uniform(.082, .10) + T * rg.uniform(-.03, .03); j = S.U.query(b)[1]; b = S.V[j] - S.N[j] * .012; strand(B, np.linspace(a, b, 5) + rg.normal(0, .003, (5, 3)), rg.uniform(.004, .008), rg, wet=rg.random())
        if i: q = ends[i - 1]; [strand(B, np.linspace(c + u * s * .030 - n * .004, q[0] + q[1] * s * .030 - q[2] * .004, 5) + n * .004 * np.sin(np.linspace(0, np.pi, 5))[:, None], rg.uniform(.005, .009), rg, wet=rg.random()) for s in (-1, 1)]
    save('spine', out)


def wound_sinews(I, S, B, name):
    """what still spans a wound: a few stretched bands from torn edge to torn edge, some of them snapped"""
    rg = np.random.default_rng(31 if name == 'body' else 32); k = 1. if name == 'body' else .62; E = np.flatnonzero((S.rim > .0015) & (S.rim < .007 * k + .002)); T = cKDTree(S.V[E])
    for w in [w for w in I['wounds'] if (w['part'] in I['headparts']) == (name == 'head')] + ([I['rent']] if name == 'body' else []):
        if not w['strands'] and w['part'].startswith('arm'): continue
        i = np.array(T.query_ball_point(w['c'], 1.25 * max(w['L'], w['W'])))
        if len(i) < 40: continue
        i = E[i]; d = S.V[i] - w['c']; ok = S.N[i] @ w['n'] > .2; i, d = i[ok], d[ok]; b = np.cross(w['n'], w['a']); x, y = d @ w['a'] / w['L'], d @ b / w['W']; n = int(np.clip(1 + 260 * w['L'] * w['W'], 1, 7)) + (rg.random() < .5); done = 0
        for _ in range(60):
            if done >= n: break
            p = rg.integers(len(i)); along = rg.random() < .72; far = np.flatnonzero((np.abs(x + x[p]) < .45) & (np.abs(y - y[p]) < .55) if along else (np.abs(y + y[p]) < .45) & (np.abs(x - x[p]) < .6))
            if not len(far) or (abs(x[p]) < .35 if along else abs(y[p]) < .45): continue
            q = i[rg.choice(far)]; p = i[p]; a_, b_ = S.V[p] - S.N[p] * .011 * k, S.V[q] - S.N[q] * .011 * k; L = np.linalg.norm(b_ - a_)
            if L < .05 * k: continue
            t = np.linspace(0, 1, 9)[:, None]; P = a_ + (b_ - a_) * t - w['n'] * (.006 + .07 * L) * 4 * t * (1 - t) + rg.normal(0, .05 * L, 3) * np.sin(np.pi * t) * (1 - np.abs(w['n'])); r = k * rg.uniform(.0035, .0085); done += 1
            if rg.random() < .22:                                # snapped and sprung back
                for Pp, e in ((P[:4], 1), (P[::-1][:3], -1)): Pp = Pp.copy(); Pp[-1] += w['n'] * rg.uniform(.004, .016) + np.array([0, 0, -.016]); strand(B, hold(Pp, False), r, rg, wet=rg.random())
            else:
                strand(B, hold(P), r, rg, wet=rg.random(), fibre=.30)
                for _ in range(rg.integers(0, 3)): o = rg.normal(0, r * 1.3, 3); strand(B, hold(P + o * np.sin(np.pi * t) + o * .5), r * rg.uniform(.25, .5), rg, 7, wet=rg.random())


def hangings(I, S, B):
    """torn ends: out of the two hollow arms and under the waist"""
    rg = np.random.default_rng(77); J = I['joints']; X = np.array([1., 0, 0])
    for e, f, dp, n, sx, sy in ((J['hand_R'], J['forearm_R'], .30, 9, .10, .15), (J['hand_L'], J['forearm_L'], .13, 6, .075, .11)):
        T = R.unit(e - f); u = R.unit(X - (X @ T) * T); v = np.cross(T, u)
        for i in range(n): a = rg.uniform(0, 6.28); q = rg.uniform(.25, .9) ** .5; o = (u * np.cos(a) * sx + v * np.sin(a) * sy) * q; l = rg.uniform(.35, .9) * dp; P = np.array([e - T * dp + o * .8, e - T * dp * .7 + o, e - T * (dp - l) + o * .9 + rg.normal(0, .010, 3), e - T * (dp - l) + o * .8 + T * .02 + np.array([0, 0, -.018]) + rg.normal(0, .010, 3)]); P[:, 2] = np.maximum(P[:, 2], .02); strand(B, hold(P, False), rg.uniform(.005, .011), rg, wet=rg.random())


def jaw_sinews(I, B):
    """the torn left cheek and the right mouth corner: the original's straps on their own paths, drawn tight, with finer fibres; strands of slime across the corners"""
    from f_form import original
    m = original(); gum = m.bucket('head_gums', 'gum', smooth=True); rg = np.random.default_rng(9); cs = [c for c in HD.CORDS if c['bucket'] is gum and len(c['P']) == 16]; print('cheek straps', len(cs))
    for c in cs:
        P, r = c['P'], c['R'].mean(); strand(B, hold(P[::2]), r * .74, rg, 12, wet=1., fibre=.26)
        for _ in range(4 if r > .012 else 1): o = rg.normal(0, r * .9, 3); i = rg.integers(0, 4); q = P[i:16 - rg.integers(0, 4)][::3]; strand(B, hold(q + o * np.linspace(-.2, 1, len(q))[:, None]), rg.uniform(.0025, .0055), rg, 7, wet=1.)
    for i in range(16):
        sd = 1 if i % 2 else -1; b0 = rg.uniform(.36, .47); a = HD.Hw(sd * rg.uniform(.13, .235), b0, .015); b = HD.Hw(sd * rg.uniform(.16, .235), b0 - .01 + .02 * rg.random(), rg.uniform(-.42, -.16)); t = np.linspace(0, 1, 7)[:, None]; strand(B, hold(a + (b - a) * t + rg.normal(0, .010, 3) * np.sin(np.pi * t)), rg.uniform(.0022, .0060), rg, 7, wet=1.)


if __name__ == '__main__':
    t0 = time.time(); I = pickle.load(open(W + 'info.pkl', 'rb')); teeth(I); rods(I); B = R.Bag(); Sb, Sh = Surf('body'), Surf('head'); G = np.load(W + 'gums.npz'); HOLD.update(V=np.concatenate([Sb.V, Sh.V, G['V']]), N=np.concatenate([Sb.N, Sh.N, R.normals(G['V'], G['Q'])])); HOLD['T'] = cKDTree(HOLD['V']); wound_sinews(I, Sb, B, 'body'); wound_sinews(I, Sh, B, 'head'); spine(I, Sb, B); hangings(I, Sb, B); jaw_sinews(I, B); save('sinew', B); print(round(time.time() - t0, 1), 's')

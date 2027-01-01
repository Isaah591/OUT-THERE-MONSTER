"""ASTRA R08, refinement: teeth (same places, lengths, bends), rods (same places, directions, lengths, thickness), sinews and cables, torn sheet edges.
    python r_parts.py -> work/teeth.npz, rods.npz, sinew.npz, cable.npz, shards.npz"""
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
    def __init__(s, name): z = np.load(f'{W}skin_{name}.npz'); s.V, s.N, s.H, s.B, s.wd, s.fl = z['V'], z['N'], z['H'], z['base'], z['wound'], z['flesh']; s.dp = z['dpw']; s.T = cKDTree(s.B); s.U = cKDTree(s.V)

    def base(s, P): return s.T.query(P, workers=-1)[1]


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
    """eight corroded iron vertebrae, no two alike, breaking through the split in his back"""
    out = R.Bag(); rg = np.random.default_rng(88); ax, bk = I['ax'], I['bk']; X = np.array([1., 0, 0]); C = I['spine']; ends = []
    for i, c in enumerate(C):
        n = R.unit(S.N[S.base(c)] * .3 + bk); T = R.unit((C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)])); u = R.unit(np.cross(T, n) + rg.normal(0, .13, 3)); n = np.cross(u, T); n = n if n @ bk > 0 else -n; T = np.cross(n, u); T = T if T @ ax > 0 else -T; k = rg.uniform(1.32, 1.70); M = np.array([u, T, n]); G = R.Grid(np.full(3, -.17), np.full(3, .17), .0040, .05); P = G.pts(G.box(np.full(3, -1), np.full(3, 1))) / k; tl = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); f = R.fbm(P + i * 3.3, 26, 3, 820) * .0050 + .004 * np.abs(R.noise(P + i, 60, 821))
        G.D = R.obox(P, (0, 0, -.022), np.eye(3), (.036, .027, .034), .006); G.D = R.smin(G.D, R.obox(P, (.004 * rg.normal(), -.016, .022), tl(-rg.uniform(.35, .75)), (.0115 + .003 * rg.random(), .017, .036 + .012 * rg.random()), .004), .006)
        for sd in (-1, 1): a = sd * rg.uniform(.05, .45); Rz = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); G.D = R.smin(G.D, R.obox(P, (sd * .044, .006 * rg.normal(), -.022), Rz, (.026 + .008 * rg.random(), .011, .012), .004), .006)
        G.D = np.minimum(G.D, R.capsule(P, (0, -.060, -.032), (0, .060, -.032), .017)); G.D = ((G.D + f) * k).astype(np.float32); V, Q = R.nets(G.D, G.lo, .0040); V, Q, _ = R.largest(V, Q); out.add(c + n * .016 + V @ M, Q, tone=rg.random()); ends.append((c, u, n, T, k))
    for i, (c, u, n, T, k) in enumerate(ends):
        for sd in (-1, 1): a = c + u * sd * .060 * k - n * .010; b = c + u * sd * rg.uniform(.082, .10) + T * rg.uniform(-.03, .03); j = S.U.query(b)[1]; b = S.V[j] - S.N[j] * .012; strand(B, np.linspace(a, b, 5) + rg.normal(0, .003, (5, 3)), rg.uniform(.004, .008), rg, wet=rg.random())
        if i: q = ends[i - 1]; [strand(B, np.linspace(c + u * s * .030 - n * .004, q[0] + q[1] * s * .030 - q[2] * .004, 5) + n * .004 * np.sin(np.linspace(0, np.pi, 5))[:, None], rg.uniform(.005, .009), rg, wet=rg.random()) for s in (-1, 1)]
    # the pivots: a washer and a worn, six-sided bolt head on the outside of every knee and ankle
    J = I['joints']
    for sd, x in (('R', -1), ('L', 1)):
        for jt, up, r in (('knee_', (0, 0, -.045), .040), ('ankle_', (0, 0, -.055), .031)):
            q = J[jt + sd] + np.array(up) + X * x * .30; k = S.U.query(q)[1]; m = np.flatnonzero((np.linalg.norm(S.V - (S.V[k]), axis=1) < .05)); n = R.unit(S.N[m].mean(0)); n = R.unit(n + .6 * X * x); u = R.unit(np.cross(n, (.1, .2, 1))); M = np.array([u, np.cross(n, u), n]); G = R.Grid((-.07, -.07, -.05), (.07, .07, .05), .0030, .05); P = G.pts(G.box(np.full(3, -1), np.full(3, 1))); rho = np.hypot(P[..., 0], P[..., 1]); an = np.arctan2(P[..., 1], P[..., 0]); a6 = (an + rg.uniform(0, 1)) % (np.pi / 3) - np.pi / 6; f = .0016 * R.fbm(P + ord(sd) % 7 + r * 90, 60, 2, 840) + .0022 * R.step(.2, .7, R.noise(P + r * 50, 45, 841)); w = np.maximum(rho - r * (1 - .10 * R.step(.2, .6, R.noise(P + r * 9, 24, 842))), np.abs(P[..., 2] + .012) - .018); h = np.maximum(rho * np.cos(a6) - r * .56, np.abs(P[..., 2]) - .0195 + .003 * R.noise(P, 30, 843)); G.D = (R.smin(w, h, .003) + f).astype(np.float32); V, Q = R.nets(G.D, G.lo, .0030); V, Q, _ = R.largest(V, Q); out.add(S.V[m].mean(0) + n * .004 + V @ M, Q, tone=rg.random())
    save('spine', out)


def wound_sinews(I, S, B, C, name):
    rg = np.random.default_rng(31 if name == 'body' else 32)
    for iw, w in enumerate([w for w in I['wounds'] if (w['part'] in I['headparts']) == (name == 'head')] + I['new_' + name]):
        if w['n'] @ np.array([0, 0, -1]) > .55 and w['L'] < .16 and w['part'].startswith('arm'): continue          # the arm ends are hollow
        if 'spine' in w: continue
        c, a, n = w['c'], w['a'], R.unit(w['n']); b = np.cross(n, a); L, Wd = w['L'] * 1.08, w['W']; k = max(3, int(Wd / .0125)); dp = min(.052, .6 * min(w['L'], Wd), S.dp[iw])
        def put(x, y, depth): P = c + np.outer(x, a) + np.outer(y, b); i = S.base(P); h = ((S.B[i] - P) @ n); return P + np.outer(h - depth, n)
        for j in range(k):
            y0 = (j + .5) / k * 2 - 1 + rg.normal(0, .10); lay = rg.random(); r = rg.uniform(.0045, .0105) * (1.25 if rg.random() < .25 else 1); span = L * np.sqrt(max(1 - .62 * y0 * y0, .12)); m = 9; x = np.linspace(-span, span, m) + rg.normal(0, .01); y = Wd * .86 * (y0 + .22 * rg.normal() * np.linspace(-1, 1, m) + .10 * np.sin(np.linspace(0, 3.1, m) * rg.uniform(.5, 1.5) + rg.uniform(0, 6))); e = np.abs(np.linspace(-1, 1, m)); de = (.30 + .45 * lay) * dp + .010 * e ** 3 - .003
            if rg.random() < .20 and k > 4:                                                                     # snapped: two ends that have sprung back
                for sg in (1, -1): q = 5; P = put(x[::sg][:q], y[::sg][:q], de[::sg][:q]); P[-1] = P[-2] + (P[-2] - P[-3]) * .4 + n * rg.uniform(.004, .022) + np.array([0, 0, -.014]); strand(B, hold(P, False), r * .8, rg, wet=rg.random())
            else: strand(B, hold(put(x, y, de)), r, rg, wet=rg.random())
            if rg.random() < .8: i = rg.integers(1, m - 3); y1 = np.clip(y[i + 2] + rg.normal(0, .8) * Wd / k, -.9 * Wd, .9 * Wd); strand(B, put(np.linspace(x[i], x[i + 2], 5), np.linspace(y[i], y1, 5), np.full(5, de[i])), .0026, rg, 6, wet=1.)     # thin cross fibres
        if name == 'body' and w['L'] > .12 and rg.random() < .8:                                                 # one corroded cable among the sinews
            y0 = rg.uniform(-.4, .4) * Wd; m = 9; cable(C, hold(put(np.linspace(-L, L, m), y0 + .012 * np.sin(np.linspace(0, 5, m)), .22 * dp + .016 * np.abs(np.linspace(-1, 1, m)) ** 3)), .0062, rg)


def cable(C, P, r, rg, frayed=False):
    """a steel cable of six twisted wires, rusted through in places"""
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = max(12, int(L / .0035)); P = R.spline(P, n); T, X, Y = R.frames(P, (.2, .3, 1)); s = np.linspace(0, L, n); tn = rg.random()
    for k in range(6):
        a = k * np.pi / 3 + s / r * .55; q = P + (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * r * .58
        if frayed: f = R.step(L - .07, L, s)[:, None] * rg.uniform(.4, 1.2); q = q + f * (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * .022 * rg.uniform(.3, 1.4)
        m = n if not frayed else n - rg.integers(0, 12); V, Q, t, _ = R.sweep(q[:m], np.full(m, r * .47), 7, (.1, 1, .2)); C.add(V, Q, tone=tn, t=t)


def hangings(I, S, B, C):
    """what holds him together: straps and cables at the shoulder of the long arm, under the torn waist, between skull and shoulders, out of the arm ends"""
    rg = np.random.default_rng(77); J = I['joints']; X = np.array([1., 0, 0]); near = lambda p, inn=.012: (lambda i: S.V[i] - S.N[i] * inn)(S.U.query(p)[1])
    def clear(P):                                               # no strap in front of a rod: the rods stay readable
        q = np.concatenate([P[:-1] + (P[1:] - P[:-1]) * f for f in np.linspace(0, 1, 6)])
        return min(np.linalg.norm((q - r['base'] - np.outer(np.clip((q - r['base']) @ R.unit(r['dir']), 0, r['L'] + .05), R.unit(r['dir']))) * (1, .25, 1), axis=1).min() for r in I['rods']) > .075
    def rope(a, b, sag, r, kind='s', wob=.012, out=None, **k):
        a, b = near(a), near(b)
        if np.linalg.norm(b - a) < .09: return
        t = np.linspace(0, 1, 9)[:, None]; P = a + (b - a) * t + np.array([0, 0, -1]) * sag * 4 * t * (1 - t) + rg.normal(0, wob, 3) * np.sin(np.pi * t) + rg.normal(0, wob * .6, 3) * np.sin(2 * np.pi * t)
        if out is not None:                                     # on the legs: a tendon runs free from end to end, never half buried in the plate
            for _ in range(20):
                i = S.U.query(P[2:-2])[1]; h = ((P[2:-2] - S.V[i]) * S.N[i]).sum(1)
                if h.min() > r * .10: break
                P[1:-1] += (out * .0025) * np.sin(np.pi * t[1:-1]) ** .7
            else: return
            if kind == 's' and clear(P):                        # a frayed bundle drawn tight, not one smooth cord
                sx = R.unit(np.cross(P[-1] - P[0], out))
                for _ in range(rg.integers(3, 6)): o = rg.normal(0, r * .75, 2); q = P + np.outer(np.sin(np.pi * t[:, 0] * rg.uniform(.7, 1.3) + rg.uniform(-.6, .6)), sx * o[0] + out * abs(o[1]) * .4) + np.outer(1 - 2 * t[:, 0], sx * rg.normal(0, r * .7)); strand(B, q, r * rg.uniform(.28, .55), rg, 7, wet=rg.uniform(0, .5), fibre=.3)
                return
        if clear(P): (strand(B, P, r, rg, wet=rg.random(), **k) if kind == 's' else cable(C, P, r, rg))
    for i in range(9):                                          # armpit of the long arm: overstretched straps
        u = np.clip(i / 8 + rg.normal(0, .05), 0, 1); a = np.array([-.40, -.60 + .10 * np.sin(i * 2.1), 2.10 - .42 * u ** 1.3]) + rg.normal(0, .02, 3); b = J['shoulder_R'] + (J['elbow_R'] - J['shoulder_R']) * (.10 + .50 * u) + np.array([.10, .03 * np.sin(i * 1.7), 0]); rope(a, b, .010 + .03 * rg.random(), rg.uniform(.006, .014), 's' if i not in (3, 6) else 'c') if i not in (3, 6) else rope(a, b, .03, .0068, 'c')
    for i in range(5): u = i / 4; a = np.array([.36, -.66 + .22 * u, 1.99 - .16 * u]); b = J['shoulder_L'] + (J['elbow_L'] - J['shoulder_L']) * (.25 + .4 * u) + np.array([-.09, .02, 0]); rope(a, b, .012, rg.uniform(.006, .011))
    for sd in 'RL':                                              # the open joints of the legs: hamstrings behind the knee, the tendon and a cable over the heel
        hp, kn, an = J['hip_' + sd], J['knee_' + sd], J['ankle_' + sd]; td = R.unit((J['toe_' + sd] - an) * (1, 1, 0)); sx = np.cross((0, 0, 1), td); up, dn = R.unit(hp - kn), R.unit(an - kn)
        for i, o in enumerate((-.075, -.025, .03, .08)): rope(kn + up * rg.uniform(.15, .20) - td * .16 + sx * o, kn + dn * rg.uniform(.10, .15) - td * .22 + sx * (o + rg.normal(0, .012)), -.006, rg.uniform(.007, .012), 's' if i != 2 else 'c', .005, out=-td)
        for i, o in enumerate((-.045, .0, .045)): rope(an - dn * rg.uniform(.10, .14) - td * .18 + sx * o, an + np.array([0, 0, -.06]) - td * .15 + sx * o * 1.1, -.004, rg.uniform(.008, .013) if i != 1 else .0068, 's' if i != 1 else 'c', .004, out=-td)
        for i, o in enumerate((-.06, .01, .07)): rope(hp + np.array([0, 0, -.03]) + td * .20 + sx * o, kn + up * rg.uniform(.17, .24) + td * .14 + sx * (o + rg.normal(0, .02)), -.01, rg.uniform(.005, .009), 's', .006, out=td + np.array([0, 0, .5]))
    for i in range(7): x = -.26 + .52 * i / 6; a = np.array([x, -.52 + .1 * rg.normal(), 1.25]); l = rg.uniform(.05, .17); P = near(a, .01) + np.outer(np.linspace(0, 1, 6), [rg.normal(0, .015), rg.normal(0, .015), -l]) + rg.normal(0, .004, (6, 3)) * np.linspace(0, 1, 6)[:, None]; strand(B, P, rg.uniform(.004, .008), rg, wet=1.)
    e = J['hand_R']; T = R.unit(J['hand_R'] - J['forearm_R']); u = R.unit(X - (X @ T) * T); v = np.cross(T, u)
    for i in range(15): a = rg.uniform(0, 6.28); q = rg.uniform(.2, .95) ** .5; o = (u * np.cos(a) * .10 + v * np.sin(a) * .13) * q; l = rg.uniform(.10, .29); P = np.array([e - T * .30 + o * .8, e - T * .2 + o, e - T * (.30 - l) + o * .9 + rg.normal(0, .012, 3), e - T * (.30 - l) + o * .8 + T * .02 + np.array([0, 0, -.018]) + rg.normal(0, .012, 3)]); P[:, 2] = np.maximum(P[:, 2], .02); P = hold(P, False); (cable(C, P, .0075, rg, True) if i % 5 == 0 else strand(B, P, rg.uniform(.007, .016), rg, wet=rg.random()))
    e = J['hand_L']; T = R.unit(J['hand_L'] - J['forearm_L']); u = R.unit(X - (X @ T) * T); v = np.cross(T, u)
    for i in range(12): a = rg.uniform(0, 6.28); q = rg.uniform(.1, .9) ** .5; o = (u * np.cos(a) * .075 + v * np.sin(a) * .11) * q; l = rg.uniform(.05, .17); P = np.array([e - T * .13 + o * .9, e - T * .08 + o, e - T * (.13 - l) + o + rg.normal(0, .01, 3), e - T * (.13 - l) + o + T * .03 + rg.normal(0, .012, 3)]); P = hold(P, False); (cable(C, P, .0065, rg, True) if i % 5 == 0 else strand(B, P, rg.uniform(.006, .013), rg, wet=rg.random()))


def jaw_sinews(I, B, C):
    """the torn left cheek and the right mouth corner: the original's straps on their own paths, drawn tight, with finer fibres; strands of slime across the corners"""
    from r_form import original
    m = original(); gum = m.bucket('head_gums', 'gum', smooth=True); rg = np.random.default_rng(9); cs = [c for c in HD.CORDS if c['bucket'] is gum and len(c['P']) == 16]; print('cheek straps', len(cs))
    for c in cs:
        P, r = c['P'], c['R'].mean(); strand(B, hold(P[::2]), r * .74, rg, 12, wet=1., fibre=.26)
        for _ in range(4 if r > .012 else 1): o = rg.normal(0, r * .9, 3); i = rg.integers(0, 4); q = P[i:16 - rg.integers(0, 4)][::3]; strand(B, hold(q + o * np.linspace(-.2, 1, len(q))[:, None]), rg.uniform(.0025, .0055), rg, 7, wet=1.)
    for i in range(16):
        sd = 1 if i % 2 else -1; b0 = rg.uniform(.36, .47); a = HD.Hw(sd * rg.uniform(.13, .235), b0, .015); b = HD.Hw(sd * rg.uniform(.16, .235), b0 - .01 + .02 * rg.random(), rg.uniform(-.42, -.16)); t = np.linspace(0, 1, 7)[:, None]; strand(B, hold(a + (b - a) * t + rg.normal(0, .010, 3) * np.sin(np.pi * t)), rg.uniform(.0022, .0060), rg, 7, wet=1.)
    J = I['joints']; H = Surf('head'); S = Surf('body')                                # skull to shoulders and chest
    for sd, top, bot in ((1, [(.20, .70, .02), (.23, .66, -.02), (.21, .60, -.08), (.14, .72, -.06), (.24, .62, .06), (.10, .70, -.08)], [(.30, -.72, 2.18), (.33, -.80, 2.05), (.24, -.86, 1.98), (.16, -.84, 1.95), (.36, -.70, 2.25), (.10, -.86, 1.92)]), (-1, [(-.20, .70, .02), (-.23, .66, -.02), (-.21, .60, -.08), (-.12, .72, -.06), (-.24, .62, .05)], [(-.30, -.72, 2.16), (-.32, -.80, 2.04), (-.24, -.86, 1.97), (-.14, -.84, 1.93), (-.36, -.68, 2.22)])):
        for i, (a, b) in enumerate(zip(top, bot)):
            a = HD.Hw(*a); k = H.U.query(a)[1]; a = H.V[k] - H.N[k] * .012; k = S.U.query(b)[1]; b = S.V[k] - S.N[k] * .012; t = np.linspace(0, 1, 9)[:, None]; P = a + (b - a) * t + np.array([sd * .03, -.02, -.02]) * np.sin(np.pi * t) + rg.normal(0, .008, 3) * np.sin(2 * np.pi * t)
            if i in (2, 4): cable(C, P, .0085, rg)
            else: strand(B, P, rg.uniform(.011, .019), rg, 12, wet=rg.random(), fibre=.26)


def shards(I, S, name, B):
    """edges of sheet that have come away: rooted in the plate, bent outwards, torn along the free side"""
    rg = np.random.default_rng(55 if name == 'body' else 56); J = I['joints']; k = 1. if name == 'body' else .62; wd = S.wd; V, N = S.V, S.N; P = []; hollow = lambda a: np.linalg.norm(V - J[a], axis=1)
    def pick(mask, n, d):
        i = rg.permutation(np.flatnonzero(mask))[:6000]; o = []
        for j in i:
            if all(np.linalg.norm(V[j] - V[q]) > d for q in o): o.append(j)
            if len(o) >= n: break
        return o
    ws = [w for w in I['wounds'] if (w['part'] in I['headparts']) == (name == 'head')] + I['new_' + name]; cen = cKDTree(np.array([w['c'] for w in ws]))
    for j in pick((wd < -.004) & (wd > -.014), 120 if name == 'body' else 26, .045 * k): out = V[j] - ws[cen.query(V[j])[1]]['c']; P.append((j, out, rg.uniform(.022, .055), rg.uniform(.45, 1.15)))
    if name == 'body':
        bk = I['bk']; up = N[:, 2] > .55
        for j in pick(up & (V[:, 2] > 2.12), 24, .085): P.append((j, np.array([np.sign(V[j, 0]) * .8, rg.uniform(-.2, .9), .2]), rg.uniform(.07, .165), rg.uniform(.35, .85)))
        for j in pick((N @ bk > .6) & (np.abs(V[:, 0] - .02) < .30) & (V[:, 2] > 1.35), 30, .11): P.append((j, np.array([rg.normal(0, .5), .2, rg.uniform(.2, 1)]), rg.uniform(.06, .14), rg.uniform(.3, .8)))
        for j in pick((np.abs(V[:, 2] - 1.30) < .035) & (np.abs(V[:, 0]) < .45) & (V[:, 1] > -.6) & (V[:, 1] < .32) & (np.abs(N[:, 2]) < .5), 46, .040): P.append((j, np.array([0, 0, -1.]) + N[j] * .25, rg.uniform(.045, .115), rg.uniform(-.15, .35)))
        zb = V[(np.abs(V[:, 0] - .04) < .05) & (np.abs(V[:, 1] + .02) < .10)][:, 2].min(); cr = (np.abs(V[:, 0] - .04) < .12) & (np.abs(V[:, 1]) < .22) & (V[:, 2] < zb + .07)
        for j in pick(cr & (np.abs(N[:, 2]) < .6), 14, .034): P.append((j, np.array([0, 0, -1.]) + N[j] * .2, rg.uniform(.035, .080), rg.uniform(-.1, .3)))          # the torn lower edge of the crotch block
        for h, f, r in (('hand_R', 'forearm_R', .26), ('hand_L', 'forearm_L', .22)):
            T = R.unit(J[h] - J[f]); q = (V - J[h]) @ T
            for j in pick((np.abs(q + .03) < .02) & (hollow(h) < r) & (np.abs(N @ T) < .5), 30, .030): P.append((j, T, rg.uniform(.04, .085), rg.uniform(-.1, .45)))
        for j in pick(wd < -.05, 90, .13): P.append((j, rg.normal(0, 1, 3), rg.uniform(.03, .07), rg.uniform(.25, .7)))
    else:
        hl = (V - HD.HEAD['origin']) @ np.stack(HD.frame(), 1) / HD.HEAD['scale'] ** 2; sock = np.array([[-.18, 0, .08], [.137, 0, .09]])
        for j in pick((hl[:, 2] > .26) & (wd < -.03), 30, .055): P.append((j, np.array([rg.normal(0, .5), 1, .3]), rg.uniform(.022, .05), rg.uniform(.25, .7)))
        for j in pick((hl[:, 2] < -.12) & (wd < -.02) & (np.abs(N[:, 1]) < .8), 22, .06): P.append((j, np.array([0, rg.uniform(.2, 1), -1]), rg.uniform(.02, .045), rg.uniform(.2, .6)))
    if name == 'body':
        for c, d, w in I['toes']: P.append((S.U.query(c)[1], d, rg.uniform(.046, .066), -rg.uniform(.10, .30), w * rg.uniform(.82, .95)))      # a broken, overgrown nail of iron on every toe
    for j, out, ln, lift, *wide in P:
        n = N[j]; t = R.unit(out - (out @ n) * n + rg.normal(0, .15, 3) * k); t = R.unit(t - (t @ n) * n); b = np.cross(n, t); w = wide[0] if wide else ln * rg.uniform(.55, 1.15); nu, nv = 9, 9; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); sl = rg.uniform(-.45, .45); end = np.interp(v[0], np.linspace(-1, 1, 5), np.clip(rg.uniform(.45, 1.1, 5), 0, 1.1)); x = u * end[None] * ln * k; y = (v * (1 - .45 * u ** 1.4 * rg.uniform(.3, 1.3)) + sl * u) * w * .5 * k; ang = lift * (1.2 * u + .6 * u * u); z = np.cumsum(np.r_[np.zeros((1, nv)), np.diff(x, axis=0) * np.sin(ang[1:])], 0); xx = np.cumsum(np.r_[np.zeros((1, nv)), np.diff(x, axis=0) * np.cos(ang[1:])], 0); z += .10 * ln * k * R.noise(np.stack([x * 30, y * 30, np.full_like(x, j % 97)], -1), 1, 800) * u - .10 * w * k * lift * v ** 2 * u; root = V[j] - n * .010 - t * .012; p = root + xx[..., None] * t + y[..., None] * b + (z + .006 * k)[..., None] * n; th = rg.uniform(.0024, .0040) * (k ** .5) * (2.2 if wide else 1); q = p - n * th * (1 - .4 * u[..., None]); A = np.concatenate([p.reshape(-1, 3), q.reshape(-1, 3)]); m = nu * nv; i = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None]).ravel(); F = [np.stack([i, i + nv, i + nv + 1, i + 1], 1), np.stack([i, i + 1, i + nv + 1, i + nv], 1) + m]; ring = np.r_[np.arange(nv), np.arange(1, nu) * nv + nv - 1, (nu - 1) * nv + np.arange(nv - 2, -1, -1), np.arange(nu - 2, 0, -1) * nv]; r2 = np.roll(ring, -1); F.append(np.stack([ring, r2, r2 + m, ring + m], 1)); e = np.minimum(np.minimum((1 - u) * ln * .9, (1 - np.abs(v)) * w * .5), 1).ravel(); B.add(A, np.concatenate(F), edge=np.r_[e, e], tone=rg.random(), under=np.r_[np.zeros(m), np.ones(m)])
    z = np.load(f'{W}skin_{name}.npz'); rr = .0098 if name == 'body' else .0056        # rivets, half eaten
    for j, n in zip(z['rivet'], z['rivet_n']): f = rg.uniform(.75, 1.12) * rr; u = R.unit(np.cross(n, (.31, .52, .79))); v = np.cross(n, u); a = np.arange(10) * .6283; q = np.concatenate([V[j] + n * h * f + (np.outer(np.cos(a), u) + np.outer(np.sin(a), v)) * f * w * (1 + .07 * rg.normal(size=10))[:, None] for h, w in ((-.5, 1.05), (.18, 1.0), (.52, .72), (.66, .30))]); i = (np.arange(3)[:, None] * 10 + np.arange(10)[None]).ravel(); i1 = (np.arange(3)[:, None] * 10 + (np.arange(10) + 1)[None] % 10).ravel(); B.add(q, np.concatenate([np.stack([i, i1, i1 + 10, i + 10], 1), [[30, 31, 32, 33], [30, 33, 34, 39], [34, 35, 38, 39], [35, 36, 37, 38]]]), edge=.012, tone=rg.random(), under=0)
    print('torn edges', name, len(P), 'rivets', len(z['rivet']))


if __name__ == '__main__':
    t0 = time.time(); I = pickle.load(open(W + 'info.pkl', 'rb')); teeth(I); rods(I); B, C, D = R.Bag(), R.Bag(), R.Bag(); Sb, Sh = Surf('body'), Surf('head'); G = np.load(W + 'gums.npz'); HOLD.update(V=np.concatenate([Sb.V, Sh.V, G['V']]), N=np.concatenate([Sb.N, Sh.N, R.normals(G['V'], G['Q'])])); HOLD['T'] = cKDTree(HOLD['V']); wound_sinews(I, Sb, B, C, 'body'); wound_sinews(I, Sh, B, C, 'head'); spine(I, Sb, B); hangings(I, Sb, B, C); jaw_sinews(I, B, C); save('sinew', B); save('cable', C); shards(I, Sb, 'body', D); shards(I, Sh, 'head', D); save('shards', D); print(round(time.time() - t0, 1), 's')

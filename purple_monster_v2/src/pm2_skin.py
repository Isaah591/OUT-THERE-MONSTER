"""Livid (Purple Monster V2), step 2: the skin. Relief first, then colour.

    python pm2_skin.py IN.npz OUT.npz

Relief   folds across the joints and round the arched neck, veins that run down the limbs, muscle fibre showing through, stretch marks
         where it grew faster than its hide, roots of the teeth under the gums, calluses on everything it stands on.
Colour   blood that has settled. The arched back is drained and ashen; whatever hangs lowest (head, forearms, fists, shin, foot, belly)
         has filled with dark violet, in blotches and marbling along the border; wherever weight presses, the stain is squeezed out pale.
"""
import sys, time
import numpy as np
from scipy.spatial import cKDTree
import pm2_shape as S
from pm2_build import normals, near
from pm2_sdf import curve
from pm2_noise import noise, fbm


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def crease(phase):
    """broad rolls with narrow valleys; 0 on the roll, 1 in the valley"""
    return 1 - np.abs(np.sin(phase * np.pi)) ** .55


def unit(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)


class Skin:
    def __init__(s, d):
        s.v, s.f, s.n = d['v'].astype(np.float64), d['f'], d['n'].astype(np.float64)
        s.tooth, s.eye, s.nail = [d['d_' + k] for k in ('teeth', 'eye', 'nail')]
        s.tree = cKDTree(s.v); s.h = np.zeros(len(s.v)); s.rng = np.random.default_rng(5)
        s.flesh = np.clip(np.minimum(np.minimum(s.tooth / .004, s.eye / .003), s.nail / .004) - .4, 0, 1)
        s.bones()

    def bones(s):
        """nearest bone of every vertex, how far along it is, and the direction it runs"""
        size = dict(trunk=.25, neck=.18, head=.17, upperarm=.13, forearm=.09, fist=.07, thigh=.15, shin=.085, foot=.09)
        best = np.full(len(s.v), 9.); s.seg = np.zeros(len(s.v), int); s.t = np.zeros(len(s.v)); s.ax = np.zeros_like(s.v); s.names = []
        for i, (k, p) in enumerate(S.bones().items()):
            q = curve(p, 10) if len(p) > 2 else np.linspace(p[0], p[1], 12); s.names.append(k); r = size[k.split('_')[0]]
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
            for j in range(len(q) - 1):
                ab = q[j + 1] - q[j]; w = s.v - q[j]; t = np.clip(w @ ab / (ab @ ab), 0, 1); dd = np.linalg.norm(w - t[:, None] * ab, axis=1) / r
                m = dd < best; best[m] = dd[m]; s.seg[m] = i; s.t[m] = (L[j] + t[m] * (L[j + 1] - L[j])); s.ax[m] = ab / np.linalg.norm(ab)
        s.kind = np.array([k.split('_')[0] for k in s.names])[s.seg]

    def on(s, *k): return np.isin(s.kind, k)

    # ------------------------------------------------------------------------------------------------ relief
    def folds(s):
        P = s.v; w1, w2 = noise(P, .16, 0), noise(P, .06, 1); br = np.clip(.62 + .75 * noise(P, .075, 2, 4.), 0, 1.15)
        # the neck: deep rolls on the inside of the bend, fine rings where the skin is stretched over the outside
        nk = step(P[:, 1], -.20, -.36) * step(P[:, 2], 1.16, 1.30) * step(-P[:, 2], -1.80, -1.66) * (np.abs(P[:, 0]) < .27)
        ang = np.degrees(np.arctan2(-(P[:, 1] + .24), P[:, 2] - 1.18)); inner = step(s.n[:, 1], -.15, .55)     # rolls fan out from the hollow under the neck
        s.h -= nk * inner * .0095 * crease(ang / 12.5 + .55 * w1 + .10 * w2) * br
        s.h -= nk * (1 - inner) * .0052 * crease(ang / 5.2 + .75 * w1 + .28 * w2) * br * (.35 + .65 * step(-P[:, 2], -1.62, -1.40))
        # joints
        J = S.J
        for k, ax, R, lam, amp, side in (('elbow', (.05, -.1, 1), .115, .021, .0062, None), ('wrist', (.0, .2, 1), .075, .0135, .0036, None), ('knee', (0, -.5, 1), .120, .022, .0060, None),
                                         ('hock', (0, .3, 1), .090, .017, .0046, None), ('hip', (.2, .4, 1), .190, .034, .0060, (0, 1, 0)), ('shoulder', (.9, .1, -.5), .20, .034, .0065, (.2, -.3, -.9))):
            a = np.array(ax, float); a /= np.linalg.norm(a)
            for sx in (1, -1):
                c, q = np.array(J[k]) * (sx, 1, 1), a * (sx, 1, 1); D = P - c; w = np.exp(-(D ** 2).sum(1) / R ** 2)
                m = w > .02
                if side: w = w * step(s.n @ (np.array(side) * (sx, 1, 1)), .0, .7)
                s.h[m] -= (w * amp * crease((D @ q) / lam + .8 * w1 + .30 * w2) * br)[m]
        # the loin and the belly
        t = s.on('trunk') * step(P[:, 1], .36, .62) * step(-P[:, 1], -1.02, -.86); s.h -= t * .0044 * crease((P[:, 1] * .8 + P[:, 2] * -.45) / .034 + .9 * w1 + .3 * w2) * br * step(-s.n[:, 2], -.6, .2)
        # skin pulled towards the shared eye socket, and towards the corners of the mouth
        q = S.HL(P); th = np.arctan2(q[:, 2] - S.MID[2], q[:, 0] - S.MID[0]); r = np.hypot(q[:, 0] - S.MID[0], q[:, 2] - S.MID[2])
        fr = s.on('head') * step(-q[:, 1], .02, .11) * step(-q[:, 2], -.075, -.045)
        s.h -= fr * .0048 * crease(th * 26 / (2 * np.pi) + .42 * w1 + .30 * w2) * step(r, .10, .15) * step(-r, -.30, -.18) * br
        th2 = np.arctan2(q[:, 2] - .10, q[:, 1] + .02); r2 = np.hypot(q[:, 2] - .10, q[:, 1] + .02); sd = s.on('head', 'neck') * step(np.abs(q[:, 0]), .10, .15)
        s.h -= sd * .0044 * crease(th2 * 34 / (2 * np.pi) + .5 * w1 + .3 * w2) * step(r2, .02, .05) * step(-r2, -.22, -.10) * br
        # rings of the windpipe
        wp = np.exp(-(P[:, 0] / .030) ** 4) * nk * (1 - inner); s.h += wp * .0052 * (np.abs(np.sin(np.pi * ang / 3.5)) ** .8 - .55)
        # the crown: the hide is loose and has slid down
        cr = s.on('head') * step(-q[:, 2], .12, .24); s.h -= cr * .0062 * crease((q[:, 2] - .5 * np.abs(q[:, 0]) - .3 * q[:, 1]) / .027 + .9 * w1 + .3 * w2) * br

    def strokes(s, P, U, L, W, amp, wob=.25):
        """short grooves (amp < 0) or ridges at points P along U; returns how strongly each vertex is marked"""
        m = np.zeros(len(s.v)); I = s.tree.query_ball_point(P, L, workers=4); ph = s.rng.random((len(P), 2)) * 6.28
        N = s.n[s.tree.query(P)[1]]
        for i, ix in enumerate(I):
            ix = np.asarray(ix)
            if len(ix) < 6: continue
            D = s.v[ix] - P[i]; u = D @ U[i] / L[i]; w = (D @ np.cross(N[i], U[i])) / W[i] + wob * np.sin(u * 4 + ph[i, 0]) + wob * .5 * np.sin(u * 9 + ph[i, 1])
            g = np.exp(-w * w) * np.clip(1 - u * u, 0, 1) ** .8 * (s.n[ix] @ N[i] > .3)
            m[ix] = np.maximum(m[ix], g); s.h[ix] += amp[i] * g - .30 * amp[i] * np.exp(-(np.abs(w) - 1.7) ** 2 * 1.6) * np.clip(1 - u * u, 0, 1)
        return m

    def scatter(s, n, mask):
        i = s.rng.choice(len(s.v), n, p=mask / mask.sum()); return i

    def marks(s):
        P = s.v; r = s.rng
        # fibre of the muscles, along the limb
        m = s.on('upperarm', 'forearm', 'thigh', 'shin', 'neck') * 1. + .5 * s.on('trunk'); i = s.scatter(3600, m * s.flesh + 1e-9)
        U = unit(s.ax[i] + r.normal(0, .10, (len(i), 3))); U = unit(U - s.n[i] * (U * s.n[i]).sum(1)[:, None])
        s.strokes(P[i], U, r.uniform(.04, .09, len(i)), r.uniform(.0045, .0085, len(i)), r.choice([-1, 1], len(i)) * r.uniform(.0009, .0024, len(i)), .15)
        # stretch marks, across the direction of growth, in families
        z = P[:, 2]; m = (s.on('upperarm') * .9 + s.on('trunk') * step(s.n[:, 2], -.45, .15) + s.on('thigh') * .9 + s.on('neck') * .30) * step(noise(P, .15, 3, 2.), -.02, .35) * s.flesh
        i = s.scatter(1500, m + 1e-9); U = np.cross(s.n[i], s.ax[i]) + s.ax[i] * (.35 * noise(P[i], .2, 4))[:, None]; U = unit(U)
        s.striae = s.strokes(P[i], U, r.uniform(.018, .052, len(i)), r.uniform(.0030, .0056, len(i)), -r.uniform(.0014, .0030, len(i)), .35)

    def veins(s):
        r = s.rng; X, R = [], []

        def walk(p, sign, steps, w, depth=0):
            k = s.tree.query(p)[1]; d = None; pts = []
            for q in range(steps):
                n = s.n[k]; a = s.ax[k] * sign; g = np.array([noise(s.v[k][None], .055, c, 5. + c)[0] for c in range(3)])
                t = unit(a - n * (a @ n)) + .95 * (g - n * (g @ n)); t = unit(t if d is None else t + 1.1 * d); d = t
                k = s.tree.query(s.v[k] + t * .011)[1]
                if s.flesh[k] < .9 or s.kind[k] == 'foot' and s.v[k][2] < .05: break
                pts.append(s.v[k] + 0.); ww = w * (1 - .65 * q / steps)
                if depth < 2 and r.random() < .075 and q > 3: walk(s.v[k] + np.cross(n, t) * .012 * r.choice([-1, 1]), sign, int(steps * .55), ww * .72, depth + 1)
            if len(pts) > 5:
                c = curve(np.c_[pts, w * (1 - .65 * np.linspace(0, 1, len(pts)))], 5); X.append(c[:, :3]); R.append(c[:, 3] * np.clip(np.minimum(np.arange(len(c)), np.arange(len(c))[::-1]) / 8, .25, 1))
        for names, count, steps, w in ((('forearm',), 26, 42, .0052), (('upperarm',), 16, 40, .0050), (('neck',), 16, 40, .0048), (('thigh',), 16, 36, .0048), (('shin',), 14, 30, .0046), (('head',), 26, 22, .0036), (('trunk',), 18, 30, .0040)):
            for i in s.scatter(count, s.on(*names) * s.flesh * 1. + 1e-9): walk(s.v[i], 1, steps, w)
        X, R = np.concatenate(X), np.concatenate(R); d, i = cKDTree(X).query(s.v, distance_upper_bound=.02, workers=4); ok = np.isfinite(d); g = np.zeros(len(s.v))
        g[ok] = np.exp(-(d[ok] / R[i[ok]]) ** 2) * np.clip(R[i[ok]] / .0045, 0, 1.1); s.vein = g * s.flesh; s.h += .0042 * s.vein

    def roots(s):
        """the roots of the teeth stand out under the gums"""
        X = []
        for _, f in S.teeth():
            a, b = f.q[0, :3], f.q[-1, :3]; u = (a - b) / np.linalg.norm(a - b); X.append(a + u * np.linspace(-.004, .040, 10)[:, None] + 0.)
        q = S.HL(s.v); X = np.concatenate(X); d, i = cKDTree(X).query(s.v, distance_upper_bound=.05, workers=4); ok = np.isfinite(d); e = (i[ok] % 10) / 9
        P, a = s.v[ok], X[i[ok]]; D = P - a; n = s.n[ok]; across = np.linalg.norm(D - n * (D * n).sum(1)[:, None], axis=1)
        s.gum = np.zeros(len(s.v)); s.gum[ok] = np.exp(-(d[ok] / .030) ** 2) * (1 - .6 * e); g = np.zeros(len(s.v)); g[ok] = np.exp(-(across / .0085) ** 2) * (1 - e ** 2)
        front = step(-q[:, 1], -.02, .06); s.h += .0075 * g * s.flesh * front - .0022 * s.gum * s.flesh * front

    def callus(s):
        P = s.v; r = s.rng
        fist = s.on('fist') * np.maximum(step(-P[:, 2], -.095, -.045) * step(-P[:, 1], .06, .14), step(-P[:, 1], .235, .268) * step(P[:, 2], .13, .16)); toe = s.on('foot') * step(-P[:, 2], -.10, -.03)
        el = sum(np.exp(-((P - (np.array([.606, .215, 1.0]) * (q, 1, 1))) ** 2).sum(1) / .05 ** 2) for q in (1, -1)); kn = sum(np.exp(-((P - (np.array([.066, .475, .655]) * (q, 1, 1))) ** 2).sum(1) / .045 ** 2) for q in (1, -1))
        s.pad = np.clip(fist + toe * .9 + el + kn, 0, 1) * s.flesh; m = s.pad > .02; s.crack = np.zeros(len(P))
        if m.sum() < 9000: return
        lo, hi = P[m].min(0) - .02, P[m].max(0) + .02; c = P[m][r.choice(m.sum(), 9000)] + r.normal(0, .002, (9000, 3)); T = cKDTree(c); keep = np.ones(len(c), bool)
        for i in range(len(c)):
            if keep[i]:
                j = np.array(T.query_ball_point(c[i], .0125 + .005 * noise(c[i][None], .05, 1)[0])); keep[j[j > i]] = False
        d, _ = cKDTree(c[keep]).query(P[m], k=2, workers=4); e = d[:, 1] - d[:, 0]; g = np.exp(-(e / .0016) ** 2)
        s.crack = np.zeros(len(P)); s.crack[m] = g * s.pad[m]; s.h += .0026 * s.pad - .0020 * s.crack

    def rim_distance(s):
        """on the eyes: how far a point is from the edge of its opening"""
        from pm2_sdf import Almond
        ed = np.full(len(s.v), .05); m = (s.eye < .003) & s.on('head')
        for p, nn, u, l, ww in S.EYES.values():
            f = Almond(S.H(p), S.HR @ np.array(nn, float), S.HR @ np.array(u, float), l, ww, .046, 'cut', .10); dd, hh = f.outline(s.v[m]); ed[m] = np.where((np.abs(hh) < .06) & (dd < .004), np.minimum(ed[m], np.abs(dd)), ed[m])
        return ed

    def relief(s):
        s.folds(); s.marks(); s.veins(); s.roots(); s.callus()
        s.h += .0036 * fbm(s.v, .070, 2) + .0013 * fbm(s.v, .016, 4, 2)
        t = s.tooth < .0025                                                                             # teeth: worn, chipped, faintly ridged
        g = .0007 * noise(s.v * (1, 1, .22), .0065, 3)
        q = S.HL(s.v); s.rimd = s.rim_distance(); e = (s.eye < .0015) & s.on('head'); pl = np.zeros(len(s.v))
        for p, *_ in S.EYES.values():
            th = np.arctan2(q[:, 2] - p[2], q[:, 0] - p[0]); near_ = np.linalg.norm(q - p, axis=1) < .115; pl = np.where(near_ & e, np.exp(-s.rimd / .016) * .0022 * (crease(th * 34 / (2 * np.pi) + 1.2 * noise(s.v, .05, 2)) - .4), pl)
        s.v = s.v + s.n * (s.h * s.flesh + g * t - pl)[:, None]; s.n = normals(s.v, s.f)
        s.cavity = np.clip(-s.h / .006, 0, 1) * s.flesh

    # ------------------------------------------------------------------------------------------------ colour
    def colour(s):
        P, n = s.v, s.n; lin = lambda c: np.where(np.array(c) / 255 < .04045, np.array(c) / 255 / 12.92, ((np.array(c) / 255 + .055) / 1.055) ** 2.4)
        z = P[:, 2]; y = P[:, 1]; q = S.HL(P); b1, b2, b3 = fbm(P, .16, 0), fbm(P, .05, 1), fbm(P, .018, 3)
        # how much blood has settled here
        # (it has crept up the limbs in streaks, further on some sides than on others, and gathers in patches higher up)
        run = noise(P * (1, 1, .16), .050, 3) * .75 + noise(P * (1, 1, .22), .022, 1) * .35; sx = np.sign(P[:, 0]) * step(np.abs(P[:, 0]), .1, .3)
        arm = s.on('upperarm', 'forearm', 'fist') * step(-z + .13 * run + .07 * sx, -1.34, -.40); lg = s.on('thigh', 'shin', 'foot') * step(-z + .13 * run, -1.08, -.32)
        hd = s.on('head', 'neck') * step(-z + .11 * run, -1.76, -1.02); bl = s.on('trunk', 'thigh', 'neck', 'upperarm') * step(-n[:, 2], .10, .95) * step(-z, -1.66, -1.25) * .60
        patch = .52 * step(noise(P, .23, 5, 1.7) + .35 * b2, .30, 1.0) * s.on('trunk', 'neck', 'upperarm', 'thigh')
        pool = np.clip(np.max([arm, lg, hd, bl], 0) + patch, 0, 1); mid = 4 * pool * (1 - pool)
        k = np.clip(pool + mid * (.30 * b1 + .26 * b2), 0, 1); k = step(k, .06, .94)
        # marbling: a net of small dark vessels along the border of the stain
        a, b = np.abs(noise(P + .006 * b3[:, None], .050, 4)), np.abs(noise(P, .028, 5, 3.)); net = np.maximum(np.exp(-(a / .085) ** 2), .7 * np.exp(-(b / .10) ** 2))
        net = net * step(pool + .25 * b1, .02, .28) * (1 - .75 * step(k, .55, 1))
        # pressed pale: over bone and on the pads
        bone = np.zeros(len(P)); J = S.J
        for c, r in (((.215, -.10, 1.90), .10), ((.150, .10, 1.93), .10), (J['elbow'], .05), ((.066, .47, .655), .05), ((.055, 1.09, .22), .05)):
            for sx in (1, -1): bone = np.maximum(bone, np.exp(-((P - np.array(c) * (sx, 1, 1)) ** 2).sum(1) / r ** 2))
        press = np.clip(np.maximum(.62 * s.pad * (1 - s.crack), .55 * bone) * (.8 + .5 * b2), 0, 1)
        strut = s.on('head') * np.exp(-(np.linalg.norm((q - S.MID) * (1, .4, 1), axis=1) / .040) ** 2)
        ash, clay, mauve, stain, black = [lin(c) for c in ((140, 135, 130), (103, 94, 97), (84, 61, 80), (53, 29, 52), (25, 15, 27))]
        wine, sinew, silver = lin((92, 34, 48)), lin((150, 126, 124)), lin((136, 104, 140))
        mix = lambda c, d, w: c + (d - c) * np.clip(w, 0, 1)[:, None]
        c = mix(np.tile(ash, (len(P), 1)), clay,   .46 + 1.05 * b1 + .55 * b2 + .25 * b3); c = mix(c, mauve, step(k, 0, .42)); c = mix(c, stain, step(k, .32, .80)); c = mix(c, black, .82 * step(k, .74, 1.0) * (.75 + .5 * b1))
        c = mix(c, stain, .62 * net * (1 - .6 * press)); c = mix(c, lin((74, 44, 82)), .42 * s.vein * (1 - .5 * k))
        c = mix(c, silver, .55 * s.striae * (.45 + .55 * k)); c = mix(c, lin((92, 60, 88)), .55 * s.striae * (1 - k))
        c = mix(c, sinew, .50 * press); c = mix(c, sinew, .55 * strut)
        c = mix(c, wine, .34 * s.cavity * (1 - .5 * k)); c = c * (1 - .50 * s.cavity * (.6 + .4 * k))[:, None]; c = mix(c, black, .75 * s.crack)
        # raw round the mouth and at the lids
        er = s.on('head') * np.exp(-(s.eye / .009) ** 2); c = mix(c, wine, .62 * er); c = mix(c, wine * .8, .72 * s.gum * step(-q[:, 1], -.04, .04))
        c *= (1 + .10 * b3 + .06 * b2)[:, None]
        rough = .60 - .16 * k - .12 * s.striae - .10 * er - .16 * s.gum + .16 * s.pad + .05 * b2
        # inside of the mouth
        inside = (np.abs(q[:, 0]) < .125) & (q[:, 1] > -.245) & (q[:, 1] < .085) & (np.abs(q[:, 2] - .125) < .070) & (s.tooth > .002) & (s.kind != 'neck'); dp = step(q[:, 1] - S.tooth_line(q[:, 0] / .26)[:, 1], .012, .045) * inside
        c = mix(c, lin((14, 5, 9)), dp); rough = np.where(dp > .5, .35, rough)
        # nails: dark horn, paler and split towards the tip
        w = np.clip(1.4 - s.nail / .0022, 0, 1); c = mix(c, mix(np.tile(lin((26, 20, 23)), (len(P), 1)), lin((66, 56, 52)), .35 + .6 * noise(P * (1, .15, 1), .006, 2)), w); rough = rough + (.42 - rough) * w
        # teeth: long, stained at the root, dull ivory at the edge, hairline cracks
        w = np.clip(1.4 - s.tooth / .0020, 0, 1); e = np.abs(q[:, 2] - S.tooth_line(np.clip(np.arctan2(q[:, 0], .06 - q[:, 1]) / 2.0, -1, 1))[:, 2]); e = step(e, .006, .062)
        tc = mix(np.tile(lin((146, 134, 112)), (len(P), 1)), lin((84, 62, 46)), e * 1.05 + .45 * b2 + .25 * b3); tc = mix(tc, lin((44, 24, 26)), step(e, .60, .95) * .9)
        tc = mix(tc, lin((70, 52, 38)), .55 * np.exp(-(noise(P * (1, 1, .18), .007, 5) / .10) ** 2)); c = mix(c, tc, w); rough = rough + (.30 - rough) * w
        # the eyes: clouded membrane, lilac cloud drifting through it, violet towards the rim; no pupil
        w = np.clip(1.5 - s.eye / .0014, 0, 1) * s.on('head'); rim = np.exp(-s.rimd / .017); cl = fbm(P, .045, 2)
        ec = mix(np.tile(lin((172, 166, 164)), (len(P), 1)), lin((126, 110, 134)), .42 + 1.1 * cl + .4 * b3); ec = mix(ec, lin((74, 40, 68)), .98 * rim); c = mix(c, ec, w); rough = rough + (.12 + .10 * rim - rough) * w
        s.rim = rim * w
        s.masks = dict(pool=k, eye=w, tooth=np.clip(1.4 - s.tooth / .0020, 0, 1))
        return np.clip(c, 0, 1), np.clip(rough, .08, .95)


if __name__ == '__main__':
    t0 = time.time(); s = Skin(np.load(sys.argv[1])); print('skin on', len(s.v), f'{time.time() - t0:.0f} s', flush=True)
    s.relief(); print('relief', f'{time.time() - t0:.0f} s', flush=True); c, r = s.colour()
    flat = np.clip(np.maximum(s.masks['eye'], s.masks['tooth']), 0, 1)
    np.savez(sys.argv[2], v=s.v.astype(np.float32), f=s.f, c=c.astype(np.float32), r=r.astype(np.float32), n=s.n.astype(np.float32), micro=(1 - flat).astype(np.float32), pool=s.masks['pool'].astype(np.float32), eye=(s.masks['eye'] * (.2 + .8 * s.rim)).astype(np.float32)); print('done', f'{time.time() - t0:.0f} s')

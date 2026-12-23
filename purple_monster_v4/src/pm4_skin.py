"""Purple Monster V4, step 2: the surface. Relief first, then colour.

    python pm4_skin.py IN.npz OUT.npz

The hide has dried, and it has hardened wherever it tore; every part of the body has aged in its own way.
Relief   a few ridges behind the torn edges; long wrinkles along the limbs, broad folds where they bend; bare taut leather on breast and thighs; crusted knots and roots;
         vertical splinters in the broken crown; old gouges; cords and fibre in the dark tissue underneath.
Colour   deep withered purple, greyer where it is worn, wine-red where it is thin; torn edges pale as horn; the tissue underneath almost black.
"""
import sys, time
import numpy as np
from scipy.spatial import cKDTree
import pm4_shape as S
from pm4_build import near, normals, step, undrift
from pm4_sdf import Ell, Tube, curve
from pm4_noise import noise, fbm


def crease(phase): return 1 - np.abs(np.sin(phase * np.pi)) ** .85
def w_(P): return noise(P, .03, 4)
def z_(P): return P[:, 2]
def valley(x, w): return np.exp(-np.abs(x / w) ** 1.3)
def unit(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)


class Skin:
    def __init__(s, d):
        S.ready()
        s.v, s.f, s.n = d['v'].astype(np.float64), d['f'], d['n'].astype(np.float64); s.d, s.m, s.e, s.lv = [d[k].astype(np.float64) for k in ('d', 'm', 'e', 'lv')]
        s.tooth, s.eye, s.claw, s.thread, s.strip = [np.clip(d['d_' + k].astype(np.float64), 0, None) for k in ('teeth', 'eye', 'claw', 'thread', 'strip')]
        s.real()
        s.tree = cKDTree(s.v); s.h = np.zeros(len(s.v)); s.rng = np.random.default_rng(5); s.q = S.HL(undrift(s.v)); s.bones()
        s.soft = np.clip(np.minimum(np.minimum(s.tooth / .004, s.eye / .003), s.claw / .004) - .4, 0, 1)               # everything that is not tooth, eye or claw
        loose = np.clip(1.5 - np.minimum(s.strip, s.thread) / .003, 0, 1)
        # dark tissue: inside a tear, or on the underside of a sheet
        s.core = np.clip(np.maximum(step(-s.m, -.0035, .0015), step(-s.d, .0045, .0085) * step(-s.m, -.034, -.022)), 0, 1) * (1 - loose) * s.soft
        u = undrift(s.v).astype(np.float32); mo = np.minimum(Ell(S.H((0, -.090, -.185)), (.158, .140, .092), S.HR)(u), Tube([(*S.H((0, -.10, -.185)), .078), (*S.H((0, .07, -.13)), .052)], 6)(u)); s.mouth = step(-mo, -.030, -.012) * step(s.q[:, 1], -.205, -.150) * s.soft * (1 - loose)
        s.crown = step(-S.HOLLOW(u), -.012, -.003) * step(s.q[:, 2], .055, .075) * s.soft; s.core = np.maximum.reduce([s.core, s.mouth, s.crown])                    # the hollow in the crown is bare as well
        s.grown = np.clip(1.6 - near(S.GROWN, u, .02) / .005, 0, 1) * (1 - s.core) * s.soft
        s.hide = (1 - s.core) * s.soft; s.loose = loose * s.soft
        s.edge = np.where(s.lv > 0, np.minimum(np.where(s.e > 0, s.e, .07), np.clip(s.m, 0, None)), np.clip(s.m, 0, None)); fl = d['d_flap'].astype(np.float64); s.edge = np.where(loose > .5, np.where(fl > -.5, np.clip(fl, 0, None), .009), s.edge)
        s.rim = np.exp(-(s.edge / .017) ** 1.4) * s.hide; s.shade = np.exp(-(np.clip(-s.e, 0, None) / .020) ** 1.3) * (s.e < 0) * (1 - (s.lv > 0)) * s.hide

    def real(s):
        """measure from the tears that are really open, so no edge is painted round a hole that is not there"""
        import scipy.sparse as sp
        o = (s.m < 0) & (s.d < -.0045); f = s.f[o[s.f].all(1)]; k, lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(o),) * 2), directed=False); area = np.linalg.norm(np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]), axis=1) / 2
        a = np.bincount(lab[s.f[:, 0]], area * o[s.f].all(1), k); big = o & (a[lab] > 1.5e-4); d = cKDTree(s.v[big]).query(s.v, distance_upper_bound=.07)[0]; d = np.minimum(d, .07); s.m = np.where(s.m > 0, np.maximum(s.m, np.clip(d - .008, 0, None)), np.where(big | (d < .010), s.m, .002))

    def bones(s):
        size = dict(trunk=.24, head=.18, upperarm=.11, forearm=.10, hand=.07, thigh=.14, shin=.09, foot=.09)
        best = np.full(len(s.v), 9.); s.seg = np.zeros(len(s.v), int); s.ax = np.zeros_like(s.v); s.names = []
        for i, (k, p) in enumerate(S.bones().items()):
            q = curve(p, 8) if len(p) > 2 else np.linspace(p[0], p[1], 10); s.names.append(k); r = size[k.split('_')[0]]
            for j in range(len(q) - 1):
                ab = q[j + 1] - q[j]; w = s.v - q[j]; t = np.clip(w @ ab / (ab @ ab), 0, 1); dd = np.linalg.norm(w - t[:, None] * ab, axis=1) / r; m = dd < best; best[m] = dd[m]; s.seg[m] = i; s.ax[m] = ab / np.linalg.norm(ab)
        s.kind = np.array([k.split('_')[0] for k in s.names])[s.seg]

    def on(s, *k): return np.isin(s.kind, k)

    # ------------------------------------------------------------------------------------------------ relief
    def strokes(s, P, U, L, W, amp, wob=.25, lip=.30):
        """short grooves (amp < 0) or welts at points P along U; returns how strongly each vertex is marked"""
        m = np.zeros(len(s.v)); I = s.tree.query_ball_point(P, L, workers=4); ph = s.rng.random((len(P), 2)) * 6.28; N = s.n[s.tree.query(P)[1]]
        for i, ix in enumerate(I):
            ix = np.asarray(ix)
            if len(ix) < 6: continue
            D = s.v[ix] - P[i]; u = D @ U[i] / L[i]; w = (D @ np.cross(N[i], U[i])) / W[i] + wob * np.sin(u * 4 + ph[i, 0]) + wob * .5 * np.sin(u * 9 + ph[i, 1])
            g = np.exp(-w * w) * np.clip(1 - u * u, 0, 1) ** .8 * (s.n[ix] @ N[i] > .3); m[ix] = np.maximum(m[ix], g); s.h[ix] += amp[i] * g - lip * amp[i] * np.exp(-(np.abs(w) - 1.7) ** 2 * 1.6) * np.clip(1 - u * u, 0, 1)
        return m

    def scatter(s, n, mask): return s.rng.choice(len(s.v), n, p=mask / mask.sum())

    def tangent(s, i, U): return unit(U - s.n[i] * (U * s.n[i]).sum(1)[:, None])

    def growth(s):
        """rows of ridges behind every torn edge, like the rings of a shell or a hoof: steep towards the edge, sloping away from it"""
        P = s.v; lam = .0125 * (1 + .45 * noise(P, .10, 3)); ph = s.edge / lam + .80 * noise(P, .050, 1) + .16 * noise(P, .018, 4); fr = ph - np.floor(ph); saw = np.where(fr < .22, fr / .22, 1 - (fr - .22) / .78)
        a = np.exp(-(s.edge / .036) ** 1.5) * np.clip(.35 + 1.5 * noise(P, .13, 5), 0, 1.2); s.saw = (saw - .5) * a * s.hide * (1 - .35 * s.on('head')); s.h += .0046 * s.saw + .0022 * s.rim * (1 - .7 * s.loose)
        n = noise(P * (1, 1, .20), .011, 0) * s.loose; s.h += .0026 * n

    def wrinkles(s):
        P = s.v; w1, w2 = noise(P, .15, 0), noise(P, .055, 1); br = np.clip(.60 + .80 * noise(P, .08, 2, 4.), 0, 1.2); far = step(s.edge, .010, .045); lim = s.hide * (1 - .5 * s.loose) * (.35 + .65 * far)
        # leather that has shrunk: long wrinkles drawn along the limb and round the trunk, a finer net between them
        along = s.ax; A = P - along * (P * along).sum(1)[:, None] * .74; B = P * (1, 1, 2.6) * 1.0; tr = s.on('trunk'); Q = np.where(tr[:, None], B * .62, A)
        a = noise(Q + .010 * np.c_[w2, w1, w2], .050, 4, 1.); b = noise(Q + .006 * np.c_[w1, w2, w1], .024, 5, 3.); c = noise(P, .0115, 2, 5.); k = lim * (1.15 - .35 * s.on('head', 'hand', 'foot')) * np.clip(.80 + 1.5 * noise(P, .24, 3, 7.), .25, 1.3)
        s.wr = (valley(a, .16) * .0040 + valley(b, .18) * .0021 * (.5 + .5 * br) + valley(c, .22) * .0008) * k; s.h -= s.wr
        # deep folds where the body bends
        J = S.J; fold = np.zeros(len(P))
        for n, ax, R, l, amp, side in (('elbow', (.05, -.15, 1), .115, .024, .0070, (0, -1, 0)), ('wrist', (.0, .3, 1), .070, .0145, .0042, None), ('knee', (0, .1, 1), .115, .024, .0070, (0, 1, 0)), ('ankle', (0, .2, 1), .085, .017, .0050, (0, -1, 0)), ('shoulder', (.8, .0, -.6), .17, .032, .0060, (0, -.6, -.7)), ('hip', (.3, 0, 1), .17, .034, .0070, (0, -1, 0))):
            q = np.array(ax, float); q /= np.linalg.norm(q)
            for sx in (1, -1):
                D = P - np.array(J[n]) * (sx, 1, 1); w = np.exp(-(D ** 2).sum(1) / R ** 2)
                if side: w = w * step(s.n @ (np.array(side) * (sx, 1, 1)), -.2, .6)
                fold = np.maximum(fold, w * amp * crease(D @ (q * (sx, 1, 1)) / l + .9 * w1 + .35 * w2) * br)
        t = tr * step(P[:, 2], 1.24, 1.34) * step(-P[:, 2], -1.62, -1.50); fold += t * .0052 * crease(P[:, 2] / .030 + 1.0 * w1 + .35 * w2 + 1.4 * np.abs(P[:, 0])) * br
        nk = np.exp(-((P[:, 2] - 1.98) / .07) ** 2) * (np.abs(P[:, 0]) < .19) * tr; fold += nk * .0050 * crease((P[:, 2] + .3 * P[:, 1]) / .022 + .8 * w1 + .3 * w2) * br; s.h -= fold * lim; s.fold = fold * lim
        # the bend of each talon
        for sx in (1, -1):
            for q, *_ in S.DIGITS.values():
                q = np.array(q) * (sx, 1, 1); c = curve(q, 10); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; dd, k = cKDTree(c).query(P, distance_upper_bound=.05); i = np.flatnonzero(np.isfinite(dd)); u = L[k[i]] + ((P[i] - c[k[i]]) * unit(np.gradient(c, axis=0))[k[i]]).sum(1)
                j = [L[np.linalg.norm(c - x, axis=1).argmin()] for x in q[1:3]]; w = np.exp(-((u - j[0]) / .034) ** 2); s.h[i] -= .0048 * w * crease(u / .023 + .5 * w1[i] + .3 * w2[i]) * lim[i]
        # the face: skin drawn towards the sockets, long folds from the eyes to the teeth, the hood creased from the peak downwards
        q = s.q; hd = s.on('head') * s.hide * (1 - s.loose); g = np.zeros(len(P)); s.sock = np.full(len(P), .2); pu = undrift(P).astype(np.float32)
        for f, p, nn in S.HEAD.PITS: x = f(pu); dep = (q - p) @ np.array(nn); fr = step(-q[:, 1], .0, .05); s.sock = np.minimum(s.sock, np.where(fr < .1, .2, np.where((x < .007) & (dep < -.010), dep, np.maximum(x, .0005))))         # distance to a socket outside, depth inside
        for (p, nn, w, l, _), kn in zip(S.EYES.values(), (8, 9, 7)):
            D = q - np.array(p); r = np.sqrt((D[:, 0] / w) ** 2 + (D[:, 2] / l) ** 2); th = np.arctan2(D[:, 2] / l, D[:, 0] / w); fr = step(-q[:, 1], .02, .07);
            g += fr * .0062 * crease(th * kn / (2 * np.pi) + .7 * w1 + .55 * w2 + .5 * r) * step(s.sock, .004, .016) * step(-r, -3.0, -1.9) * br
        dn = step(-q[:, 1], .03, .10) * step(-q[:, 2], .030, .060) * step(q[:, 2], -.135, -.115); g += dn * .0034 * crease(q[:, 0] / .024 + .55 * w1 + .5 * w2 + 1.5 * q[:, 2]) * br
        an = np.arctan2(q[:, 0] + .02, -(q[:, 1] - .07)); up = step(q[:, 2], .075, .15); g += up * .0065 * crease(an * 15 / (2 * np.pi) + 1.0 * w1 + .35 * w2) * br * step(s.sock, .008, .03)
        ck = noise(P * (1.25, 1, .62) + .004 * np.c_[w2, w1, w2], .021, 3); ck2 = noise(P + .003 * np.c_[w1, w2, w1], .0105, 1, 2.); g += (.0030 * valley(ck, .13) * np.clip(.65 + .9 * w1, 0, 1.2) + .0013 * valley(ck2, .16)) * step(s.sock, .003, .010); jw = step(-q[:, 2], .23, .28); g += jw * .0060 * crease(q[:, 0] / .034 + .9 * w1 + .5 * w2) * br; s.h -= g * hd; s.fold += g * hd

    def marks(s):
        P = s.v; r = s.rng; z = P[:, 2]
        # hard growths: raised welts that have grown across the hide where it is struck and stretched most
        out = s.on('forearm', 'upperarm') * step(np.abs(P[:, 0]) / 1.0 - np.interp(z, (.9, 1.4, 1.9), (.56, .53, .40)), -.01, .05); back = s.on('trunk') * step(s.n[:, 1], .1, .6) * step(z, 1.5, 1.75); top = step(z, 1.86, 1.96) * s.on('trunk', 'upperarm')
        kn = sum(np.exp(-((P - np.array((.262 * q, -.12, .705))) ** 2).sum(1) / .085 ** 2) for q in (1, -1)); el = sum(np.exp(-((P - np.array((.54 * q, .12, 1.40))) ** 2).sum(1) / .08 ** 2) for q in (1, -1)); cr = s.on('head') * step(s.q[:, 2] + .5 * s.q[:, 1], .02, .12); sh = s.on('shin') * step(-s.n[:, 1], .3, .8) * .6
        s.hard = np.clip(.55 * out * (P[:, 0] > 0) + .5 * back + .7 * top * (P[:, 0] > 0) + .6 * kn + .6 * el + cr * .5 + sh * .6 + 1.2 * s.grown, 0, 1) * s.hide * (1 - s.loose) * step(s.sock, .015, .04); g = np.clip(s.hard * (noise(P, .12, 1, 9.) > -.15) + .02, 0, 1) * s.hide * (1 - s.loose) * step(s.sock, .015, .04)
        i = s.scatter(430, g * step(s.edge, .012, .030) + 1e-9); U = s.tangent(i, s.ax[i] * .4 + np.cross(s.n[i], s.ax[i]) * r.choice([-1, 1], len(i))[:, None] * .6 + r.normal(0, .35, (len(i), 3))); s.welt = s.strokes(P[i], U, r.uniform(.014, .046, len(i)), r.uniform(.0040, .0085, len(i)), r.uniform(.0018, .0050, len(i)), .55, .15)
        i = s.scatter(620, (g * .4 + s.grown) * step(s.edge, .016, .034) + 1e-9); s.knob = s.strokes(P[i], s.tangent(i, r.normal(0, 1, (len(i), 3))), r.uniform(.006, .013, len(i)), r.uniform(.0030, .0065, len(i)), r.uniform(.0012, .0034, len(i)), .2, .10)
        cr = noise(P * (1, 1, .6), .019, 1) ; s.h += s.grown * (.0030 * noise(P, .024, 4) - .0036 * valley(cr, .15))                                                 # the growths are cracked and crusted
        # old gouges
        i = s.scatter(46, s.hide * (1 - s.loose) * step(s.edge, .01, .03) * (1 - s.on('head')) + 1e-9); U = s.tangent(i, r.normal(0, 1, (len(i), 3)) + s.ax[i] * .6); s.gouge = s.strokes(P[i], U, r.uniform(.035, .095, len(i)), r.uniform(.0030, .0060, len(i)), -r.uniform(.0030, .0060, len(i)), .22, .45)
        # the tissue underneath: cords along the body, dried threads across them
        c = s.core * (1 - s.mouth); i = s.scatter(2600, c + 1e-9); ax = np.where((s.on('trunk') & (np.abs(P[:, 2] - 1.45) < .25))[:, None], np.cross(s.n, (0, 0, 1.)), s.ax); U = s.tangent(i, ax[i] + r.normal(0, .10, (len(i), 3)))
        s.h -= s.mouth * (.0060 * crease(s.q[:, 1] / .020 + 1.1 * w_(P)) + .0030 * valley(noise(P, .022, 1), .2))
        fb = noise(P - ax * (P * ax).sum(1)[:, None] * .84, .017, 2) + .35 * w_(P); s.h -= .0034 * valley(fb, .22) * c; s.cord = s.strokes(P[i], U, r.uniform(.05, .12, len(i)), r.uniform(.0048, .0095, len(i)), r.uniform(.0014, .0038, len(i)), .12, .30)

    def relief(s):
        s.growth(); s.wrinkles(); s.marks(); P = s.v; s.h += (.0052 * fbm(P, .065, 2) + .0018 * fbm(P, .015, 4, 2)) * s.hide * (1 - .6 * s.loose)
        t = s.tooth < .0025; g = .0008 * noise(P * (1, 1, .20), .0060, 3) + .0005 * noise(P, .004, 1); cl = s.claw < .0025; k = -.0011 * crease(noise(P * (1, 1, .35), .010, 5) * 2.2) - .0016 * valley(noise(P * (1, 1, .12), .013, 2), .14) + .0012 * noise(P, .022, 1)
        s.v = s.v + s.n * (np.clip(s.h, -.012, .012) * s.soft + g * t + k * cl)[:, None]; s.blind(); s.n = normals(s.v, s.f)

    def blind(s):
        """the eyeballs: the voxel grid leaves circular steps on a surface that faces it squarely, and circles read as a pupil. Each eye is made smooth, then collapsed
        into crooked folds that run right across it, like a dried grape"""
        s.fe = np.zeros(len(s.v))
        pu = undrift(s.v).astype(np.float32)
        for ball, turn in zip(S.eyeballs(), (.5, -.7, 1.0)):
            i = np.flatnonzero((s.eye < .0035) & (ball(pu) < .006) & (((s.v - s.v[np.argmin(np.where(s.eye < .002, ball(pu), 9))]) ** 2).sum(1) < .02)); k = s.eye[i] < .0015; x = s.v[i]; a = unit(s.n[i][k].mean(0)); t = unit(np.cross((0, 0, 1.), a)); b = np.cross(a, t); o = x[k].mean(0)
            u, h, z = [(x - o) @ e for e in (t, b, a)]; A = np.c_[np.ones(len(u)), u, h, u * u, u * h, h * h, (u * u + h * h) ** 2 * 1e2]; fit = A @ np.linalg.lstsq(A[k], z[k], rcond=None)[0]; wob = .0065 * noise(x, .022, 2) + .0025 * noise(x, .008, 3)
            fold = 0
            for an, off, wd, dp in ((turn, .004, .0042, .0046), (turn + .35, -.009, .0030, .0030), (turn - .28, .014, .0030, .0028), (turn + 1.25, .008, .0026, .0018)): fold = np.maximum(fold, dp * valley(u * np.sin(an) - h * np.cos(an) + wob - off, wd))
            m = np.clip((.0035 - s.eye[i]) / .0020, 0, 1); s.v[i] = x + a * ((np.clip(fit - z, -.004, .004) - fold) * m)[:, None]; s.fe[i] = np.maximum(s.fe[i], fold / .0046 * m)

    # ------------------------------------------------------------------------------------------------ colour
    def colour(s):
        P, q = s.v, s.q; lin = lambda c: np.where(np.array(c) / 255 < .04045, np.array(c) / 255 / 12.92, ((np.array(c) / 255 + .055) / 1.055) ** 2.4); mix = lambda c, d, w: c + (d - c) * np.clip(w, 0, 1)[:, None]; full = lambda c: np.tile(lin(c), (len(P), 1))
        b1, b2, b3 = fbm(P, .20, 0), fbm(P, .055, 1), fbm(P, .016, 3); run = noise(P * (1, 1, .18), .040, 3)
        plum, deep, ash, wine, horn, bone, dust = [lin(c) for c in ((66, 45, 74), (38, 25, 47), (86, 76, 94), (70, 33, 47), (118, 101, 119), (152, 137, 142), (84, 75, 80))]
        c = mix(full((66, 45, 74)), deep, .42 + 1.0 * b1 + .45 * b2); c = mix(c, ash, 1.1 * step(b1 * .6 + b2 * .5 + .25 * run, .10, .55)); c = mix(c, wine, .75 * step(noise(P, .17, 4, 2.) + .4 * b2, .22, .75))
        c = mix(c, dust, .30 * step(s.n[:, 2], .35, .95) * (.6 + b3)); c = mix(c, deep * .72, .75 * np.clip((s.wr + s.fold) / .0050, 0, 1)); c = mix(c, ash, .30 * np.clip(s.h / .004, 0, 1))
        c = mix(c, horn, .62 * np.maximum(s.welt, .8 * s.knob) * (.7 + .5 * b2)); c = mix(c, wine * .55, .85 * s.gouge); c = mix(c, ash * (.80 + .6 * np.clip(b2 + .8 * b3, -.5, 1))[:, None], .80 * s.grown); c = mix(c, bone * .80, .70 * s.grown * np.clip(s.h / .003, 0, 1)); c = mix(c, deep * .45, .80 * s.grown * np.clip(-s.h / .003, 0, 1)); s.rim = s.rim * (1 - .5 * s.grown)
        # torn edges: wine-red behind, then ridge upon ridge of pale horn
        c = mix(c, wine, .50 * np.exp(-((s.edge - .034) / .016) ** 2) * s.hide); c = mix(c, horn, 1.0 * np.exp(-(s.edge / (.0100 * np.clip(1 + 1.4 * b2 + 1.2 * b1, .15, 2))) ** 1.5) * (.85 + .3 * b2) * s.hide); c = mix(c, bone, .80 * np.exp(-(s.edge / .0065) ** 2) * (.75 + .5 * b3) * s.hide * (1 - .5 * s.loose)); c = mix(c, deep * .6, .75 * np.clip(-s.saw * 2.2, 0, 1)); c = mix(c, plum, .20 * s.loose)
        c = c * (1 - .55 * s.shade)[:, None]; rough = .80 - .20 * s.rim - .14 * np.maximum(s.welt, s.knob) + .06 * b2
        er = np.exp(-(np.clip(s.sock, 0, None) / .012) ** 1.2) * s.on('head') * s.hide; c = mix(c, wine * .45, .70 * er)                                       # raw and dark round the sockets
        lip = np.exp(-(s.tooth / .012) ** 1.3) * s.on('head') * s.hide; c = mix(c, wine * .55, .70 * lip); rough = rough - .22 * lip
        # underneath
        k = mix(full((17, 8, 18)), lin((46, 18, 34)), .50 * s.cord + .35 * b2 + .20 * b3); k = mix(k, lin((58, 36, 58)), .25 * step(s.cord, .75, 1.0)); k = k * (1 - .55 * step(-s.d, .016, .030) * (1 - s.cord))[:, None]; c = mix(c, k, s.core); rough = rough + (.68 - .12 * s.cord - rough) * s.core
        dp = step(q[:, 1], -.10, -.02) * s.mouth; c = mix(c, lin((8, 3, 6)), np.maximum(dp, .9 * s.mouth)); rough = rough + (.95 - rough) * s.mouth; th = np.clip(1.5 - s.thread / .003, 0, 1) * s.soft; c = mix(c, lin((44, 25, 32)), .85 * th)
        ins = step(-s.sock, .004, .020) * s.on('head') * (s.eye > .0012); c = mix(c, lin((13, 7, 13)), ins * .96); rough = rough + (.7 - rough) * ins                    # inside the sockets
        x = q - np.array((0, -.06, -.185)); inn = step(-(s.n @ S.HR * unit(x)).sum(1), -.30, .05) * (np.abs(q[:, 0]) < .195) * step(-q[:, 2], .085, .105) * step(q[:, 2], -.315, -.290) * step(q[:, 1], -.215, -.150) * step(-q[:, 1], -.12, -.08) * s.soft; c = mix(c, lin((20, 8, 14)), .92 * inn); rough = rough + (.75 - rough) * inn      # the inner side of the cheeks
        bare = step(-s.claw, -.052, -.012) * s.soft * (.75 + .4 * b2); c = mix(c, lin((24, 15, 22)), .88 * bare); rough = rough - .20 * bare                                          # fingers and toes blacken towards the claws
        # claws: black horn, worn grey at the tip
        w = np.clip(1.5 - s.claw / .0022, 0, 1); tip = np.clip(noise(P * (1, 1, .22), .008, 2) * .6 + .35, 0, 1); hc = mix(full((23, 17, 20)), lin((96, 80, 68)), .62 * tip * np.clip(.7 + 1.6 * b2, .1, 1.4)); hc = mix(hc, lin((14, 9, 12)), .85 * valley(noise(P * (1, 1, .12), .013, 2), .16)); hc = mix(hc, lin((60, 34, 34)), .45 * step(b3, .10, .5)); c = mix(c, hc, w); rough = rough + (.60 + .14 * b3 - rough) * w                       # worn, streaked, dull
        # teeth: brown at the root, dirty ivory, cracked; no two the same shade
        w = np.clip(1.5 - s.tooth / .0020, 0, 1); T = S.teeth(); own = np.zeros(len(P)); dist = np.full(len(P), 9.); al = np.zeros(len(P)); ix = np.flatnonzero(w > 0); pu = undrift(P[ix]).astype(np.float32); rr = np.random.default_rng(2).uniform(-1, 1, len(T))
        for j, (_, f) in enumerate(T):
            a, e = f.q[0, :3], f.q[-1, :3]; t = np.clip((pu - a) @ (e - a) / ((e - a) @ (e - a)), 0, 1); dd = np.linalg.norm(pu - a - t[:, None] * (e - a), axis=1); m = dd < dist[ix]; dist[ix[m]] = dd[m]; own[ix[m]] = rr[j]; al[ix[m]] = t[m]
        tc = mix(full((132, 115, 94)), lin((66, 46, 38)), .42 + .34 * own + .6 * b3 + .4 * b2); tc = mix(tc, lin((40, 20, 22)), step(-al, -.52, -.12)); tc = mix(tc, lin((58, 40, 32)), .60 * np.exp(-(noise(P * (1, 1, .16), .0065, 5) / .10) ** 2)); c = mix(c, tc, w); rough = rough + (.30 - rough) * w
        # the eyes: dead, clouded, dried at the edge; no pupil, nothing that glows
        w = np.clip(1.6 - s.eye / .0012, 0, 1) * s.on('head'); cl = fbm(P, .020, 2); ec = mix(full((124, 114, 110)), lin((70, 59, 66)), .40 + 1.1 * cl + .5 * b3); rim = np.zeros(len(P))
        for p, nn, ww, l, _ in S.EYES.values(): D = q - np.array(p); r = np.sqrt((D[:, 0] / ww) ** 2 + (D[:, 2] / l) ** 2) + .55 * noise(P, .024, 1); rim = np.maximum(rim, np.where(r < 1.6, step(r, .60, 1.25), 0))   # blotchy: a round edge would look like an iris
        ec = mix(ec, lin((74, 34, 42)), .55 * np.exp(-(noise(P, .012, 4) / .10) ** 2)); ec = mix(ec, lin((26, 14, 22)), np.maximum(.75 * rim, .75 * s.fe)); c = mix(c, ec, w); rough = rough + (.62 - rough) * w; s.eyem = w
        c = c * (1 + .12 * b3 + .06 * b2)[:, None]; return np.clip(c, 0, 1), np.clip(rough, .08, .95)


if __name__ == '__main__':
    t0 = time.time(); s = Skin(np.load(sys.argv[1])); print('skin on', len(s.v), f'dark tissue {s.core.mean():.2f}', f'{time.time() - t0:.0f} s', flush=True); s.relief(); print('relief', f'{time.time() - t0:.0f} s', flush=True); c, r = s.colour(); w = np.clip(1.5 - np.minimum(s.tooth, s.claw) / .002, 0, 1)
    np.savez(sys.argv[2], v=s.v.astype(np.float32), f=s.f, c=c.astype(np.float32), r=r.astype(np.float32), n=s.n.astype(np.float32), micro=((1 - np.maximum(w, s.eyem)) * (1 - .45 * s.core)).astype(np.float32), eye=np.zeros(len(s.v), np.float32), hide=s.hide.astype(np.float32), core=s.core.astype(np.float32), rim=s.rim.astype(np.float32), eyem=s.eyem.astype(np.float32)); print('done', f'{time.time() - t0:.0f} s')

"""ASTRA R08, third round: everything that is open - his old wounds, the seams where he bends, the holes round the rods, the hollow arm ends, the rent over the spine.  Called by f_form.py"""
import numpy as np
import r_lib as R
from f_form import X, Z, SHELL, cavity, carve, chain, shards_, streak, wounds

DEEP = {0: .072, 2: .060, 4: .046, 5: .036, 10: .052, 12: .056}                 # the large ones go deeper (the others by their size)


def band(G, S, D, Fl, c, T, lo, w, share, seed, g=None, r=.30, face=None, depth=.030):
    """a seam round a limb: the two edges of plate have slid apart, more here, less there.  share: how much of the way round is open; face: (direction, how much more it opens there)"""
    c, T = np.asarray(c, np.float32), R.unit(T).astype(np.float32); sl = G.box(c - r, c + r); F_ = S['Fm'][sl]; k_ = np.abs(F_) < .09; P = G.pts(sl)[k_]; q = P - c; t = q @ T + lo + .030 * R.fbm(P, 7, 2, seed) + .007 * R.noise(P, 34, seed + 1); n = .5 + .62 * R.noise(P, 6.5, seed + 2)
    if face is not None: v = q - (q @ T)[..., None] * T; n = n + face[1] * (v @ R.unit(face[0]).astype(np.float32)) / np.maximum(np.linalg.norm(v, axis=-1), 1e-3)
    e = w * np.clip((n - (1 - share)) / .45, -.5, 1.15) - np.abs(t); e = shards_(P, F_[k_], e.astype(np.float32), seed + 3, .05, .016); e = np.where(np.linalg.norm(q, axis=-1) < r - .01, e, -.2); E_ = np.full(F_.shape, -.2, np.float32); E_[k_] = e; cavity(G, S['Fm'], D, Fl, sl, E_, T if g is None else g, depth, seed, .012)


def seam(G, S, D, Fl, a, b, r, seed, g, depth=.030):
    """an open, uneven gap along the line where two blocks meet"""
    (s1, d1), (s2, d2) = a, b; sl = tuple(slice(max(i.start, j.start), min(i.stop, j.stop)) for i, j in zip(s1, s2))
    if any(q.stop <= q.start for q in sl): return
    c = lambda s0, d0: d0[tuple(slice(q.start - o.start, q.stop - o.start) for q, o in zip(sl, s0))]; h_ = np.hypot(c(s1, d1), c(s2, d2)); k_ = h_ < .10; P = G.pts(sl)[k_]; e = r * (1 + .75 * R.noise(P, 8, seed) + .25 * R.noise(P, 37, seed + 1)) - h_[k_]; e = shards_(P, S['Fm'][sl][k_], e.astype(np.float32), seed + 2, .045, .5 * r) if r > .015 else e; E_ = np.full(h_.shape, -.2, np.float32); E_[k_] = e; cavity(G, S['Fm'], D, Fl, sl, E_, g, depth, seed, .006)


def body(G, m, S, D, Fl):
    J, tp, ax, bk, pt = S['J'], S['tp'], S['ax'], S['bk'], S['part']; W = [w for p in m.parts if p['group'] == 'body' for w in wounds(p)]
    for i, w in enumerate(W):
        if i in DEEP: w['depth'] = DEEP[i]
    ends = [i for i, w in enumerate(W) if not w['strands'] and w['part'].startswith('arm')]; carve(G, S['Fm'], D, Fl, [w for i, w in enumerate(W) if i not in ends])
    # the rent over the spine
    at = lambda p: S['Fm'][tuple(np.round((p - G.lo) / G.h).astype(int))]
    q = tp(.605, -.010); d = next(d for d in np.arange(0, .7, .004) if at(q + bk * d) > 0); S['rent'] = dict(c=q + bk * d, a=R.unit(ax + X * -.12), n=bk, L=.275, W=.066, part='torso', strands=True, spine=True, depth=.050); carve(G, S['Fm'], D, Fl, [S['rent']], base=90)
    # nape and pelvis: only pieces of plate are left
    for n, share, g, sd in (('neck', .60, (0, -.62, .55), 530), ('pelvis', .30, (0, -.2, 1.), 540)):
        sl, d = pt[n]; F_ = S['Fm'][sl]; k_ = (np.abs(F_) < .09) & (d < F_ + .006); P = G.pts(sl)[k_]; e = .11 * (share - .5 + .62 * R.fbm(P, 4.2, 2, sd)); E_ = np.full(F_.shape, -.2, np.float32); E_[k_] = shards_(P, F_[k_], e.astype(np.float32), sd, .07, .030); cavity(G, S['Fm'], D, Fl, sl, E_, R.unit(g), .030, sd + 1, .010)
    seam(G, S, D, Fl, pt['torso'], pt['pelvis'], .030, 545, (0, -.3, 1.), .034)
    # round every rod the plate is burst
    for i, r in enumerate(q for q in m.info['rods'] if q['host'] != 'skull'):
        c, d = np.asarray(r['base'], float), R.unit(r['dir']); sl = G.box(c - .13, c + .13); P = G.pts(sl); q = P - c.astype(np.float32); t = q @ d.astype(np.float32); v = q - t[..., None] * d.astype(np.float32); rho = np.linalg.norm(v, axis=-1); u = R.unit(np.cross(d, Z if abs(d[2]) < .9 else X)); an = np.arctan2(v @ np.cross(d, u).astype(np.float32), v @ u.astype(np.float32)); rg = np.random.default_rng(70 + i); ph = rg.uniform(0, 6.28, 2); e = r['r'] + .010 + .024 * np.abs(np.sin(1.5 * an + ph[0])) ** 2.5 + .012 * np.abs(np.sin(2.5 * an + ph[1])) ** 4 + .008 * R.noise(P, 22, 500 + i) - rho; cavity(G, S['Fm'], D, Fl, sl, np.where(np.abs(t) < .11, e, -.2).astype(np.float32), d, .026, 510 + 3 * i, .008)
    # seams where he bends
    A, B = (np.array(S[k], float) for k in 'AB'); sR, eR, sL, eL = J['shoulder_R'], J['elbow_R'], J['shoulder_L'], J['elbow_L']
    band(G, S, D, Fl, sR + (eR - sR) * .36, eR - sR, 0, .030, .58, 600, face=(X, .25)); band(G, S, D, Fl, sL + (eL - sL) * .42, eL - sL, 0, .026, .50, 606, face=(-X, .2))
    band(G, S, D, Fl, eR, R.unit(eR - A[2]) + R.unit(A[4] - eR), 0, .046, .62, 612, face=((.25, -1, .1), .55), depth=.040); band(G, S, D, Fl, eL, R.unit(eL - B[1]) + R.unit(B[3] - eL), 0, .036, .50, 618, face=((0, -1, 0), .55), depth=.034)
    for n, (k, sd) in enumerate((('R', -1), ('L', 1))):
        hp, kn, an, to = (J[q + k] for q in ('hip_', 'knee_', 'ankle_', 'toe_')); up, dn = R.unit(hp - kn), R.unit(an - kn); td = R.unit((to - an) * (1, 1, 0))
        seam(G, S, D, Fl, pt['torso'], pt['thigh_' + k], .034, 630 + n, up, .036); seam(G, S, D, Fl, pt['thigh_' + k], pt['shin_' + k], .024, 640 + n, up, .034); seam(G, S, D, Fl, pt['shin_' + k], pt['ankle_' + k], .020, 650 + n, dn, .028); seam(G, S, D, Fl, pt['ankle_' + k], pt['foot_' + k], .009, 660 + n, td, .016)
        for i, t in enumerate(pt['toes_' + k]): seam(G, S, D, Fl, pt['foot_' + k], t, .0095, 670 + 5 * n + i, td, .018)
        # the gaps between the toes run back over the instep
        heel = np.array([an[0], an[1], 0.]) - td * .10; si = np.cross(Z, td); fl = S['foot'][k]; rt = np.random.default_rng(80 + n)
        for i in (-1, 0, 1): c = heel + td * (fl - .15 - .035) + si * i * .084; u = np.stack([R.unit(si + td * i * .10), R.unit(td - si * i * .10), Z]); l = rt.uniform(.050, .085); sl, h = G.func(c - .22, c + .22, lambda P: R.obox(P, c - td * l * .6, u, (.0070, .04 + l, .16), .003) + .004 * R.noise(P, 21, 690 + i)); D[sl] = np.maximum(D[sl], np.where(S['Fm'][sl] > -.030, -h, -9))
    # arm ends: the long arm is a torn, hollow sleeve with muscle inside, the short one is stove in
    for n, pts, hf, dp in (('long', A, (.112, .188), .30), ('short', B, (.098, .140), .13)):
        b = pts[-1]; T = R.unit(pts[-1] - pts[-2]); u = R.unit(X - (X @ T) * T); M = np.array([u, np.cross(T, u), T], np.float32); r = .36; sl = G.box(b - r, b + r); P = G.pts(sl); q = (P - b.astype(np.float32)) @ M.T; an = np.arctan2(q[..., 1], q[..., 0]); j = .014 * R.fbm(P, 9, 3, 41); wd = 1 - .30 * R.step(0, 1, -q[..., 2] / dp); rr = ((np.abs(q[..., 0]) / (hf[0] * wd)) ** 3.5 + (np.abs(q[..., 1]) / (hf[1] * wd)) ** 3.5) ** (1 / 3.5); hole = np.maximum((rr - 1) * hf[0] + j + .010 * streak(P, T, 43), -(q[..., 2] + dp + 2.5 * j)); near = q[..., 2] > -dp - .06; D[sl] = np.maximum(D[sl], np.where(near, -hole, -9)); rim = np.where(q[..., 2] > -.20, q[..., 2] - (.014 - .050 * np.abs(np.sin(an * 2.5 + 1.5 * R.noise(P, 6, 51))) ** 1.5 - .034 * np.abs(R.noise(P, 15, 52))), -9); D[sl] = np.maximum(D[sl], rim).astype(np.float32); fl = (np.abs(hole) < 1.6 * G.h) & (q[..., 2] < -.055 - 2 * j); Fl[sl] = np.maximum(Fl[sl], fl)
        rg = np.random.default_rng(7 if n == 'long' else 8)
        for i in range(9 if n == 'long' else 6):                # what is left of the muscle inside: torn cords of different lengths
            a = rg.uniform(0, 6.28); f = rg.uniform(.15, .78) ** .6; o = M[0] * np.cos(a) * hf[0] * f + M[1] * np.sin(a) * hf[1] * f; l = rg.uniform(.35, .86) * dp; t = np.linspace(0, 1, 6)[:, None]; Pl = b - T * (dp + .03) + o * .8 + (T * l + o * .25) * t + rg.normal(0, .006, (6, 3)); rad = rg.uniform(.018, .030) * (1 - .62 * t[:, 0] ** 2); s_, d_ = chain(G, Pl, rad); S['Fr'][s_] = np.minimum(S['Fr'][s_], d_); S['raw'].append((Pl, rad))

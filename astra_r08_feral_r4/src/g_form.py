"""ASTRA R08, feral rework, fourth round: the body's form (round 3's, with the short arm cut off).  Muscle masses -> tears -> broken iron plates over them -> bone; everything is one closed surface.
    python g_form.py [STEP]      -> work/form_body.npz (V, Q, mat 0 iron / 1 flesh / 2 bone, and guides for the surface)"""
import os, pickle, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy import ndimage as ND
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_plan as G  # noqa: E402
T0 = time.time(); say = lambda *a: print(f'{time.time() - T0:6.1f}', *a, flush=True)
# plate size, and how much longer than wide (along the part)
SIZE = dict(trunk=(.235, 1.1), hump=(.245, 1.2), shoulder=(.205, 1.2), neck=(.10, 1.5), armR=(.175, 1.8), foreR=(.200, 1.9), armL=(.145, 1.6), foreL=(.145, 1.8), legR=(.135, 1.8), legL=(.135, 1.8), foot=(.115, 1.4), head=(.085, 1.1))


def chain(g, P, r, n=10, m=.125, rough=None):
    """distance to a tapering tube through the points, in its own part of the grid"""
    q = R.spline(np.c_[P, r], n) if len(P) > 2 else np.linspace(np.r_[P[0], r[0]], np.r_[P[-1], r[-1]], max(2, n // 3)); p, r = q[:, :3], np.maximum(q[:, 3], .002); sl = g.box(p.min(0) - r.max() - m, p.max(0) + r.max() + m); o = np.full([s.stop - s.start for s in sl], g.far, np.float32); lo = g.lo + np.array([s.start for s in sl]) * g.h
    for i in range(len(p) - 1):
        e = m + max(r[i], r[i + 1]); a = np.clip(np.floor((np.minimum(p[i], p[i + 1]) - e - lo) / g.h).astype(int), 0, o.shape); b = np.clip(np.ceil((np.maximum(p[i], p[i + 1]) + e - lo) / g.h).astype(int) + 1, 0, o.shape); s = tuple(slice(x, y) for x, y in zip(a, b)); X = np.stack(np.meshgrid(*[lo[k] + np.arange(a[k], b[k]) * g.h for k in range(3)], indexing='ij'), -1).astype(np.float32); o[s] = np.minimum(o[s], R.capsule(X, p[i], p[i + 1], r[i], r[i + 1]))
    return sl, o


def near(P, lines):
    """nearest point on a set of polylines: distance, which line, position along it (metres), direction"""
    a = np.concatenate([l[:-1] for l in lines]); b = np.concatenate([l[1:] for l in lines]); num = np.concatenate([np.full(len(l) - 1, i) for i, l in enumerate(lines)]); s0 = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))][:-1] for l in lines]); d, j = cKDTree((a + b) / 2).query(P, min(6, len(a)), workers=-1); best = np.full(len(P), 9.); n, s, c, t = np.zeros(len(P), int), np.zeros(len(P)), np.zeros((len(P), 3)), np.zeros((len(P), 3))
    for k in range(j.shape[1]):
        q = j[:, k]; e = b[q] - a[q]; u = np.clip(((P - a[q]) * e).sum(1) / (e * e).sum(1), 0, 1); x = a[q] + u[:, None] * e; w = np.linalg.norm(P - x, axis=1); ok = w < best; best[ok] = w[ok]; n[ok] = num[q[ok]]; l = np.linalg.norm(e[ok], axis=1); s[ok] = s0[q[ok]] + u[ok] * l; c[ok] = x[ok]; t[ok] = e[ok] / l[:, None]
    return best, n, s, c, t


def snap(P, D, lo, h, n=12):
    """points moved onto the zero level of a field"""
    P = np.array(P, float); at = lambda p: ND.map_coordinates(D, ((p - lo) / h).T, order=1, mode='nearest'); E = np.eye(3) * h * 1.5; g = lambda p: R.units(np.stack([at(p + e) - at(p - e) for e in E], 1))
    for _ in range(n): P = P - g(P) * np.clip(at(P), -.06, .06)[:, None] * .8
    return P, g(P)


def tears(P, TT):
    """signed distance to the nearest tear (inside negative), which one, and the place along it"""
    d, n, s, c, t = np.full(len(P), .5, np.float32), np.zeros(len(P), np.int16), np.zeros(len(P), np.float32), None, None
    for i, q in enumerate(TT):
        L = R.spline(np.c_[q['P'], q['W']], 16); tr = cKDTree(L[:, :3]); x, j = tr.query(P, distance_upper_bound=L[:, 3].max() + .16, workers=-1); ok = np.flatnonzero(j < len(L)); w = x[ok] - L[j[ok], 3]; u = w < d[ok]; d[ok[u]] = w[u]; n[ok[u]] = i; s[ok[u]] = j[ok[u]] / 15
    return d, n, s


def groups(C, N, g, rg, size, p=.62, most=3):
    """neighbouring cells that are one and the same sheet of iron"""
    n = len(C); up = np.arange(n); size = np.broadcast_to(size, n); cnt = np.ones(n, int); T = cKDTree(C)
    def top(i):
        while up[i] != i: i = up[i]
        return i
    for i in rg.permutation(n):
        if rg.random() > p: continue
        j = np.array([q for q in T.query_ball_point(C[i], size[i] * 1.9) if q != i and N[q] @ N[i] > .55])
        if not len(j): continue
        e = R.units(C[j] - C[i]); k = j[np.argmax(np.abs(e @ g[i]) + .25 * rg.random(len(j)))]; a, b = top(i), top(k)
        if a != b and cnt[a] + cnt[b] <= most: up[b] = a; cnt[a] += cnt[b]
    return np.unique([top(i) for i in range(n)], return_inverse=True)[1]


def plates(P, Fs, N, td, S, rg, k=1., peel=.034):
    """broken iron over a smooth mass: distance to the metal.  Sheets that lie over one another or are cracked apart, flatter than what they cover, bent up where the body has burst them.
    P points near the mass, Fs distance to it, N its outward direction there, td distance to the tears, S the cells' middles with direction, size, sheet"""
    w = P + .024 * k * np.stack([R.fbm(P, 4.5 / k, 2, 300 + i) for i in range(3)], -1) + .0070 * k * np.stack([R.noise(P, 24 / k, 310 + i) for i in range(3)], -1) + .0038 * k * np.stack([R.noise(P, 66 / k, 315 + i) for i in range(3)], -1); Q = w - N * Fs[:, None] * .8; C, CN, CG, CS, gr = S['C'], S['N'], S['g'], S['s'], S['grp']; _, j = cKDTree(C).query(Q, min(12, len(C)), workers=-1); d = np.empty(j.shape, np.float32)
    for c_ in range(j.shape[1]): q = j[:, c_]; e = Q - C[q]; al = (e * CG[q]).sum(1); d[:, c_] = np.sqrt(np.maximum((e * e).sum(1) - al ** 2 * (1 - 1 / CS[q, 1] ** 2), 0)) / CS[q, 0] + .6 * np.maximum(.3 - (N * CN[q]).sum(1), 0)
    r = np.arange(len(P)); a = d.argmin(1); i = j[r, a]; gi = gr[i]; d2 = np.where(gr[j] == gi[:, None], 9., d); b = d2.argmin(1); o = j[r, b]; go = gr[o]; edge = np.clip((d2[r, b] - d[r, a]) * .5 * CS[i, 0] * .9, 0, .5); wound = np.exp(-np.maximum(td, 0) / (.040 * k + .35 * np.asarray(peel))); cu = np.clip(.55 + .9 * R.noise(P, 6.5 / k, 320), 0, 1.3); nz = [R.noise(P, f / k, s_) for f, s_ in ((20, 322), (30, 323), (40, 324), (9, 321))]; rag = td + .024 * k * R.fbm(P, 11 / k, 3, 325) + .010 * k * np.abs(R.noise(P, 52 / k, 326)); lo_, hi_ = np.minimum(gi, go), np.maximum(gi, go); h_ = np.modf(np.abs(np.sin(lo_ * 12.9898 + hi_ * 78.233)) * 43758.5453)[0]; lap = h_ < .62; best = np.full(len(P), 9., np.float32); tp = np.zeros(len(P), np.float32)
    for q, g_, other, e in ((i, gi, go, edge), (o, go, gi, -edge)):
        over = S['pr'][g_] > S['pr'][other]; pl = ((P - C[q]) * CN[q]).sum(1); f = Fs + np.clip(pl - Fs, -.024 * k, .010 * k) * .45; up = S['off'][g_] + S['lift'][g_] + np.clip(((P - S['mid'][g_]) * S['tilt'][g_]).sum(1), -.02 * k, S['rise'][g_]) + peel * k * wound * cu + np.where(lap & over, .016 * k * np.exp(-np.abs(e) / (.055 * k)), 0) + .012 * k * np.exp(-np.maximum(e, 0) / (.018 * k)) * np.clip(nz[3] - .1, 0, 1) * 1.6; th = np.maximum(S['th'][g_] + .004 * k * nz[0], S['min']); body = np.maximum(f - up - th, up - .003 * k * (1 + .6 * nz[1]) - f); gap = np.where(lap, np.where(over, -.030 * k - .012 * k * nz[2], -.016 * k), S['gap'][g_] + .0035 * k * nz[2]); D = np.maximum(np.maximum(body, gap - e), .004 * k - rag); D = np.where(S['gone'][g_], .2, D); w_ = D < best; best[w_] = D[w_]; tp[w_] = (up + th)[w_]; i = np.where(w_, q, i) if q is o else i
    return best, gr[i], edge, tp


def sheets(S, rg, k=1.):
    """what each whole sheet has of its own"""
    g = S['grp']; n = g.max() + 1; cnt = np.bincount(g); S['mid'] = np.stack([np.bincount(g, S['C'][:, a]) for a in range(3)], 1) / cnt[:, None]; first = np.array([np.flatnonzero(g == x)[0] for x in range(n)]); S['pr'] = rg.random(n); S['part_g'] = S['part'][first]
    for q in ('lift', 'tilt', 'th', 'off', 'gap', 'gone'): S[q] = S[q][first]
    return S


def seed(V, N, parts, td, rg, size):
    """middles of the plates, spread over the surface with each part's own spacing"""
    rad = np.array([size[p][0] for p in parts]); order = rg.permutation(len(V)); t = cKDTree(V); free = np.ones(len(V), bool); o = []
    for i in order:
        if not free[i]: continue
        o.append(i); q = np.array(t.query_ball_point(V[i], rad[i] * .92 * rg.uniform(.75, 1.25))); free[q] = False
    return np.array(o)


def layout(G, K, sd_, lo, hi, h0, h):
    """where every plate of iron sits, and its own turn, lift and thickness"""
    ms = [dict(q, L=R.spline(np.c_[q['P'], q['R']], 12) if len(q['P']) > 2 else np.linspace(np.r_[q['P'][0], q['R'][0]], np.r_[q['P'][-1], q['R'][-1]], 6)) for q in G.M]; co = R.Grid(lo, hi, h0, .14); [co.add(chain(co, q['P'], q['R']), K.get(q['part'], .075)) for q in ms]; V0, Q0 = R.nets(co.D, co.lo, h0); N0 = R.normals(V0, Q0); mn = near(V0, [q['L'][:, :3] for q in ms]); part = np.array([ms[i]['part'] for i in mn[1]]); TT = []
    for q in G.T: L = R.spline(np.c_[q['P'], q['W']], 9); p, nn = snap(L[:, :3], co.D, co.lo, h0) if q['n'] != 'rod' else (L[:, :3], np.tile([0, 0, 1.], (9, 1))); TT.append(dict(q, P=p, W=L[:, 3], N=nn))
    rg = np.random.default_rng(sd_); td0, tn0, _ = tears(V0, TT); i = seed(V0, N0, part, td0, rg, SIZE); ax = mn[4][i]; up = np.array([0, .45, 1.]); gr = np.where(np.isin(part[i], ['trunk', 'hump'])[:, None], up, ax); gr = R.units(gr + rg.normal(0, .25, gr.shape)); gr = R.units(gr - (gr * N0[i]).sum(1)[:, None] * N0[i]); n = len(i); sz = np.array([SIZE[p] for p in part[i]]); big = np.isin(part[i], ['trunk', 'hump', 'shoulder', 'foreR']); small = part[i] == 'foot'
    kind = rg.random(n); lift = np.where(kind < .12, .017, np.where(kind < .36, .008, 0)) * np.where(small, .25, np.where(big, 1.15, .8)); tl = R.units(np.cross(N0[i], rg.normal(0, 1, (n, 3)))) * (rg.uniform(.01, .09, n) * np.where(small, .5, 1))[:, None]
    S = dict(C=V0[i].astype(float), N=R.units(N0[i] + rg.normal(0, .05, (n, 3))), g=gr, s=sz * np.c_[rg.uniform(.8, 1.25, n), np.ones(n)], lift=lift, th=rg.uniform(.010, .019, n) * np.where(small, .55, 1), off=np.full(n, -.004), tilt=tl, gap=rg.uniform(.0004, .0036, n) * np.where(small, .6, 1), gone=np.isin(part[i], ['neck']) & (rg.random(n) < .8), part=part[i]); S['grp'] = groups(S['C'], S['N'], gr, rg, sz[:, 0]); S = sheets(S, rg); q = rg.random(len(S['mid'])) < .22; w = np.isin(S['part_g'], ['hump', 'shoulder', 'trunk', 'foreR']); S['rise'] = np.where(q & w, np.where(np.isin(S['part_g'], ['trunk']), .030, .055), .03); S['tilt'] = S['tilt'] * np.where(q & w, 3.0, 1)[:, None]; S['min'] = max(.009, 1.5 * h); return S, TT, rg


def neck_plates(S, co, ms, TT, h0, h):
    """round 2's plates without those of its neck, and the new neck's own: small, overlapping like tiles, most of them gone"""
    V0, Q0 = R.nets(co.D, co.lo, h0); N0 = R.normals(V0, Q0); mn = near(V0, [q['L'][:, :3] for q in ms]); part = np.array([ms[i]['part'] for i in mn[1]]); ok = np.flatnonzero(part == 'neck'); V, N, ax = V0[ok], N0[ok], mn[4][ok]; rg = np.random.default_rng(31); i = seed(V, N, np.full(len(V), 'neck'), None, rg, dict(neck=(.120, 1))); n = len(i); g = R.units(ax[i] + rg.normal(0, .35, (n, 3))); g = R.units(g - (g * N[i]).sum(1)[:, None] * N[i])
    X = dict(C=V[i].astype(float), N=R.units(N[i] + rg.normal(0, .07, (n, 3))), g=g, s=np.c_[.120 * rg.uniform(.75, 1.3, n), np.full(n, 1.35)], lift=rg.choice((0., .010, .022), n, p=(.4, .35, .25)), th=rg.uniform(.010, .017, n), off=np.full(n, .002), tilt=R.units(np.cross(N[i], rg.normal(0, 1, (n, 3)))) * rg.uniform(.05, .28, n)[:, None], gap=rg.uniform(.001, .005, n), gone=np.zeros(n, bool), part=np.full(n, 'neck')); X['grp'] = groups(X['C'], X['N'], g, rg, X['s'][:, 0], .45, 2); X = sheets(X, rg); m = len(X['mid']); X['gone'] = np.array([not G.keep(c, u) for c, u in zip(X['mid'], rg.random(m))]); X['rise'] = np.full(m, .05)
    k = S['part'] != 'neck'; o = dict(S); n0 = len(S['mid'])
    for q in ('C', 'N', 'g', 's', 'part'): o[q] = np.concatenate([S[q][k], X[q]])
    o['grp'] = np.concatenate([S['grp'][k], X['grp'] + n0])
    for q in ('mid', 'pr', 'part_g', 'lift', 'tilt', 'th', 'off', 'gap', 'gone', 'rise'): o[q] = np.concatenate([S[q], X[q]])
    return o


def bundle(q):
    """a muscle as the bundles it is made of, wound round one another"""
    L = R.spline(np.c_[q['P'], q['R']], 14); T, X, Y = R.frames(L[:, :3], (.3, .2, 1)); t = np.linspace(0, 1, 14); rg = np.random.default_rng(len(q['n']) * 7 + int(abs(q['P']).sum() * 100)); o = []
    for i in range(q['fas']): a = 2 * np.pi * (i / q['fas'] + q['tw'] * t) + rg.uniform(-.25, .25) + .25 * np.sin(t * 5 + i * 2.1); w = L[:, 3] * (.64 + .10 * np.sin(t * 4 + i)) ; r = L[:, 3] * rg.uniform(.34, .50) * (.86 + .22 * np.sin(np.pi * t)); o.append((L[:, :3] + (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * w[:, None], r))
    return o


def stump(q, g, F, I, Bn, h):
    """the forearm hacked through: bundles of muscle torn off at different lengths, two splintered bones, sinews hanging out, the iron sleeve burst open round it"""
    c, ax, fc, x, y = (q[k] for k in ('c', 'axis', 'face', 'x', 'y')); sl = g.box(c - .30, c + .30); X = g.pts(sl); pl = ((X - c) @ fc).astype(np.float32); ins = lambda a, d: c + d * (np.cos(np.radians(a)) * x + np.sin(np.radians(a)) * y); k = -(x @ fc) / (ax @ fc), -(y @ fc) / (ax @ fc); on = lambda p: p + ax * (((p - c) @ x) * k[0] + ((p - c) @ y) * k[1])          # a place in the plane of the cut
    near_ = np.linalg.norm(X - c, axis=-1) < .29; base = pl + .016 + .012 * R.fbm(X, 15, 2, 700) + .008 * R.noise(X, 48, 701); F[sl] = np.where(near_, np.maximum(F[sl], base), F[sl]); S = R.Grid(g.lo, g.hi_, h, .12)
    dx, dy = (X - c) @ x, (X - c) @ y; th = np.arctan2(dy, dx); ring = np.stack([np.cos(th), np.sin(th), 0 * th], -1); rim = np.interp(np.degrees(th) % 360, *np.array(q['rim'], float).T, period=360) + .014 * R.noise(ring, 5.5, 704) + .010 * np.abs(R.noise(X, 30, 705)) + .005 * R.noise(X, 75, 706); I[sl] = np.where(near_, np.maximum(I[sl], pl - rim), I[sl])          # the torn edge of the iron: tongues and notches
    for i, (a, d, r, o) in enumerate(q['mus']):                                   # packed tight, every bundle hacked off where the blade went through it, a little proud or a little drawn back
        p = on(ins(a, d)); s_, d_ = chain(g, np.array([p - ax * .11, p + ax * .09]), np.array([r, r]), n=6, m=.06); Y = g.pts(s_); v = Y - p; rr = np.linalg.norm(v - (v @ ax)[..., None] * ax, axis=-1) / r; cut_ = ((Y - c) @ fc) - o + .006 * np.clip(rr, 0, 1.3) ** 2 - .006 * R.noise(Y, 34, 720 + i) - .0035 * R.noise(Y, 110, 740 + i); S.D[s_] = R.smin(S.D[s_], np.maximum(d_, cut_), .0045)
    F[sl] = np.minimum(F[sl], np.where(near_, S.D[sl], .12))
    for i, (a, d, r, l) in enumerate(q['cords']):
        p = on(ins(a, d)); t = np.linspace(0, 1, 5); rg = np.random.default_rng(70 + i); P = np.array([p - ax * .05, p + ax * .02, p + ax * .045 + (0, 0, -.25 * l), p + ax * .05 + (0, 0, -.62 * l) + rg.normal(0, .008, 3), p + ax * .045 + (0, 0, -l) + rg.normal(0, .014, 3)]); s_, d_ = chain(g, P, r * np.array([1.8, 1.3, .9, .7, .35]), n=24, m=.05); F[s_] = R.smin(F[s_], d_, .004)
    for i, b in enumerate(q['bones']):                                            # snapped, not cut: blunt, splintered all round, the marrow open
        p = on(c + b['at'][0] * x + b['at'][1] * y); e = R.unit(ax + b['lean'][0] * x + b['lean'][1] * y); t = p + e * b['out']; s_, d_ = chain(g, np.array([p - ax * .14, p, t + e * .08]), np.array([b['r'][0], b['r'][0], b['r'][1]]), n=14, m=.05); Y = g.pts(s_); v = Y - t; h_ = v @ e; rd = v - h_[..., None] * e; an = np.arctan2(rd @ y, rd @ x); rg_ = np.stack([np.cos(an), np.sin(an), 0 * an], -1); end = h_ - .014 * R.noise(rg_, 2.6, 710 + i) - .009 * R.noise(rg_, 6., 712 + i) - sum(l_ * np.clip(1 - np.abs(np.angle(np.exp(1j * (an - a_)))) / .62, 0, 1) for a_, l_ in zip(b['side'], b['spl'])); d_ = np.maximum(d_, end); d_ = np.maximum(d_, -np.maximum(np.linalg.norm(rd, axis=-1) - b['r'][1] * .46, -h_ - .060)); Bn.D[s_] = np.minimum(Bn.D[s_], d_)


def grow(h, sd_=2, save_as='body'):
    lo, hi = (-1.60, -2.10, -.02), (1.16, .88, 2.98); part = save_as == 'arm'; lo_, hi_ = ((.30, -1.45, .80), (1.10, -.30, 1.95)) if part else (lo, hi); g = R.Grid(lo_, hi_, h, .14); g.hi_ = hi_; say('grid', g.n); ms = [dict(q, L=R.spline(np.c_[q['P'], q['R']], 12) if len(q['P']) > 2 else np.linspace(np.r_[q['P'][0], q['R'][0]], np.r_[q['P'][-1], q['R'][-1]], 6)) for q in G.M]
    with ThreadPoolExecutor(4) as ex: F = list(ex.map(lambda q: chain(g, q['P'], q['R']), ms))
    K = dict(foot=.022, legR=.024, legL=.024, armR=.028, armL=.026, foreR=.030, foreL=.026, neck=.05, trunk=.050, hump=.055, shoulder=.045); sm = R.Grid(lo_, hi_, h, .14)                  # two masses: one smooth (the iron lies on it), one with every muscle standing out
    for q, r in zip(ms, F):
        sm.add(r, K.get(q['part'], .075))
        if q.get('fas'): g.add(chain(g, q['P'], q['R'] * .80), .014); [g.add(chain(g, p, x, n=16), .007) for p, x in bundle(q)]
        else: g.add(r, .014)
    say('masses')
    # the plates are laid out exactly as in round 2, on round 2's own masses; only the neck gets new ones
    h0 = .016; S, TT, rg = layout(G.OLD, K, sd_, lo, hi, h0, h); n_old = len(G.OLD.T); co = R.Grid(lo, hi, h0, .14); [co.add(chain(co, q['P'], q['R']), K.get(q['part'], .075)) for q in ms]
    for q in G.T[n_old:]: L = R.spline(np.c_[q['P'], q['W']], 9); p, nn = snap(L[:, :3], co.D, co.lo, h0); TT.append(dict(q, P=p, W=L[:, 3], N=nn))
    S = neck_plates(S, co, ms, TT, h0, h); say('cells', len(S['C']), 'sheets', len(S['mid']), 'tears', len(TT))
    # work only close to the skin
    band = np.flatnonzero(((sm.D < .118) & (sm.D > -.085)).ravel()); ijk = np.stack(np.unravel_index(band, sm.n), 1); P = (sm.lo + ijk * h).astype(np.float32); Fs, Fm = sm.D.ravel()[band], g.D.ravel()[band]; gd = np.stack([ND.sobel(ND.gaussian_filter(sm.D, 1.2), axis=a).ravel()[band] for a in range(3)], 1); N = R.units(gd).astype(np.float32); say('band', len(band)); td, tn, ts = tears(P - N * np.clip(Fs, -.02, .2)[:, None], TT); dep = np.array([q['d'] for q in TT])[tn]; pel = np.array([q['peel'] for q in TT])[tn]
    parts = np.array_split(np.arange(len(P)), 12 + len(P) // 400000)
    with ThreadPoolExecutor(4) as ex: o = list(ex.map(lambda a: plates(P[a], Fs[a], N[a], td[a], S, rg, 1., pel[a]), parts))
    iron, pid, edge, top = (np.concatenate([x[k] for x in o]) for k in range(4)); say('iron')
    flesh = Fm + .018; q = R.step(.03, -.045, td); flesh = flesh + np.where(dep > 0, dep * q + .010 * q, (dep - .016) * q).astype(np.float32); big_ = np.flatnonzero(np.array([q['d'] for q in TT]) >= .05); hol = np.isin(tn, big_) & (td < -.02); flesh = np.where(hol, np.maximum(flesh, -(td + .02) * .8), flesh)
    F = np.minimum(g.D, .12) + .018; Fl = F.ravel(); Fl[band] = flesh; F = Fl.reshape(sm.n); I = np.full(sm.n, .14, np.float32); I.ravel()[band] = iron; Bn = R.Grid(lo_, hi_, h, .12); Cd = R.Grid(lo_, hi_, h, .12)
    # deep hollows go further in than the band
    for q in TT:
        if q['d'] >= .05:
            for a, w, nn in zip(q['P'], q['W'], q['N']): c_ = a - nn * .01; r_ = max(w * .80, .02); sl, d = g.func(c_ - .3, c_ + .3, lambda X: np.sqrt((((X - c_) - ((X - c_) @ nn)[..., None] * nn) ** 2).sum(-1) + (((X - c_) @ nn) * r_ / q['d']) ** 2) - r_); F[sl] = np.maximum(F[sl], -d * min(1, q['d'] / r_) ** .5)
    for q in G.C: p, _ = snap(q['P'][[0, -1]], sm.D, sm.lo, h); P_ = q['P'].copy(); L = R.spline(P_, 9); u = np.linspace(-1, 1, 9); Cd.add(chain(g, L, q['r'] * (.72 + .5 * np.abs(u) ** 1.5)), .010)
    for q in G.B:                                                                 # kinked, not curved: every bend is an old break
        P_, r_ = q['P'], q['R']
        for i_ in range(len(P_) - 1): Bn.add(chain(g, P_[i_:i_ + 2], r_[i_:i_ + 2], m=.05), .010)
    for q in G.SNAP:
        for i_ in range(len(q['P']) - 1): Bn.add(chain(g, q['P'][i_:i_ + 2], q['R'][i_:i_ + 2], m=.05), .008)
        e_ = q['P'][-1]; ax_ = R.unit(q['P'][-1] - q['P'][-2]); sl, X = g.box(e_ - .08, e_ + .08), None; X = g.pts(sl); al = (X - e_) @ ax_; Bn.D[sl] = np.maximum(Bn.D[sl], np.where(np.linalg.norm(X - e_, axis=-1) < .075, al - .004 + .030 * R.noise(X, 42, 50) + .012 * R.noise(X, 110, 51), -9))
    bone = list(G.B) + list(G.SNAP)
    for q in TT:                                                                  # broken ribs bent out of the tears like hooks
        if not q['ribs']: continue
        L = R.spline(np.c_[q['P'], q['W'], q['N']], 40); a = R.units(np.gradient(L[:, :3], axis=0)); s = np.linspace(.17, .88, q['ribs'])
        for k_, u in enumerate(s):
            for sd in (-1, 1):
                if rg.random() < .12: continue
                i_ = int(np.clip((u + rg.normal(0, .010) + .010 * sd) * 39, 0, 39)); c_, w, nn = L[i_, :3], L[i_, 3], R.unit(L[i_, 4:]); bb = np.cross(nn, a[i_]) * sd; ln = rg.uniform(.80, 1.15) * (1.1 if q['n'] == 'chest' else .75); p = np.array([c_ + bb * (w + .105) - nn * .046, c_ + bb * (w + .045) - nn * .0215, c_ + bb * (w * .62) - nn * .007 - a[i_] * .010, c_ + bb * (w * (.60 - .44 * ln)) - nn * .010 - a[i_] * .024 * ln]); r_ = np.array([.0250, .0255, .0240, .0200]) * rg.uniform(.85, 1.15) * (1 if q['n'] == 'chest' else .8); bone.append(dict(n='rib', P=p, R=r_, nn=nn))
    q = [x for x in TT if x['n'] == 'back'][0]; L = R.spline(np.c_[q['P'], q['N']], 80); a = R.units(np.gradient(L[:, :3], axis=0)); J = []
    for u, ln, le in G.SPINE:
        i_ = int((u + 1) / 2 * 79); c_, nn, ax_ = L[i_, :3], R.unit(L[i_, 3:] + (0, .25, 0)), a[i_]; sd = np.cross(nn, ax_); d_ = R.unit(nn + sd * le * .55 + ax_ * .45); c_ = c_ - nn * .050; J.append(c_); p = np.array([c_, c_ + d_ * ln * .45, c_ + R.unit(d_ + sd * le * .3) * ln * .85, c_ + R.unit(d_ + sd * le * .5 + ax_ * .2) * ln * 1.15]); r_ = np.array([.050, .030, .021, .005]); bone.append(dict(n='spine', P=p, R=r_, nn=ax_)); Bn.add(chain(g, p[:2], r_[:2]), .012)
        for z in (-1, 1): p = np.array([c_, c_ + sd * z * .050 + nn * .015, c_ + sd * z * rg.uniform(.075, .105) + nn * rg.uniform(.0, .03) + ax_ * .02]); Bn.add(chain(g, p, np.array([.030, .021, .010])), .012)
    for x, y in zip(J[:-1], J[1:]): Bn.add(chain(g, np.array([x, y]), np.array([.034, .034]), n=6), .012)
    for i_, (x, y, z_, ln, le) in enumerate(G.NAPE):
        c_ = np.array([x, y, z_]); d_ = R.unit(np.array([le * .5, .55, 1.])); sd = np.array([1., 0, 0]); p = np.array([c_ - d_ * .04, c_ + d_ * ln * .45, c_ + R.unit(d_ + sd * le * .25 + (0, .2, 0)) * ln * .85, c_ + R.unit(d_ + sd * le * .4 + (0, .45, 0)) * ln * 1.12]); Bn.add(chain(g, p, np.array([.046, .030, .020, .006]), m=.06), .012)
        for z in (-1, 1): Bn.add(chain(g, np.array([c_, c_ + sd * z * .045 + d_ * .012, c_ + sd * z * (.078 + .01 * (i_ % 3)) + (0, .012, -.004)]), np.array([.030, .021, .011]), m=.06), .012)
    nb = np.flatnonzero((np.abs(Bn.D) < .03).ravel()); X = (sm.lo + np.stack(np.unravel_index(nb, sm.n), 1) * h).astype(np.float32); Bn.D.ravel()[nb] += .0050 * R.noise(X, 24, 60) + .0036 * R.noise(X, 62, 61) + .0022 * R.noise(X, 130, 62); say('bone'); L = R.spline(np.c_[G.PIPE['P'], G.PIPE['R']], 60); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L[:, :3], axis=0), axis=1))]; F = R.smin(F, Cd.D, .012); sl, d = chain(g, L[:, :3], L[:, 3] + .0060 * np.sin(s_ / .0235 * 2 * np.pi), n=90); F[sl] = R.smin(F[sl], d, .006); stump(G.STUMP, g, F, I, Bn, h); D = np.minimum(np.minimum(F, I), Bn.D); z = (sm.lo[2] + np.arange(sm.n[2]) * h).astype(np.float32); D = np.maximum(D, (.002 - z)[None, None, :]); D = D.astype(np.float32)
    for _ in range(3): thin = (ND.uniform_filter((D < 0).astype(np.float32), 11) < .045) & (D < h); D[thin] = np.maximum(D[thin], .5 * h)          # no iron hanging on a hair
    V, Q = R.nets(D, sm.lo, h); V, Q, *_ = R.largest(V, Q, .004); say('skin', len(V)); at = lambda A, p=V: ND.map_coordinates(A, ((p - sm.lo) / h).T, order=1, mode='nearest')
    dI, dF, dB = at(I), at(F), at(Bn.D); mat = np.argmin(np.stack([dI, dF, dB]), 0).astype(np.int8); dist, mi, ms_, mc, mt = near(V, [q['L'][:, :3] for q in ms]); cd, ci, cs, cc, ct = near(V, [R.spline(q['P'], 9) for q in G.C]); on = at(Cd.D) < .004; mi = np.where(on, 500 + ci, mi); ms_ = np.where(on, cs, ms_); mc = np.where(on[:, None], cc, mc); mt = np.where(on[:, None], ct, mt); tdv, tnv, _ = tears(V, TT); inv = np.zeros(sm.n, np.int32); inv.ravel()[band] = np.arange(len(band)) + 1; k_ = inv[tuple(np.clip(np.round((V - sm.lo) / h).astype(int), 0, np.array(sm.n) - 1).T)] - 1; ok = k_ >= 0
    np.savez(f'{W}form_{save_as}.npz', V=V, Q=Q, mat=mat, fs=at(sm.D).astype(np.float32), td=tdv, tn=tnv, plate=np.where(ok, pid[k_], -1).astype(np.int32), edge=np.where(ok, edge[k_], .2).astype(np.float32), top=np.where(ok, top[k_], 0).astype(np.float32), mus=mi.astype(np.int32), along=ms_.astype(np.float32), c=mc.astype(np.float32), g=mt.astype(np.float32), dI=dI, dF=dF, dB=dB)
    pickle.dump(dict(tears=TT, bones=bone, plates=S, h=h), open(f'{W}info_{save_as}.pkl', 'wb')); say('saved', [int((mat == i).sum()) for i in range(3)])


if __name__ == '__main__': grow(float(sys.argv[1]) if len(sys.argv) > 1 else .012, save_as='arm' if 'arm' in sys.argv else 'body')

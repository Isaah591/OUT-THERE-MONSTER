"""ASTRA R08, feral rework, sixth round: head C in three closed parts that fit into one another: U skull, L lower jaw, S the muscles and throat between them.  Each: hull -> bare bone -> muscles -> slabs of iron -> a socket round every tooth.
Built straight and wrung at the end.  Where the jaw or a tooth of the other jaw passes in the course of the whole movement, the surface makes way for it.
    python g_head.py C [STEP]      -> work/form_head_U.npz, _L, _S (wj: how far each point goes with the jaw, 0 .. 1), work/info_head_C.pkl
Head space in real metres: u to his left, v forward, w up, zero between the eyes."""
import multiprocessing as mp
import os, pickle, sys
import numpy as np
from scipy import ndimage as ND
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_form as F  # noqa: E402
import heads as HD  # noqa: E402
import jaw as JW  # noqa: E402
from g_form import say  # noqa: E402


def axes(a):
    """columns: where u, v, w point in the world, for a head turned by yaw, pitch, roll (degrees)"""
    y, p, r = np.radians(a); c, s = np.cos, np.sin; Rz = np.array([[c(y), -s(y), 0], [s(y), c(y), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]]); Ry = np.array([[c(r), 0, s(r)], [0, 1, 0], [-s(r), 0, c(r)]]); return Rz @ Rx @ Ry @ np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1]], float)


class Place:
    """from head space to the world and back"""
    def __init__(s, S): s.o = np.array(S['at'], float); s.k = S.get('scale', 1.); s.A = axes(S['turn']) * s.k
    def world(s, p): return s.o + np.atleast_2d(p) @ s.A.T
    def local(s, p): return (np.atleast_2d(p) - s.o) @ s.A / s.k ** 2


def poly2(P, V):
    """signed distance to a flat polygon (inside negative)"""
    d = np.full(len(P), 9., np.float32); ins = np.zeros(len(P), bool)
    for i in range(len(V)):
        a, b = V[i], V[(i + 1) % len(V)]; e = b - a; w = P - a; t = np.clip((w @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(w - t[:, None] * e, axis=1)); c = (a[1] > P[:, 1]) != (b[1] > P[:, 1]); ins ^= c & (P[:, 0] < (b[0] - a[0]) * (P[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(ins, -d, d)


def slab(g, B, q, i):
    """one broken slab of iron: an outline laid on the skull, as thick as armour, flatter than what it covers, tilted or lifted where the head has pushed it off"""
    P = np.array(q['P'], float); p, nn = F.snap(P, B, g.lo, g.h); p = P if q.get('loose') else p; c = p.mean(0); n = R.unit(nn.mean(0)) if q.get('n') is None else R.unit(np.array(q['n'], float)); x = R.unit(np.cross((0, 0, 1.) if abs(n[2]) < .8 else (0, 1., 0), n)); y = np.cross(n, x); pol = np.stack([(p - c) @ x, (p - c) @ y], 1); m = .07; sl = g.box(p.min(0) - m, p.max(0) + m); X = g.pts(sl); sh = X.shape[:3]; X = X.reshape(-1, 3); e = X - c.astype(np.float32); a = np.stack([e @ x, e @ y], 1).astype(np.float32); rg = np.random.default_rng(100 + i); j = q.get('jag', 1.)
    w = a + j * .0100 * np.stack([R.fbm(X, 13, 2, 400 + 3 * i), R.fbm(X, 13, 2, 401 + 3 * i)], 1) + j * .0060 * np.stack([R.noise(X, 42, 402 + i), R.noise(X, 42, 430 + i)], 1) + j * .0026 * np.stack([R.noise(X, 105, 403 + i), R.noise(X, 105, 431 + i)], 1); d2 = poly2(w, pol); pl = (e @ n).astype(np.float32); f = B[sl].ravel(); fl = q.get('flat', .45); mid = np.median((p - c) @ n); s = f * (1 - fl) + np.clip(pl - mid, -.05, .05) * fl; t = q.get('tilt'); off = q.get('off', .012) + (np.clip(a @ np.array([np.dot(t, x), np.dot(t, y)], np.float32), -.03, .07) if t is not None else 0) + .0035 * R.noise(X, 9, 450 + i); th = q.get('th', .013) * .62 + .0022 * R.noise(X, 22, 460 + i); pe = q.get('peel', 0.); off = off + pe * np.exp(-np.clip(-d2, 0, 1) / .022) * np.clip(.5 + .9 * R.noise(X, 11, 455 + i), 0, 1.3); z = np.abs(s - off) - th
    D = np.maximum(z, d2); r = .0022; k = np.maximum(z + r, 0) ** 2 + np.maximum(d2 + r, 0) ** 2; D = np.where((z > -r) & (d2 > -r), np.sqrt(k) - r, D)          # worn edges
    for _ in range(q.get('holes', 0)): hc = p[rg.integers(len(p))] * .55 + c * .45 + rg.normal(0, .015, 3); D = np.maximum(D, rg.uniform(.008, .018) * (1 + .5 * R.noise(X, 60, 470 + i)) - np.linalg.norm(X - hc, axis=1))
    D = np.where(np.abs(pl - mid) > .16, .1, D); return sl, np.minimum(D, .1).reshape(sh).astype(np.float32), d2.reshape(sh)


def strand(g, q, rg):
    """a strand of muscle or sinew: thick where it holds on, thin where it is stretched"""
    P, r = np.array([x[:3] for x in q], float), np.array([x[3] for x in q], float); return F.chain(g, P, r, n=max(14, 7 * len(P)), m=.05)


BOX = dict(U=((-.36, -.50, -.42), (.36, .36, .36)), L=((-.32, -.36, -.74), (.34, .32, -.10)), S=((-.30, -.36, -.60), (.30, .04, .10)))


def on(q, part):
    o = q[-1] if isinstance(q, list) else q.get('on'); o = o if isinstance(o, str) else 'up'; return part in dict(up='U', jaw='L').get(o, o)


def points(c): return np.array([x for x in c if not isinstance(x, str)], float)


def fields(S, part, step, sockets=True):
    """all the distance fields of one part, on its own grid in the straight head"""
    h = step; lo, hi = (np.array(x) for x in BOX[part]); g = R.Grid(lo, hi, h, .10); n = g.n; rg = np.random.default_rng(1); new = lambda: (lambda q: (setattr(q, 'n', n), setattr(q, 'D', np.full(n, .10, np.float32)), q)[2])(R.Grid(lo, hi, h, .10)); X = g.pts(g.box(lo, hi)); mine = lambda k: [q for q in S[k] if on(q, part)]; teeth = [t for t in S['teeth'] if (t['jaw'] == 'upper') == (part == 'U') and part != 'S'] if sockets else []
    hull = new(); [hull.add(strand(g, q['P'], rg), q.get('k', .035 if part == 'U' else .030)) for q in (S['hull'] if part == 'U' else S['jaw'] if part == 'L' else [])]; B = hull.D
    # cavities: sockets, nose, mouth; each an uneven hollow
    cut = np.full(n, -1., np.float32); dark = np.full(n, .1, np.float32); icut = np.full(n, -1., np.float32)
    for i, q in enumerate(S['cuts']):
        if not on(q, part): continue
        c, r, A = np.array(q['c'], float), np.array(q['r'], float), axes(q.get('turn', (0, 0, 0))); sl = g.box(c - r.max() - .05, c + r.max() + .05); Y = X[sl] - c.astype(np.float32); Y = Y @ (A @ np.diag([1, -1, 1])).astype(np.float32); e = np.linalg.norm(Y / r.astype(np.float32), axis=-1); d = (e - 1) * r.min() + q.get('rough', .006) * R.fbm(X[sl], 24, 2, 500 + i); cut[sl] = np.maximum(cut[sl], -d); icut[sl] = np.maximum(icut[sl], -(d + q.get('iron', .0)))
        if q.get('dark', True): dark[sl] = np.minimum(dark[sl], d + q.get('dk', .004))
    # bare bone
    bn = new(); [bn.add(strand(g, q['P'], rg), q.get('k', .012)) for q in mine('bone')]
    for t in teeth:
        d = R.unit(t['d']); a = t['p'] + d * .006; bare = t['ang'] > 0 and t['row'] == 'row'
        if bare: bn.add(F.chain(g, np.array([a - d * .060, a - d * .020, a - d * 0]), np.array([t['r'] * .78, t['r'] * 1.16, t['r'] * 1.20]), n=8, m=.05), .008)          # the root stands out under the bone, the socket has a rim
    for i, q in enumerate(S['bare']):
        if not on(q, part): continue
        c, r = np.array(q['c'], np.float32), np.array(q['r'], np.float32); sl = g.box(c - r - .04, c + r + .04); e = (np.linalg.norm((X[sl] - c) / r, axis=-1) - 1) * r.min() + .010 * R.fbm(X[sl], 16, 2, 900 + i) + .004 * R.noise(X[sl], 60, 920 + i); bn.D[sl] = np.minimum(bn.D[sl], np.maximum(B[sl] - .0025, e))
    nb = np.flatnonzero((np.abs(bn.D) < .03).ravel()); Y = X.reshape(-1, 3)[nb]
    if len(nb): bn.D.ravel()[nb] += (.0016 * R.fbm(Y, 20, 2, 31) + .0012 * R.noise(Y, 80, 32) + .0045 * np.clip(R.noise(Y, 62, 33) - .42, 0, 1)).astype(np.float32)
    bn.D = np.maximum(bn.D, cut + .001)
    for i, c in enumerate(S['splits']):
        if not on(c, part): continue
        L, _ = F.snap(R.spline(points(c), 24), B, lo, h); sl = g.box(L.min(0) - .04, L.max(0) + .04); Y = X[sl].reshape(-1, 3); Y = Y + .008 * np.stack([R.fbm(Y, 26, 2, 180 + k) for k in range(3)], -1); cd, _, cs, _, _ = F.near(Y, [L]); ln = np.linalg.norm(np.diff(L, axis=0), axis=1).sum(); w = (.0062 * np.clip(np.minimum(cs, ln - cs) / .04, .1, 1) - cd).reshape(bn.D[sl].shape); bn.D[sl] = np.maximum(bn.D[sl], np.minimum(w, bn.D[sl] + .012))
    # flesh: the hull itself, muscles over it, gums
    mus, gum, thr = new(), new(), new(); cords = [points(q['P'])[:, :3] for q in mine('mus')]; [mus.add(strand(g, q['P'], rg), q.get('k', .004)) for q in mine('mus')]; [thr.add(strand(g, q['P'], rg), q.get('k', .012)) for q in mine('throat')]; cords += [points(q['P'])[:, :3] for q in mine('throat')] if part == 'S' else []
    for t in teeth: q = np.random.default_rng(700 + t['no']); d = R.unit(t['d']); k_ = (q.uniform(.004, .012) if t['ang'] > 0 and t['row'] == 'row' else q.uniform(.001, .006)) + .12 * t['r']; gum.add(F.chain(g, np.array([t['p'] - d * .016, t['p'] + d * k_]), np.array([t['r'] + .0030, t['r'] + .0006]), n=6, m=.05), .004)
    gum.D += (.0020 * R.fbm(X * np.float32((1, 1, .35)), 40, 3, 73) + .0016 * np.abs(R.noise(X * np.float32((1, 1, .2)), 74, 74)) - .0004).astype(np.float32); thr.D += .0045 * np.abs(R.noise(X * np.float32((1, 1, .3)), 34, 75)) + .0018 * R.noise(X * np.float32((1, 1, .3)), 60, 76); rings = [q for q in S['rings'] if part == 'U']; rn = new(); [rn.add(strand(g, q['P'], rg), .005) for q in rings]; cords += [points(q['P'])[:, :3] for q in rings]
    Ff = np.maximum(B + .004 + .003 * R.fbm(X, 18, 2, 77), cut); Ff = R.smin(Ff, mus.D, .006); Ff = np.maximum(Ff, cut); Ff = R.smin(Ff, np.minimum(gum.D, thr.D), .004); Ff = R.smin(Ff, rn.D, .006)
    # iron
    I = np.full(n, .10, np.float32); own = np.full(n, -1, np.int16); edge = np.full(n, .2, np.float32)
    for i, q in enumerate(S['iron']):
        if not on(q, part): continue
        sl, d, d2 = slab(g, B, q, i); d = np.maximum(d, icut[sl] - (1 if q.get('whole') else 0)); w = d < I[sl]; I[sl] = np.where(w, d, I[sl]); own[sl] = np.where(w, i, own[sl]); edge[sl] = np.where(w, -d2, edge[sl])
    wide = ND.gaussian_filter(I, .010 / h); proud = np.clip(wide - I, 0, .02); I = I + proud * np.clip(.40 + .9 * R.fbm(X, 18, 2, 63) + .5 * R.noise(X, 50, 64), 0, 1.2) * .8
    for i, c in enumerate(S['cracks']):                                              # thin, forked, deep
        if not on(c, part): continue
        L, _ = F.snap(R.spline(points(c), 24), B, lo, h); sl = g.box(L.min(0) - .05, L.max(0) + .05); Y = X[sl].reshape(-1, 3); Y = Y + .009 * np.stack([R.fbm(Y, 24, 2, 80 + k) for k in range(3)], -1); cd, _, cs, _, _ = F.near(Y, [L]); ln = np.linalg.norm(np.diff(L, axis=0), axis=1).sum(); w = .0042 * np.clip(np.minimum(cs, ln - cs) / .03, .1, 1) - cd; I[sl] = np.maximum(I[sl], np.minimum(w.reshape(I[sl].shape), I[sl] + .016))
    D = np.minimum(np.minimum(Ff, I), bn.D).astype(np.float32); say('fields', part, n); return dict(part=part, lo=lo, h=h, D=D, B=B, I=I, Ff=Ff, bn=bn.D, gum=gum.D, thr=thr.D, own=own, edge=edge, dark=dark, cords=cords, strips=[len(q['P']) for q in mine('mus')])


def swept(P, rows):
    """how far places are from everything a row of balls sweeps through: rows = [(places of its balls, radii)]"""
    c = np.concatenate([a for a, _ in rows]); r = np.concatenate([b for _, b in rows]); d = np.full(len(P), .2)
    for a, b in ((0, .006), (.006, .012), (.012, .019), (.019, .027), (.027, .1)):
        k = (r >= a) & (r < b)
        if k.any(): q, j = cKDTree(c[k]).query(P, k=min(6, int(k.sum())), workers=-1, distance_upper_bound=.14); rr = np.r_[r[k], 0]; d = np.minimum(d, (q - rr[j]).reshape(len(P), -1).min(1))
    return d


def make_way(f, other, teeth, room=.0040, play=.0046, only_look=False):
    """takes away from a part what would be in the way of the other part (None: nothing) and of the other jaw's teeth, at any angle from wide open to shut; returns how near each point is to such a place"""
    D, lo, h = f['D'], f['lo'], f['h']; i = np.flatnonzero((D < .016).ravel() & (D > -.060).ravel()); x = np.stack(np.unravel_index(i, D.shape), 1) * h + lo; p = HD.wring(x).astype(np.float32); s = -1 if f['part'] == 'U' else 1; free = np.full(len(p), .2, np.float32)          # in the frame of this part the other one turns the other way
    if other is not None: free = np.min([other.at(JW.turn(p, s * a)) for a in np.arange(-JW.WIDE, JW.SHUT + .1, 3.)], 0) - play
    if teeth: rows = [(JW.turn(c, -s * a), r) for t in teeth for c, r in JW.paths(t) for a in JW.SWEEP]; free = np.minimum(free, swept(p, rows) - room)
    a = np.full(D.shape, -.2, np.float32); a.ravel()[i] = -free; cutaway = int(((D.ravel()[i] < 0) & (free < 0)).sum()); f['D'] = D if only_look else np.maximum(D, a); f['way'] = np.maximum(a, f.get('way', a)); only_look or say('made way', f['part'], 'litres taken away', round(cutaway * h ** 3 * 1000, 3))


def along_strands(x, cords):
    """how far a place of the muscles goes with the jaw: 0 at the end in the skull, 1 at the end in the jaw"""
    L = [R.spline(c, 10) for c in cords]; ln = np.array([np.linalg.norm(np.diff(l, axis=0), axis=1).sum() for l in L]); _, n, s, _, _ = F.near(x, L); return R.step(.08, .92, s / ln[n])


def yield_to(f, teeth, room=.0090):
    """the muscles and the throat give way to every tooth: worked out at each angle, with the muscles stretched as they are at that angle"""
    D, lo, h = f['D'], f['lo'], f['h']; i = np.flatnonzero((D < .014).ravel() & (D > -.045).ravel()); x = np.stack(np.unravel_index(i, D.shape), 1) * h + lo; w = along_strands(x, f['cords'])[:, None]; p = HD.wring(x); free = np.full(len(p), .2); up, dn = ([(c, r) for t in teeth if t['jaw'] == k for c, r in JW.paths(t, 60)] for k in ('upper', 'lower'))
    for a in np.arange(-JW.WIDE, JW.SHUT + .1, 3.): q = p * (1 - w) + JW.turn(p, a) * w; free = np.minimum(free, np.minimum(swept(q, up), swept(JW.turn(q, -a), dn)) - room)
    a = np.full(D.shape, -.2, np.float32); a.ravel()[i] = -free; n = int(((D.ravel()[i] < 0) & (free < 0)).sum()); f['D'] = np.maximum(D, a); f['way'] = a; say('made way S litres taken away', round(n * h ** 3 * 1000, 3))


def grow(name, step):
    S = HD.design(name); pl = Place(S); pool = mp.get_context('fork').Pool(3); f = dict(zip('ULS', pool.starmap(fields, [(S, k, step) for k in 'ULS']))); pool.close(); up = [t for t in S['teeth'] if t['jaw'] == 'upper']; dn = [t for t in S['teeth'] if t['jaw'] == 'lower']
    make_way(f['L'], None, up); make_way(f['U'], JW.Field(f['L']['D'], f['L']['lo'], step, .005), dn); make_way(f['L'], JW.Field(f['U']['D'], f['U']['lo'], step, .006), [], play=0., only_look=True); yield_to(f['S'], S['teeth']); out = {}
    for k, q in f.items():
        D, lo, h = q['D'], q['lo'], q['h']
        for _ in range(2): thin = (ND.uniform_filter((D < 0).astype(np.float32), 9) < .05) & (D < h); D[thin] = np.maximum(D[thin], .5 * h)
        V, Q = R.nets(D, lo, h); V, Q, pcs = R.largest(V, Q, .004); at = lambda A, o=1, V=V, lo=lo: ND.map_coordinates(A, ((V - lo) / h).T, order=o, mode='nearest'); dI, dF, dB, dG, dT = at(q['I']), at(q['Ff']), at(q['bn']), at(q['gum']), at(q['thr']); mat = np.argmin(np.stack([dI, dF, dB]), 0).astype(np.int8); lines = [R.spline(c, 10) for c in q['cords']]; dist, mi, ms, mc, mt = F.near(V, lines); say('part', k, len(V), 'pieces', pcs)
        if k == 'S':
            wj = along_strands(V, q['cords']); sm = R.smoother(len(V), Q)
            for _ in range(int((.016 / h) ** 2)): wj = wj + .6 * (sm @ wj - wj)
        else: wj = np.full(len(V), float(k == 'L'))
        out[k] = (V, Q, mat, dI, dF, dB, dG, dT, mi, ms, mc, mt, at, wj)
    soft = cKDTree(np.concatenate([o[0][o[2] == 1] for o in out.values()]))
    for k, (V, Q, mat, dI, dF, dB, dG, dT, mi, ms, mc, mt, at, wj) in out.items():
        q = f[k]; iron = np.flatnonzero(mat == 0); td = np.full(len(V), -.02, np.float32); td[iron] = soft.query(V[iron], workers=-1)[0]; Vw = HD.wring(V); cw = HD.wring(mc); tw = R.units(HD.wring(mc + .01 * mt) - cw); inner = R.step(.010, -.004, dT) * (dT < np.minimum(dG, dI) + .004)
        if k != 'U': e = at(q['D'], 1, V + .004 * R.units(V - np.array((0, .03, -.305)))); inner = inner * (1 - R.step(-.0005, .0025, e) * R.step(-.385, -.425, V[:, 2]))          # black only inside the mouth: what faces out below the chin is raw meat
        np.savez(f'{W}form_head_{k}.npz', V=pl.world(Vw).astype(np.float32), Q=Q, mat=mat, fs=at(q['B']).astype(np.float32), td=td, tn=np.zeros(len(V), np.int16), plate=np.maximum(at(q['own'].astype(np.float32), 0), 0).astype(np.int32), edge=np.clip(at(q['edge']), 0, .2).astype(np.float32), top=np.zeros(len(V), np.float32), mus=mi.astype(np.int32), along=ms.astype(np.float32), c=pl.world(cw).astype(np.float32), g=(tw @ pl.A.T / pl.k).astype(np.float32), dI=dI, dF=dF, dB=dB, gum=dG, wall=dT, uvw=V.astype(np.float32), wj=wj.astype(np.float32), way=(at(q['way']) if 'way' in q else np.full(len(V), -.2)).astype(np.float32), dark=np.maximum(R.step(.006, -.014, at(q['dark'])), .97 * inner).astype(np.float32)); pickle.dump(dict(tears=[]), open(f'{W}info_head_{k}.pkl', 'wb')); say('head', k, 'size', np.ptp(pl.world(Vw), axis=0).round(3), [int((mat == i).sum()) for i in range(3)])
    eyes = [dict(c=pl.world(e['c'])[0], r=e['r'] * pl.k, iris=e['iris'], look=pl.A / pl.k @ R.unit(np.array(e['look'], float)), kind=e.get('kind', 0)) for e in S['eyes']]
    T = [dict(t, p=HD.wring(t['p'])[0], d=HD.along(t['p'], t['d']), bd=HD.along(t['p'], t['bd'])) for t in S['teeth']]; pickle.dump(dict(tears=[], eyes=eyes, h=step, teeth=T, rods=S['rods'], place=(pl.o, pl.A), joint=(pl.world(JW.A_)[0], pl.world(JW.B_)[0])), open(f'{W}info_head_{name}.pkl', 'wb'))


if __name__ == '__main__': grow(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .006)

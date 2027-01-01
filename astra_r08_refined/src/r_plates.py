"""ASTRA R08, refinement: the skin.  Torn sheets of three sizes are laid over the form one after another, each lying on what is already there, stiff, a little tilted and buckled, with a broken outline; wounds are burst open from inside, rods have split and rucked up the plate they pass through.
    python r_plates.py body|head -> work/skin_NAME.npz (V, Q, N and per-point values: edge, layer, tone, flesh, wound, rod, hole, col for the clay view)"""
import os, pickle, sys, time
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402


def outline(rng, a, b):
    """a broken sheet: 5-8 straight cuts and up to two corners torn off; returns (directions, distances)"""
    if rng.random() < .7:                                    # cut sheet: four long sides out of square, a corner or two torn off
        th = np.array([0, .5, 1, 1.5]) * np.pi + rng.normal(0, .13, 4); r = np.array([a, b, a, b]) * rng.uniform(.80, 1.08, 4); k = rng.integers(0, 4, rng.integers(1, 3)); c = (k + .5) * np.pi / 2 + rng.normal(0, .25, len(k)); D = np.stack([np.cos(np.r_[th, c]), np.sin(np.r_[th, c])], 1); return D, np.r_[r, np.hypot(a * np.cos(c), b * np.sin(c)) * rng.uniform(.82, 1.05, len(k))]
    n = rng.integers(5, 9); th = np.sort((np.arange(n) + rng.uniform(-.33, .33, n)) * 2 * np.pi / n + rng.uniform(0, 6.28)); D = np.stack([np.cos(th), np.sin(th)], 1); r = 1 / np.sqrt((D[:, 0] / a) ** 2 + (D[:, 1] / b) ** 2) * rng.uniform(.70, 1.12, n); return D, r


class Skin:
    def __init__(s, V, N, grain, seed):
        s.V, s.N, s.rng = V, N, np.random.default_rng(seed); s.g = R.units(grain - (grain * N).sum(1)[:, None] * N); s.H = np.zeros(len(V), np.float32); s.edge = np.full(len(V), .05, np.float32); s.tone = np.zeros(len(V), np.float32); s.layer = np.zeros(len(V), np.float32); s.T = cKDTree(V); s.keep = np.ones(len(V), np.float32); s.jag = R.fbm(V, 34, 3, 201); s.jag2 = R.noise(V, 95, 202); s.n = 0; s.id = np.zeros(len(V), np.int32); s.rivets = []; s.block = None

    def seeds(s, dens, d):
        """points at least d apart, thinned by dens (0..1 per vertex)"""
        o = s.rng.permutation(np.flatnonzero(s.rng.random(len(s.V)) < min(1, 9 / max((d / .004) ** 2, 9)))); o = o[s.rng.random(len(o)) < dens[o]]; P = s.V[o]; ok = np.ones(len(o), bool); t = cKDTree(P); nb = t.query_ball_point(P, d, workers=-1)
        for i in range(len(o)):
            if ok[i]:
                for j in nb[i]:
                    if j > i: ok[j] = False
        return o[ok]

    def lay(s, ids, size, thick, stiff, lift, ragged, cap=.034, spin=.22, rivet=0.):
        rng = s.rng
        for i in ids:
            a = size[0] * rng.uniform(.62, 1.35); b = size[1] * rng.uniform(.62, 1.35); c, n0 = s.V[i], s.N[i]; near = np.array(s.T.query_ball_point(c, max(a, b) * 1.25)); near = near[s.N[near] @ n0 > .15]
            if len(near) < 12: continue
            bl = s.block is not None and s.block[i]
            if s.block is not None: near = near[(s.block[near] == bl) & ((s.N[near] @ n0 > .80) if bl else True)]          # the blocks of the legs: a plate stays on its own face of its own block
            if len(near) < 12: continue
            n = R.unit(s.N[near].mean(0)); d = s.V[near] - c; h = d @ n; ok = np.abs(h) < .55 * max(a, b); near, d, h = near[ok], d[ok], h[ok]; u = R.unit(s.g[i] - (s.g[i] @ n) * n); an = rng.normal(0, spin) if rng.random() < .8 else rng.uniform(0, 3.14); w = np.cross(n, u); u, w = u * np.cos(an) + w * np.sin(an), w * np.cos(an) - u * np.sin(an); x, y = d @ u, d @ w; D, r = outline(rng, a, b); e = (np.outer(x, D[:, 0]) + np.outer(y, D[:, 1]) - r).max(1)
            for _ in range(rng.integers(0, 3)): k = rng.uniform(0, 6.28); q = np.array([np.cos(k) * a, np.sin(k) * b]) * rng.uniform(.75, 1.0); e = np.maximum(e, min(a, b) * rng.uniform(.18, .42) - np.hypot(x - q[0], y - q[1]))   # bites
            e = e + ragged * min(a, b) * .055 * s.jag[near] + .0012 * s.jag2[near]; ins = e < .0025
            if ins.sum() < 8: continue
            core = near[e < 0] if (e < 0).any() else near[ins]; H0 = np.percentile(s.H[core], rng.uniform(45, 78)); mean = h[e < 0].mean() if (e < 0).any() else 0; flat = stiff * np.clip(mean - h, -.010, .022); f = np.clip(-e / (min(a, b) * .8), 0, 1); t = thick * rng.uniform(.7, 1.35); tilt = (x * rng.normal(0, 1) + y * rng.normal(0, 1)) * .045; curl = lift * rng.uniform(.2, 1.6) * np.clip(1 - f * 2.2, 0, 1) ** 2 * R.step(-.1, .7, R.noise(s.V[near], 9, 210 + s.n % 40)); dent = .0045 * R.noise(s.V[near], 8.5, 260 + s.n % 40)
            top = np.minimum(H0 + t + flat * (.35 if bl else 1) + tilt * (.5 if bl else 1) + curl + dent * (.5 if bl else 1), (.013 + .004 * np.sin(s.n * 1.7)) if bl else cap + .006 * np.sin(s.n * 1.7)); m = R.step(.0018, -.0018, e); new = s.H[near] * (1 - m) + top * m; up = (new > s.H[near] + .0004) & ins; k = near[up]; s.H[k] = new[up]; s.edge[k] = np.maximum(-e[up], 0); s.tone[k] = rng.random(); s.layer[k] += 1; s.id[k] = s.n + 1
            if rng.random() < rivet:
                for q in rng.permutation(4)[:rng.integers(1, 3)]:
                    if q >= len(D): continue
                    g = np.array([-D[q, 1], D[q, 0]]); sp = rng.uniform(.030, .044)
                    for v in np.arange(-max(a, b), max(a, b), sp): z = D[q] * (r[q] - .015) + g * v; j = np.argmin((x - z[0]) ** 2 + (y - z[1]) ** 2); (s.rivets.append((near[j], s.n + 1)) if (x[j] - z[0]) ** 2 + (y[j] - z[1]) ** 2 < 3e-5 and e[j] < -.009 and rng.random() < .90 else None)
            out = (e > 0) & (e < .012); k = near[out]; s.edge[k] = np.minimum(s.edge[k], .02 + e[out]); s.n += 1


def wound_field(V, N, W, seed=0):
    """how far inside the nearest wound each point is, in metres (positive inside), with a torn, star-like border; also the wound's number"""
    best, who = np.full(len(V), -.2, np.float32), np.full(len(V), -1); j = R.fbm(V, 13, 3, 301 + seed); j2 = R.noise(V, 41, 302 + seed)
    for i, w in enumerate(W):
        r = 1.8 * max(w['L'], w['W']) + .05; d = V - w['c']; k = np.flatnonzero((d * d).sum(1) < r * r); k = k[N[k] @ w['n'] > .1]; d = d[k]; b = np.cross(w['n'], w['a']); x, y = d @ w['a'], d @ b; rg = np.random.default_rng(int(abs(w['c']).sum() * 1e5) % 2 ** 31); an = np.arctan2(y / w['W'], x / w['L']); ph = rg.uniform(0, 6.28, 3); star = 1 + .16 * np.sin(3 * an + ph[0]) + .13 * np.sin(5 * an + ph[1]) + .13 * np.abs(np.sin(4 * an + ph[2] + 1.2 * j[k])); q = np.hypot(x / w['L'], y / w['W']) / star; e = (1 - q) * w['W'] * np.where(np.abs(x) / w['L'] > .6, 1.25, 1) + .016 * j[k] + .003 * j2[k]; up = e > best[k]; best[k[up]] = e[up]; who[k[up]] = i
    return best, who


def metal_behind(V, N, Q, m):
    """how much metal lies under each point of a wound (9 m where it is not asked for), smoothed towards the thinner side"""
    from embreex import rtcore_scene as E; from embreex.mesh_construction import TriangleMesh
    import a_rods; sc = E.EmbreeScene(); TriangleMesh(sc, a_rods.tris(V, Q).astype(np.float32)); m = np.flatnonzero(m); h = np.minimum(sc.run((V[m] - N[m] * .002).astype(np.float32), (-N[m]).astype(np.float32), query='DISTANCE') + .002, .3); T = cKDTree(V[m]); _, j = T.query(V[m], 24, workers=-1); h = np.minimum(h, np.sort(h[j], 1)[:, 2]); h = np.minimum(h, h[j].mean(1)); t = np.full(len(V), 9.); t[m] = h; return t


def run(name):
    t0 = time.time(); z = np.load(f'{ROOT}/work/form_{name}.npz'); V, Q = z['V'], z['Q']; I = pickle.load(open(f'{ROOT}/work/info.pkl', 'rb')); N = R.normals(V, Q); S = R.smoother(len(V), Q)
    for _ in range(3): N = R.units(S @ N).astype(np.float32)
    s = Skin(V, N, z['grain'], 5 if name == 'body' else 6); W = [w for w in I['wounds'] if (w['part'] in I['headparts']) == (name == 'head')] + I['new_' + name]; wd, who = wound_field(V, N, W); hosts = [r for r in I['rods'] if (r['host'] == 'skull') == (name == 'head')]; J = I['joints']
    joint = np.min([np.linalg.norm(V - J[k], axis=1) - r for k, r in (('knee_R', .13), ('knee_L', .13), ('ankle_R', .13), ('ankle_L', .13), ('elbow_R', .14), ('elbow_L', .13), ('shoulder_R', .17), ('shoulder_L', .17), ('hip_R', .16), ('hip_L', .16))], axis=0); busy = np.maximum(R.step(.05, -.05, joint), R.step(-.09, -.01, wd)); quiet = 1 - busy; sc = z['scale'] if 'scale' in z else np.ones(len(V)); k = 1.0 if name == 'body' else .62; no = z['noplate'] if 'noplate' in z else np.zeros(len(V)); ok = (wd < .012) & (no < .5); print('fields', round(time.time() - t0, 1), flush=True)
    leg = np.zeros(len(V)); toe = leg
    if 'block' in z: s.block = z['block']; leg = (s.block > 0).astype(float); toe = z['toe'].astype(float); busy = busy * (1 - .85 * leg)
    # the metal under the sheets: scabbed, pitted
    sp = np.full(len(V), 9.); front = np.zeros(len(V))
    if name == 'head': import head as HD; hl = (V - HD.HEAD['origin']) @ np.stack(HD.frame(), 1) / HD.HEAD['scale'] ** 2; front = R.step(.34, .22, hl[:, 1]) * R.step(-.09, -.05, hl[:, 2])          # the mask of the face: its own heavy slabs stay clear
    s.H += (1 - .65 * front) * (.0022 * R.fbm(V, 24, 3, 401) - .0035 * R.step(.45, .8, R.noise(V, 60, 402))); foot = R.step(.34, .20, V[:, 2]) * (np.minimum(np.linalg.norm(V[:, :2] - J['ankle_R'][:2], axis=1), np.linalg.norm(V[:, :2] - J['ankle_L'][:2], axis=1)) < .62) if name == 'body' else np.zeros(len(V)); foot = foot * (1 - leg); rel = 1 - .45 * foot if name == 'body' else np.full(len(V), .72); few = 1 if name == 'body' else .30
    L = lambda dens, d, size, th, st, li, ra, **q: s.lay(s.seeds(dens * ok, d * k), (size[0] * k, size[1] * k), th * (k ** .5), st, li * k, ra, **q); patch = R.step(-.05, .35, R.fbm(V, 2.6, 2, 403))
    if leg.any(): L(leg * (1 - toe), .080, (.105, .078), .0062, .93, .007, .75, spin=.10, rivet=.42); L(toe * .8, .05, (.05, .03), .0035, .9, .003, .8, spin=.1); print('legs', s.n, flush=True)
    L((1 - .8 * foot) * (1 - .75 * front) * (1 - leg), .165, (.205, .135), .0072, .88, .012, .7, spin=.12, rivet=.80 if name == 'body' else .30); print('big', s.n, round(time.time() - t0, 1), flush=True)
    L((.10 + .5 * patch + .2 * busy) * .30 * few * (1 - .7 * front) * (1 - .5 * leg) * (1 - toe), .105, (.100, .062), .0056, .6, .014, .8, rivet=.18); print('middle', s.n, round(time.time() - t0, 1), flush=True)
    L((.02 + .16 * patch + .55 * busy) * .13 * few * (1 - .6 * front) * (1 - .5 * leg) * (1 - toe) + .3 * foot, .046, (.042, .026), .0040, .45, .010, 1.0, spin=.6); print('small', s.n, round(time.time() - t0, 1), flush=True); s.H *= rel
    H, edge = s.H, s.edge
    # corrosion: holes eaten through, mostly in from the edges, and pits
    cell = R.noise(V, 21, 404) + .5 * R.noise(V, 47, 405); hole = R.step(.86, .97, cell) * (no < .5) * (1 - foot) * (1 - toe) * (1 - .8 * front); H = H - .020 * hole; edge = np.where((hole > .05) & (hole < .6), 0, edge); H = H - .0022 * R.step(.25, .8, R.noise(V, 85, 406)) * (1 - hole)
    # wounds: the plate is pushed out round the opening and curls back; inside, a deep bed
    n1 = R.noise(V, 26, 407); rim = np.exp(-np.maximum(-wd, 0) / .020) * (wd < .002); H = H + rim * (.011 + .013 * n1) * k * rel * (1 - .55 * leg); crack = R.step(.86, .97, np.abs(np.sin(np.arctan2(*[((V - np.array([w['c'] for w in W])[who]) * a).sum(1) for a in (np.cross(np.array([w['n'] for w in W]), np.array([w['a'] for w in W]))[who], np.array([w['a'] for w in W])[who])]) * 3.5 + 2 * n1))) * np.exp(-np.maximum(-wd, 0) / .035) * (wd < 0); H = H - .012 * crack * k
    dpw = np.array([.058 if 'spine' in w else min(.052, .6 * min(w['L'], w['W'])) for w in W]); behind = metal_behind(V, N, Q, wd > -.002)
    for i in range(len(W)): k = (who == i) & (wd > .004); dpw[i] = min(dpw[i], max(np.percentile(behind[k], 10) - .016, .012)) if k.any() else dpw[i]          # never deeper than the wall it is cut into
    dp = dpw[who]; inside = R.step(.0, .016, wd); bed = -dp * R.step(-.004, .045, wd) - .006 + .0045 * R.fbm(V, 40, 2, 408); bed = np.maximum(bed, -np.maximum(behind - .012, .004)); H = np.where(wd > -.001, H * (1 - inside) + bed * inside, H); edge = np.where((wd < .003) & (wd > -.006), np.minimum(edge, np.abs(wd)), edge); flesh = inside.copy()
    # rods: the plate is split into petals and rucked up, a crust of scale grips the bar
    rd = np.full(len(V), 9., np.float32); ra = np.zeros(len(V), np.float32); rr = np.full(len(V), .027, np.float32)
    for q in hosts:
        d = V - q['base']; m = np.flatnonzero(((d * d).sum(1) < .16 ** 2) & (N @ q['dir'] > -.1)); d = d[m]; h = np.array([0, 0, 1.]) if abs(q['dir'][2]) < .9 else np.array([1., 0, 0]); u = R.unit(np.cross(q['dir'], h)); v = np.cross(q['dir'], u); x, y = d @ u, d @ v; e = np.hypot(x, y); up = e < rd[m]; m = m[up]; rd[m] = e[up]; ra[m] = np.arctan2(y, x)[up]; rr[m] = q['r']
    t = rd / rr; pet = np.abs(np.sin(ra * 2.5 + 1.6 * n1)); ring = np.exp(-((t - 1.75) / .80) ** 2); H = H + ring * (.010 + .024 * pet) * np.minimum(rr / .027, 1.1) * (1 if name == 'body' else .6); H = H - .018 * R.step(.22, .02, pet) * np.exp(-((t - 2.1) / 1.0) ** 2); H = np.where(t < 1.32, H + .008 - .008 * R.step(1.0, 1.32, t) + .004 * n1, H); edge = np.where((t < 3) & (pet < .16) & (t > 1.4), np.minimum(edge, .002), edge); edge = np.where(np.abs(t - 1.35) < .10, .001, edge)
    H = H + .25 * (S @ H - H); no_ = no.astype(np.float32); H = H * (1 - no_)
    U = V + N * H[:, None]; U = R.smooth(U, S, 1, .35, -.36).astype(np.float32); N2 = R.normals(U, Q); o = dict(dpw=dpw, edge=edge, layer=s.layer, tone=s.tone, flesh=np.maximum(flesh, no_ * z['fleshy'] if 'fleshy' in z else 0), wound=wd, who=who.astype(np.int16), rod=t, hole=hole, H=H, base=V); rv = np.array([j for j, q in s.rivets if s.id[j] == q and wd[j] < -.012 and hole[j] < .05 and t[j] > 3 and no[j] < .1], int); c = np.exp(-edge / .0035)[:, None]; col = (np.array([.16, .10, .07]) + .10 * s.tone[:, None] * np.array([1, .55, .35])) * (1 - c) + c * np.array([.55, .22, .06]); f = o['flesh'][:, None]; col = col * (1 - f) + f * np.array([.16, .02, .02])
    np.savez(f'{ROOT}/work/skin_{name}.npz', V=U, Q=Q, N=N2, col=col.astype(np.float32), rivet=rv, rivet_n=N[rv], **{a: np.asarray(b, np.float32) if a != 'who' else b for a, b in o.items()}); print('skin', name, 'sheets', s.n, 'rivets', len(rv), 'raised at most', round(float(H.max()), 3), round(time.time() - t0, 1))


if __name__ == '__main__': sys.path.append(f'{os.path.dirname(ROOT)}/experimental_02/src'); run(sys.argv[1])

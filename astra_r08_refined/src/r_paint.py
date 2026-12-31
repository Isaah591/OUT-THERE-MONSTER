"""ASTRA R08, refinement: colour, worn metal, roughness for every point (rust that follows the sheets' edges, streaks below rods, wounds and holes, dirt in hollows, bare steel on rubbed corners, raw and dried tissue, old ivory).
    python r_paint.py -> adds work/paint_NAME.npz (col linear RGB, met, rgh)"""
import os, pickle, sys, time
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
W = f'{ROOT}/work/'; NAMES = ['skin_body', 'skin_head', 'gums', 'throat', 'teeth', 'rods', 'sinew', 'cable', 'shards', 'spine']; lin = lambda h: np.array([((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in bytes.fromhex(h)])
SCALE, UMBER, MID, WARM, BRIGHT, OCHRE, STEEL = (lin(x) for x in ('1f1613', '3f251a', '683620', '8b4824', 'bd6426', '95703f', '77706a'))
mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
_S = {}


def _ao(a):
    import embreex.rtcore as rc, embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    if 'e' not in _S:
        V, T = _S['VT']; s = rs.EmbreeScene(); TriangleMesh(s, V, T); _S['e'] = s
    n, i0, i1, far = a; V, N = _S['pts'][n]; V, N = V[i0:i1], N[i0:i1]; rg = np.random.default_rng(i0); K = 14; hit = np.zeros(len(V))
    for _ in range(K): d = rg.normal(size=V.shape); d = R.units(R.units(d) + N * 1.001).astype(np.float32); q = _S['e'].run((V + N * .0016).astype(np.float32), d, query='DISTANCE', dists=np.full(len(V), far, np.float32)); hit += q < far * .999
    return 1 - hit / K


def ambient(Z, far=.16):
    """how open each point is to its surroundings (0 buried, 1 free)"""
    o, Vs, Ts = 0, [], []
    for z in Z.values(): Q = z['Q']; Vs.append(z['V']); Ts.append(np.concatenate([Q[:, :3], Q[:, [0, 2, 3]]]) + o); o += len(z['V'])
    _S['VT'] = (np.concatenate(Vs).astype(np.float32), np.concatenate(Ts).astype(np.int32)); _S['pts'] = {n: (z['V'], z['N']) for n, z in Z.items()}; job = [(n, i, min(i + 60000, len(z['V'])), far) for n, z in Z.items() for i in range(0, len(z['V']), 60000)]
    with Pool(4) as p: r = p.map(_ao, job, 1)
    out = {n: [] for n in Z}
    for j, x in zip(job, r): out[j[0]].append(x)
    return {n: np.concatenate(x) for n, x in out.items()}


def drips(V, N, src, seed):
    """streaks running down from sources (point, half width, length, strength)"""
    o = np.zeros(len(V)); rg = np.random.default_rng(seed); wob = .010 * R.noise(V * (1, 1, .5), 14, seed) + .004 * R.noise(V, 45, seed + 1); br = .55 + .45 * R.noise(V * (1, 1, .12), 120, seed + 2)
    for p, w, L, s in src:
        for _ in range(max(2, int(w / .012))):
            q = p + np.array([rg.uniform(-w, w), rg.uniform(-w, w), rg.uniform(-.01, .02)]); l = L * rg.uniform(.35, 1.2); b = rg.uniform(.004, .013); dz = q[2] - V[:, 2]; k = np.flatnonzero((dz > -.01) & (dz < l) & (np.abs(V[:, 0] - q[0]) < .09) & (np.abs(V[:, 1] - q[1]) < .22)); d = V[k] - q; T = R.units(np.cross(N[k], (0, 0, 1.))); lat = np.abs((d * T).sum(1) + wob[k]); off = np.abs((d * N[k]).sum(1)); f = dz[k] / l; o[k] = np.maximum(o[k], s * np.exp(-(lat / (b * (1 - .4 * f))) ** 2) * (1 - f) ** .7 * (off < .07) * np.clip(br[k] + .3 * (1 - f), 0, 1))
    return o


def rust(V, N, ao, edge, tone, seed=0, sheet=1.):
    """dark iron under oxide; each sheet has its own age, and only some of them are breaking up fresh along the edge"""
    h = lambda k: np.modf(np.abs(np.sin(tone * 917.3 + k * 12.9)) * 43758.5)[0]; n1, n2, n3 = R.fbm(V, 5, 3, 900 + seed), R.fbm(V, 23, 3, 903 + seed), R.fbm(V, 90, 2, 906 + seed); wall = 1 - R.step(.55, .9, np.abs(N[:, 2])); run_ = R.fbm(V * (1, 1, .07), 46, 3, 921 + seed); old = np.clip(.5 + .55 * n1 + .60 * (h(1) - .5) * sheet, 0, 1)
    c = mix(np.tile(MID, (len(V), 1)), UMBER, .25 + .9 * R.step(.25, .75, old) + .3 * n2); c = mix(c, WARM, .75 * R.step(.10, .55, R.fbm(V, 11, 3, 912 + seed) - .5 * (old - .5))); c = mix(c, SCALE, .92 * R.step(.10, .55, R.fbm(V, 7, 3, 909 + seed) + .75 * (old - .5) + .18 * n3)); c = mix(c, WARM * 1.05, .60 * wall * R.step(.16, .60, run_)); c = mix(c, SCALE, .55 * wall * R.step(.12, .55, -run_))
    fresh = R.step(.52, .80, h(2)) * sheet + (1 - sheet); fresh = np.maximum(fresh, .12) * np.clip(.45 + .9 * R.noise(V, 9, 915 + seed), 0, 1); creep = np.exp(-edge / (.007 + .012 * np.clip(.5 + n2, 0, 1))) * np.clip(.55 + .8 * n2, 0, 1); c = mix(c, WARM, .75 * creep * np.clip(fresh + .25, 0, 1)); c = mix(c, BRIGHT, .70 * np.exp(-(edge / .0032) ** 2) * fresh); c = mix(c, SCALE, .55 * np.exp(-((edge - .0) / .0030) ** 2) * (1 - np.clip(fresh * 2, 0, 1))); c = mix(c, OCHRE, .42 * R.step(.22, .75, R.fbm(V, 31, 3, 918 + seed)) * R.step(.3, .95, N[:, 2])); return c * (1 + .24 * n3)[:, None] * (1 + .30 * (h(3) - .5) * sheet)[:, None], n1, n2, n3


def run():
    t0 = time.time(); I = pickle.load(open(W + 'info.pkl', 'rb')); Z = {n: dict(np.load(f'{W}{n}.npz')) for n in NAMES}
    for z in Z.values(): z['N'] = z['N'] if 'N' in z else R.normals(z['V'], z['Q'])
    if 'fast' in sys.argv: A = dict(np.load(W + 'ao.npz')); A = A if all(len(A[n]) == len(Z[n]['V']) for n in NAMES) else ambient(Z)
    else: A = ambient(Z)
    np.savez(W + 'ao.npz', **A); print('ambient', round(time.time() - t0, 1), flush=True); J = I['joints']; all_w = I['wounds'] + I['new_body'] + I['new_head']
    for name, z in Z.items():
        V, N, ao = z['V'], z['N'].astype(float), A[name]; dirt = np.clip((ao - .12) / .62, 0, 1); met = np.zeros(len(V)); rgh = np.full(len(V), .85); spec = np.ones(len(V)); low = R.step(.55, .0, V[:, 2])
        if name in ('skin_body', 'skin_head'):
            c, n1, n2, n3 = rust(V, N, ao, z['edge'], z['tone'], 0 if name == 'skin_body' else 40); head = name == 'skin_head'; src = [(r['base'] + r['dir'] * .01, r['r'] * 1.3, .42 if not head else .16, 1.) for r in I['rods'] if (r['host'] == 'skull') == head]; bl = [(w['c'] - np.array([0, 0, .5 * min(w['W'], .1)]), min(w['W'], w['L']) * .8, (.34 if not head else .12) * (w['L'] / .12) ** .5, .95) for w in all_w if (w['part'] in I['headparts']) == head]
            if head: import head as HD; bl += [(HD.Hw(x, -.01, h), .035, .16, .9) for x, h in ((-.20, .01), (-.15, .0), (.11, .02), (.17, .03), (-.21, .02), (.12, .03))]
            s1, s2 = drips(V, N, src, 930), drips(V, N, bl, 940); c = mix(c, mix(np.tile(BRIGHT, (len(V), 1)), WARM, .5 + .5 * n2), .80 * s1); c = mix(c, lin('2a0f0c'), .78 * s2); c = mix(c, SCALE * .55, z['hole'] * 1.0); far = np.maximum(-z['wound'], 0); c = mix(c, lin('330f0c'), .75 * np.exp(-far / .022) * np.clip(.7 + .7 * n2, 0, 1) * (z['wound'] < 0)); rb = z['rod']; c = mix(c, mix(np.tile(SCALE, (len(V), 1)), BRIGHT, .35 + .6 * n2), .8 * R.step(2.6, 1.5, rb))
            S = R.smoother(len(V), z['Q']); cv = ((V - S @ V) * N).sum(1); rub = R.step(.00030, .00085, cv) * R.step(.0, .45, R.fbm(V, 6, 2, 950) + .35 * n3) * (1 - z['flesh']) * R.step(.45, .8, ao) * R.step(-.006, -.030, z['wound']); met = .85 * rub; c = mix(c, STEEL * (1 + .5 * n3)[:, None], .62 * rub); rgh = .86 - .36 * rub - .10 * s1; fl = z['flesh']; meat = mix(np.tile(lin('5a1214'), (len(V), 1)), lin('1c0607'), .42 + .8 * n2); c = mix(c, meat, fl); rgh = rgh * (1 - fl) + fl * (.34 + .18 * n2)
            sc = R.step(.042, .014, c @ np.array([.21, .72, .07])) * (1 - z['flesh']) * R.step(.35, .75, ao) * np.clip(.75 + n3, 0, 1); met = np.maximum(met, .55 * sc); rgh = rgh - .30 * sc; c = c * (1 + .9 * sc)[:, None]          # bare mill scale: dark, but it shines like iron
            if head: k = np.load(W + 'form_head.npz')['socket'].astype(float); k = S @ (S @ k); sk = 1 - .985 * k; rgh = np.maximum(rgh, k); spec = 1 - k
            c = mix(c, lin('30241b'), .55 * low * np.clip(.6 + n2, 0, 1)) if not head else c; c = c * (.16 + .84 * dirt)[:, None] * (sk[:, None] if head else 1)
        elif name == 'shards': c, *_ , n3 = rust(V, N, ao, z['edge'] * 1., z['tone'], 7); c = mix(c, SCALE, .55 * z['under']); rb = np.exp(-(z['edge'] / .0022) ** 2) * R.step(.2, .6, R.noise(V, 19, 951)); met = .7 * rb; c = mix(c, STEEL, .6 * rb); c = c * (.25 + .75 * dirt)[:, None]; rgh = .85 - .3 * rb
        elif name == 'spine': S = R.smoother(len(V), z['Q']); cv = ((V - S @ V) * N).sum(1); c, n1, n2, n3 = rust(V, N, ao, np.full(len(V), .03), z['tone'], 9); rb = R.step(.00012, .00055, cv) * R.step(-.35, .25, n1 + .5 * n3); met = .8 * rb; c = mix(c, STEEL * 1.25, .75 * rb); c = mix(c, lin('3a0f0c'), .5 * R.step(.9, .4, ao)); c = c * (.20 + .80 * dirt)[:, None]; rgh = .80 - .32 * rb
        elif name == 'rods': n1, n2, n3 = R.fbm(V, 14, 3, 960), R.fbm(V, 48, 3, 961), R.fbm(V, 150, 2, 962); c = mix(np.tile(WARM * .9, (len(V), 1)), np.tile(BRIGHT * .45 + OCHRE * .30 + STEEL * .25, (len(V), 1)), .50 + .9 * n1 + .4 * n2) * 1.02; c = mix(c, SCALE * 1.2, .85 * R.step(.16, .6, n2 + .4 * z['scab'])); c = mix(c, BRIGHT, .65 * R.step(.30, .75, R.fbm(V, 33, 3, 963)) + .7 * np.exp(-np.clip(z['along'], 0, 9) / .030)); rb = z['edge'] * R.step(-.1, .4, n1 + .4 * n3); bare = R.step(.10, .45, n1 - .5 * n2) * (1 - rb); met = .85 * rb + .55 * bare; c = mix(c, STEEL * .55, .55 * bare); c = mix(c, STEEL * 1.05, .80 * rb); c = mix(c, SCALE, .75 * z['dark']); c = c * ((.25 + .75 * dirt) * (1 + .25 * n3))[:, None]; rgh = .80 - .36 * rb - .22 * bare
        elif name == 'cable': n2 = R.fbm(V, 40, 3, 970); c = mix(np.tile(SCALE, (len(V), 1)), MID, .5 + n2); c = mix(c, BRIGHT, .8 * R.step(.2, .6, R.fbm(V, 18, 2, 971))); met = .5 * R.step(.1, .5, n2); c = mix(c, STEEL * .6, .5 * met); c = c * (.2 + .8 * dirt)[:, None]; rgh = np.full(len(V), .6)
        elif name == 'sinew': n1, n2 = R.fbm(V, 15, 3, 980), R.fbm(V, 60, 2, 981); taut = 1 - np.abs(2 * z['t'] - 1); c = mix(np.tile(lin('6e1719'), (len(V), 1)), lin('a63a2c'), .4 + .7 * n1 + .5 * (z['tone'] - .5)); c = mix(c, lin('c08a68'), .66 * R.step(.45, 1, taut + .5 * n2) * R.step(.35, .8, z['tone'])); c = mix(c, lin('220809'), .60 * R.step(.0, .6, -n1 + .3 * n2) ); c = mix(c, MID, .55 * R.step(.25, .0, np.minimum(z['t'], 1 - z['t']) * 1.6)); c = c * (.26 + .74 * dirt)[:, None]; rgh = np.clip(.42 - .16 * z['wet'] + .16 * n2, .16, .7)
        elif name == 'gums': n1, n2 = R.fbm(V, 16, 3, 985), R.fbm(V, 55, 3, 986); c = mix(np.tile(lin('3c0d10'), (len(V), 1)), lin('74241f'), .30 + .9 * n1); c = mix(c, lin('1c0709'), R.step(.0, .5, n2 - .4 * n1)); c = mix(c, lin('9c6a55'), .35 * R.step(.40, .8, n2)); c = c * (.12 + .88 * dirt)[:, None]; rgh = np.clip(0.50 + .28 * n2, .26, .85)
        elif name == 'throat': n1 = R.fbm(V, 20, 3, 987); c = mix(np.tile(lin('38090c'), (len(V), 1)), lin('0c0304'), .5 + .7 * n1); c = c * (.08 + .72 * dirt * (1 - .75 * z['deep']))[:, None]; rgh = np.full(len(V), .38)
        else: t = z['t']; n1, n2, n3 = R.fbm(V * (1, 1, .3), 60, 3, 990), R.fbm(V, 120, 3, 991), R.fbm(V, 26, 3, 992); c = mix(np.tile(lin('b28648'), (len(V), 1)), lin('dcb570'), .35 + .6 * z['tone'] - .5 * n3); c = mix(c, lin('6b4019'), .62 * z['groove'] * (1 - .45 * t) + .45 * R.step(.1, .6, n1)); old = np.modf(z['tone'] * 7.31)[0]; c = c * (.62 + .45 * R.step(.05, .55, old))[:, None]; c = mix(c, lin('2f1a0c'), .95 * R.step(.50, .02, t + .20 * n1 + .14 * n3 + .12 * (old - .5))); c = mix(c, lin('3a0f0c'), .70 * R.step(.22, .02, t + .10 * n3)); c = mix(c, lin('4b2c12'), .60 * R.step(.80, 1.02, t + .08 * n3)); c = mix(c, lin('140a05'), .9 * z['crack']); c = mix(c, lin('7a5a2c'), .5 * z['chip']); c = mix(c, lin('3b2410'), .75 * R.step(.42, .62, n2)); c = c * (.30 + .70 * dirt)[:, None]; rgh = np.clip(.44 + .18 * n1 + .25 * z['chip'], .25, .85)
        np.savez(f'{W}paint_{name}.npz', spec=spec.astype(np.float32), col=np.clip(c, .0004, 1).astype(np.float32), met=np.clip(met, 0, 1).astype(np.float32), rgh=np.clip(rgh, .1, 1).astype(np.float32))
    print('painted', round(time.time() - t0, 1))


if __name__ == '__main__': sys.path.append(f'{os.path.dirname(ROOT)}/experimental_02/src'); run()

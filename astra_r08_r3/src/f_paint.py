"""ASTRA R08, third round: colour, worn metal, roughness for every point (rust that follows the sheets' edges, streaks below rods, wounds and holes, dirt in hollows, bare steel on rubbed corners, raw and dried tissue, old ivory).
    python f_paint.py -> adds work/paint_NAME.npz (col linear RGB, met, rgh)"""
import os, pickle, sys, time
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
W = f'{ROOT}/work/'; NAMES = ['skin_body', 'skin_head', 'gums', 'throat', 'teeth', 'rods', 'sinew', 'spine']; lin = lambda h: np.array([((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in bytes.fromhex(h)])
SCALE, UMBER, MID, WARM, BRIGHT, OCHRE, STEEL = (lin(x) for x in ('1c1513', '38241b', '5c3523', '7c4629', 'b0622d', '8c6d47', '77706a'))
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


def run():
    t0 = time.time(); I = pickle.load(open(W + 'info.pkl', 'rb')); Z = {n: dict(np.load(f'{W}{n}.npz')) for n in NAMES}
    for z in Z.values(): z['N'] = z['N'] if 'N' in z else R.normals(z['V'], z['Q'])
    if 'fast' in sys.argv: A = dict(np.load(W + 'ao.npz')); A = A if all(len(A[n]) == len(Z[n]['V']) for n in NAMES) else ambient(Z)
    else: A = ambient(Z)
    np.savez(W + 'ao.npz', **A); print('ambient', round(time.time() - t0, 1), flush=True); J = I['joints']; all_w = I['wounds'] + [I['rent']]
    for name, z in Z.items():
        V, N, ao = z['V'], z['N'].astype(float), A[name]; dirt = np.clip((ao - .12) / .62, 0, 1); met = np.zeros(len(V)); rgh = np.full(len(V), .85); spec = np.ones(len(V)); low = R.step(.55, .0, V[:, 2])
        if name in ('skin_body', 'skin_head'):
            head = name == 'skin_head'; k = .62 if head else 1.; sd = 40 if head else 0; n1, n2, n3 = R.fbm(V, 4.5, 3, 900 + sd), R.fbm(V, 23, 3, 903 + sd), R.fbm(V, 90, 2, 906 + sd); n5 = R.fbm(V, 11, 3, 912 + sd); tone, gone, wet, edge, rim, fl, raw, deep, cord, se = (z[q].astype(float) for q in ('tone', 'gone', 'wet', 'edge', 'rim', 'flesh', 'raw', 'deep', 'cord', 'seam')); up = R.step(.25, .95, N[:, 2]); under = R.step(-.1, -.85, N[:, 2]); wall = 1 - R.step(.55, .9, np.abs(N[:, 2])); run_ = R.fbm(V * (1, 1, .06), 42, 3, 921 + sd)
            # whole iron: dark, each plate its own age; where layers have lifted: red-brown, then raw orange powder in the deepest pits
            old = np.clip(.5 + .50 * n1 + .75 * (tone - .5), 0, 1); c = mix(np.tile(UMBER, (len(V), 1)), MID, .15 + .95 * old + .35 * n5); c = mix(c, SCALE, .88 * R.step(.10, .55, -n1 * .6 + n5 * .7 + .25 * n3 - .5 * (old - .5))); c = mix(c, WARM, .55 * R.step(.10, .55, n2 + .5 * n5) * (.35 + .65 * old)); big = R.fbm(V, 1.7 / k ** .5, 2, 960 + sd); c = mix(c, SCALE, .78 * R.step(.02, .34, big + .30 * n5 + .12 * (.5 - tone))); c = mix(c, lin('6a5a4b'), .42 * R.step(.12, .42, -big + .35 * n2 + .25 * n5) * R.step(-.1, .4, N[:, 2] + .3 * n1))          # whole stretches have gone black, others have bleached
            c = mix(c, mix(np.tile(MID, (len(V), 1)), WARM, .5 + 1.1 * n2), .80 * np.clip(gone * 2.2, 0, 1)); c = mix(c, mix(np.tile(WARM, (len(V), 1)), BRIGHT, .35 + .9 * n5), .55 * np.clip(gone * 2 - .7, 0, 1)); c = mix(c, lin('3a1a12'), .80 * np.clip(gone * 3 - 1.5, 0, 1) * R.step(-.3, .3, n2)); pit = R.step(.0012, .0060, -z['H'].astype(float)); c = mix(c, SCALE * .8, .55 * pit * (1 - fl))
            fresh = np.clip(.40 + 1.1 * R.noise(V, 6.5, 915 + sd) + .5 * (wet - .5), 0, 1); c = mix(c, BRIGHT, .62 * np.exp(-(edge / .0026) ** 2) * fresh); c = mix(c, WARM, .45 * np.exp(-edge / .011) * fresh); c = mix(c, SCALE, .60 * np.exp(-(edge / .0024) ** 2) * (1 - np.clip(fresh * 2, 0, 1)))
            c = mix(c, WARM * 1.05, .50 * wall * R.step(.14, .55, run_)); c = mix(c, SCALE * 1.1, .60 * wall * R.step(.10, .50, -run_)); c = mix(c, OCHRE, .46 * R.step(.10, .65, R.fbm(V, 19, 3, 918 + sd) + .25 * n1) * up); c = mix(c, SCALE, .50 * under); c = c * (1 + .22 * n3)[:, None] * (1 + .34 * (tone - .5))[:, None]; c = mix(c, SCALE * .7, .85 * np.clip(z['crack'], 0, 1))
            # what has run down: rust from rods and holes, old blood from the wounds; the iron round a wound is soaked and black
            src = [(r['base'] + r['dir'] * .01, r['r'] * 1.5, .46 if not head else .16, 1.) for r in I['rods'] if (r['host'] == 'skull') == head]; bl = [(w['c'] - np.array([0, 0, .5 * min(w['W'], .1)]), min(w['W'], w['L']) * .9, (.40 if not head else .13) * (w['L'] / .12) ** .5, 1.) for w in all_w if (w['part'] in I['headparts']) == head]
            if head: import head as HD; bl += [(HD.Hw(x, -.01, h), .035, .16, .9) for x, h in ((-.20, .01), (-.15, .0), (.11, .02), (.17, .03), (-.21, .02), (.12, .03))]
            s1, s2 = drips(V, N, src, 930), drips(V, N, bl, 940); c = mix(c, mix(np.tile(BRIGHT, (len(V), 1)), WARM, .55 + .5 * n2), .62 * s1); c = mix(c, lin('250d0a'), .80 * s2); soak = np.exp(-np.maximum(rim - .004, 0) / (.030 * k)) * np.clip(.75 + .9 * n2 + .4 * n5, 0, 1); c = mix(c, lin('230c0a'), .86 * soak); c = mix(c, SCALE * .5, z['hole']); rb = z['rod']; c = mix(c, mix(np.tile(SCALE, (len(V), 1)), BRIGHT, .30 + .7 * n2), .55 * R.step(3.2, 1.6, rb))
            S = R.smoother(len(V), z['Q']); cv = ((V - S @ V) * N).sum(1); rub = R.step(.00022, .00070, cv) * R.step(.0, .45, R.fbm(V, 5, 2, 950) + .35 * n3 + .25 * (1 - wet)) * (1 - fl) * (1 - deep) * R.step(.45, .8, ao) * R.step(.006, .030, rim); met = .80 * rub; c = mix(c, STEEL * (1 + .5 * n3)[:, None], .50 * rub); rgh = .88 - .34 * rub - .12 * s1
            sc = R.step(.040, .012, c @ np.array([.21, .72, .07])) * (1 - fl) * (1 - deep) * (1 - soak) * R.step(.35, .75, ao) * np.clip(.75 + n3, 0, 1); met = np.maximum(met, .50 * sc); rgh = rgh - .26 * sc; c = c * (1 + .8 * sc)[:, None]          # bare mill scale: dark, but it shines like iron
            # the torn edge and the inside of the iron
            c = mix(c, mix(np.tile(SCALE, (len(V), 1)), lin('4a2015'), .5 + .9 * n2), .85 * deep * (1 - fl))
            # muscle: old, dark, drying; cords catch the light, pale sinew shows on some, black scab and rust dust where it meets the iron
            m1, m2 = R.fbm(V, 7, 3, 955 + sd), R.fbm(V, 34, 3, 956 + sd); meat = mix(np.tile(lin('1b0507'), (len(V), 1)), lin('5b1513'), .10 + .95 * cord + .25 * m1); meat = mix(meat, lin('8d3a2b'), .50 * R.step(.62, .95, cord) * np.clip(.5 + m2, 0, 1)); meat = mix(meat, lin('a3795c'), .55 * R.step(.66, .96, cord + .14 * m2) * R.step(.18, .60, m1)); meat = mix(meat, lin('140607'), .75 * R.step(.12, .60, -m1 + .5 * m2)); meat = mix(meat, lin('3b1a12'), .55 * raw * np.clip(.55 + .9 * m2, 0, 1)); meat = mix(meat, MID * .8, .45 * raw * up * np.clip(.5 + m2, 0, 1)); c = mix(c, meat, fl); rgh = rgh * (1 - fl) + fl * np.clip(.50 + .22 * m2 + .14 * raw - .12 * cord, .28, .85); met = met * (1 - fl)
            if 'noplate' in np.load(W + f'form_{name[5:]}.npz').files: q = np.load(W + 'form_head.npz'); k_ = q['socket'].astype(float); k_ = S @ (S @ k_); sk = 1 - .985 * k_; rgh = np.maximum(rgh, k_); spec = 1 - k_; gum = np.clip(q['fleshy'], 0, 1) * (1 - k_); c = mix(c, lin('2a090b') * (1 + .5 * n2)[:, None], gum); rgh = rgh * (1 - gum) + .5 * gum
            c = mix(c, lin('2f251d'), .60 * low * np.clip(.6 + n2, 0, 1)) if not head else c; c = c * (.14 + .86 * dirt)[:, None] * (sk[:, None] if head else 1)
        elif name == 'spine': S = R.smoother(len(V), z['Q']); cv = ((V - S @ V) * N).sum(1); n1, n2, n3 = R.fbm(V, 14, 3, 965), R.fbm(V, 40, 3, 966), R.fbm(V, 120, 2, 967); c = mix(np.tile(SCALE, (len(V), 1)), MID, .45 + n1 + .5 * n2); c = mix(c, WARM, .6 * R.step(.15, .6, n2)); rb = R.step(.00012, .00055, cv) * R.step(-.35, .25, n1 + .5 * n3); met = .5 * rb; c = mix(c, STEEL * .9, .45 * rb); c = mix(c, lin('2a0d0a'), .6 * R.step(.9, .4, ao)); c = c * (.20 + .80 * dirt)[:, None]; rgh = .80 - .32 * rb
        elif name == 'rods': n1, n2, n3 = R.fbm(V, 14, 3, 960), R.fbm(V, 48, 3, 961), R.fbm(V, 150, 2, 962); c = mix(np.tile(WARM * .9, (len(V), 1)), np.tile(BRIGHT * .45 + OCHRE * .30 + STEEL * .25, (len(V), 1)), .50 + .9 * n1 + .4 * n2) * 1.02; c = mix(c, SCALE * 1.2, .85 * R.step(.16, .6, n2 + .4 * z['scab'])); c = mix(c, BRIGHT, .65 * R.step(.30, .75, R.fbm(V, 33, 3, 963)) + .7 * np.exp(-np.clip(z['along'], 0, 9) / .030)); rb = z['edge'] * R.step(-.1, .4, n1 + .4 * n3); bare = R.step(.10, .45, n1 - .5 * n2) * (1 - rb); met = .85 * rb + .55 * bare; c = mix(c, STEEL * .55, .55 * bare); c = mix(c, STEEL * 1.05, .80 * rb); c = mix(c, SCALE, .75 * z['dark']); c = c * ((.25 + .75 * dirt) * (1 + .25 * n3))[:, None]; rgh = .80 - .36 * rb - .22 * bare
        elif name == 'sinew': n1, n2 = R.fbm(V, 15, 3, 980), R.fbm(V, 60, 2, 981); taut = 1 - np.abs(2 * z['t'] - 1); c = mix(np.tile(lin('451012'), (len(V), 1)), lin('7c2a20'), .4 + .7 * n1 + .5 * (z['tone'] - .5)); c = mix(c, lin('a57a5c'), .62 * R.step(.45, 1, taut + .5 * n2) * R.step(.35, .8, z['tone'])); c = mix(c, lin('220809'), .60 * R.step(.0, .6, -n1 + .3 * n2) ); c = mix(c, MID, .55 * R.step(.25, .0, np.minimum(z['t'], 1 - z['t']) * 1.6)); c = c * (.26 + .74 * dirt)[:, None]; rgh = np.clip(.60 - .12 * z['wet'] + .20 * n2, .38, .85)
        elif name == 'gums': n1, n2 = R.fbm(V, 16, 3, 985), R.fbm(V, 55, 3, 986); c = mix(np.tile(lin('3c0d10'), (len(V), 1)), lin('74241f'), .30 + .9 * n1); c = mix(c, lin('1c0709'), R.step(.0, .5, n2 - .4 * n1)); c = mix(c, lin('9c6a55'), .35 * R.step(.40, .8, n2)); c = c * (.12 + .88 * dirt)[:, None]; rgh = np.clip(0.50 + .28 * n2, .26, .85)
        elif name == 'throat': n1 = R.fbm(V, 20, 3, 987); c = mix(np.tile(lin('38090c'), (len(V), 1)), lin('0c0304'), .5 + .7 * n1); c = c * (.08 + .72 * dirt * (1 - .75 * z['deep']))[:, None]; rgh = np.full(len(V), .38)
        else:                                                    # old ivory: streaked along its length, rotten brown at the root, dull worn tips, no two the same age
            t = z['t']; L1 = V * (1, 1, .10); n1, n3, n4, n6 = R.fbm(L1, 70, 3, 990), R.fbm(V, 26, 3, 992), R.fbm(L1, 190, 2, 993), R.fbm(V, 9, 2, 994); old = np.modf(z['tone'] * 7.31)[0]; c = mix(np.tile(lin('9a7138'), (len(V), 1)), lin('d3ae68'), .35 + .6 * z['tone'] - .5 * n3 + .35 * n1); c = mix(c, lin('8f8468'), .22 * R.step(.05, .55, n6) * R.step(.25, .6, t)); c = mix(c, lin('5f3c1b'), .60 * z['groove'] * (1 - .45 * t) + .55 * R.step(.02, .5, n1)); c = mix(c, lin('2a170c'), .70 * R.step(.16, .50, n4) * (.35 + .65 * R.step(.9, .2, t))); c = c * (.55 + .52 * R.step(.05, .65, old))[:, None]; c = mix(c, lin('2b170b'), .95 * R.step(.54, .02, t + .24 * n1 + .16 * n3 + .18 * (old - .5))); c = mix(c, lin('3a0e0b'), .78 * R.step(.26, .02, t + .14 * n3 + .10 * n1)); c = mix(c, lin('3a0d0a'), .50 * R.step(.25, .6, R.fbm(L1, 40, 3, 995)) * R.step(.9, .3, t)); c = mix(c, lin('5b4326'), .55 * R.step(.80, 1.02, t + .10 * n3)); c = mix(c, lin('120905'), .9 * z['crack']); c = mix(c, lin('7f6a45'), .5 * z['chip']); c = c * (.26 + .74 * dirt)[:, None]; rgh = np.clip(.46 + .20 * n1 + .22 * z['chip'] + .10 * n3, .28, .88)
        np.savez(f'{W}paint_{name}.npz', spec=spec.astype(np.float32), col=np.clip(c, .0004, 1).astype(np.float32), met=np.clip(met, 0, 1).astype(np.float32), rgh=np.clip(rgh, .1, 1).astype(np.float32))
    print('painted', round(time.time() - t0, 1))


if __name__ == '__main__': sys.path.append(f'{os.path.dirname(ROOT)}/experimental_02/src'); run()

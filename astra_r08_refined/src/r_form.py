"""ASTRA R08, refinement: the body's form.  The original's own blocks (experimental_02/src/body.py: same pose, sizes and joints) become one distance field: blended where they meet, dented, ribbed, with a spine, real shoulders and a torn waist.
    python r_form.py -> work/form_body.npz"""
import os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path[:0] = [HERE, f'{REPO}/experimental_02/src']; sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import body, head  # noqa: E402  (the original's own numbers, read only)
from model import Model  # noqa: E402
H = .0067


def original(): m = Model(8); body.build_body(m); head.build_head(m); return m


def wounds(p): return [dict(c=z['c'], a=z['a'], n=z['n'], L=z['L'], W=z['W'], strands=z.get('strands', True), part=p['name']) for z in p['wounds'].z]


def build():
    t0 = time.time(); m = original(); J = m.info['joints']; G = R.Grid((-1.42, -1.86, -.06), (1.0, .82, 2.72), H); parts = {p['name']: p for p in m.parts if p['group'] == 'body'}
    toes = []; k = dict(torso=.02, neck=.09, pelvis=.05, hip_R=.05, hip_L=.05, groin=.04, arm_long=.035, arm_short=.045, thigh_R=.05, thigh_L=.05, shin_R=.035, shin_L=.035, ankle_R=.05, ankle_L=.05, foot_R=.05, foot_L=.05); seg = []
    for n, p in parts.items():
        co = p['coarse']; V = co.arrays(); V = V.copy()
        if n.startswith('toe'):                                  # toes: the same blocks, broken to wedges of different lengths
            r = np.random.default_rng(sum(map(ord, n)) * 7); d = R.unit((V[4:].mean(0) - V[:4].mean(0)) * 0 + (J['toe_' + n[4]] - J['ankle_' + n[4]]) * (1, 1, 0)); f = (V - V.mean(0)) @ d; w = f > 0; V[w] += d * r.uniform(-.012, .016); V[w & (V[:, 2] > .05), 2] -= r.uniform(.012, .034); u = np.cross((0, 0, 1), d); q = (V - V.mean(0)); toes.append((V.mean(0) + d * (q @ d).max() * .70 + np.array([0, 0, q[:, 2].max() * .7]), d, 2 * np.abs(q @ u).max()))
        sl, d = G.poly(V, co.F)
        if n in ('torso', 'arm_long', 'arm_short', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L'): P = G.pts(sl); d = d + (.009 if n == 'torso' else .013) * R.fbm(P, 3.1, 2, 11) + .012 * R.step(.35, .75, R.noise(P, 5.3, 12)) * (1 if n == 'torso' else R.step(.10, .26, np.linalg.norm(P - np.float32(co.path[-1]), axis=-1)))   # beaten out of true, stove in here and there
        G.add((sl, d), k.get(n, .006 if n[0] == 't' and n[1] == 'o' and n[2] == 'e' else .012)); print(n, round(time.time() - t0, 1), flush=True)
        if hasattr(co, 'path'): seg += [(a, b) for a, b in zip(co.path[:-1], co.path[1:])]
        elif n.startswith('toe') or n.startswith('ankle'): c = V.mean(0); d = R.unit((J['toe_' + n[-1 if n[0] == 'a' else 4]] - J['ankle_' + n[-1 if n[0] == 'a' else 4]]) * (1, 1, 0)); seg.append((c - d * .05, c + d * .05))
        else: c = V.mean(0); seg.append((c - R.unit(J['pelvis_x']) * .12, c + R.unit(J['pelvis_x']) * .12))
    X = np.array([1., 0, 0]); ax = R.unit(J['torso_axis']); bk = R.unit(np.cross(X, ax)); bk = bk if bk[1] > 0 else -bk
    tp = lambda s, x=0, b=0: J['spine'] + (J['chest_top'] - J['spine']) * ((s - .34) / .70) + X * x + bk * b
    # shoulders: a real yoke of buckled plate between the chest and each arm (the long arm used to stand beside the body)
    for sd, a, b, r in ((-1, tp(.93, -.24, -.02), J['shoulder_R'] + (.05, 0, .015), .100), (1, tp(.93, .24, -.02), J['shoulder_L'] + (-.02, .0, .03), .115)):
        G.add(G.func(np.minimum(a, b) - .3, np.maximum(a, b) + .3, lambda P: np.maximum(R.capsule(P * np.float32((1, 1, 1)), a, b, r, r * 1.05), -.2) + .010 * R.fbm(P, 9, 2, 5)), .07)
    # where the crooked spine lies under the back (r_parts.py puts the iron vertebrae there)
    rg = np.random.default_rng(21); y = np.linspace(.30, .93, 8); surf = []
    for i, s in enumerate(y):
        x = -.012 + .016 * np.sin(i * 1.9) - .055 * (s - .62); q = tp(s, x)
        hit = [d for d in np.arange(0, .6, .004) if G.at((q + bk * d)[None])[0] > 0][:1]; surf.append(q + bk * (hit[0] if hit else .3))
    # ribs pushing through the plate on both flanks and the front, uneven
    sl = G.box((-.55, -1.0, 1.35), (.52, .35, 2.35)); P = G.pts(sl); s = (P - J['spine']) @ ax.astype(np.float32) + .10 * ((P - J['spine'].astype(np.float32)) @ bk.astype(np.float32)); side = np.abs(P[..., 0] - .005); ph = s * 2 * np.pi / .118 + side * 5.5 * (1 + .25 * np.sign(P[..., 0])) + .9 * R.noise(P, 4, 3); amp = R.step(.10, .20, side) * R.step(-.12, .0, s) * (1 - R.step(.28, .42, s)) * (.6 + .6 * R.noise(P, 3.2, 9)) * (1 - R.step(.02, .16, (P - J['spine'].astype(np.float32)) @ bk.astype(np.float32))); near = np.linalg.norm(np.stack([np.maximum(np.abs(P[..., 0]) - .43, 0)]), axis=0) < 1e-3; G.D[sl] -= np.where(near, .013 * amp * np.maximum(np.cos(ph), -.4), 0).astype(np.float32); del P, s, side, ph, amp
    # the waist: the straight hem becomes a torn edge and the middle is hollowed so the legs hang out of a broken shell
    sl = G.box((-.5, -.62, 1.10), (.52, .36, 1.42)); P = G.pts(sl); z = 1.262 + .040 * R.fbm(P * (1, 1, 0), 7.5, 3, 31) + .02 * np.sign(np.sin(P[..., 0] * 31 + 4 * R.noise(P * (1, 1, 0), 5, 7))) * R.step(.1, .3, np.abs(P[..., 0])); legs = np.minimum(np.minimum(R.capsule(P, J['hip_R'], J['knee_R'], .165), R.capsule(P, J['hip_L'], J['knee_L'], .165)), R.capsule(P, J['pelvis'] - (0, 0, .11), J['pelvis'] - (0, 0, .10), .10)); d = np.maximum(P[..., 2] - z, -legs); G.D[sl] = -R.smin(-G.D[sl], d.astype(np.float32), .012); del P
    # arm ends: the long arm is a torn, hollow sleeve; the short one is stove in
    for n, dp in (('arm_long', .30), ('arm_short', .12)):
        co = parts[n]['coarse']; T, u, v = (co.frames[i][-1] for i in range(3)); e = co.arrays()[co.rings[-1]]; b = e.mean(0); r = [np.abs((e - b) @ q).max() - .044 for q in (u, v)]; M = np.array([u, v, T]); print(n, 'end', np.round(r, 3))
        def hole(P):
            q = (P - b.astype(np.float32)) @ M.astype(np.float32).T; j = .012 * R.fbm(P, 11, 3, 41); wd = 1 - .25 * R.step(0, 1, -q[..., 2] / dp); e = ((np.abs(q[..., 0]) / (r[0] * wd)) ** 4 + (np.abs(q[..., 1]) / (r[1] * wd)) ** 4) ** .25; return np.maximum((e - 1) * r[0] + j, -(q[..., 2] + dp + j))
        G.cut(G.func(b - .34, b + .34, hole), .014)
        def rim(P): q = (P - b.astype(np.float32)) @ M.astype(np.float32).T; an = np.arctan2(q[..., 1], q[..., 0]); return np.where(q[..., 2] > -.16, -(q[..., 2] - (.012 - .034 * np.abs(np.sin(an * 3.5 + 1.3 * R.noise(P, 7, 51))) - .03 * np.abs(R.noise(P, 17, 52)))), .08)
        sl, d = G.func(b - .32, b + .32, rim); G.D[sl] = -R.smin(-G.D[sl], d, .006)
    print('field', round(time.time() - t0, 1)); from scipy import ndimage as ND; G.D = ND.gaussian_filter(G.D, .7)
    V, Q = R.nets(G.D, G.lo, H); V, Q, nc = R.largest(V, Q); S = R.smoother(len(V), Q); V = R.smooth(V, S, 2); V, Q = R.divide(V, Q); S = R.smoother(len(V), Q); V = R.smooth(V, S, 2).astype(np.float32); print('mesh', len(V), len(Q), 'pieces', nc, round(time.time() - t0, 1), V.min(0).round(3), V.max(0).round(3))
    A, B = np.array([a for a, _ in seg]), np.array([b for _, b in seg]); best, g = np.full(len(V), 9.), np.zeros((len(V), 3))
    for a, b in seg: q = b - a; t = np.clip((V - a) @ q / (q @ q), 0, 1); d = np.linalg.norm(V - a - t[:, None] * q, axis=1); w = d < best; best[w] = d[w]; g[w] = R.unit(q)
    W = [w for p in m.parts for w in wounds(p)]; rods = [dict(base=r['base'], dir=r['dir'], L=r['L'], r=r['r'], host=r['host']) for r in m.info['rods']]
    np.savez(f'{ROOT}/work/form_body.npz', V=V, Q=Q, grain=g.astype(np.float32), spine=np.array(surf))
    # new openings: one long rent down the back beside the spine, joining the two small old ones
    new = []
    for s_, x, L, W_, tw in ((.615, -.012, .300, .088, -.12),):
        q = tp(s_, x); d = next(d for d in np.arange(0, .6, .004) if G.at((q + bk * d)[None])[0] > 0); new.append(dict(c=q + bk * d, a=R.unit(ax + X * tw), n=bk, L=L, W=W_, strands=True, part='torso', spine=True))
    import pickle; pickle.dump(dict(joints=J, wounds=W, rods=rods, teeth=m.info['teeth'], pupils=m.info['pupils'], bk=bk, ax=ax, headparts=[p['name'] for p in m.parts if p['group'] == 'head'], new_head=[], new_body=new, toes=toes, spine=np.array(surf)), open(f'{ROOT}/work/info.pkl', 'wb')); print('done', round(time.time() - t0, 1))


if __name__ == '__main__': os.makedirs(ROOT + '/work', exist_ok=True); build()

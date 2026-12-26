"""The withered skin for the body with an anatomy: the colours and measures of pm5_skin.py, but its wrinkles follow what lies under them.

    python pm5_anatomy_skin.py          q_x_anatomy -> sk_x_anatomy

pm5_skin.py draws one upright grain over the whole body, which hides the forms. Here wrinkles run along the muscle below, gather across the joints and fade out in between.
"""
import os, sys
import numpy as np
from scipy import ndimage
import pm5_shape as S
from pm5_noise import noise
from pm5_shape import step
from pm5_anatomy import flaky
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); K = {}
# joints where the hide gathers in cross folds: middle, reach, strength
JOINT = [((-.360, -.080, 1.740), .13, 1.), ((.330, -.080, 1.760), .12, 1.), ((-.360, .170, 1.700), .12, .8), ((.330, .150, 1.690), .11, .8), ((-.520, .040, 1.440), .13, 1.), ((.460, -.180, 1.440), .12, 1.), ((-.270, .150, .680), .13, 1.), ((.240, .190, .660), .12, 1.), ((-.200, -.130, 1.120), .13, .8), ((.170, -.120, 1.110), .12, .8), ((-.290, .080, 1.440), .14, .7), ((.250, .080, 1.430), .13, .7), ((-.400, -.130, .260), .11, .8), ((.300, -.060, .270), .11, .8), ((-.630, -.120, 1.060), .10, .7), ((.560, -.360, 1.050), .10, .7)]


def ways(v, N, f):
    """for every point which way the flesh runs, along the surface"""
    from pm5_build import laplace
    z = np.load(W + '/x_anatomy_more.npz'); way = z['way']; c = tuple(np.clip(np.round((v - S.LO) / S.STEP).astype(int), 0, np.array(way.shape[1:]) - 1).T); d = np.stack([way[i][c] for i in range(3)], 1) / 127.; A = laplace(f, len(v)); T = np.einsum('ij,ik->ijk', d, d).reshape(-1, 9)
    for _ in range(30): T = A @ T
    e = np.linalg.eigh(T.reshape(-1, 3, 3))[1][:, :, 2]; e = e - (e * N).sum(1)[:, None] * N; e /= np.linalg.norm(e, axis=1)[:, None] + 1e-9
    F = z['F'].astype(np.float32); at = lambda q: ndimage.map_coordinates(q, ((v - S.LO) / S.STEP).T, order=1, mode='nearest'); wide = [at(ndimage.gaussian_filter(F, s)) - at(F) for s in (3, 6)]; g = step(at(np.load(W + '/explore_base.npz')['guard'].astype(np.float32)), .02, .60); K.update(v=v, N=N, e=e, b=np.cross(N, e), g=g, cleft=(1 - g) * (np.clip(-wide[0] / .0060, -1, 1.5) * .6 + np.clip(-wide[1] / .0140, -1, 1.5) * .6))          # g: head and pincers keep the approved skin          # cleft: above nought between the forms, below on top of them


def drawn(P, d, size, long, ch, seed, n=9):
    """a noise drawn out along d"""
    t = np.linspace(-1, 1, n) * long; g = np.cos(t / long * np.pi / 2.2); return sum(w * noise(P + u * d, size, ch, seed) for u, w in zip(t, g)) / np.sqrt((g ** 2).sum()) / 1.25


def PART(k):
    P, N, e, b, cl = (K[i][k] for i in ('v', 'N', 'e', 'b', 'cleft')); big, mid = noise(P, .33, 0, 5), noise(P, .13, 1, 2); crest = lambda x, w: np.exp(-np.abs(x) / w)
    a1, a2 = drawn(P, e, .024, .055, 1, 5), drawn(P, e, .0115, .030, 2, 6); on = step(mid + .4 * big, -.35, .30); fold = crest(a1, .20) * on; fine = crest(a2, .25) * step(noise(P, .09, 3, 8), -.40, .25)          # dry folds along the muscle, in drifts
    j = np.zeros(len(P))
    for c, r, s in JOINT: j = np.maximum(j, s * step(1 - np.linalg.norm(P - c, axis=1) / r, .0, .65))
    x1, x2 = drawn(P, b, .022, .045, 4, 15), drawn(P, b, .050, .060, 5, 17); cross = crest(x1, .22) * j; slack = crest(x2, .16) * step(noise(P, .16, 2, 19), .10, .45) * (1 - j)          # folds across the joints, and a few slack ones elsewhere
    s1 = drawn(P, e, .070, .080, 3, 25); split = np.exp(-(s1 / .060) ** 2) * step(noise(P, .17, 4, 27), .12, .42) * step(np.abs(N[:, 2]), .95, .7)          # long dry splits, few
    y = drawn(P, e, .085, .085, 2, 41); lift = step(noise(P, .15, 0, 43) + .35 * mid, -.18, .12); lip = np.exp(-np.clip(y, 0, None) / .10) * step(y, -.012, .012) * lift; under = np.exp(-(y / .055) ** 2) * (y < .004) * lift          # where the dry skin has come loose: one side of the edge stands up, the other lies in its shade
    z = drawn(P, b, .075, .040, 3, 45); lift2 = step(noise(P, .13, 1, 47), .02, .28); lip = np.maximum(lip, .8 * np.exp(-np.clip(z, 0, None) / .09) * step(z, -.012, .012) * lift2); under = np.maximum(under, .8 * np.exp(-(z / .05) ** 2) * (z < .004) * lift2)
    h = .0062 * lip - .0036 * under - .0062 * fold - .0030 * fine - .0056 * cross - .0050 * slack - .0068 * split + .0022 * noise(P, .045, 2, 4) + .0030; dark = np.clip(np.maximum.reduce([.95 * split, .85 * under, .66 * fold, .66 * cross, .50 * slack, .36 * fine]), 0, 1); pale = np.clip(.42 * step(-cl, .05, .8) + .45 * lip + .20 * noise(P, .10, 2, 6), 0, 1) * (1 - dark); wine = np.clip(.75 * split + .40 * step(cl, .15, .9) + .40 * step(-big, .25, .7), 0, 1)
    c1, c2 = drawn(P, e, .016, .060, 1, 34), drawn(P, e, .034, .080, 3, 36); r = crest(c1, .35) + .8 * crest(c2, .30); q = np.maximum(.75 * flaky(P), K['g'][k])[:, None]; H = np.stack([h, dark, pale, wine], 1) * (1 - q) + q * np.stack(surface(P, N, 'withered'), 1); return H.astype(np.float32), np.stack([.0070 * (.8 - r), 1.8 * (1 - .9 * r)], 1).astype(np.float32)


if __name__ == '__main__':
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pm5_skin.py'); t = open(p).read(); a = "R = p.map(_part, [(q, w, kind) for q, w in zip(np.array_split(v, k_), np.array_split(N, k_))], chunksize=1)"; assert t.count(a) == 1; t = t.replace(a, "R = p.map(PART, np.array_split(np.arange(len(v)), k_), chunksize=1)")
    a = "range(4 * (kind == 'withered'))"; assert t.count(a) == 1; i = t.index('\n', t.index(a)); t = t[:i].replace(a, 'range(2)') + "\n    J = H\n    for _ in range(2): J = .5 * (J + A @ J)\n    H = H + K['g'][:, None] * (J - H)" + t[i:]
    a = "    k_ = max(4, len(v) // 90000)\n"; assert t.count(a) == 1; t = t.replace(a, a + "    ways(v, N, f)\n"); a = "    cav = np.zeros(len(v)); s = x.copy()\n"; assert t.count(a) == 1; t = t.replace(a, a.replace("    cav", "    c = c * np.clip(1 - .55 * K['cleft'], .38, 1.32)[:, None]; cav", 1))          # the clefts between the forms darker, their crowns worn paler
    keep = {k: globals()[k] for k in ('PART', 'ways', 'K', 'drawn')}; sys.argv = [p, W + '/q_x_anatomy.npz', W + '/sk_x_anatomy.npz', 'withered']; g = globals(); exec(compile(t.replace("if __name__ == '__main__':", "g_ = globals(); g_.update(keep)\nif __name__ == '__main__':"), p, 'exec'), g)

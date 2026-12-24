"""Purple Monster V5, step 3: the skin. It raises or lowers the finished sculpt by a few millimetres and gives it its colours; the shape stays as it is.

    python pm5_skin.py SCULPT.npz OUT.npz KIND            KIND: crust | fibre | blight
crust   dried hide: broad cracks in some places, leathery folds in others, thin curling skin at the torn edges
fibre   mummified tissue: long grain, splits that follow the limbs, raised cords like roots
blight  tight hide that something grows on: clusters of hard knots, burst blisters, pits
"""
import sys, time
import numpy as np
from scipy.spatial import cKDTree
from multiprocessing import Pool
from pm5_noise import noise
from pm5_shape import step
from pm5_build import normals, laplace

lin = lambda c: (lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4))(np.asarray(c, float) / 255)
mix = lambda a, b, t: a + (b - a) * (t[:, None] if np.ndim(a) == 2 or np.ndim(b) == 2 or np.ndim(t) == 1 else t)
HIDE, PALE, COAL, WINE, DUST, FLESH, DEEP, CORD, TOOTH = (lin(c) for c in ((84, 65, 93), (136, 118, 138), (57, 44, 68), (80, 34, 52), (112, 98, 118), (18, 11, 16), (8, 5, 8), (36, 24, 31), (126, 110, 118)))


TINT = dict(crust=((86, 62, 98), .85, .62), fibre=((78, 57, 92), 1.0, .50), blight=((94, 68, 99), .60, .85))          # ground colour, share of charcoal, share of burgundy

#   'withered': the skin of kind fibre in the final, darker colours: bruised violet and charcoal, burgundy only as an undertone
WITHERED = dict(HIDE=(38, 31, 58), PALE=(58, 51, 78), COAL=(27, 25, 38), WINE=(43, 21, 38), DUST=(49, 46, 66), FLESH=(15, 7, 11), DEEP=(5, 3, 6), CORD=(29, 14, 21), TOOTH=(78, 68, 80)); BRUISE = lin((28, 26, 58)); HORN = [(92, 68, 100), (34, 24, 36), (62, 26, 38)]
TINT['withered'] = ((38, 31, 58), .95, .26); RIM = (58, 34, 44)

def cells(P, size, seed, stretch=(1, 1, 1), warp=.35, jit=.49):
    """irregular cells: distance to the nearest border and a random number per cell"""
    st = np.asarray(stretch, float); W = (P + warp * size * np.stack([noise(P, size * 1.3, i, seed) for i in range(3)], 1) + 1.2) / st; r = np.random.default_rng(seed); lo = np.floor(W.min(0) / size) - 2; n = (np.ceil(W.max(0) / size) + 2 - lo).astype(int)
    g = np.stack(np.meshgrid(*[np.arange(i) for i in n], indexing='ij'), -1).reshape(-1, 3) + lo; h = np.modf(np.abs(np.sin(g @ np.array([[127.1, 269.5, 113.5], [311.7, 183.3, 271.9], [74.7, 246.1, 124.6]]) + seed) * 43758.5453))[0]; q = (g + .5 + (h - .5) * 2 * jit) * size
    d, i = cKDTree(q).query(W, k=2); return (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(q[i[:, 1]] - q[i[:, 0]], axis=1) + 1e-9), h[i[:, 0], 0]


def tears(P, size, seed, w, share, st=(1, 1, 1)):
    """splits that wander, branch and fade out: where a slow noise crosses nought, only in parts"""
    Q = P / np.asarray(st, float); a = noise(Q, size, 1, seed) + .30 * noise(Q, size * .35, 2, seed); b = noise(Q, size * .8, 4, seed + 3) + .30 * noise(Q, size * .3, 5, seed); on = step(noise(P, size * 1.05, 3, seed), .25 - share, .60 - share); on2 = step(noise(P, size * .95, 0, seed + 5), .35 - share, .70 - share); x = np.minimum(np.abs(a) / (w * (.25 + on)), np.abs(b) / (w * .7 * (.25 + on2))); return np.exp(-x ** 1.4) * np.maximum(on, on2), x


ridge = lambda x, w: np.exp(-(x / w) ** 2)
def cracks(P, size, seed, width, st=(1, 1, 1), warp=.45): e, r = cells(P, size, seed, st, warp); w = width * (.35 + .9 * np.clip(.5 + noise(P, size * 1.6, 3, seed), 0, 1.3)); return np.exp(-np.clip(e, 0, None) / w), e, r


def bumps(P, clusters, size, seed):
    """clusters of round growths: height (0..1), and for each point its growth's random number and relative distance"""
    r = np.random.default_rng(seed); k = 11000; q = r.uniform((-.80, -.72, 0), (.72, .46, 2.45), (k, 3)); c = noise(q, .20, 1, seed) + .5 * noise(q, .09, 2, seed); q = q[c > clusters]; R = size * (.45 + 1.0 * r.random(len(q)) ** 2.2); d, i = cKDTree(q).query(P, k=4); x = d / R[i]; j = x.argmin(1); a = np.arange(len(P)); return np.sqrt(np.clip(1 - x[a, j] ** 2, 0, 1)), r.random(len(q))[i[a, j]], x[a, j]


def grain(P, N, size, long, ch, seed=0, warp=.35):
    """a noise drawn out along the limbs, laid on from the front and from the side so that it never runs across them"""
    w = np.abs(N) ** 3 + 1e-3; w = w[:, :2] / w[:, :2].sum(1)[:, None]; b = warp * size * noise(P, size * 4, 5, seed + 2)
    a = noise(np.c_[P[:, 0] + b, np.zeros(len(P)), P[:, 2] / long], size, ch, seed); c = noise(np.c_[P[:, 1] + 3.1 + b, np.zeros(len(P)), P[:, 2] / long], size, ch, seed); return a * w[:, 1] + c * w[:, 0]


def surface(P, N, kind):
    """height in metres, crack darkness, paleness and wine-colour of the hide at every point"""
    big = noise(P, .33, 0, 5); mid = noise(P, .15, 1, 2)
    if kind == 'crust':                  # broad leathery fields that have shrunk and split; the lips of the splits dried upwards
        q = step(big + .45 * mid, -.55, .05); c1, x1 = tears(P, .150, 11, .062, .56, (1, 1, 1.5)); c2, x2 = tears(P, .060, 12, .060, .16); near1 = np.exp(-(x1 / 5) ** 2)
        rim = np.exp(-(np.clip(x1 - 1.5, 0, None) / 1.7) ** 2) * step(x1, .7, 1.7) * step(noise(P, .2, 3, 11), -.35, .15); wr = ridge(grain(P, N, .020, 3.5, 2), .20) * step(noise(P, .16, 4, 7), .0, .45)
        h = q * (-.0165 * c1 + .0070 * rim) - .0045 * c2 * (1 - near1) + .0050 * noise(P, .090, 3, 4) + .0026 * wr * (1 - c1); return h, np.maximum(c1 * q, .7 * c2 * (1 - near1)), .65 * rim * q + .25 * wr + .30 * noise(P, .10, 2, 6), np.clip(.9 * c1 * q + .5 * near1 * q, 0, 1)
    if kind in ('fibre', 'withered'):                  # sinew and root: ropes that swell, fork and split along the limbs
        a = grain(P, N, .040, 5.5, 2, 3, .9); b = grain(P, N, .020, 6.0, 4, 1, .7); rope = 1 - np.clip(np.abs(a) / .42, 0, 1); rope = np.sqrt(np.clip(1 - rope ** 2, 0, 1)); q = step(big + .5 * mid, -.6, -.05); fine = 1 - np.clip(np.abs(b) / .30, 0, 1)
        v = noise(P * (1, 1, .60), .170, 3, 9); root = ridge(v, .085) * step(noise(P, .30, 4, 4), -.30, .1); v2 = noise(P * (1, 1, .75), .095, 5, 2); root = np.maximum(root, .60 * ridge(v2, .080) * step(noise(P, .22, 1, 8), -.05, .35)); split = ridge(a, .085) * q
        h = q * (.0105 * (rope - .75) - .0070 * split) - .0022 * fine * q + (1 - q) * .0045 * noise(P, .08, 2, 4) + .0115 * root * (1 - .6 * split)
        if kind == 'withered':                                 # drier and harsher: the same cords, thinner, and the hide between them split and flaking
            c1, x1 = tears(P, .120, 11, .050, .42, (1, 1, 1.6)); c2, x2 = tears(P, .048, 12, .055, .24, (1, 1, 1.4)); lip = np.exp(-(np.clip(x1 - 1.4, 0, None) / 1.5) ** 2) * step(x1, .7, 1.6); h = h - .0035 * root - .0110 * c1 + .0032 * lip - .0040 * c2 * (1 - c1); return h, np.clip(np.maximum(np.maximum(split, .30 * fine * q), np.maximum(.95 * c1, .6 * c2)), 0, 1), .60 * root + .30 * (rope - .5) * q + .35 * lip, np.clip(.7 * split + .8 * np.exp(-(x1 / 4) ** 2) + .40 * step(-big, .2, .7), 0, 1)
        return h, np.maximum(split, .30 * fine * q), .75 * root + .30 * (rope - .5) * q, np.clip(.8 * split + .45 * step(-big, .2, .7), 0, 1)
    b, rb, x = bumps(P, -.06, .027, 31); burst = (rb > .58) * np.exp(-(x / .48) ** 2.6) * (b > 0); lip = (rb > .58) * np.exp(-((x - .62) / .16) ** 2); s, rs, xs = bumps(P + .4, .20, .012, 37); s = s * (b <= 0)          # tight, smooth hide that something grows in: swellings in colonies, many burst open
    f = ridge(noise(P * (1, 1, 1.7), .10, 2, 1), .10); h = .0165 * b - .0260 * burst + .0030 * lip + .0055 * s + .0045 * noise(P, .10, 3, 4) - .0040 * f; return h, np.maximum(burst, .35 * f), .55 * b * (1 - burst) + .5 * lip + .5 * s, np.clip(burst + .55 * np.exp(-np.clip(x - .9, 0, None) / .35) * (x < 3) + .25 * step(mid, .1, .7), 0, 1)


def core(P, N):
    """the dark tissue in the gaps: dried cords that follow the limbs"""
    a = grain(P, N, .022, 7, 1, 4); b = grain(P, N, .050, 5, 3, 6); r = ridge(a, .30) + .7 * ridge(b, .22); return .0065 * (r - .6), r


def _part(a): P, N, k = a; return np.stack(surface(P, N, k), 1).astype(np.float32), np.stack(core(P, N), 1).astype(np.float32)


if __name__ == '__main__':
    if sys.argv[3] == 'withered': globals().update({k: lin(c) for k, c in WITHERED.items()}); HORN = [(44, 38, 60), (15, 13, 21), (36, 16, 27)]; RIM = (34, 19, 24)
    t0 = time.time(); src, out, kind = sys.argv[1:4]; d = dict(np.load(src)); v, f, n = d['v'].astype(float), d['f'], d['n'].astype(float); A = laplace(f, len(v)); m, e2 = d['m'], d['e2']; hand = step(-d['digit'], -.004, .002) * step(-v[:, 2], -.98, -.92); N = n.copy()
    for _ in range(4): N = A @ N
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; jaw = step(-d['chin'], -.004, .001); shred = np.maximum(step(-d['shred'], -.005, .001), step(-d['flap'], -.005, .001)); tooth = step(-d['teeth'], -.003, .0)
    k = step(m, -.003, .005) * step(-d['d'], -.028, -.0) if False else step(m, -.002, .006); k = np.maximum(np.maximum(k, np.maximum(jaw, tooth)), np.maximum(shred, hand)); hole = step(d['hole'], .006, .030); k = k * (1 - hole)
    on = d['claw'].astype(float) if 'claw' in d else np.zeros(len(v)); along, horn, cut = (d['along'].astype(float), on * (1 - d['cover']), on * d['cut']) if 'claw' in d else (on, on, on)          # claw hands (pm5_hands.py): hide over their roots, bare dried horn below it
    k = np.maximum(k, on); hole = hole * (1 - on); m, e2 = np.where(on > .5, np.maximum(.03, m), m), np.where(on > .5, -.05, e2)
    k_ = max(4, len(v) // 90000)
    with Pool(4) as p: R = p.map(_part, [(q, w, kind) for q, w in zip(np.array_split(v, k_), np.array_split(N, k_))], chunksize=1)
    H = np.concatenate([a for a, _ in R]); C = np.concatenate([b for _, b in R]);
    for _ in range(4 * (kind == 'withered')): H = .5 * (H + A @ H)          # no crack finer than the mesh can carry: it would fall apart into a row of dots
    h, dark, pale, wine = H.T.copy(); hd = (d['part'] == 5) & (kind == 'withered'); h[hd] *= .60; dark[hd] *= .60; pale[hd] *= .7; fine = step(np.maximum(m, .05 * hand), .0, .016) * .75 + .25; calm = 1 - .45 * hand - .45 * jaw * (1 - hand) - .25 * on - .45 * horn
    claw = np.zeros(len(v)); tip = np.array([[-.500, -.370, .624], [-.516, -.265, .561], [-.447, -.400, .743], [.527, -.625, .595], [.454, -.550, .694], [.468, -.525, .775]]); q = np.linalg.norm(v[:, None] - tip[None], axis=2).min(1) if len(v) < 3e6 else np.full(len(v), 9); claw = hand * step(-q, -.085, -.020)
    up = (h * fine * calm * (1 - .8 * claw) * k + C[:, 0] * (1 - k) * (1 - hole)) * (1 - .6 * tooth); up = np.clip(up, -.018, .018); x = v + N * up[:, None]
    # colour: broad drifts of violet, charcoal and wine; dust on what stands out, dark in what lies deep; the torn edges dry out dark and thin
    b1, b2, b3 = noise(v, .42, 2, 3), noise(v, .19, 4, 1), noise(v, .075, 0, 2); ground, coal, red = TINT[kind]; base = mix(np.broadcast_to(lin(ground), v.shape), np.broadcast_to(COAL, v.shape), step(b1 + .55 * b2, -.10, .50) * coal); base = mix(base, np.broadcast_to(WINE, v.shape), red * step(-b2 + .3 * b3, .15, .70)); base = mix(base, np.broadcast_to(BRUISE, v.shape), .75 * step(noise(v, .30, 1, 12) + .4 * noise(v, .11, 3, 12), .10, .55)) if kind == 'withered' else base; base = base * (1 + .16 * b3 + .08 * noise(v, .022, 5))[:, None]
    base = mix(base, np.broadcast_to(PALE, v.shape), np.clip(pale, 0, 1) * .60); base = mix(base, np.broadcast_to(DUST, v.shape), .30 * step(N[:, 2], .25, .9) * step(b3 + b1, -.4, .5)); base = mix(base, np.broadcast_to(WINE, v.shape), .60 * wine); base = mix(base, np.broadcast_to(DEEP, v.shape), .86 * np.clip(dark, 0, 1))
    if on.any():                                                # the horn: the hide's own violet, greyer, then almost black at the tip; dry pale streaks along it, wine in the splits and under the torn hide
        g = noise(v, .060, 3, 6); hc = mix(np.broadcast_to(lin(HORN[0]), v.shape), np.broadcast_to(lin(HORN[1]), v.shape), step(along + .12 * g, .50, .96)); hc = hc * (1 + .22 * b3 + .12 * noise(v, .022, 5))[:, None]; hc = mix(hc, np.broadcast_to(lin(HORN[2]), v.shape), .55 * np.exp(-np.abs(d['cover'] - .5) / .35) * step(b2, -.3, .4)); base = mix(base, hc, horn); base = mix(base, np.broadcast_to(DEEP, v.shape), .85 * np.clip(cut, 0, 1))
    edge = np.exp(-np.clip(m, 0, None) / .010) * (1 - hand); base = mix(base, np.broadcast_to(lin(RIM), v.shape), .55 * edge * (1 - .6 * shred)); lay = np.exp(-(np.clip(-e2, 0, None) / .010) ** 2) * (e2 < .0) * step(m, .01, .02) * (1 - hand); base = base * (1 - .55 * lay)[:, None]
    flesh = mix(np.broadcast_to(DEEP, v.shape), np.broadcast_to(FLESH, v.shape), np.clip(C[:, 1], 0, 1)); flesh = mix(flesh, np.broadcast_to(CORD, v.shape), .30 * step(C[:, 1], 1.0, 1.6)); c = mix(flesh, base, k); r = .80 + .04 * b3
    c = mix(c, np.broadcast_to(lin((46, 32, 42)), v.shape), .55 * claw); c = mix(c, np.broadcast_to(TOOTH, v.shape) * (.80 + .35 * b3)[:, None], .30 * tooth * np.maximum(step(-v[:, 2], -2.040, -2.005) * (v[:, 2] > 1.985), step(v[:, 2], 1.935, 1.965) * (v[:, 2] <= 1.985)))
    cav = np.zeros(len(v)); s = x.copy()
    for w, it in ((1.0, 6), (.8, 14)):                          # what lies deeper than its surroundings is darker, what stands out is worn paler
        for _ in range(it): s = A @ s
        cav += w * np.clip(((s - x) * N).sum(1) / .0045, -1.2, 1.4)
    dry = kind == 'withered'; r = r - .13 * np.clip(-cav, 0, 1.2) * k * dry; c = c * np.clip(1 - (.42 if dry else .30) * cav * (1 - hole), .25 if dry else .35, 1.6 if dry else 1.45)[:, None];          # ridges worn and a little glossier, so that a torch picks them out
    c = c * (1 - .985 * hole)[:, None]; r = r + (.95 - r) * hole; micro = np.clip(k * (1 - .8 * tooth) * (1 - .6 * claw) * (1 - hole), 0, 1)
    np.savez(out, v=x.astype(np.float32), f=f, n=normals(x, f).astype(np.float32), c=np.clip(c, 0, 1).astype(np.float32), r=np.clip(r, .3, .97).astype(np.float32), micro=micro.astype(np.float32), eye=np.zeros(len(v), np.float32), k=k.astype(np.float32)); print(kind, 'hide', round(float(k.mean()), 2), 'median lift mm', round(float(np.median(np.abs(up))) * 1000, 2), f'{time.time() - t0:.0f} s')

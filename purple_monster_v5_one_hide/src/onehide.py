"""One hide for the whole creature: the head and both hands get the hide of the body. It is grown with the body's own recipe (purple_monster_v5_r4_study/hide/src/closed.py: the same nets of creases at the same scale, cords, swellings, the same rules for colour and
shine), as a fine relief on the approved surface. The form under it stays: no point of the approved parts is moved except by the relief, which runs out to nothing at the lips, the eye sockets, thin edges and claw tips. The strip of the body beside them, which had been
evened out and tinted to meet the old waxy surface, gets the hide back.
    python onehide.py SCULPT.npz OUT.npz       in the work folder of the hides (field.npz of purple_monster_v5_study/build.sh hides); SCULPT: a joined sculpt (hide + teeth) of purple_monster_v5_study/both.py.     FINE=0: without the finer net, for a quick look"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path[:0] = [REPO + '/purple_monster_v5_r4_study/hide/src']; sys.dont_write_bytecode = True
import numpy as np, scipy.sparse as sp, scipy.spatial
from scipy.sparse.csgraph import dijkstra, connected_components
import closed, pm5_build as B
from closed import Closed, KD, step, mix, unit
BAND, REACH, FINE = .085, .16, int(os.environ.get('FINE', 1))


def finer(v, n, f, split):
    """one more point on every edge between two marked points, on the curve the normals give; old points keep place and number. Returns v, f, the two ends of each new point"""
    N = len(v); E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); key, inv = np.unique(E[:, 0].astype(np.int64) * N + E[:, 1], return_inverse=True); a, b = key // N, key % N; on = split[a] & split[b]
    num = np.where(on, N + np.cumsum(on) - 1, -1); m = num[inv].reshape(3, -1).T; a, b = a[on], b[on]; e = v[b] - v[a]; mid = .5 * (v[a] + v[b]); same = (n[a] * n[b]).sum(1) > .3
    mid = mid + np.where(same[:, None], .125 * ((e * n[a]).sum(1)[:, None] * -n[a] + (e * n[b]).sum(1)[:, None] * n[b]) * -1, 0)
    c = (m >= 0).sum(1); T = [f[c == 0]]; q = c == 3; g, h = f[q], m[q]; T += [np.c_[g[:, 0], h[:, 0], h[:, 2]], np.c_[g[:, 1], h[:, 1], h[:, 0]], np.c_[g[:, 2], h[:, 2], h[:, 1]], h]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3; q = (c == 1) & (m[:, i] >= 0); g, h = f[q], m[q]; T += [np.c_[g[:, i], h[:, i], g[:, k]], np.c_[h[:, i], g[:, j], g[:, k]]]
        q = (c == 2) & (m[:, i] < 0); g, h = f[q], m[q]; T += [np.c_[h[:, j], g[:, k], h[:, k]], np.c_[g[:, i], g[:, j], h[:, j]], np.c_[g[:, i], h[:, j], h[:, k]]]
    return np.r_[v, mid], np.concatenate(T), (a, b)


class Part(Closed):
    """the head, both hands and the strip of body beside them, with what the recipe wants to know about them"""
    def __init__(s, v, f, zone, near, base):
        s.v, s.f, s.N = v, f, len(v); s.zone = zone; s.near = near; A = s.A_ = B.laplace(f, s.N).tocsr().astype(float); s.A = A.astype(np.float32); s.n0 = B.normals(v, f)
        e = np.linalg.norm(v[f] - v[np.roll(f, 1, 1)], axis=2); h = np.bincount(f.ravel(), e.ravel(), s.N) / np.maximum(np.bincount(f.ravel(), minlength=s.N), 1); s.h_ = h = np.maximum(h, 1e-4); s.unit = np.quantile(h[near <= 0], .4); s.al = np.minimum(1, (s.unit / h) ** 2)
        s.n = unit(s.even(s.n0, .006)); W = sp.coo_matrix((np.r_[e.ravel()], (f.ravel(), np.roll(f, 1, 1).ravel())), (s.N,) * 2).tocsr(); s.W = W = W.maximum(W.T)
        r = np.flatnonzero((near > 0) & (near < .012)); far = dijkstra(W, False, r, min_only=True); far[~np.isfinite(far)] = 0; s.far = s.even(far, .010)          # way over the surface from the neck and the wrists: the hide runs that way, as it runs up the neck and down the arms
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; N = np.cross(b - a, c - a); q = (N ** 2).sum(1)[:, None] + 1e-20; g = (np.cross(N, b - a) * (s.far[f[:, 2]] - s.far[f[:, 0]])[:, None] - np.cross(N, c - a) * (s.far[f[:, 1]] - s.far[f[:, 0]])[:, None]) / q; G = np.zeros_like(v)
        for i in range(3): np.add.at(G, f[:, i], g * np.sqrt(q))
        G = unit(s.even(unit(G), .022)); s.d = unit(G - s.n * (G * s.n).sum(1)[:, None]); s.b = unit(np.cross(s.n, s.d)); s.area = np.sqrt(q).sum() / 2; s.coarse = np.random.default_rng(5).permutation(s.N)[:200000]; s.on = np.arange(s.N); s.rng = np.random.default_rng(7)
        z = np.zeros(s.N); s.h, s.dark, s.pale, s.raw, s.tint, s.tone, s.a, s.bone, s.wound = (z.copy() for _ in range(9)); s.wound += 1; s.part = np.full(s.N, 5); s.lock = np.full(s.N, .3); s.col, s.rough = base; s.bone = z.copy()

    def even(s, x, reach):
        """evened out over the surface, the same reach in metres on the fine and on the coarser net"""
        al = s.al[:, None] if x.ndim > 1 else s.al
        for _ in range(max(1, int((reach / s.unit) ** 2 / 1.5))): x = x + al * (s.A_ @ x - x)
        return x

    def soft(s, x, reach): return s.even(x.astype(float), reach)

    def thick(s):
        """how thick the flesh is under each point, up to 3 cm: from the points whose surface looks the other way"""
        o = s.coarse; t = KD(s.v[o]); out = np.full(s.N, .030)
        for i in range(0, s.N, 100000):
            k = slice(i, i + 100000); e, j = t.query(s.v[k], k=96, workers=4, distance_upper_bound=.030); ok = np.isfinite(e); j = np.where(ok, j, 0); w = s.v[o][j] - s.v[k][:, None]; ok &= ((s.n0[o][j] * s.n0[k][:, None]).sum(2) < -.3) & ((w * s.n0[k][:, None]).sum(2) < 0) & (np.abs((w * s.n0[k][:, None]).sum(2)) > .6 * e); out[k] = np.where(ok, e, .030).min(1)
        return out


    def girth(s, hand):
        """half the thickness of the limb or claw a point belongs to: the surface is cut into slices along the way from the wrist"""
        out = np.full(s.N, .2); k = np.floor(s.far / .012).astype(int); q = hand[s.f].all(1); F = s.f[q]; F = np.r_[F[:, [0, 1]], F[:, [1, 2]]]; F = F[k[F[:, 0]] == k[F[:, 1]]]; l = connected_components(sp.coo_matrix((np.ones(len(F)), (F[:, 0], F[:, 1])), (s.N,) * 2), directed=False)[1]; c = np.maximum(np.bincount(l), 1); m = np.stack([np.bincount(l, s.v[:, i]) / c for i in range(3)], 1); out[hand] = (np.bincount(l, np.linalg.norm(s.v - m[l], axis=1)) / c)[l][hand]; return s.even(np.minimum(out, .12), .012)


def main(src, out):
    t0 = time.time(); z = {k: q for k, q in np.load(src).items()}; v0, f0, n0 = z['v'].astype(float), z['f'].astype(np.int64), z['n'].astype(float); zone, old = z['zone'], z['src'] >= 0; hide = old & (zone == 0)
    d = np.full(len(v0), 9.); q = ~old & (zone == 0); d[q] = KD(v0[hide]).query(v0[q], workers=4, distance_upper_bound=.2)[0]; d[hide] = 0
    # a finer net on the head and the hands: the creases of the body are narrower than the old points stand apart
    if FINE: V, F, (a, b) = finer(v0, B.normals(v0, f0), f0, hide)
    else: V, F, a, b = v0, f0, np.zeros(0, int), np.zeros(0, int)
    up = lambda x: np.concatenate([x, .5 * (x[a] + x[b])]); C, R, M, K = (up(z[k].astype(float)) for k in ('c', 'r', 'micro', 'k')); d = np.r_[d, np.zeros(len(a))]; ZN = np.r_[zone, np.zeros(len(a), zone.dtype)]; HD = np.r_[hide, np.ones(len(a), bool)]
    use = (ZN == 0) & (d < REACH + .02); G = F[use[F].all(1)]; l = connected_components(sp.coo_matrix((np.ones(2 * len(G)), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), (len(V),) * 2), directed=False)[1]; c = np.bincount(l[G[:, 0]], minlength=l.max() + 1); G = G[c[l[G[:, 0]]] > 3000]; i = np.unique(G); at = np.full(len(V), -1); at[i] = np.arange(len(i)); g = at[G]; print('points', len(i), 'of the head and hands', HD[i].sum(), round(time.time() - t0), 's', flush=True)
    # the colour the hide starts from: the body's own, broad and even, as its recipe has it; here the old colour of these parts, evened out in the same way and brought to the body's average
    w = np.load('field.npz'); wl = w['lock']; col, rough = w['col'].astype(float), w['rough'].astype(float); body = wl > .06; e, j = KD(w['v'][::2].astype(float)).query(V[i], k=6, workers=4); j = j * 2; q = np.exp(-(e / .012) ** 2) + 1e-9; q /= q.sum(1)[:, None]; base = (col[j] * q[..., None]).sum(1); ro = (rough[j] * q).sum(1)
    s = Part(V[i], g, ZN[i], d[i], (base, ro)); hd = HD[i]; near = s.near; base = s.even(base, .03); m0 = col[body & (w['v'][:, 2] > 1.2)].mean(0); t = (1 - step(near, .03, BAND))[:, None]; s.col = base.copy(); m1 = base[hd].mean(0); lb = np.quantile(col[body].mean(1), np.linspace(.03, .97, 30))
    for q in (np.abs(s.v[:, 0]) < .35, s.v[:, 0] <= -.35, s.v[:, 0] >= .35):          # head, right hand, left hand: light and dark patches spread as on the body, partly where they were; the lightest places of the old surface (chin, knuckles) no longer stand out
        i_ = np.flatnonzero(q); L = base[i_].mean(1); rank = lambda x: np.argsort(np.argsort(x)) / len(x); x = rank(.4 * rank(L) + .6 * rank(s.noise(.11, 12)[i_])); own = base[i_] / L[:, None]; new = np.interp(x, np.linspace(0, 1, 30), lb)[:, None] * (.4 * own + .6 * m0 / m0.mean()); s.col[i_] = mix(base[i_], new, t[i_, 0])
    s.col = s.even(s.col, .012); s.rough = np.median(rough[body]) + .25 * (s.even(ro, .03) - np.median(rough[body])); print('net', s.unit.round(5), 'm; colour of these parts before', m1.round(4), 'body', m0.round(4), round(time.time() - t0), 's', flush=True)
    # where the relief must run out: lips and sockets, edges of flaps, thin claw tips. In the strip of body the old relief is there already: the new one only fills in where it had been taken out
    q = F[((ZN[F] > 0) & (ZN[F] < 4)).any(1)]; q = np.unique(q[ZN[q] == 0]); q = at[q]; e = dijkstra(s.W, False, q[q >= 0], min_only=True, limit=.05); e = np.minimum(e, .05);          # (over the surface, not through a thin lip)
    th = s.even(np.minimum(s.thick(), .03), .004); slim = step(th, .002, .016); s.rim = step(e, .0005, .007)
    live = lambda x, n: ((x - s.even(x, .009)) * n).sum(1) * 1000; bumpy = np.sqrt(np.maximum(s.even(live(s.v, s.n) ** 2, .022), 0)); bare = np.where(hd, 1, 1 - step(bumpy, .35, .95)) * (1 - step(near, .11, REACH)); fill = np.where(hd, 1, np.maximum(1 - step(near, .004, .045), bare))
    crisp = 1 - .80 * step(((s.v - s.even(s.v, .007)) * s.n).sum(1), .0020, .0040)          # sharp edges stay sharp
    L = C[i].mean(1); deep = 1 - step(L / np.maximum(s.even(L, .03), 1e-6), .16, .42); deep = np.where(hd, deep, 0) * step(e, .004, .012)          # the deep splits stay as dark and as clean as they were
    closed.grain(s); body_ = step(s.noise(.17, 5), -.25, .45); s.cords(np.clip(.25 + .75 * body_, 0, 1)); s.knots(.017, .0062, .0026, step(s.noise(.12, 4), .22, .62), 3); print('recipe', s.N, round(time.time() - t0), 's', flush=True)
    # the claws: the same hide drawn tight, only its run lengthwise is left
    hand = np.abs(s.v[:, 0]) > .35; gi = s.girth(hand); R_ = s.v[:, 0] < 0; claw = np.maximum(1 - step(gi, .046, .062), np.where(R_, step(s.far, .43, .55), step(s.far, .35, .47))) * hand * hd * step(s.far, .20, .26); claw = s.even(claw, .015); keep = [q.copy() for q in (s.h, s.dark, s.pale, s.tint, s.tone)]; s.h, s.dark, s.pale, s.tint, s.tone = (np.zeros(s.N) for _ in range(5))
    s.crease(s.cells(.120, .0105, 45, keep=.05, wob=.5, k=16), .0026, .0014, dark=.55, plate=.0004); fib = s.strands(.0065, 3); s.h += .0011 * (fib - .5); s.dark = 1 - (1 - s.dark) * (1 - .22 * (1 - step(fib, .15, .5))); s.pale += .25 * step(fib, .6, .95); print('claws', round(claw[hd].mean(), 3), 'of the surface', round(time.time() - t0), 's', flush=True)
    s.h, s.dark, s.pale, s.tint, s.tone = (q * (1 - claw) + x * claw for q, x in zip(keep, (s.h, s.dark, s.pale, s.tint, s.tone)))
    s.h -= s.even(s.h, .020) * .8          # only the skin's own relief: nothing that would shift the form under it
    rms = np.sqrt(s.even(s.h ** 2, .022)); q = hd & (claw < .1); s.h *= np.where(hd, np.clip((np.median(rms[q]) / np.maximum(rms, 1e-5)) ** .7, .85, 1.9), 1) * (1 - claw) + claw          # equally strong everywhere: no smooth lip beside a wrinkled brow
    lim = np.minimum(.0050, .22 * th); hi = np.minimum(lim, .0030); h = np.where(s.h < 0, -lim * np.tanh(-s.h * AMP / lim), hi * np.tanh(s.h * AMP / hi)) * fill * s.rim * (.45 + .55 * slim) * crisp * (1 - deep)
    P = s.v + s.n0 * h[:, None]; A = s.A_; al = s.al[:, None]; q = (A @ P - P) * .35; w_ = (s.rim * fill * (1 - deep) * crisp)[:, None]; P = P + q * w_; P = P - (A @ q) * .35 * w_
    tor = ~hd & (near > .13) & (near < REACH + .02); print('fine relief (deviation from the surface evened over 9 mm), mm: head', live(P, s.n)[hd & ~hand & (s.rim > .9)].std().round(2), 'hands without claws', live(P, s.n)[hd & hand & (claw < .1)].std().round(2), 'claws', live(P, s.n)[claw > .8].std().round(2), 'strip beside them', live(P, s.n)[~hd & (near < .05)].std().round(2), 'before', live(s.v, s.n)[~hd & (near < .05)].std().round(2), 'body further on', live(P, s.n)[tor].std().round(2)); a0, a1 = live(s.v, s.n), live(P, s.n); q = lambda m: np.sqrt(max(a1[m].var() - a0[m].var(), 0)).round(2); print('   of that new: head', q(hd & ~hand & (s.rim > .9)), 'hands', q(hd & hand & (claw < .1)), 'claws', q(claw > .8))
    # colour and shine: the body's rules (closed.py, finish), with the same reach on this net
    n = B.normals(P, g); k_ = (.00239 / s.unit) ** 2

    def go(x, c):
        for _ in range(int(c * k_)): x = x + al * (A @ x - x)
        return x
    g1 = go(P, 10); c1 = ((g1 - P) * n).sum(1) / .0018; g2 = go(g1, 60); c2 = ((g2 - g1) * s.n).sum(1) / .0042; g3 = go(g2, 260); c3 = ((g3 - g2) * s.n).sum(1) / .0085; up_ = lambda x: np.clip(np.tanh(x), 0, 1); fade = (.5 + .5 * slim) * np.where(hd, 1, fill); s.dark *= fade; s.pale *= fade; s.tone *= fade
    s.pale = s.pale + .25 * up_(-c3); s.dark = 1 - (1 - np.clip(s.dark, 0, 1)) * (1 - .55 * up_(1.1 * c2)) * (1 - .20 * up_(c3)) * (1 - .35 * up_(c1)); s.pale = s.pale + .50 * up_(-c2) + .30 * up_(-c1)
    s.pale = .65 * np.tanh(s.pale / .65)          # (the lightest the hide of the body gets)
    c = s.col; m = c.mean(1, keepdims=True); mott = s.noise(.085, 2) * .5 + s.noise(.030, 3) * .3; c = c * (1 + .22 * mott)[:, None]; c = mix(c, m * np.array((1.0, .40, 1.60)), .35 * step(s.noise(.13, 6), .0, .8)); c = c * (1 + s.pale * 1.15)[:, None]; c = mix(c, m * np.array((.86, .40, 1.74)) * 1.7, np.clip(s.pale, 0, 1) * .45)
    c = c * (1 - .90 * np.clip(s.dark, 0, 1) ** .9)[:, None]; c = mix(c, c.mean(1, keepdims=True) * np.array((1.55, .55, 1.30)), np.clip(s.tint, 0, 1) * .6); c = c * (1 + .10 * s.noise(.006, 1) + .55 * s.tone)[:, None]
    # its colour wanders between blue and burgundy as that of the body does: the same spread of hue over patches of the same size, on what was there
    near_ = (d > .19) & (ZN == 0) & (V[:, 2] > .9) & (K > .9); q = np.random.default_rng(2).permutation(np.flatnonzero(near_))[:120000]; e_, j_ = KD(V[q]).query(V[q[:20000]], k=40, workers=4); x = C[q][j_].mean(1); have = np.quantile(x[:, 0] / x[:, 2], np.linspace(.03, .90, 30)); x = s.even(c, .015); rb = x[:, 0] / x[:, 2]
    for q in (np.abs(s.v[:, 0]) < .35, s.v[:, 0] <= -.35, s.v[:, 0] >= .35):
        i_ = np.flatnonzero(q); x = np.argsort(np.argsort(rb[i_])) / len(i_); w_ = s.noise(.10, 11)[i_]; w_ = np.argsort(np.argsort(w_)) / len(i_); x = .5 * x + .5 * w_; x = np.argsort(np.argsort(x)) / len(i_); g_ = np.interp(x, np.linspace(0, 1, 30), have) / rb[i_]; g_ = np.clip(g_, .55, 1.8) ** (.5 * t[i_, 0]); m_ = c[i_].mean(1); c[i_, 0] *= g_; c[i_, 2] /= g_; c[i_] *= (m_ / c[i_].mean(1))[:, None]
    far_ = (d > .12) & (ZN == 0) & (V[:, 2] > .9); want = C[far_].mean(0); gain = np.ones((s.N, 3))          # on average each part has exactly the colour of trunk and arms
    for q in (np.abs(s.v[:, 0]) < .35, s.v[:, 0] <= -.35, s.v[:, 0] >= .35): gain[q] = 1 + (want / c[q & hd & (s.rim > .5) & (deep < .1)].mean(0) - 1) * t[q]
    c = c * s.even(gain, .02); q = hd & (s.rim > .5) & (deep < .1); print('average colour: body', want.round(5), 'head', c[q & ~hand].mean(0).round(5), 'hands', c[q & hand].mean(0).round(5))
    r = s.rough * (1 + .03 * s.noise(.02, 5)); r = mix(r - .10 * np.clip(s.pale, 0, 1), np.full(s.N, .95), np.clip(s.dark, 0, 1) * .8); mi = 1 - .75 * np.clip(s.dark, 0, 1)
    T = np.where(hd, 1, np.maximum(1 - step(near, .035, BAND), bare)) * (1 - (1 - step(e, .0, .005)) * step(C[i, 0] / (C[i, 2] + 1e-9), .45, .85)) * (1 - deep); C[i] = mix(C[i], np.clip(c, 0, 1), T); R[i] = R[i] * (1 - T) + np.clip(r, .35, .97) * T; M[i] = M[i] * (1 - T) + np.clip(mi, 0, 1) * T
    V1 = V.copy(); V1[i] = P; nn = np.r_[n0, unit(n0[a] + n0[b])]; new = B.normals(V1, F); touched = np.zeros(len(V), bool); touched[i[(T > 0) | (np.abs(h) > 1e-6)]] = 1; nn[touched] = new[touched]
    mv = ((V1 - V)[i] * s.n0).sum(1) * 1000; low = s.even((V1 - V)[i], .015); q = hd & (s.rim > .5); print('relief mm: 1, 5, 50, 95, 99 %', np.quantile(mv[q], [.01, .05, .5, .95, .99]).round(2), 'furthest', np.abs(mv).max().round(2), '| form under it moved mm: 95 %', np.quantile(np.linalg.norm(low[hd], axis=1), .95).round(5) * 1000, 'furthest', np.linalg.norm(low[hd], axis=1).max().round(5) * 1000)
    print('light and spread of colour, these parts', c[q].mean().round(4), (c[q].mean(1).std() / c[q].mean()).round(2), 'shine', np.quantile(r[q], [.1, .5, .9]).round(2), 'body', C[(d > .1) & (ZN == 0)].mean().round(4), np.quantile(R[(d > .1) & (ZN == 0)], [.1, .5, .9]).round(2))
    np.savez(out, v=V1.astype(np.float32), f=F.astype(np.int32), n=nn.astype(np.float32), c=C.astype(np.float32), r=R.astype(np.float32), micro=M.astype(np.float32), eye=np.r_[z['eye'], np.zeros(len(a), np.float32)], k=K.astype(np.float32), src=np.r_[z['src'], np.full(len(a), -2)], zone=ZN); print(out, len(V), 'points', round(time.time() - t0), 's')


AMP = float(os.environ.get('AMP', .72))
if __name__ == '__main__': main(*sys.argv[1:3])

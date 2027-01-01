"""ASTRA R08, third round: the body's form.  The original's joints, lengths, rods and wounds; on them an iron shell with anatomy (rib cage, hump, shoulder girdle, elbows, haunches, calves, heavy feet) over a body of dead muscle.
Where the shell has burst, and where he bends, the muscle shows: shell, torn rim, hollow and flesh are one closed surface, not pieces laid on top.
    python f_form.py [clay]     -> work/form_body.npz, work/info.pkl       (H=.012 for a quick look)"""
import hashlib, os, pickle, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path[:0] = [HERE, f'{REPO}/experimental_02/src']; sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402
import body, head as HD, kernel as K  # noqa: E402  (the original's own numbers, read only)
from model import Model  # noqa: E402
H = float(os.environ.get('H', .0067)); X = np.array([1., 0, 0]); Z = np.array([0, 0, 1.]); W = ROOT + '/work/'


def original(): m = Model(8); body.build_body(m); HD.build_head(m); return m


def wounds(p): return [dict(c=z['c'], a=z['a'], n=z['n'], L=z['L'], W=z['W'], strands=z.get('strands', True), part=p['name']) for z in p['wounds'].z]


def block(G, V, F):
    """distance field of one closed block (kept between runs where FORMCACHE names a folder)"""
    c = os.environ.get('FORMCACHE')
    if not c: return G.poly(V, F)
    f = f"{c}/{hashlib.md5(np.asarray(V, float).round(6).tobytes() + str((F, G.h, tuple(G.lo))).encode()).hexdigest()}.pkl"
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    r = G.poly(V, F); pickle.dump(r, open(f, 'wb')); return r


def axes(w, u):
    """three square axes from a main direction w and a hint u: rows (u, v, w)"""
    w = R.unit(w); u = np.asarray(u, float); u = R.unit(u - (u @ w) * w); return np.array([u, np.cross(w, u), w])


def slab(G, c, M, half, r=.03, seed=0, rough=.009, taper=0.):
    """a battered block with flat faces and broken edges"""
    c, half = np.asarray(c, float), np.asarray(half, float); e = np.abs(M.T) @ half + .07
    def f(P):
        if taper: q = (P - c.astype(np.float32)) @ M.astype(np.float32).T; s = (1 - taper * np.clip(q[..., 2] / half[2], -1, 1))[..., None]; P = c.astype(np.float32) + np.concatenate([q[..., :2] / s, q[..., 2:]], -1) @ M.astype(np.float32)
        return R.obox(P, c, M, half, r) + rough * R.fbm(P, 6, 2, 1000 + seed)
    return G.func(c - e, c + e, f)


def chain(G, P, r, flat=1., hint=(1, 0, 0), k=.0):
    """one swollen cord along a line; flat < 1 makes it a strap"""
    P = np.asarray(P, float); r = np.broadcast_to(r, (len(P),)); m = r.max() / flat + .04; T, Xx, Y = R.frames(P, hint); lo, hi = P.min(0) - m, P.max(0) + m
    def f(Q):
        o = None
        for i in range(len(P) - 1):
            q = Q
            if flat < 1: x = Xx[i].astype(np.float32); q = Q + ((Q - P[i].astype(np.float32)) @ x)[..., None] * x * (flat - 1)          # wide across the hint, thin through it
            d = R.capsule(q, P[i], P[i + 1], r[i], r[i + 1]); o = d if o is None else np.minimum(o, d)
        return o
    return G.func(lo, hi, f)


def bellies(a, b, sa, sb, r, n, bulge, rg, m=9, fat=1.):
    """a muscle: n spindles that fan out between two lines (centre a, half spread sa) -> (centre b, half spread sb), pushed out by bulge in the middle; returns (line, radii)"""
    a, b, sa, sb, bulge = (np.asarray(q, float) for q in (a, b, sa, sb, bulge)); o = []; l = b - a; L = np.linalg.norm(l); e = l / L * min(.055, .16 * L); a, b = a - e - .25 * bulge, b + e - .25 * bulge; n = 2 * n + 1
    for i in range(n):
        u = (i + .5) / n * 2 - 1 + rg.normal(0, .07); w = rg.uniform(.70, 1.25) * (1.25 - .45 * abs(u)); t = np.linspace(0, 1, m)[:, None]; P = (a + sa * u * 1.10) * (1 - t) + (b + sb * 1.05 * (u + rg.normal(0, .16))) * t + .62 * bulge * np.sin(np.pi * t) * (1 - .5 * u * u) + rg.normal(0, .007, 3) * np.sin(2 * np.pi * t) + rg.normal(0, .012, 3) * np.sin(np.pi * t); f = np.sin(np.pi * np.clip(t[:, 0], .02, .98)); o.append((P, r * .56 * w * (.66 + .34 * f ** .8 * fat)))
    return o


def streak(P, g, seed, f=46.):
    """fibres: ridges that run along g, in bundles; 0 in the furrows, 1 on the cords"""
    g = np.asarray(g, np.float32); q = P - .90 * (P @ g)[..., None] * g; q = q + .010 * np.stack([R.noise(P, 9, seed + i) for i in range(3)], -1); a = 1 - np.abs(R.noise(q, f, seed + 5)) * 2.0; b = 1 - np.abs(R.noise(q, f * 2.3, seed + 6)) * 2.0; return np.clip(.68 * a + .32 * b, 0, 1)


SHELL = .019                                    # thickness of the iron at a torn edge


def cavity(G, Fm, D, Fl, sl, e, g, depth, seed, under=.020, SHELL=SHELL):
    """opens the shell where e > 0 (e: metres inside the opening): overhanging torn rim, hollow behind it, floor of muscle whose cords run along g"""
    d = Fm[sl]; k = (e > -.05) & (d > -depth - .05) & (d < .035)          # only near the skin and the opening
    if not k.any(): return
    P, dp, e = G.pts(sl)[k], -d[k], e[k]; u = e + under * R.step(SHELL * .7, SHELL * 1.5, dp); bed = depth * R.step(-.012, .050, e) + (SHELL + .004) * (1 - R.step(-.012, .050, e)) + .007 * R.noise(P, 13, seed) - .012 * streak(P, g, seed) + .004; C = np.maximum(-u, dp - bed); on = C < G.h * 1.2; x = D[sl]; x[k] = np.maximum(x[k], np.where(u > -.02, -C, -9)); flo = on & (dp - bed > -u - .002) & (e > -.03); y = Fl[sl]; y[k] = np.maximum(y[k], flo)


def opening(P, w, seed, grow=1.):
    """metres inside a torn, star-like outline that spreads along the cracks of the plate"""
    L, Wd = w['L'] * grow, w['W'] * grow; q = P - w['c'].astype(np.float32); b = np.cross(w['n'], w['a']); x, y, z = (q @ np.asarray(v, np.float32) for v in (w['a'], b, w['n'])); rg = np.random.default_rng(seed); ph = rg.uniform(0, 6.28, 3); j = R.fbm(P, 12, 3, seed); j2 = R.noise(P, 42, seed + 3); an = np.arctan2(y / Wd, x / L); star = 1 + .15 * np.sin(3 * an + ph[0]) + .12 * np.sin(5 * an + ph[1]) + .16 * np.abs(np.sin(3.5 * an + ph[2] + 1.3 * j)) ** 3; e = (1 - np.hypot(x / L, y / Wd) / star) * Wd + .019 * j + .004 * j2; return np.where(np.abs(z) < .13, e, -.3)


def shards_(P, d, e, seed, size=.046, amp=.026):
    """breaks a soft outline into the angular pieces a brittle plate snaps into"""
    k = (np.abs(e) < .075) & (np.abs(d) < .075)
    if not k.any(): return e
    q = P[k]; rg = np.random.default_rng(seed); lo, hi = q.min(0), q.max(0); n = int(np.prod((hi - lo) / size + 1)) + 8; C = rg.uniform(lo, hi, (n, 3)); _, i = cKDTree(C).query(q, workers=-1); e = e.copy(); e[k] += rg.uniform(-amp, amp, n).astype(np.float32)[i]; return e


def carve(G, Fm, D, Fl, ws, deep=1., base=40):
    for i, w in enumerate(ws):
        r = 1.35 * max(w['L'], w['W']) + .05; c = w['c']; sl = G.box(c - r, c + r); F_ = Fm[sl]; k = np.abs(F_) < .10; P = G.pts(sl)[k]; e = np.full(F_.shape, -.2, np.float32); e[k] = shards_(P, F_[k], opening(P, w, base + i).astype(np.float32), base + i, size=max(.030, .30 * min(w['L'], w['W'])), amp=.20 * min(w['L'], w['W']) + .006); cavity(G, Fm, D, Fl, sl, e, w['a'], deep * w.get('depth', min(.060, .024 + .36 * min(w['L'], w['W']))), 300 + base + 7 * i)


def shape(G, m):
    """the iron shell (Fm) and the bare muscle (Fr) as two fields, and the seams where he bends"""
    t0 = time.time(); J = m.info['joints']; rg = np.random.default_rng(17); ax = R.unit(J['torso_axis']); bk = np.cross(ax, X); parts = {p['name']: p for p in m.parts if p['group'] == 'body'}; seg = []; part = {}
    tp = lambda s, x=0, b=0: np.array([.005, .005, 1.425]) + ax * s * (1.11 / 1.15) + X * x + bk * b
    Fm = np.full(G.n, .08, np.float32); Fr = Fm.copy()
    def put(F, r, k): sl, d = r; F[sl] = R.smin(F[sl], d, k) if k > 0 else np.minimum(F[sl], d)
    def lof(n, P, hv, ch=.22, seed=1, jit=.006, k=.02, rough=.010, slim=.006, hint=X):
        co = K.loft(n, P, hv, hint, chamfer=ch, rng=np.random.default_rng(seed), jit=jit); V = co.arrays(); sl, d = block(G, V, co.F); Q = G.pts(sl); d = d + slim - .012 + rough * R.fbm(Q, 3.3, 2, 1100 + seed) + rough * .9 * R.step(.35, .75, R.noise(Q, 5.1, 1130 + seed)); part[n] = (sl, d.astype(np.float32)); seg.extend(zip(co.path[:-1], co.path[1:])); return sl, d
    path = lambda P, ts: (lambda P, c: np.stack([np.interp(ts, c, P[:, i]) for i in range(3)], 1))(np.asarray(P, float), np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1))])
    # ---- trunk: pelvis, a heavy waist, the rib cage, the hump between the shoulders
    s = [-.10, .08, .25, .42, .62, .82, 1.00, 1.10, 1.17]; hw = [(.345, .300), (.385, .352), (.374, .352), (.384, .384), (.398, .408), (.398, .416), (.392, .414), (.352, .366), (.285, .295)]; hd = [(.210, .212), (.250, .250), (.258, .256), (.288, .284), (.335, .306), (.384, .302), (.412, .286), (.388, .256), (.300, .196)]
    put(Fm, lof('torso', [tp(a) for a in s], [(*a, *b) for a, b in zip(hw, hd)], .24, 3, .009, slim=.010), 0)
    # the two shoulder blades, no twins: the one of the long arm is dragged down and out
    for c_, tl, h_, sd_ in ((tp(.74, -.222, .352), -.30, (.198, .178, .050), 1), (tp(.80, .252, .380), .22, (.142, .152, .044), 2)):
        x_ = -1 if sd_ == 1 else 1; q_ = [(slab(G, c_, axes(bk + .24 * x_ * X - .10 * ax, ax + tl * X), h_, .014, sd_, taper=.30), .018), (slab(G, c_ + bk * .030 + ax * h_[0] * .40 + X * x_ * .035, axes(bk + .26 * x_ * X + .15 * ax, x_ * X + .42 * ax), (h_[1] * 1.02, .038, .036), .014, sd_ + 20, taper=.24), .018)]
        for (sl, d), k_ in q_:
            r_ = m.info['rods'][1]; v_ = G.pts(sl) - np.float32(r_['base']); u_ = np.float32(R.unit(r_['dir'])); d = np.maximum(d, .075 - np.linalg.norm(v_ - (v_ @ u_)[..., None] * u_, axis=-1)) if sd_ == 2 else d; put(Fm, (sl, d), k_)
    for x_, sc_, sd_ in ((-1, 1., 5), (1, .86, 6)): put(Fm, slab(G, tp(.56, x_ * .352, .130), axes(x_ * X + .55 * bk, ax + .16 * x_ * X), (.150 * sc_, .235, .050), .020, sd_ + 20, .010, taper=.26), .030)
    put(Fm, slab(G, tp(-.125, .050, .222), axes((0, 1., .10) - .12 * X, Z + .18 * X), (.118, .135, .024), .012, 27, .009, taper=.34), .014)
    # ---- shoulder girdle: wedges of plate from the collar to each arm
    sR, sL = J['shoulder_R'], J['shoulder_L']
    put(Fm, slab(G, (-.415, -.610, 2.215), axes(sR - tp(1.0, -.15), ax), (.125, .135, .175), .040, 3, .012, taper=.10), .045); put(Fm, slab(G, (.395, -.650, 2.265), axes(sL + (0, 0, .12) - tp(1.0, .1), ax), (.130, .150, .130), .040, 4, .012, taper=.06), .045)
    for c_, h_, sd_ in ((sR + np.array([0, .01, .062]), (.105, .150, .070), 31), (sL + np.array([-.01, .01, .070]), (.112, .155, .085), 32)): put(Fm, slab(G, c_, axes((0, 0, 1.), X + .1 * ax), h_, .020, sd_, .010, taper=.16), .030)
    # ---- the long arm: shoulder cap, a wrung upper arm, a crooked elbow, a forearm that gets heavier to its blunt end
    A = body.POSE['arm_long']; LA = np.linalg.norm(np.diff(np.array(A), axis=0), axis=1).cumsum(); ts = [0, .05, .14, .31, LA[1], .5 * (LA[1] + LA[2]), LA[2] - .05, LA[2] + .04, LA[2] + .22, LA[3], .5 * (LA[3] + LA[4]), LA[4]]
    hA = [(.095, .100, .150, .140), (.112, .128, .186, .176), (.118, .142, .196, .190), (.110, .128, .184, .178), (.101, .106, .170, .164), (.102, .108, .166, .166), (.110, .134, .172, .198), (.108, .138, .174, .200), (.116, .134, .188, .188), (.130, .142, .210, .204), (.143, .150, .224, .222), (.158, .158, .240, .240)]
    hA = [tuple(np.array(h) * (1 if i < 3 else 1.06 if i < 5 else 1.15, 1 if i < 3 else 1.06 if i < 5 else 1.15, 1 if i < 2 else 1.06, 1 if i < 2 else 1.06)) for i, h in enumerate(hA)]
    Pa = path(A, ts); Pa[-1] += .030 * R.unit(Pa[-1] - Pa[-2]); put(Fm, lof('arm_long', Pa, hA, .24, 5, .007, slim=.010), .034)
    # ---- the short arm: a raised, lumpy shoulder, elbow, thick stump
    B = body.POSE['arm_short']; LB = np.linalg.norm(np.diff(np.array(B), axis=0), axis=1).cumsum(); ts = [0, .06, .19, LB[0] + .06, .5 * (LB[0] + LB[1]), LB[1] - .10, LB[1] - .01, LB[1] + .12, LB[2], LB[3]]; hB = [(.115, .110, .135, .130), (.135, .128, .165, .160), (.146, .130, .182, .178), (.138, .122, .176, .174), (.118, .110, .164, .160), (.122, .112, .160, .178), (.128, .114, .164, .186), (.138, .124, .180, .180), (.137, .128, .178, .176), (.140, .136, .190, .188)]
    hB = [tuple(np.array(h) * (1 if i < 3 else 1.07)) for i, h in enumerate(hB)]; Pb = path(B, ts); Pb[-1] += .028 * R.unit(Pb[-1] - Pb[-2]); put(Fm, lof('arm_short', Pb, hB, .24, 6, .007, slim=.008), .034)
    # ---- legs: haunches that carry the trunk, blunt knees, calves, hocks; the left one is braced behind him, the right one is bent under the load
    for sd, out in (('R', -1), ('L', 1)):
        hp, kn, an, to = (J[q + sd] for q in ('hip_', 'knee_', 'ankle_', 'toe_')); io = lambda i, o, f, b: (i, o, f, b) if sd == 'R' else (o, i, f, b); up = R.unit(hp - kn); dn = R.unit(an - kn); fw = R.unit(np.cross(X, up)); fw = fw if fw[1] < 0 else -fw; fs = R.unit(np.cross(X, dn)); fs = fs if fs[1] < 0 else -fs
        if sd == 'R': hT = [io(.116, .152, .164, .204), io(.120, .158, .168, .206), io(.112, .140, .154, .178), io(.102, .118, .134, .142), io(.098, .104, .122, .118)]; bow = -X * .006
        else: hT = [io(.120, .150, .176, .192), io(.124, .158, .180, .194), io(.114, .144, .164, .172), io(.104, .122, .138, .142), io(.098, .106, .120, .118)]; bow = X * .012
        hT = [tuple(np.array(h) * (.915 if sd == 'R' else .965)) for h in hT]; L = np.linalg.norm(hp - kn); put(Fm, lof('thigh_' + sd, [hp + up * .09 - fw * .012, hp - up * .05 * L - fw * .016, hp - up * .36 * L - fw * .006, hp - up * .70 * L, kn - up * .02], hT, .22, 7 + (sd == 'L'), .006, slim=.008), .030)
        l = np.linalg.norm(an - kn); q = lambda t: kn + dn * l * t + bow * np.sin(np.pi * np.clip(t, 0, 1)) * 2
        hS = [io(.116, .122, .138, .108), io(.120, .128, .150, .132), io(.120, .128, .132, .156), io(.114, .122, .122, .150), io(.103, .108, .112, .118), io(.106, .112, .116, .120)]
        hS = [tuple(np.array(h) * f) for h, f in zip(hS, (1.02, 1.06, 1.15, 1.17, 1.17, 1.06))]
        sh = lof('shin_' + sd, [kn + up * .085, kn + dn * .02, q(.20), q(.40), q(.76), q(1.02)], hS, .22, 9 + (sd == 'L'), .007, slim=.004); put(Fm, sh, 0)
        put(Fm, slab(G, kn + fs * .118 + up * .015 + X * out * .006, axes(fs + .25 * up, X), (.082, .088, .046), .016, 9 + (sd == 'L'), .008, taper=.20), .014)                    # the kneecap: a split block that juts out
        td = R.unit((to - an) * (1, 1, 0)); si = np.cross(Z, td); heel = np.array([an[0], an[1], 0.]) - td * .10; fl = body.POSE['foot' + sd]; fwd = .158
        ft = K.loft('foot_' + sd, [heel - td * .015 + (0, 0, .108), heel + td * .10 + (0, 0, .125), heel + td * .24 + (0, 0, .104), heel + td * (fl - .15) + (0, 0, .066)], [(.128, .128, .108, .106), (.150, .150, .125, .123), (.160, .160, .104, .102), (fwd * 1.06, fwd * 1.06, .066, .064)], si, chamfer=.25, rng=np.random.default_rng(31 + (sd == 'L')), jit=.006); sl, d = block(G, ft.arrays(), ft.F); d = d - .006 + .006 * R.fbm(G.pts(sl), 7, 2, 1180 + (sd == 'L')); part['foot_' + sd] = (sl, d); put(Fm, (sl, d), 0); seg.append((heel, heel + td * .3))
        sl, d = slab(G, heel + td * .055 + (0, 0, .222), np.array([td, si, Z]), (.162, .136, .078), .020, 12 + (sd == 'L'), .007, taper=.10); part['ankle_' + sd] = (sl, d); put(Fm, (sl, d), .012)          # the hock
        rt = np.random.default_rng(51 + (sd == 'L')); tw = 2 * fwd * 1.06 / 4; toe = []
        for i in range(4):                                       # four blunt toes, spread under the weight, no two alike
            o = (i - 1.5) * tw; an_ = (i - 1.5) * .060 + rt.normal(0, .020); D_ = R.unit(td * np.cos(an_) + si * np.sin(an_)); S_ = np.cross(Z, D_); ln = .168 + .024 * rt.random() - .012 * abs(i - 1.5) + (.018 if i == (1 if sd == 'R' else 2) else 0); h_ = .049 + .009 * rt.random(); c = heel + td * (fl - .17) + si * o * 1.02 + D_ * ln / 2 + (0, 0, h_)
            V, Fq = (lambda co: (co.arrays(), co.F))(K.box('toe', c, D_, S_, Z, (ln / 2 + .01, tw * .37, h_), rng=rt, jit=.005, taper=(.80, .88))); kn_ = V[:, 2] > .05; sl, d = block(G, V, Fq); Pt = G.pts(sl); ft_ = (Pt - c.astype(np.float32)) @ D_.astype(np.float32) / (ln / 2); d = d - .003 + .010 * R.fbm(Pt, 11, 3, 1200 + i) + .016 * np.clip(ft_ - .35, 0, 1) * np.clip((Pt[..., 2] - .04) / .05, 0, 1); toe.append((sl, d)); put(Fm, (sl, d), .010); sl, d = slab(G, c - D_ * ln * .10 + (0, 0, h_ * .62), np.array([D_, S_, Z]), (.032, tw * .36, .032), .012, 60 + i, .006); put(Fm, (sl, d), .012); wn = R.unit(Z + D_ * (.85 + .25 * rt.random()) + S_ * rt.normal(0, .12)); sl, d = slab(G, c + D_ * (ln * .40) + (0, 0, h_ * .42), axes(wn, D_), (.036 + .008 * rt.random(), tw * (.24 + .05 * rt.random()), .011), .003, 70 + i, .006); put(Fm, (sl, d), .002)        # knuckle
        part['toes_' + sd] = toe
    for n, sc, dx in (('pelvis', 1.075, 0), ('neck', 1.03, 0)):
        co = parts[n]['coarse']; V = co.arrays(); c = V.mean(0); sl, d = block(G, c + (V - c) * sc, co.F); Q = G.pts(sl); d = d - .008 + .009 * R.fbm(Q, 4, 2, 1230) + .008 * R.step(.3, .75, R.noise(Q, 6, 1231)); part[n] = (sl, d.astype(np.float32)); put(Fm, (sl, d), 0)
    print('blocks', round(time.time() - t0, 1), flush=True)
    # ribs under the plate on both flanks, uneven; the furrow of the spine
    sl = G.box((-.55, -1.0, 1.35), (.52, .40, 2.35)); P = G.pts(sl); s_ = (P - J['spine'].astype(np.float32)) @ ax.astype(np.float32); bb = (P - J['spine'].astype(np.float32)) @ bk.astype(np.float32); side = np.abs(P[..., 0] - .005); ph = (s_ + .16 * bb) * 2 * np.pi / .125 + .8 * R.noise(P, 3.4, 3) + (P[..., 0] > 0) * 1.3; amp = R.step(.16, .30, side) * R.step(-.16, -.02, s_) * (1 - R.step(.26, .40, s_)) * (.55 + .6 * R.noise(P, 2.8, 9)) * (1 - R.step(.10, .26, bb)) * (side < .44); Fm[sl] -= (.017 * amp * np.maximum(np.cos(ph), -.55)).astype(np.float32)
    lat = P[..., 0] + .012 - .016 * np.sin(s_ * 9) + .055 * (s_ - .05); fur = 1.25 * np.exp(-(lat / .060) ** 2) * R.step(-.28, -.10, s_) * (1 - R.step(.44, .58, s_)) * (bb > .10); Fm[sl] += (.030 * fur).astype(np.float32); del P, s_, bb, side, ph, amp, lat, fur
    print('ribs', round(time.time() - t0, 1), flush=True)
    # ---- bare muscle
    def muscle(*a, k=.005, flat=1., hint=X, **q):
        for P_, r_ in bellies(*a, rg, **q): sl, d = chain(G, P_, r_, flat, hint); k_ = d < .03; d = d + .005; d[k_] -= .010 * streak(G.pts(sl)[k_] - P_[4].astype(np.float32), R.unit(P_[-1] - P_[0]), len(raw) % 7, 60.); put(Fr, (sl, d), k); raw.append((P_, r_))
    raw = []
    for n, k in (('pelvis', 0), ('hip_R', .02), ('hip_L', .02), ('groin', .02), ('neck', .03)): co = parts[n]['coarse']; sl, d = block(G, co.arrays(), co.F); put(Fr, (sl, d + .010 - .012 * streak(G.pts(sl), (0, -.5, .8) if n == 'neck' else (0, -.25, 1.), 1400 + len(n))), k)
    muscle(tp(.77, -.33, .10), (-.640, -.610, 2.045), ax * .165, R.unit(np.array(A[2]) - A[1]) * .150, .042, 7, (-.020, .030, .010)); muscle(tp(.84, -.26, -.24), (-.640, -.800, 2.030), ax * .165, R.unit(np.array(A[2]) - A[1]) * .145, .040, 7, (0, -.035, -.01))          # the broad back muscle and the chest muscle that carry the long arm
    muscle(tp(.66, .36, .06), (.480, -.610, 1.950), ax * .165, (0, .04, -.145), .038, 6, (.020, .020, 0)); muscle(tp(.84, .28, -.24), (.440, -.850, 2.035), ax * .150, (0, 0, -.130), .037, 6, (.01, -.030, 0))
    for sd in (-1, 1):                                           # neck: from the skull to collar and shoulders
        muscle(HD.Hw(sd * .19, .66, .10), np.array([sd * .36, -.59, 2.30]), (0, .05, .05), (sd * .06, .05, 0), .046, 4, (sd * .010, .02, .035)); muscle(HD.Hw(sd * .20, .56, -.04), tp(1.0, sd * .20, -.24), (0, .05, -.03), (sd * .08, 0, 0), .040, 4, (sd * .035, -.02, -.01))
    for sd, out in (('R', -1), ('L', 1)):
        hp, kn, an, to = (J[q + sd] for q in ('hip_', 'knee_', 'ankle_', 'toe_')); up, dn = R.unit(hp - kn), R.unit(an - kn); td = R.unit((to - an) * (1, 1, 0)); si = np.cross(Z, td)
        for i in (-1, 1): muscle(kn + up * .20 - td * .125 + X * i * .062, kn + dn * .17 - td * .075 * (1 if sd == 'R' else 1.3) + X * i * .070, X * .014, X * .010, .019, 2, -td * .030)          # hamstrings
        heel = np.array([an[0], an[1], 0.]) - td * .10; muscle(kn + dn * .50 - td * .105, heel - td * .100 + (0, 0, .225), X * .030, X * .016, .021, 3, -td * .030)          # the tendon of the heel
        muscle(np.array([J['pelvis'][0] + out * .055, hp[1] - .02, 1.29]), hp - up * .24 - X * out * .065, (0, .11, 0), (0, .07, .03), .046, 4, (0, 0, -.01))          # groin to inner thigh
    for a, e, b, o in ((A[2], A[3], A[4], (.02, -.150, 0)), (B[1], B[2], B[3], (0, -.130, 0))): a, e, b = (np.array(q, float) for q in (a, e, b)); muscle(e + R.unit(a - e) * .22 + o, e + R.unit(b - e) * .20 + o, X * .050, X * .042, .034, 4, np.array(o) * .05)          # across the elbow's bend
    print('muscle', len(raw), round(time.time() - t0, 1), flush=True)
    return dict(Fm=Fm, Fr=Fr, part=part, seg=seg, raw=raw, tp=tp, ax=ax, bk=bk, J=J, A=A, B=B, t0=t0, foot=dict(R=body.POSE['footR'], L=body.POSE['footL']))


def build():
    m = original(); G = R.Grid((-1.42, -1.86, -.06), (1.0, .86, 2.78), H); S = shape(G, m); Fm, Fr, J, tp, ax, bk = (S[k] for k in ('Fm', 'Fr', 'J', 'tp', 'ax', 'bk')); D = Fm.copy(); Fl = np.zeros(G.n, np.float32); t0 = S['t0']
    if 'clay' not in sys.argv: import f_open; f_open.body(G, m, S, D, Fl)
    print('open', round(time.time() - t0, 1), flush=True); D = np.maximum(D, np.minimum(.011 + .006 * R.noise(G.pts((slice(0, 1), slice(0, 1), slice(0, 1))), 1)[0, 0, 0] - Fr, Fm + .030)); D = R.smin(D, Fr, .004).astype(np.float32); rawl = (Fr < np.where(D > Fr - .02, Fm, 9) - .0) & (Fr < G.h * 1.5); D = np.maximum(D, -(G.lo[2] + np.arange(G.n[2]) * H)[None, None].astype(np.float32))
    finish(G, D, Fm, Fr, Fl, S, m, t0)


def finish(G, D, Fm, Fr, Fl, S, m, t0):
    from scipy import ndimage as ND; D = ND.gaussian_filter(D, .55); V, Q = R.nets(D, G.lo, H); V, Q, nc = R.largest(V, Q); M = R.smoother(len(V), Q); V = R.smooth(V, M, 1)
    if 'clay' not in sys.argv: V, Q = R.divide(V, Q); M = R.smoother(len(V), Q); V = R.smooth(V, M, 2)
    V = V.astype(np.float32); at = lambda F, o=1: ND.map_coordinates(F, ((V - G.lo) / H).T, order=o, mode='nearest'); d, r, fl = at(Fm), at(Fr), at(Fl); A, B = np.array([a for a, _ in S['seg']]), np.array([b for _, b in S['seg']]); best, g = np.full(len(V), 9.), np.zeros((len(V), 3))
    for a, b in zip(A, B): q = b - a; t = np.clip((V - a) @ q / (q @ q), 0, 1); e = np.linalg.norm(V - a - t[:, None] * q, axis=1); w = e < best; best[w] = e[w]; g[w] = R.unit(q)
    np.savez(W + 'form_body.npz', V=V, Q=Q, d=d.astype(np.float32), r=r.astype(np.float32), fl=fl.astype(np.float32), grain=g.astype(np.float32)); print('mesh', len(V), len(Q), 'pieces', nc, V.min(0).round(3), V.max(0).round(3), round(time.time() - t0, 1))
    J = m.info['joints']; ws = [w for p in m.parts for w in wounds(p)]; rods = [dict(base=r['base'], dir=r['dir'], L=r['L'], r=r['r'], host=r['host']) for r in m.info['rods']]; pickle.dump(dict(joints=J, wounds=ws, rods=rods, teeth=m.info['teeth'], pupils=m.info['pupils'], bk=S['bk'], ax=S['ax'], raw=S['raw'], rent=S.get('rent'), headparts=[p['name'] for p in m.parts if p['group'] == 'head']), open(W + 'info.pkl', 'wb'))


if __name__ == '__main__': os.makedirs(W, exist_ok=True); sys.modules['f_form'] = sys.modules['__main__']; build()

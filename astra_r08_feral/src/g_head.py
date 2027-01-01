"""ASTRA R08, feral rework: the head, at the size it has in the game.  A skull under a cracked iron mask; brows driven down over the eyes, lips torn back off the gums, one cheek ripped open, the jaw wrenched out of line.
    python g_head.py [STEP]      -> work/form_head.npz (same fields as the body) and work/info_head.pkl
Head space: u to his left, v forward, w up, zero between the eyes; metres in real size."""
import os, pickle, sys
import numpy as np
from scipy import ndimage as ND
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_form as F  # noqa: E402
from g_form import say  # noqa: E402
ORIGIN = np.array([-.080, -1.320, 2.535]); SC = np.array([.80, .86, .85]);              # SC brings the head to the size it has in the game
YAW, PITCH, ROLL = np.radians((7, 5, -7))                     # a little to his left, glaring from under the brows, the head askew


def axes():
    c, s = np.cos, np.sin; Rz = np.array([[c(YAW), -s(YAW), 0], [s(YAW), c(YAW), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, c(PITCH), -s(PITCH)], [0, s(PITCH), c(PITCH)]]); Ry = np.array([[c(ROLL), 0, s(ROLL)], [0, 1, 0], [-s(ROLL), 0, c(ROLL)]]); return Rz @ Rx @ Ry @ np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1]], float)      # columns: where u, v, w point in the world


AX = axes(); world = lambda p: ORIGIN + (np.atleast_2d(p) * SC) @ AX.T; local = lambda p: (np.atleast_2d(p) - ORIGIN) @ AX / SC
# ---- the jaw: hinges, corners, chin; pushed to his left and hanging lower on the right
JAW = np.array([(-.225, -.16, -.10), (-.238, -.05, -.275), (-.185, .085, -.455), (-.085, .165, -.575), (.035, .190, -.605), (.145, .150, -.555), (.212, .060, -.420), (.238, -.06, -.245), (.222, -.16, -.075)]); JR = np.array([.050, .050, .050, .052, .054, .052, .049, .049, .048])
LIP = np.array([(-.222, -.10, -.055), (-.212, .055, -.060), (-.160, .165, -.072), (-.080, .222, -.098), (.0, .238, -.108), (.080, .222, -.090), (.160, .165, -.050), (.212, .055, -.035), (.222, -.10, -.045)]); LR = np.array([.030, .034, .036, .038, .040, .038, .036, .034, .030])
CHIN = (np.array([(-.09, .17, -.60), (-.045, .225, -.655), (.06, .225, -.665), (.115, .175, -.60)]), np.array([.042, .040, .042, .040]))
EYES = [dict(c=(.118, .185, .004), a=(.070, .047), roll=.36, side=1), dict(c=(-.114, .188, -.004), a=(.062, .037), roll=.46, side=-1)]
SKULL = [  # name, points with radii
    ('cran', (.075, -.20, .020, .168), (.072, -.04, .030, .155)), ('cran2', (-.075, -.20, .022, .168), (-.066, -.04, .028, .155)), ('fore', (.055, .08, .050, .098), (-.055, .085, .046, .098)), ('occ', (0, -.33, -.02, .10), (.0, -.30, -.10, .09)),
    ('browL', (.020, .236, .022, .027), (.070, .236, .044, .031), (.160, .192, .088, .034), (.230, .086, .092, .024)), ('browR', (-.014, .238, .012, .029), (-.068, .238, .032, .033), (-.160, .196, .072, .035), (-.230, .088, .076, .024)),
    ('nose', (.0, .195, .040, .040), (.004, .230, -.030, .037), (-.004, .244, -.095, .038)), ('cheekL', (.075, .232, -.070, .030), (.165, .168, -.048, .034), (.232, .040, -.020, .038), (.235, -.10, .0, .036)), ('cheekR', (-.075, .232, -.075, .031), (-.160, .170, -.058, .035), (-.232, .045, -.035, .040), (-.235, -.10, -.02, .037)),
    ('templeL', (.218, .0, .065, .050), (.215, -.14, .03, .060)), ('templeR', (-.215, .0, .055, .052), (-.215, -.14, .02, .060)), ('crest', (.045, .13, .130, .026), (.066, -.02, .190, .034), (.056, -.20, .190, .038), (.04, -.34, .15, .030), (.03, -.42, .12, .016))]
TEARS = [dict(n='cheekL', d=.030, P=np.array([(.205, .10, -.075), (.245, -.03, -.16), (.240, -.11, -.30), (.215, -.02, -.40)]), W=np.array([.030, .062, .055, .020])), dict(n='cheekR', d=.024, P=np.array([(-.215, .075, -.085), (-.248, -.05, -.15), (-.245, -.12, -.24)]), W=np.array([.026, .046, .030])), dict(n='jawL', d=.020, P=np.array([(.262, -.02, -.30), (.245, .075, -.42), (.185, .165, -.535)]), W=np.array([.026, .046, .022])), dict(n='templeL', d=.016, P=np.array([(.215, .09, .085), (.245, -.03, .09), (.22, -.14, .13)]), W=np.array([.014, .038, .022])), dict(n='crown', d=.014, P=np.array([(-.03, .17, .135), (-.055, .07, .195), (-.02, -.08, .225), (-.06, -.22, .20)]), W=np.array([.008, .022, .030, .016])), dict(n='nose', d=.046, P=np.array([(.010, .245, .004), (.000, .262, -.034), (-.012, .264, -.066)]), W=np.array([.009, .025, .015]))]


def wedge(X, c, M, a, b, side):
    """distance to a hole like an angry eye: a flat lower edge, the upper edge falling towards the nose"""
    q = (X - np.float32(c)) @ np.float32(M).T; s = np.clip(side * q[..., 0] / a, -1, 1); up, dn = b * (1.08 + .34 * s), b * (.92 - .10 * s); dz = np.maximum(q[..., 2] - up, -q[..., 2] - dn); dx = np.abs(q[..., 0]) - a; r = .016
    return (np.minimum(np.maximum(dx, dz) + r, 0) + np.hypot(np.maximum(dx + r, 0), np.maximum(dz + r, 0)) - r).astype(np.float32)


def grow(h, sd_=3, save_as='head'):
    lo, hi = (-.36, -.52, -.76), (.36, .40, .36); g = R.Grid(lo, hi, h, .10); sm = R.Grid(lo, hi, h, .10); say('head grid', g.n); jaw = R.Grid(lo, hi, h, .10)
    for n, *q in SKULL: q = np.array(q); r = F.chain(g, q[:, :3], q[:, 3], n=12); g.add(r, .022); sm.add(r, .038)
    full = g.box(lo, hi); X = g.pts(full)
    # the mask: under the brows the face falls back to the eyes
    r = F.chain(g, JAW, JR, n=36); jaw.add(r, .01); bn = R.Grid(lo, hi, h, .10); bn.add(F.chain(g, JAW, JR * .84, n=36), .01); bn.D += .003 * R.noise(X, 30, 31) + .0015 * R.noise(X, 90, 32); chin = F.chain(g, CHIN[0], CHIN[1], n=8); jaw.add(chin, .03); sm.add(r, .03); sm.add(chin, .03); g.add(r, .02); g.add(chin, .03)
    gum = R.Grid(lo, hi, h, .10); gum.add(F.chain(g, LIP, LR * .88, n=36), .01); lowgum = JAW * np.array([.93, .97, 1]) + np.array([0, .006, .040]); gum.add(F.chain(g, lowgum, JR * .66, n=36), .01); gum.D += .0035 * R.noise(X, 55, 5) + .006 * R.noise(X, 22, 6)
    # inside of the mouth: walls of stretched muscle, a throat that goes on into the neck
    wall = R.Grid(lo, hi, h, .10); rg = np.random.default_rng(4); cords = []
    wall.add(F.chain(g, np.array([(0, -.20, -.12), (0, -.24, -.34), (.02, -.12, -.50), (.02, .04, -.58)]), np.array([.19, .17, .13, .09]), n=14), .03)
    thr = g.func(lo, hi, lambda P: (np.linalg.norm((P - np.float32((.005, -.02, -.300))) / np.float32((.178, .225, .225)), axis=-1) - 1) * .178); hole = F.chain(g, np.array([(0, -.14, -.28), (.0, -.30, -.26), (0, -.50, -.22)]), np.array([.105, .085, .070]), n=8)
    wall.cut(thr, .015); wall.cut(hole, .02); g.cut(thr, .01); sm.cut(thr, .01)
    for sd, n in ((1, 11), (-1, 9)):                                          # the cheeks are gone; straps of muscle still hold the jaw
        for i in range(n): u = i / (n - 1); a = np.array([sd * (.208 + .012 * rg.random()), .085 - .24 * u + rg.normal(0, .008), -.060]); b = np.array([sd * (.215 + .012 * rg.random()), .015 - .17 * u + rg.normal(0, .010), -.385 + .20 * u + rg.normal(0, .015)]); mid = (a + b) / 2 + np.array([sd * rg.uniform(.004, .022), rg.normal(0, .010), 0]); r_ = rg.uniform(.0065, .0175) * (1 if u > .25 else .7); P = np.array([a, mid, b]); cords.append(P); wall.add(F.chain(g, P, np.array([r_ * 1.5, r_, r_ * 1.5]), m=.035), .008)
    for i in range(26): sd = rg.choice((-1, 1)); u = rg.random(); a = np.array([sd * rg.uniform(.19, .225), .10 - .26 * u, -.07]); b = np.array([sd * rg.uniform(.19, .225), .03 - .18 * u + rg.normal(0, .03), -.36 + .18 * u]); P = np.array([a, (a + b) / 2 + rg.normal(0, .012, 3), b]); cords.append(P); wall.add(F.chain(g, P, np.array([.006, rg.uniform(.0022, .005), .006]), m=.03), .004)
    tongue = F.chain(g, np.array([(.01, -.16, -.42), (.02, .0, -.475), (.035, .085, -.450), (.055, .125, -.405)]), np.array([.060, .055, .036, .012]), n=14); wall.add(tongue, .02); wall.D += .005 * R.noise(X, 40, 8) + .003 * R.noise(X, 90, 9); say('mouth')
    h0 = .012; co = R.Grid(lo, hi, h0, .10); [co.add(F.chain(co, np.array(q)[:, :3], np.array(q)[:, 3], n=12), .038) for _, *q in SKULL]; co.add(F.chain(co, JAW, JR, n=36), .03); co.add(F.chain(co, CHIN[0], CHIN[1], n=8), .03); co.cut(co.func(lo, hi, lambda P: (np.linalg.norm((P - np.float32((.005, -.02, -.300))) / np.float32((.178, .225, .225)), axis=-1) - 1) * .178), .01); V0, Q0 = R.nets(co.D, co.lo, h0); N0 = R.normals(V0, Q0); TT = []
    import g_plan as G
    HR = [dict(n='rod', d=.008, P=local(np.array([q['a'] - (q['b'] - q['a']) * .15, q['a'], q['a'] + (q['b'] - q['a']) * .15])), W=np.full(3, q['r'] * 1.25)) for q in G.HRODS]
    for q in TEARS + HR: L = R.spline(np.c_[q['P'], q['W']], 9); p, nn = F.snap(L[:, :3], co.D, co.lo, h0); TT.append(dict(q, P=p, W=L[:, 3], N=nn))
    rg = np.random.default_rng(sd_); td0, *_ = F.tears(V0, TT); i = F.seed(V0, N0, np.full(len(V0), 'head'), td0, rg, F.SIZE); n = len(i); gr = R.units(rg.normal(0, 1, (n, 3)) * (.6, .6, 1)); gr = R.units(gr - (gr * N0[i]).sum(1)[:, None] * N0[i]); kind = rg.random(n); tl = R.units(np.cross(N0[i], rg.normal(0, 1, (n, 3))))
    S = dict(C=V0[i].astype(float), N=R.units(N0[i] + rg.normal(0, .05, (n, 3))), g=gr, s=np.c_[F.SIZE['head'][0] * rg.uniform(.8, 1.3, n), rg.uniform(1, 1.7, n)], lift=np.where(kind < .2, .012, np.where(kind < .5, .006, 0)), th=rg.uniform(.009, .015, n), off=np.full(n, -.002), tilt=tl * rg.uniform(.02, .16, n)[:, None], gap=rg.uniform(.0008, .003, n), gone=np.zeros(n, bool), part=np.full(n, 'head'), grp=F.groups(V0[i], N0[i], gr, rg, F.SIZE['head'][0])); S = F.sheets(S, rg); S['min'] = max(.006, 1.5 * h); S['rise'] = np.full(len(S['mid']), .017); say('head cells', n, 'sheets', len(S['mid']))
    band = np.flatnonzero((np.abs(sm.D) < .060).ravel()); ijk = np.stack(np.unravel_index(band, sm.n), 1); P = (sm.lo + ijk * h).astype(np.float32); Fs, Fm = sm.D.ravel()[band], g.D.ravel()[band]; gd = np.stack([ND.sobel(ND.gaussian_filter(sm.D, 1.5), axis=a).ravel()[band] for a in range(3)], 1); N = R.units(gd).astype(np.float32); td, tn, ts = F.tears(P - N * np.clip(Fs, -.02, .2)[:, None], TT); dep = np.array([q['d'] for q in TT])[tn]
    thr_ = Mi = R.Grid(lo, hi, h, .10); Mi.add(thr, .001); Mi.add(hole, .001); inside = Mi.D.ravel()[band]; td2 = np.minimum(td, inside - .018 + .007 * R.noise(P, 30, 12)); rimU = F.near(P, [R.spline(LIP + (0, .02, .006), 40)])[0] - .030 - .010 * R.noise(P, 18, 13); rimL = F.near(P, [R.spline(lowgum + (0, .012, .016), 40)])[0] - .036 - .010 * R.noise(P, 16, 14); td2 = np.minimum(np.minimum(td2, rimU), rimL)
    iron, pid, edge, top = F.plates(P, Fs, N, td2, S, rg, .55, .050); flesh = Fm + .010 + np.where(dep > 0, dep * R.step(.02, -.03, td), 0)
    assert TEARS[2]['n'] == 'jawL'; flesh = np.where(tn == 2, flesh + .016 * R.step(.02, -.02, td), flesh); Fl = (g.D + .010).ravel(); Fl[band] = flesh; Ff = Fl.reshape(sm.n); I = np.full(sm.n, .10, np.float32); I.ravel()[band] = iron; Ff = R.smin(Ff, np.minimum(gum.D, wall.D), .010); say('head iron')
    # the eyes: torn wedges through the mask, narrow at the nose, open at the temple, pressed down by the brows
    eyes = []; dark = np.full(sm.n, .1, np.float32)
    for e in EYES:
        c_, (a, b_), ro = np.array(e['c']), e['a'], e['roll'] * e['side']; M_ = np.array([[np.cos(ro), 0, np.sin(ro)], [0, 1, 0], [-np.sin(ro), 0, np.cos(ro)]]); out = np.array([e['side'] * .34, .94, 0]); d = wedge(X + .007 * np.stack([R.noise(X, 26, 20 + k) for k in range(3)], -1), c_, M_, a, b_, e['side']); cut = np.maximum(-d, -9); I = np.maximum(I, cut); Ff = np.maximum(Ff, cut + 0); ctr = c_ + np.array([-.010 * e['side'], -.034, .015]); eyes.append(dict(c=ctr, r=.0290 if e['side'] > 0 else .0235, look=R.unit(np.array([-.05 * e['side'], 1, -.10]))))
        sock = R.obox(X, c_ + (0, -.035, 0), M_, (a + .026, .085, b_ + .026), .02); Ff = np.minimum(Ff, np.maximum(sock, cut)); dark = np.minimum(dark, np.maximum(d, X[..., 1] - c_[1] - .012))                       # a closed pocket behind each hole
    bn.D = np.maximum(bn.D, .004 - gum.D); D = np.minimum(np.minimum(Ff, I), bn.D).astype(np.float32); V, Q = R.nets(D, sm.lo, h); V, Q, *_ = R.largest(V, Q, .004); say('head skin', len(V)); at = lambda A, p=V: ND.map_coordinates(A, ((p - sm.lo) / h).T, order=1, mode='nearest')
    dI, dF, dG, dW = at(I), at(Ff), at(gum.D), at(wall.D); dB = at(bn.D); mat = np.argmin(np.stack([dI, dF, dB]), 0).astype(np.int8); inv = np.zeros(sm.n, np.int32); inv.ravel()[band] = np.arange(len(band)) + 1; k_ = inv[tuple(np.clip(np.round((V - sm.lo) / h).astype(int), 0, np.array(sm.n) - 1).T)] - 1; ok = k_ >= 0; lines = [R.spline(c, 8) for c in cords] + [R.spline(LIP, 30), R.spline(lowgum, 30), np.array([(0, .05, -.1), (0, -.35, -.1)])]; dist, mi, ms_, mc, mt = F.near(V, lines); tdv, tnv, _ = F.tears(V, TT)
    np.savez(f'{W}form_{save_as}.npz', V=world(V).astype(np.float32), Q=Q, mat=mat, fs=at(sm.D).astype(np.float32), td=tdv, tn=tnv, plate=np.where(ok, pid[k_], -1).astype(np.int32), edge=np.where(ok, edge[k_], .2).astype(np.float32), top=np.where(ok, top[k_], 0).astype(np.float32), mus=mi.astype(np.int32), along=ms_.astype(np.float32), c=world(mc).astype(np.float32), g=(mt @ AX.T).astype(np.float32), dI=dI, dF=dF, dB=dB, gum=dG, wall=dW, uvw=V.astype(np.float32), dark=np.maximum(R.step(.006, -.004, at(dark)), .85 * R.step(-.02, -.12, V[:, 1]) * R.step(.02, -.01, at(thr_.D))).astype(np.float32))
    pickle.dump(dict(tears=TT, eyes=eyes, plates=S, h=h, lowgum=lowgum, D=D, lo=sm.lo, gumD=gum.D), open(f'{W}info_{save_as}.pkl', 'wb')); say('head saved', [int((mat == i).sum()) for i in range(3)])


if __name__ == '__main__': grow(float(sys.argv[1]) if len(sys.argv) > 1 else .006, *([int(sys.argv[2]), 'head' + sys.argv[2]] if len(sys.argv) > 2 else []))

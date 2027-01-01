"""ASTRA R08, feral rework, second round: his own head again.  The blocks, brow slabs, square sockets, nose wedge, lip line and jaw of the monster in the game, at the size he has there; only what time and the body's growth did to them is new: worn edges, cracks, two torn cheeks, real gums round every tooth.
    python g_head.py [STEP]      -> work/form_head.npz (same fields as the body) and work/info_head.pkl
Everything is built in the original's own coordinates and put in place by fitcam.head at the end.  STEP is the finished spacing in metres."""
import os, pickle, sys
import numpy as np
from scipy import ndimage as ND
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import r_lib as R  # noqa: E402
import g_form as F  # noqa: E402
import fitcam as FC  # noqa: E402
from g_form import say  # noqa: E402
S_ = FC.HEAD['scale']; AX = FC.rot(FC.HEAD['turn']); world = lambda p: FC.head(p); _c, _s = np.array(FC.HEAD['about']), np.array(FC.HEAD['shift']); local = lambda p: (np.atleast_2d(p) - _c - _s) @ AX / S_ + _c
O = pickle.load(open(W + 'orig_head.pkl', 'rb')) if os.path.exists(W + 'orig_head.pkl') else None
ORDER = ['skull', 'nasal', 'forehead_a', 'forehead_b', 'crown_a', 'crown_b', 'temple_R', 'occiput_a', 'zygo_R', 'zygo_L', 'brow_R', 'brow_L', 'occiput', 'hinge_R', 'hinge_L', 'jaw']
KEEP = dict(occiput=.05, hinge_R=.035, hinge_L=.035, jaw=.010)
# where the iron of his face is open: both jaw hinges (as in the game, opened a little further), a split over the crown, a bare piece of jawbone; points, half widths, depth
TEARS = [dict(n='hingeL', d=.030, P=np.array([(.262, -1.455, 2.600), (.290, -1.360, 2.535), (.305, -1.285, 2.400), (.300, -1.265, 2.240)]), W=np.array([.018, .050, .058, .030])), dict(n='hingeR', d=.024, P=np.array([(-.318, -1.330, 2.480), (-.318, -1.300, 2.370), (-.300, -1.300, 2.230)]), W=np.array([.022, .042, .028])),
    dict(n='jawL', d=.012, P=np.array([(.315, -1.300, 2.110), (.262, -1.395, 1.955), (.200, -1.452, 1.850)]), W=np.array([.014, .026, .010])), dict(n='crown', d=.016, P=np.array([(.060, -1.520, 2.790), (.100, -1.420, 2.800), (.085, -1.300, 2.790), (.110, -1.180, 2.770)]), W=np.array([.006, .020, .024, .010])), dict(n='templeR', d=.014, P=np.array([(-.270, -1.560, 2.620), (-.318, -1.470, 2.560), (-.322, -1.390, 2.530)]), W=np.array([.006, .017, .010]))]
CRACKS = [[(-.060, -1.800, 2.560), (-.062, -1.770, 2.640), (-.050, -1.700, 2.700), (-.075, -1.600, 2.750)], [(.020, -1.790, 2.590), (.028, -1.740, 2.670), (.010, -1.690, 2.705)], [(-.050, -1.720, 2.690), (.010, -1.700, 2.705)], [(-.200, -1.760, 2.600), (-.185, -1.700, 2.690), (-.215, -1.620, 2.720)], [(.170, -1.740, 2.600), (.190, -1.660, 2.680), (.160, -1.560, 2.740)], [(-.040, -1.815, 2.480), (-.020, -1.815, 2.410), (-.045, -1.810, 2.350)], [(.250, -1.640, 2.470), (.300, -1.560, 2.440), (.290, -1.480, 2.420)], [(-.325, -1.600, 2.460), (-.330, -1.500, 2.440), (-.330, -1.400, 2.470)], [(-.150, -1.420, 2.790), (-.200, -1.300, 2.760), (-.170, -1.150, 2.740)], [(-.315, -1.240, 2.620), (-.250, -1.100, 2.600), (-.120, -1.020, 2.560)]]


def skull(h):
    """the iron of the face as in the game: every block a distance field, joined with hard steps; kept between runs"""
    f = f'{W}skull_{h:.5f}.npz'
    if os.path.exists(f): z = np.load(f); g = R.Grid(z['lo'], z['lo'] + .1, h, .10); g.n = z['D'].shape; g.D = z['D']; return g
    g = R.Grid((-.44, -1.92, 1.58), (.44, -.90, 2.94), h, .10); say('head grid', g.n)
    for n in ORDER: p = O['parts'][n]; sl, d = g.poly(p['V'], p['F'], .09); P = g.pts(sl); d = d + (.0030 * R.fbm(P, 7, 2, 61) + .0016 * R.noise(P, 24, 62) if n != 'jaw' else .0026 * R.fbm(P, 9, 2, 62)); g.add((sl, d), KEEP.get(n, .0040))
    np.savez(f, D=g.D, lo=g.lo); return g


def grow(step, save_as='head'):
    h = step / S_; g = skull(h); lo = g.lo; hi = lo + (np.array(g.n) - 1) * h; I0 = g.D; X = g.pts(g.box(lo, hi)); say('skull')
    # edges eaten away: where the block stands proud of its own blurred self, rust has taken it, unevenly
    wide = ND.gaussian_filter(I0, .014 / h); proud = np.clip(wide - I0, 0, .02); eat = np.clip(.45 + .9 * R.fbm(X, 16, 2, 63) + .5 * R.noise(X, 46, 64), 0, 1.25); I = I0 + proud * eat * .80; del eat; sm = ND.gaussian_filter(I0, .010 / h)
    band = np.flatnonzero((np.abs(sm) < .060).ravel()); ijk = np.stack(np.unravel_index(band, g.n), 1); P = (lo + ijk * h).astype(np.float32); gd = np.stack([ND.sobel(ND.gaussian_filter(sm, 1.5), axis=a).ravel()[band] for a in range(3)], 1); N = R.units(gd).astype(np.float32); Fs = sm.ravel()[band]; TT = []
    for q in TEARS: L = R.spline(np.c_[q['P'], q['W']], 9); p, nn = F.snap(L[:, :3], sm, lo, h); TT.append(dict(q, P=p, W=L[:, 3], N=nn))
    for q in O['rods']: TT.append(dict(n='rod', d=.008, P=np.array([q['a'] - q['d'] * .03, q['a'], q['a'] + q['d'] * .03]), W=np.full(3, q['r'] * 1.22), N=np.tile(q['d'], (3, 1))))
    td, tn, ts = F.tears(P - N * np.clip(Fs, -.02, .2)[:, None], TT); dep = np.array([q['d'] for q in TT])[tn]; rag = td + .016 * R.fbm(P, 17, 3, 65) + .005 * np.abs(R.noise(P, 70, 66))
    # cracks: thin, deep, forked; one side stands a little higher than the other
    cr = [F.snap(R.spline(np.array(c, float), 24), sm, lo, h)[0] for c in CRACKS]; cw = P + .010 * np.stack([R.fbm(P, 22, 2, 70 + i) for i in range(3)], -1); cd, ci, cs, cc, ct = F.near(cw, cr); ln = np.array([np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in cr])[ci]; fade = np.clip(np.minimum(cs, ln - cs) / .035, .15, 1); groove = .0046 * fade - cd; depth = -Fs - .014 * fade
    i_ = I.ravel(); ib = i_[band]; up = .007 * np.exp(-np.maximum(rag, 0) / .020) * np.clip(.6 + .8 * R.noise(P, 13, 67), 0, 1.4); ib = ib - np.where(tn < 5, up, .3 * up); ib = np.maximum(ib, -(.0120 - np.abs(Fs + .010)) * 0 - 9); cut = np.minimum(groove, Fs + .016 * fade); ib = np.maximum(ib, cut); ib = np.maximum(ib, np.where(rag < .05, -rag, -9)); i_[band] = ib; say('iron')
    # flesh under it, and all the soft parts of the original: strands at the hinges, gums, the ropes in his throat
    Fl = (I0 + .013).ravel(); Fl[band] = I0.ravel()[band] + .010 + dep * R.step(.02, -.025, td); Ff = Fl.reshape(g.n).astype(np.float32); gum, mus, thr = (R.Grid(lo, hi, h, .10) for _ in range(3)); gum.n = mus.n = thr.n = g.n; gum.D, mus.D, thr.D = (np.full(g.n, .10, np.float32) for _ in range(3)); cords = []; rg = np.random.default_rng(6)
    for k, c in enumerate(O['cords']):
        P_, r_ = R.spline(c['P'], 26), R.spline(np.c_[c['R'], c['R'], c['R']], 26)[:, 0]
        if k < 4: gum.add(F.chain(g, P_, r_ * {0: .46, 3: .42}.get(k, .74), n=40), .010)
        elif c['gum']: r_ = r_ * (.95 if k < 18 else 1.); mus.add(F.chain(g, P_ + rg.normal(0, .004, 3), r_, n=26), .004); cords.append(P_)
        else: thr.add(F.chain(g, P_ + np.array([0, .018, 0]), r_ * .86, n=26), .012)
    for sd, n in ((1, 16), (-1, 13)):                                          # thinner strands between them, no two in the same plane
        for i in range(n): u = rg.random(); a = np.array([sd * rg.uniform(.25, .29), -1.45 + .20 * u, rg.uniform(2.50, 2.60) if sd > 0 else rg.uniform(2.42, 2.48)]); b = np.array([sd * rg.uniform(.235, .285), -1.37 + .12 * u + rg.normal(0, .012), rg.uniform(2.16, 2.26)]); c = (a + b) / 2 + np.array([sd * rg.uniform(.004, .020), rg.normal(0, .012), 0]); r_ = rg.uniform(.0032, .0085); q = np.array([a, c, b]); cords.append(q); mus.add(F.chain(g, q, np.array([r_ * 1.7, r_, r_ * 1.7]), m=.035), .005)
    # gum rises round every root and shrinks back between them
    for t in O['teeth']: d, r = t['dir'], t['r']; low = t['jaw'] == 'lower'; k_ = (rg.uniform(-.010, .010) if low else rg.uniform(-.006, .014)) + .12 * r; a, b = t['root'] - d * (.004 if low else .024), t['root'] + d * (k_ + (.004 if low else 0)); gum.add(F.chain(g, np.array([a, b]), np.array([r + (-.0015 if low else .0014), r - .0002]), n=6, m=.05), .008 if low else .012)
    sl = g.box(lo, hi); gum.D += (.0036 * R.fbm(X * np.float32((1, 1, .30)), 44, 3, 73) + .0042 * np.abs(R.noise(X * np.float32((1, 1, .14)), 78, 74)) - .0006).astype(np.float32); q = X - np.float32(O['origin']); x, y, z = (q @ np.float32(a) for a in O['frame']); gum.D = np.maximum(gum.D, np.where(y < .17, z - np.interp(x, O['colx'], O['lip']).astype(np.float32) - .018, -9)).astype(np.float32)          # none of it in the eye sockets
    # the throat: a dark folded wall behind everything
    S = O['throat']; n, k = S.shape[:2]; u, v = np.meshgrid(np.linspace(0, n - 1, 200), np.linspace(0, k - 1, 120), indexing='ij'); V_ = np.stack([ND.map_coordinates(S[..., a], [u, v], order=3, mode='nearest') for a in range(3)], -1).reshape(-1, 3); sl = g.box(V_.min(0) - .05, V_.max(0) + .05); Y = g.pts(sl); d = cKDTree(V_).query(Y.reshape(-1, 3), distance_upper_bound=.09, workers=-1)[0].reshape(Y.shape[:3]); d = np.minimum(d, .09) - .016 - .007 * np.abs(R.noise(Y, (26, 26, 8), 75)); thr.D[sl] = R.smin(thr.D[sl], d.astype(np.float32), .012); thr.D += .0018 * R.noise(X * np.float32((1, 1, .3)), 52, 76)
    bn = R.Grid(lo, hi, h, .10); bn.n = g.n; bn.D = np.full(g.n, .10, np.float32); rim = O['rim']; bn.add(F.chain(g, rim[6:54] * np.array([.985, 1, 1]) + np.array([0, .002, -.004]), np.full(48, .0235), n=40), .01); bn.D += .0030 * R.noise(X, 34, 31) + .0016 * R.noise(X, 90, 32); jl = (tn == 2) & (td < .012); b_ = bn.D.ravel(); q = b_[band]; q[~jl] = .1; b_[:] = .1; b_[band] = q; bn.D = b_.reshape(g.n)
    Ff = R.smin(R.smin(Ff, mus.D, .006), np.minimum(gum.D, thr.D), .008); D = np.minimum(np.minimum(Ff, I), bn.D).astype(np.float32); say('soft parts')
    # the sockets stay as they are in the game: square, black and empty but for the eye
    eyes = []; dark = np.full(g.n, .1, np.float32); box = [((-.235, -.124), (.021, .145)), ((.070, .205), (.030, .155))]
    fr = np.array(O['frame']); BALL = .066
    for (ex, ez), (bx, bz), r in zip(((-.176, .075), (.134, .098)), box, (.0250, .0305)): eyes.append(dict(c=world(O['origin'] + np.linalg.inv(fr) @ np.array([ex, .054 + BALL, ez]))[0], r=BALL * S_, iris=float(np.arcsin(r / BALL)), look=AX @ R.unit(np.array([0, -1, -.03])))); dark = np.minimum(dark, np.maximum(np.maximum(np.maximum(bx[0] + .004 - x, x - bx[1] - .004), np.maximum(bz[0] - .002 - z, z - bz[1] - .006)), np.maximum(.016 - y, y - .14)))
    V, Q = R.nets(D, lo, h); V, Q, pcs = R.largest(V, Q, .004); say('head skin', len(V), 'pieces', pcs); at = lambda A, p=V: ND.map_coordinates(A, ((p - lo) / h).T, order=1, mode='nearest'); dI, dF, dB, dG, dT = at(I), at(Ff), at(bn.D), at(gum.D), at(thr.D); mat = np.argmin(np.stack([dI, dF, dB]), 0).astype(np.int8)
    lines = [R.spline(c, 8) for c in cords] + [R.spline(O['rim'], 30), R.spline(O['cords'][0]['P'], 30), np.array([(0, -1.35, 2.3), (0, -1.1, 2.3)])]; dist, mi, ms, mc, mt = F.near(V, lines); tdv, tnv, _ = F.tears(V, TT); own = np.zeros(len(V), np.int32); best = np.full(len(V), 9.)
    for i, n in enumerate(ORDER): q = cKDTree(R.sample(O['parts'][n]['V'], R.tris(O['parts'][n]['V'], O['parts'][n]['F']), .012)[0]).query(V, workers=-1)[0]; w = q < best - .002; own[w] = i; best[w] = q[w]
    cdv = F.near(V + .010 * np.stack([R.fbm(V, 22, 2, 70 + i) for i in range(3)], -1), cr)[0]; yv, zv = [(V - O['origin']) @ a for a in O['frame'][1:]]; inner = R.step(.010, -.004, dT) * (dT < np.minimum(dG, dI) + .004)
    np.savez(f'{W}form_{save_as}.npz', V=world(V).astype(np.float32), Q=Q, mat=mat, fs=at(sm).astype(np.float32), td=tdv * S_, tn=tnv, plate=own, edge=np.clip(cdv * S_, 0, .2).astype(np.float32), top=np.zeros(len(V), np.float32), mus=mi.astype(np.int32), along=ms.astype(np.float32), c=world(mc).astype(np.float32), g=(mt @ AX.T).astype(np.float32), dI=dI, dF=dF, dB=dB, gum=dG, wall=dT, uvw=V.astype(np.float32), dark=np.maximum(R.step(.010, -.006, at(dark)), .97 * inner).astype(np.float32))
    pickle.dump(dict(tears=TT, eyes=eyes, h=h), open(f'{W}info_{save_as}.pkl', 'wb')); say('head saved', [int((mat == i).sum()) for i in range(3)])


if __name__ == '__main__': grow(float(sys.argv[1]) if len(sys.argv) > 1 else .006)

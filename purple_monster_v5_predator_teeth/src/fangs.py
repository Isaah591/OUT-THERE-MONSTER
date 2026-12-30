"""Teeth of an old predator. Two kinds: Fang (canines, front teeth, single-pointed side teeth) and Blade (tearing teeth with several points). Form first, as in a living animal; then age:
bared roots, tartar, enamel worn off at the neck and the edges, ground tips, old chips, hairline cracks.
How a tooth is laid on the jaw, the gum round it and the block it is built in are those of R3 (purple_monster_v5_study/mouth/src/forms.py, only read).
    python fangs.py SET ...       in a work folder with gum.npz and head_base.npz; writes shells_SET.npz and box_SET.npz for purple_monster_v5_teeth_grotesque/src/join.py. Tables: tables.py"""
import os, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path[:0] = [HERE, REPO + '/purple_monster_v5_study/mouth/src']
import numpy as np, forms as F
step, mix, smin, smax, noise, lin = F.step, F.mix, F.smin, F.smax, F.noise, F.lin
ang = lambda x: np.angle(np.exp(1j * x)); bell = lambda x, w: np.exp(-(x / w) ** 2)


class Old(F.Piece):
    """what every old tooth has in common. bare: root the gum has left standing (mm); wear: ground off the point (mm); chips, cracks: how many; tartar 0..1; tone: 0 ivory .. 1 dead tooth"""
    wob = .45; bury = .012; swell = 1.8; collar = 2.2; bare = 3.; wear = 1.5; chips = 2; cracks = 1; tartar = .5; tone = 0.; eaten = .5

    def aged(s, d, th, a, b, t, u, Q, size, ridge):
        """tartar round the neck, the enamel's lower edge and its bare patches, hairline cracks; size: thickness of the tooth here (m); ridge: 1 on its cutting edges"""
        ring = np.stack([np.cos(th) * .010, np.sin(th) * .010, t * 0], -1) + s.seed; e = s.bare / 1000; reach = (.0035 + .010 * s.eaten) * min(1., s.L / .045); lift = np.clip(.40 + .95 * noise(ring, .0095, 1) + .45 * noise(Q * (1, 1, .5), .0042, 4) + .22 * noise(Q, .0019, 2), 0, 1.6)
        low = t - e - .0008 - reach * lift; en = step(low, -.0004, .0007); rim = np.clip(np.maximum(ridge, step(u, .80, 1.)), 0, 1); en = en * (1 - step(rim * (.85 + .55 * s.eaten) + .75 * noise(Q * (1, 1, .6), .0060, 2) + .40 * noise(Q, .0024, 5), .95, 1.10))
        far = np.maximum(t - e - .0010, 0) + .55 * np.maximum(e - t - .003, 0); tar = step(.75 * noise(Q, .0062, 1) + .45 * noise(Q, .0027, 3) + 1.5 * s.tartar - far / .0085, .18, .55)
        m = min(1., .35 + s.R / .016); nick = ridge * step(u, .06, .25) * (.00060 * np.clip(noise(Q, .0030, 3) + .35 * noise(Q, .0015, 1) + .1, 0, 1) + .00130 * m * step(noise(Q * (1, 1, .8), .0050, 2) + .30 * noise(Q, .0020, 4), .16, .42)); d = d + nick; en = en * (1 - step(nick / (.0013 * m), .30, .62)); pit = step(noise(Q, .0036, 0) + .55 * noise(Q, .0130, 3) + .30 * (.45 - u) + .25 * (s.eaten - .6), .52, .78) * step(u, -.05, .10); d = d + .00055 * m * pit; d = d - .00034 * en - .00075 * tar * (.65 + .8 * np.clip(noise(Q, .0021, 5) + .3, 0, 1)); cr = np.zeros(len(a))
        for i, (th0, k0, k1) in enumerate(s.lines):
            w = ang(th - th0 - .55 * noise(np.stack([t, t * 0, t * 0], -1) + s.seed + i, .016, 2) - .22 * noise(np.stack([t, t * 0, t * 0], -1) + s.seed + i, .0045, 1)) * np.maximum(size, .002); cr = np.maximum(cr, bell(w, .00040 + .00022 * np.clip(noise(Q, .006, 3), -1, 1)) * step(u, k0, k0 + .10) * (1 - step(u, k1 - .06, k1 + .02)))
        cell = np.abs(noise(Q * (1, 1, .42), .0105, 5)); net = bell(cell, .030) * step(noise(Q, .012, 0) + .35 * (s.cracks - 2) + .30 * u, .18, .45) * en; cr = np.maximum(cr, .72 * net)          # fine crazing, in patches
        return d + .00050 * cr, en, tar, np.maximum(cr, .62 * pit)

    def root_(s, t, e, a, b):
        """share of the neck's thickness left at height t: a little less below the enamel, much less inside the jaw"""
        q = np.stack([a, b, t * 0], -1) + s.seed; return 1 - .07 * step(e - t + .0035 * noise(q, .010, 1), -.0020, .0045) - .42 * step(-t, .0005, .0110)

    def lay(s, *a, **k):
        s.swell = 1.7 + 190 * s.R; s.collar = 2.2 + 70 * s.R; F.Piece.lay(s, *a, **k); g = np.random.default_rng(s.seed + 77); s.lines = [(g.choice((-1.55, -1.0, -2.2, -.3, -2.9)) + g.uniform(-.35, .35), g.uniform(.05, .45), g.uniform(.65, 1.02)) for _ in range(s.cracks)]; s.gen = g; s.scoops = []; s.scoop(); return s


class Fang(Old):
    """w: width along the jaw at the neck (mm); flat: its depth as a share of that; p: how full it stays towards the point (1 a plain cone, less is fuller); keel: the two cutting ridges; groove: the
    shallow furrows on the outer face; spade: front teeth flatten into a small cutting edge; snap: (mm lost, side in degrees, steepness) an old break that left one side standing; facet: (side in degrees, mm) ground flat by the tooth that meets it"""
    def __init__(s, w, flat=.84, p=.80, keel=1., groove=1., spade=0., tilt=(0., 0.), snap=None, facet=None, **k):
        s.R = w / 2000; s.fl = flat; s.p, s.keel, s.groove, s.spade, s.tilt, s.snap, s.facet = p, keel, groove, spade, tilt, snap, facet; s.__dict__.update(k)

    def rad(s, u): return s.R * (1 - np.clip(u, 0, 1)) ** s.p * (1 + .07 * bell(u - .07, .10)) + .0005

    def scoop(s):          # old chips: shallow shells struck off the ridges and the point, seen on the outline from the front
        g = s.gen
        at = g.permutation(s.chips)
        for i in range(s.chips): u = .24 + .62 * (at[i] + g.uniform(.15, .85)) / s.chips; th = (0., np.pi)[(i + s.seed) % 2] + g.uniform(-.38, .22) * (1 if (i + s.seed) % 2 == 0 else -1); m = .45 + .55 * min(1, s.R / .012); rc = g.uniform(.0055, .0100) * m; dp = min(g.uniform(.0010, .0021) * m, .26 * s.rad(np.array([u]))[0]); r1 = s.rad(np.array([u]))[0] + rc - dp; s.scoops.append((np.cos(th) * r1, np.sin(th) * s.fl * r1, s.bare / 1000 + u * (s.L - s.bare / 1000), rc, g.uniform(.40, .75)))

    def __call__(s, P, marks=False):
        a, b, t = s.frame(P); k = np.clip(t / s.L, 0, 1); Q = np.stack([a, b, t], -1) + s.seed * .37; e = s.bare / 1000; u = np.clip((t - e) / (s.L - e), -1, 1); uc = np.clip(u, 0, 1); f = s.fl * (1 - .42 * s.spade * step(uc, .15, .95)); y = b / f; rad = np.sqrt(a * a + y * y) + 1e-9; th = np.arctan2(y, a)
        r = s.rad(uc); r = r * s.root_(t, e, a, b); r = r * (1 + s.spade * .20 * bell(uc - .55, .30))
        up = step(uc, .04, .22); r = r * (1 + s.keel * (.085 * bell(ang(th - 1.25), .26) + .070 * bell(ang(th - 2.95), .24) + .045 * bell(ang(th + .15), .22)) * up - s.groove * (.060 * bell(ang(th + 1.25), .17) + .040 * bell(ang(th + 2.0), .14)) * up * (1 - step(uc, .50, .80)))
        r = r * (1 + .045 * noise(Q * (1, 1, .45), .015, 1) + .016 * noise(Q * (1, 1, .5), .0055, 3)); d = rad - r; ridge = np.clip(bell(ang(th - .1), .33) + bell(ang(th - 3.0), .33), 0, 1); d, en, tar, cr = s.aged(d, th, a, b, t, u, Q, r, ridge); worn = np.zeros(len(P)); br = np.zeros(len(P))
        end = t - (s.L - s.wear / 1000) + s.tilt[0] * a + s.tilt[1] * b + .0005 * noise(Q, .0036, 2); d1 = smax(d, end, .0011); worn = np.maximum(worn, step(end, -.0009, -.0001)); d = d1
        if s.facet: w = np.radians(s.facet[0]); c = np.cos(w) * a + np.sin(w) * y; rr = s.rad(np.array([.45]))[0]; q = c - (rr - s.facet[1] / 1000 + (.45 - uc) * s.R * .55) + .0003 * noise(Q, .006, 2); worn = np.maximum(worn, .85 * step(q, -.0006, .0001) * step(q - d, -.0004, .0002)); d = smax(d, q * .9, .0005)
        if s.snap: h, w, m = s.snap; w = np.radians(w); q = (t - (s.L - h / 1000) + m * (np.cos(w) * a + np.sin(w) * b) + .0022 * noise(Q, .0065, 2) + .0011 * noise(Q, .0026, 1) + .0005 * noise(Q, .0014, 3)) / np.sqrt(1 + m * m); core = bell(rad / np.maximum(r, .001), .34); q = q + .0022 * core; br = np.maximum(br, step(q, -.0010, -.0001) * step(q - d, -.0005, .0002)); cr = np.maximum(cr, br * step(core, .35, .75)); d = smax(d, q, .00030)
        for cx, cy, ct, rc, lg in s.scoops: q = -(np.sqrt((a - cx) ** 2 + ((b - cy) * .75) ** 2 + ((t - ct) * lg) ** 2) - rc - .0009 * noise(Q, .0050, 2) - .0005 * noise(Q, .0021, 4)); br = np.maximum(br, step(q - d, -.0004, .0001) * step(q, -.0009, -.0001)); d = smax(d, q, .00035)
        d = np.maximum(d, -t - s.bury); mk = np.stack([cr if s.snap else cr * (1 - br), br, worn, np.clip(u, -1, 1), en * (1 - br), tar * (1 - br)]); return (d * .82, mk, a, b, t, k, Q) if marks else d * .82


class Blade(Old):
    """a tearing tooth. w: length along the jaw (mm); thick: across it; points: (place -1..1, height share, breadth) of its cusps, the first is the tallest; swept: how far the points lean towards the throat end (+) of the jaw"""
    def __init__(s, w, thick, points, swept=0., valley=.40, **k): s.R = w / 2000; s.B = thick / 2000; s.points = points; s.fl = min(1., thick / w * 1.25); s.swept, s.valley = swept, valley; s.__dict__.update(k)

    def lay(s, *a, **k):
        x = np.linspace(-1, 1, 61); top = np.full(61, 0.)
        for c, h, w in s.points: top = np.maximum(top, h * (1 - np.clip(np.abs(x - c) / w, 0, 1) ** 1.45) ** .95)
        top = np.maximum(top, s.valley * np.sqrt(np.clip(1 - np.abs(x) ** 3.2, 0, 1))); s.top = (x, top); return Old.lay(s, *a, **k)

    def outline(s):
        e = s.bare / 1000; H = s.L - e; x, top = s.top; ax = x * s.R + s.swept * s.R * top; return np.r_[[(-s.R * .80, -.022)], [(-s.R * .84, e - .0010)], np.c_[ax, e + top * H], [(s.R * .84, e - .0010)], [(s.R * .80, -.022)]]

    def scoop(s):
        s.poly = s.outline(); g = s.gen; q = s.poly[2:-2]; w = (q[:, 1] > s.bare / 1000 + .58 * (s.L - s.bare / 1000)).astype(float)
        for _ in range(s.chips): i = g.choice(len(q), p=w / w.sum()); rc = g.uniform(.0042, .0075); dp = g.uniform(.0007, .0014); i0, i1 = max(i - 1, 0), min(i + 1, len(q) - 1); m = q[i1] - q[i0]; m = np.array((-m[1], m[0])) / (np.linalg.norm(m) + 1e-9); m = m * np.sign(m[1] + 1e-9); c = q[i] + m * (rc - dp); s.scoops.append((c[0], g.choice((-1, 1)) * s.B * .35, c[1], rc))

    def __call__(s, P, marks=False):
        a, b, t = s.frame(P); k = np.clip(t / s.L, 0, 1); Q = np.stack([a, b, t], -1) + s.seed * .37; e = s.bare / 1000; H = s.L - e; u = np.clip((t - e) / H, -1, 1); uc = np.clip(u, 0, 1)
        x_, y_ = a + .0006 * noise(Q * (1, .3, 1), .0085, 1) + .00022 * noise(Q, .0032, 2), t + .0006 * noise(Q * (1, .3, 1), .0080, 3) + .00030 * noise(Q, .0028, 4); o = polygon(x_, y_, s.poly) + .0004; ins = np.maximum(-o, 0); y = b / (s.B / s.R); th = np.arctan2(y, a)
        full = s.B * (1 - .50 * step(uc, .05, 1.0)) * (1 + .10 * bell(u - .08, .12)) * s.root_(t, e, a, b) * (1 + .07 * noise(Q, .011, 1)); hb = smin(full, .00055 + .56 * ins, .0022); d = smax(np.abs(b) - hb, o, .0009); w = step(e - t, -.0005, .0040); d = d * (1 - w) + w * smax(d, (np.sqrt((a / s.R) ** 2 + (b / s.B) ** 2) - s.root_(t, e, a, b)) * s.B, .0015); d, en, tar, cr = s.aged(d, th, a, b, t, u, Q, np.full(len(a), s.R * .8), step(ins, .0022, .0006)); br = np.zeros(len(P))
        tipw = np.interp(a - s.swept * s.R * uc, s.top[0] * s.R, s.top[1]) * H; end = t - (s.L - s.wear / 1000) + .0005 * noise(Q, .0040, 2) + .12 * a; worn = np.maximum(step(end, -.0009, -.0001), .75 * step(ins, .0016, .0004) * step(uc, .15, .45) * step(noise(Q, .009, 0), -.25, .25)); d = smax(d, end, .0009)
        for cx, cy, ct, rc in s.scoops: q = -(np.sqrt((a - cx) ** 2 + ((b - cy) * .8) ** 2 + (t - ct) ** 2) - rc - .0006 * noise(Q, .0042, 2)); br = np.maximum(br, step(q - d, -.0004, .0001) * step(q, -.0009, -.0001)); d = smax(d, q, .00035)
        d = np.maximum(d, -t - s.bury); mk = np.stack([cr * (1 - br), br, worn, np.clip(u, -1, 1), en * (1 - br), tar * (1 - br)]); return (d * .80, mk, a, b, t, k, Q) if marks else d * .80


def polygon(x, y, P):
    """signed distance from an outline, negative inside"""
    d = np.full(len(x), 1e9); s = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        ex, ey = x1 - x0, y1 - y0; wx, wy = x - x0, y - y0; h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-18), 0, 1); d = np.minimum(d, (wx - ex * h) ** 2 + (wy - ey * h) ** 2)
        m = (y0 > y) != (y1 > y); s ^= m & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-18) + x0)
    return np.sqrt(d) * np.where(s, -1, 1)


# ---- colours: aged ivory, yellow towards the root, brown at the gum; dark enough for a torch at five metres
GRIME, IVORY, YELLOW, AMBER, DENT, ROOTC, TART, DARK, PALE = lin((73, 61, 36)), lin((130, 118, 90)), lin((112, 93, 58)), lin((82, 60, 35)), lin((84, 61, 38)), lin((70, 50, 31)), lin((40, 29, 18)), lin((17, 11, 9)), lin((128, 112, 82)); GUMC = F.GUMC
def paint(q, P, mk, a, b, t, k, Q, gd, cav):
    n1, n2, n3, n4 = noise(Q * (1, 1, .45), .0060, 1), noise(Q, .015, 2), noise(Q * (1, 1, .16), .0036, 4), noise(Q, .0070, 3); T = lambda c: np.tile(c, (len(P), 1)); cr, br, worn, u, en, tar = mk; n5 = noise(Q * (1, 1, .22), .0021, 0); n6 = noise(Q, .0026, 5)
    c = mix(T(IVORY), YELLOW, np.clip(.36 + .60 * n2 + .35 * n1 + .60 * (.50 - u), 0, .95)); low = 1 - step(u + .20 * n1 + .14 * n2 + .12 * n3, .10, .98); c = mix(c, AMBER, .92 * low); c = mix(c, AMBER * .42, .85 * np.clip(low * 1.8 - .80, 0, 1)); c = mix(c, GRIME, .62 * step(n2 + .55 * n4 + .30 * n6 + .40 * (.70 - u), -.05, .55))
    c = mix(c, AMBER * .72, .78 * step(n3 + .35 * n5 + .35 * n2 + .35 * (.7 - u), .02, .50)); c = mix(c, TART * 1.4, .60 * step(n5 + .5 * n3 + .50 * (.45 - u), .28, .66)); c = mix(c, AMBER * .8, .35 * step(n4 + .5 * n2, .20, .65)); c = mix(c, TART * 1.2, .55 * step(n6 + .35 * n4, .50, .72)); c = mix(c, lin((62, 53, 42)), np.clip(q.tone * (.9 + .5 * n2), 0, .92))
    root = mix(T(ROOTC), AMBER * .50, np.clip(.45 + .7 * n1 + .5 * n4, 0, 1)); root = mix(root, DENT * .95, .75 * step(u, .10, .40)); root = mix(root, TART, .45 * step(n5 + .4 * n1, .15, .55)); c = mix(root, c, en)
    c = mix(c, DENT * (1.02 + .25 * n4)[:, None], .72 * worn); c = mix(c, DENT * .42, .60 * worn * step(n1 + .5 * n4, .05, .45)); c = mix(c, mix(T(PALE * .74), DENT * .9, np.clip(.50 + .8 * n1, 0, 1)), .85 * br); c = mix(c, TART * (1 + .5 * n4)[:, None], .90 * tar); c = mix(c, DARK, np.clip(.88 * cr * (.80 + .5 * n1), 0, .92))
    neck = 1 - step(gd + .0036 * n2 + .0018 * n1, .0006, .0075); film = 1 - step(gd + .0030 * n2 + .0020 * n1, .0002, .0038); c = mix(c, DARK * 1.3, .72 * neck); c = c * .47 * (1 + .10 * noise(Q, .0030, 3) + .10 * n2)[:, None]; c = c * (1 - .55 * np.clip(cav, 0, 1) + .18 * np.clip(-cav, 0, 1))[:, None]; c = mix(c, GUMC * (.80 + .3 * n4)[:, None], .88 * film)
    return c, np.clip(.74 - .28 * en * (1 - tar) * (1 - worn) + .10 * neck + .05 * n2, .42, .95), np.clip((.10 + .26 * en * (1 - tar)) * (1 - .8 * neck), .02, 1)


F.paint = paint
if __name__ == '__main__':
    import fangs, tables
    for n in sys.argv[1:]: t, h = tables.ALL[n](); F.build(t, n, h)

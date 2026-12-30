"""Teeth that belong to no animal. Every tooth is cut from its own hand-drawn outline, so no two share a shape: split ends, notches, hammer heads, broken plates, hollow shells.
The way a tooth is laid on the jaw, the gum that swells round it and the block it is built in are those of R3 (purple_monster_v5_study/mouth/src/forms.py, only read).
    python shapes.py SET ...       in a work folder with gum.npz and head_base.npz; writes shells_SET.npz and box_SET.npz for purple_monster_v5_teeth_grotesque/src/join.py. Tables: sets4.py"""
import os, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..')); sys.path[:0] = [HERE, REPO + '/purple_monster_v5_study/mouth/src']
import numpy as np, forms as F
step, mix, smin, smax, noise, lin = F.step, F.mix, F.smin, F.smax, F.noise, F.lin


def polygon(x, y, P):
    """signed distance from an outline, negative inside"""
    d = np.full(len(x), 1e9); s = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        ex, ey = x1 - x0, y1 - y0; wx, wy = x - x0, y - y0; h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-18), 0, 1); d = np.minimum(d, (wx - ex * h) ** 2 + (wy - ey * h) ** 2)
        m = (y0 > y) != (y1 > y); s ^= m & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-18) + x0)
    return np.sqrt(d) * np.where(s, -1, 1)


def crack(s, a, b, t, Q):
    """splits that wander up the face, widest at the broken end"""
    m = np.zeros(len(a)); k = np.clip(t / s.L, 0, 1)
    for i in range(s.cracks): x0 = s.R * (-.65 + 1.3 * ((s.seed * .37 + i * .61) % 1)); w = a - x0 - .0030 * noise(np.stack([t, t * 0, t * 0], -1) + s.seed + i, .014, 2) - .0008 * noise(np.stack([t, t * 0, t * 0], -1) + s.seed + i, .004, 1); lo = .10 + .45 * ((s.seed * .53 + i * .27) % 1); m = np.maximum(m, np.exp(-(w / (.00045 + .00055 * k)) ** 2) * step(k, lo, lo + .15))
    return m


class Cut(F.Piece):
    """outline: points (across, up) in mm, from the left foot over the top to the right foot; thick: at the foot, thin: near the top (mm); twist: degrees the tooth winds about itself on its way up;
    bow: how much the face is hollowed (mm at the edge); chips: bites out of the edges; cracks; dead: 0 bone .. 1 rotten; furrows: depth of the grooves along it"""
    wob = 1.1; bury = .012; coat = .22
    def __init__(s, outline, thick=9., thin=4., twist=0., bow=0., chips=2, cracks=1, dead=0., furrows=1., round_=1., **k):
        o = np.array(outline, float) / 1000; s.R = np.abs(o[:, 0]).max(); l, r = o[0, 0], o[-1, 0]; s.poly = np.r_[[(l * .80, -.020)], [(l * .92, -.003)], o, [(r * .92, -.003)], [(r * .80, -.020)]]; s.top = o[:, 1].max(); s.thick, s.thin, s.twist, s.bow = thick / 1000, thin / 1000, np.radians(twist), bow / 1000
        s.chips, s.cracks, s.tone, s.furrows, s.round_ = chips, cracks, dead, furrows, round_ / 1000; s.fl = min(1., thick / 2000 / s.R * 1.35); s.__dict__.update(k)

    def path(s, *p): return p

    def lay(s, *a, **k):
        F.Piece.lay(s, *a, **k); g = np.random.default_rng(s.seed + 900); s.coat = s.__dict__.get('coat', .26 - .38 * s.tone + g.uniform(-.14, .10)); s.S = s.top / s.L; q = s.poly[1:-1]; e = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1)[:-1]; hi = np.minimum(q[:-1, 1], q[1:, 1]) > .30 * s.top; w = e * hi; s.bites = []
        for _ in range(s.chips):          # a shallow scallop off an edge, like a flake struck off: the ball that takes it lies mostly outside
            i = g.choice(len(w), p=w / w.sum()); u = g.uniform(.15, .85); p = q[i] * (1 - u) + q[i + 1] * u; e_ = q[i + 1] - q[i]; m = np.array((-e_[1], e_[0])) / (np.linalg.norm(e_) + 1e-9); rc, dp = g.uniform(.0035, .0080), g.uniform(.0012, .0034); s.bites.append((*(p + m * (rc - dp)), g.choice((-1, 1)) * s.thin * g.uniform(.2, .9), rc))
        return s

    def shell(s, a, b, t, k, y, Q):
        """where the hard outer shell of the tooth is still on: never at the gum, flaked off in plates with stepped edges, gone along the broken end; 1 on, 0 the darker inner bone"""
        n = noise(Q * (1, 1, .55), .0115, 3) + .38 * noise(Q, .0046, 1) + .16 * noise(Q, .0024, 4); return step(n + s.coat - 1.5 * (1 - step(k, .10, .34)) - .75 * step(y / s.top, .80, 1.0), -.05, .06)

    def __call__(s, P, marks=False):
        a, b, t = s.frame(P); y = t * s.S; k = np.clip(t / s.L, 0, 1); w = s.twist * k * k; ca, sa = np.cos(w), np.sin(w); a, b = a * ca + b * sa, b * ca - a * sa; Q = np.stack([a, b, t], -1) + s.seed * .37; b = b - s.bow * (a / s.R) ** 2 * step(k, -.1, .4)
        x_, y_ = a + .0009 * noise(Q * (1, .3, 1), .0100, 1) + .00018 * noise(Q, .0036, 2), y + .0009 * noise(Q * (1, .3, 1), .0090, 3) + .00025 * noise(Q, .0032, 4); o = polygon(x_, y_, s.poly) + s.round_ * .3; ins = np.maximum(-o, 0)
        hb = .5 * (s.thick + (s.thin - s.thick) * step(k, .02, .95)); hb = hb * (.42 + .58 * np.sqrt(np.clip(1 - (1 - np.minimum(ins / (hb * 1.3 + 1e-6), 1)) ** 2, 0, 1))); col = np.stack([a, b * .3, t * .22], -1) + s.seed; fur = noise(col, .0078, 5) * step(noise(Q, .016, 4), -.35, .30); fine = noise(Q * (1, 1, .5), .0036, 2)
        hb = hb * (1 + .12 * noise(Q, .011, 2) + s.furrows * (.055 * fur + .03 * fine)) + .0011 * np.exp(-((t - .0065 - .0025 * noise(Q * (1, 1, 0), .008, 3)) / .0035) ** 2)          # a swollen collar over the gum
        d = smax(o, np.abs(b) - hb, .0006 * s.round_ / .001); cr = crack(s, a, b, t, Q); d = d + .0013 * cr; br = np.zeros(len(P)); pit = step(noise(Q, .0048, 1), .50, .72) * step(noise(Q, .020, 0), .0, .4); d = d + .0009 * pit; en = s.shell(a, b, t, k, y, Q); d = d - .00085 * en + .00022 * noise(Q, .0030, 5) * (1 - en)
        for i, (cx, cy, cb, rc) in enumerate(s.bites): q = -(np.sqrt((a - cx) ** 2 + (y - cy) ** 2 + ((b - cb) * .8) ** 2) - rc - .0006 * noise(Q, .0050, 2)); br = np.maximum(br, step(-np.abs(q - np.maximum(d, q)), -.0009, -.0001) * (q > d - .0002)); d = smax(d, q, .0003)
        end = step(-o, .0024, .0004) * step(k, .45, .9); d = np.maximum(d, -t - s.bury); mk = np.zeros((5, len(P))); mk[0] = cr; mk[1] = np.maximum(br, .55 * end); mk[4] = en * (1 - np.clip(1.6 * br, 0, 1)); mk[2] = np.maximum(np.clip(-1.3 * fur, 0, 1) * .28, pit); mk[3] = np.clip(y / s.top, 0, 1); return (d * .78, mk, a, b, t, k, Q) if marks else d * .78


# ---- colours: old bone, stained from the root up; dark enough for a torch at five metres
BONE, OLD, STAIN, ROOT, ROT, RAW = lin((112, 105, 89)), lin((80, 68, 49)), lin((44, 31, 22)), lin((28, 17, 15)), lin((9, 6, 6)), lin((126, 119, 103)); GUMC = F.GUMC
SHELL, AGED, INNER = lin((122, 114, 93)), lin((90, 73, 46)), lin((66, 45, 31))
def paint(q, P, mk, a, b, t, k, Q, gd, cav):
    n1, n2, n3, n4 = noise(Q * (1, 1, .35), .0055, 1), noise(Q, .015, 2), noise(Q * (1, 1, .10), .0030, 4), noise(Q, .0070, 3); T = lambda c: np.tile(c, (len(P), 1)); u = mk[3]
    en = mk[4]; inner = mix(T(INNER), STAIN, np.clip(.45 + .7 * n1 + .3 * n3, 0, 1)); inner = mix(inner, OLD, .55 * np.clip(mk[1] + .5 * step(n4, .2, .5), 0, 1) * step(u, .25, .7)); inner = mix(inner, ROT * 1.4, .75 * mk[2])
    c = mix(T(SHELL), AGED, np.clip(.36 + .60 * n2 + .40 * n1 + .5 * (.55 - u), 0, .95)); c = mix(c, STAIN, .60 * step(n4 + .35 * n2, .22, .55)); c = mix(c, lin((36, 31, 29)), np.clip(q.tone * (.9 + .5 * n2), 0, .95)); c = mix(c, ROT * 1.6, .80 * mk[2]); hair = step(-np.abs(noise(Q * (1, 1, .55), .0085, 0)), -.040, -.008) * step(noise(Q, .012, 5), .0, .4); c = mix(c, ROT * 2, .50 * hair)
    c = mix(inner, c, en); run = 1 - step(u + .34 * n1 + .20 * n3 + .18 * n2, .10, .62); c = mix(c, STAIN * .8, .75 * run); c = mix(c, ROOT, .92 * np.clip(run * 1.8 - .7, 0, 1)); streak = step(noise(Q * (1, 1, .22), .0085, 0) + .45 * (.4 - u) + .25 * n2, .22, .55); c = mix(c, ROT * 1.6, .60 * streak * (1 - .5 * en))
    c = mix(c, RAW * (1 - .5 * q.tone), .50 * mk[1] * step(u, .25, .6) * (1 - en) * (1 - .6 * streak)); c = mix(c, ROT, np.clip(.97 * mk[0], 0, .97))
    neck = 1 - step(gd + .0045 * n2 + .0022 * n1, .0008, .0105); film = 1 - step(gd + .0034 * n2 + .0022 * n1, .0003, .0045); c = mix(c, ROOT * .5, .80 * neck); c = c * .50 * (1 + .18 * noise(Q, .0030, 3) + .14 * n2)[:, None]; c = c * (1 - .60 * np.clip(cav, 0, 1) + .26 * np.clip(-cav, 0, 1))[:, None]; c = mix(c, GUMC * (.80 + .3 * n4)[:, None], .88 * film)
    return c, np.clip(.78 - .28 * en + .10 * neck + .06 * n2 + .05 * mk[1], .42, .95), np.clip((.10 + .24 * en) * (1 - .8 * neck), .02, 1)


F.paint = paint
if __name__ == '__main__':
    import shapes, sets4
    for n in sys.argv[1:]: t, h = sets4.ALL[n](); F.build(t, n, h)

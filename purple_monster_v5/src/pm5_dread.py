"""Purple Monster V5, scariness pass: the polished Design 1 with a new face, skull and mouth. Body, hide and hooked pincers come from pm5_polish.py.

    python pm5_dread.py OUT.npz VOXEL [head]          head = only the head, for a quick look
What changes in the sculpt:
  skull   gaunt instead of round: pinched temples, a brow over each socket, cheekbones over hollow cheeks, a crown that rises off-centre and is caved in on one side
  eyes    the same three places; each socket lies in a sunken orbit, has its own torn outline and widens behind the rim, so that no light reaches the back
  mouth   a slack jaw on stretched, torn cheeks, a gullet that runs back into the neck, and worn, crooked teeth of different length with gaps between them
Posture and colour follow in pm5_dread_finish.py.
"""
import hashlib, os, sys, time
import numpy as np
from scipy import ndimage
from scipy.interpolate import CubicSpline
from multiprocessing import Pool
import pm5_shape as S
import pm5_build as B
import pm5_hands as T
import pm5_polish as Q
from pm5_shape import step, smin
from pm5_build import smax, G
from pm5_noise import noise
WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', 'work'); HEAD = np.array([(-.27, -.47, 1.80), (.29, .06, 2.50)])
#        height, right, left, back, front
SKULL = [(2.418, -.024, .100, -.070, -.170), (2.398, -.074, .128, -.040, -.222), (2.362, -.116, .150, -.008, -.292), (2.320, -.136, .158, .034, -.350), (2.276, -.144, .163, .045, -.380), (2.218, -.166, .188, .045, -.388), (2.160, -.160, .188, .030, -.382), (2.116, -.136, .174, -.030, -.378),
         (2.070, -.098, .138, -.090, -.374), (2.030, -.078, .114, -.150, -.364)]
#        the lower face: a slack bag of hide over a narrow jaw, hanging a little to its left
MUZZLE = [(2.075, -.090, .134, -.10, -.366), (2.030, -.082, .124, -.11, -.352), (1.985, -.066, .110, -.13, -.336), (1.940, -.044, .096, -.15, -.322), (1.900, -.016, .080, -.18, -.312), (1.868, .010, .062, -.21, -.300)]
BONES = [[(-.040, -.322, 2.268, .008), (-.004, -.366, 2.290, .017), (.042, -.396, 2.299, .021), (.084, -.356, 2.288, .017), (.116, -.302, 2.264, .008)],                                      # brow over the upper socket
         [(-.008, -.388, 2.196, .012), (-.048, -.380, 2.212, .018), (-.094, -.342, 2.200, .018), (-.128, -.270, 2.178, .014)], [(.090, -.380, 2.198, .011), (.124, -.354, 2.211, .016), (.152, -.308, 2.198, .016), (.164, -.240, 2.178, .013)],      # brows over the two lower ones
         [(-.132, -.220, 2.126, .015), (-.102, -.300, 2.108, .015), (-.074, -.336, 2.100, .009)], [(.160, -.210, 2.126, .015), (.146, -.296, 2.106, .015), (.118, -.334, 2.098, .009)],
         [(.064, -.330, 2.335, .012), (.086, -.265, 2.380, .018), (.092, -.170, 2.398, .024), (.078, -.070, 2.376, .024), (.054, .010, 2.318, .020)],
         [(.030, -.060, 2.270, .080), (.022, .020, 2.205, .092), (.012, .080, 2.110, .095)]]              # cheekbones, and a ridge that runs back over the skull off-centre; last the nape, which carries the skull's back into the hunch
#        hollows: place, half size, how soft
HOLLOWS = [((-.168, -.230, 2.262), (.040, .090, .040), .030), ((.196, -.215, 2.262), (.036, .085, .040), .030), ((-.140, -.262, 2.040), (.046, .070, .046), .026), ((.176, -.262, 2.040), (.042, .070, .046), .026), ((-.150, -.225, 2.418), (.080, .120, .070), .034),
           ((.020, -.318, 2.392), (.150, .062, .042), .022), ((-.178, -.090, 2.330), (.040, .085, .055), .026), ((.198, -.075, 2.315), (.038, .080, .060), .026), ((.030, .048, 2.335), (.110, .045, .060), .028)]
#        the sockets: place, half width and height, direction (degrees), outline (from its left round over the top, 12 steps), tongues of torn hide that hang in from the edge: angle, length, width
EYES = [((.041, 2.236), (.0360, .0480), 0, (1.00, .96, 1.02, 1.12, 1.06, .92, .94, .98, 1.02, 1.10, 1.16, 1.02), ((1.05, .30, .13), (1.80, .42, .16), (2.45, .22, .11))),
        ((-.043, 2.160), (.0350, .0410), -36, (.92, 1.00, 1.04, .98, .96, 1.06, 1.16, 1.26, 1.24, 1.08, .92, .88), ((1.15, .24, .12), (2.10, .40, .15), (5.10, .20, .12))),
        ((.121, 2.162), (.0350, .0440), 30, (.94, .96, .98, .96, 1.02, .98, .90, .92, 1.08, 1.34, 1.30, 1.08), ((.95, .36, .14), (1.75, .28, .12), (3.60, .18, .12)))]
CRACK = [(.044, 2.275, .0085), (.036, 2.304, .0070), (.054, 2.334, .0062), (.046, 2.366, .0050), (.068, 2.400, .0030)]                 # split in the skull that runs up from the upper socket
#        teeth: root x, z, length, width, lean to its left, set back
UP = [(-.045, 2.040, .024, .0180, -.006, .008), (-.027, 2.060, .046, .0190, .008, .0), (-.006, 2.070, .021, .0240, -.004, .003), (.016, 2.076, .058, .0205, -.009, .0), (.035, 2.077, .012, .0190, .0, .006), (.054, 2.071, .036, .0235, .006, .003), (.074, 2.058, .050, .0180, .011, .001), (.090, 2.038, .018, .0170, -.004, .006)]
LO_ = [(-.021, 1.932, .032, .0175, -.008, .010), (-.002, 1.910, .017, .0225, .003, .004), (.018, 1.898, .046, .0195, -.008, .0), (.039, 1.894, .013, .0225, .002, .004), (.057, 1.902, .042, .0180, .009, .0), (.074, 1.931, .024, .0165, .004, .010)]
ARC = lambda x: 4.6 * (x - .024) ** 2


class Tooth:
    """a worn tooth: thick crown over a narrower exposed root, uneven all round, the end broken off at a slant"""
    def __init__(s, root, tip, r, seed):
        s.a, s.b, s.r, s.k = np.array(root, float), np.array(tip, float), r, seed; s.l = np.linalg.norm(s.b - s.a); s.u = (s.b - s.a) / s.l; s.lo, s.hi = np.minimum(s.a, s.b) - 1.6 * r, np.maximum(s.a, s.b) + 1.6 * r; g = np.random.default_rng(seed); s.cut = g.uniform(-.45, .45, 2); s.bow = g.uniform(-.10, .10); s.flat = g.uniform(.66, .86); s.wide = g.uniform(.35, .75)

    def __call__(s, P):
        q = P - s.a; t = q @ s.u; e = q - t[:, None] * s.u; k = np.clip(t / s.l, 0, 1); x, y = e[:, 0] - s.bow * s.l * np.sin(np.pi * k), e[:, 1] / s.flat; r = s.r * (.80 + .30 * np.exp(-((k - s.wide * .6) / .28) ** 2) - .20 * step(k, .45, 1.05)) * (1 + .22 * noise(P * (1, 1, .45) + s.k, .012, 1) + .10 * noise(P * (1, 1, .25) + s.k, .005, 3))
        return smax(np.sqrt(x * x + y * y) - r, np.maximum(t - s.l + s.cut[0] * x + s.cut[1] * e[:, 1] + .0035 * noise(P + s.k, .007, 2), -t - .012), .0025) * .85


def teeth():
    out = []
    for rows, up, y0 in ((UP, -1, -.346), (LO_, 1, -.298)):
        for i, (x, z, l, w, lean, back) in enumerate(rows): y = y0 + back + ARC(x); out.append(Tooth((x, y, z), (x + lean, y + .10 * l, z + up * l), w / 2, 7 * i + (3 if up > 0 else 0)))
    return out


ell = lambda P, c, r: (np.linalg.norm((P - c) / r, axis=1) - 1) * min(r)


def anatomy():
    """the head on the body's grid: skull, bones, hollows, orbits, and the bag of the lower face"""
    c = os.path.join(WORK, 'dread_base_' + hashlib.md5(repr(SKULL).encode()).hexdigest()[:8] + '.npz'); S._G.clear(); S.SKULL = SKULL
    if os.path.exists(c): S._G.update(np.load(c).items())
    else: S._make(); np.savez(c, **S._G)
    D, part = S._G['D'].copy(), S._G['part'].copy(); lo, hi = [np.round((q - S.LO) / S.STEP).astype(int) for q in HEAD]; b = tuple(slice(i, min(j, k)) for i, j, k in zip(lo, hi, D.shape)); q = D[b]; ax = [S.LO[k] + S.STEP * np.arange(b[k].start, b[k].stop) for k in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); d = q.ravel().astype(float); old = d.copy(); pt = part[b].ravel()
    for t in BONES: d = smin(d, S.Tube(t)(P), .030)
    for c, r, k in HOLLOWS: d = smax(d, -ell(P, np.array(c), r), k)
    G['muzzle'] = S.Stack(MUZZLE, 2.3, (.016, .03)); d = smin(d, G['muzzle'](P), .022); D[b] = d.reshape(q.shape); S._G['D'] = D.astype(np.float32); G['rim'] = brim()
    for (c, r, yaw, *_), y0 in zip(EYES, G['rim']):                              # the sunken orbit round each socket, deeper towards its lower outer corner
        t = np.radians(yaw); w = np.array([np.sin(t), -np.cos(t), 0]); s = np.sign(yaw); d = smax(d, -ell(P, np.array([c[0], y0, c[1]]) + w * .020 + np.array([.010 * s, 0, -.010]), (1.62 * r[0], .046, 1.55 * r[1])), .016)
    near = (d < .03) & (S.Tube([(.02, -.2, 2.35, .24), (.03, -.24, 1.95, .16)])(P) < 0) & ((np.abs(d - old) > 1e-4) | (pt == 5)) & (P[:, 2] > 1.85); pt = np.where(near, 5, pt); part[b] = pt.reshape(q.shape); D[b] = d.reshape(q.shape); S._G.update(D=D.astype(np.float32), part=part, soft=ndimage.gaussian_filter(D, 3.0)); G['rim'] = brim()


def brim():
    out = []
    for c, r, *_ in EYES: y = np.linspace(-.46, -.15, 300); P = np.c_[np.full(300, c[0]), y, np.full(300, c[1])]; out.append(float(y[np.argmax(S.look(P) < 0)]))
    return out


def sockets(P):
    """like cavities() of the body, but every socket has its own torn outline, undercut behind the rim"""
    d, sink, ring, pleat = np.full(len(P), .2), np.full(len(P), -.1), np.full(len(P), 9.), np.zeros(len(P))
    for (c, r, yaw, out, tongues), y0 in zip(EYES, G['rim']):
        i = np.flatnonzero((np.abs(P - (c[0], y0 + .06, c[1])) < (.17, .18, .13)).all(1))
        if not len(i): continue
        t = np.radians(yaw); w = np.array([np.sin(t), -np.cos(t), .06]); w /= np.linalg.norm(w); u = np.array([np.cos(t), np.sin(t), 0]); v = np.cross(w, u) * -1; q = P[i] - (c[0], y0, c[1]); h, a, b = q @ w, q @ u, q @ v; an = np.arctan2(b / r[1], a / r[0]) % (2 * np.pi); k = CubicSpline(np.linspace(0, 2 * np.pi, 13), out + out[:1], bc_type='periodic')(an)
        ring_ = np.c_[np.cos(an), np.sin(an), 0 * an + yaw] * .05; k = k * (1 + .07 * noise(ring_, .030, 3) + .055 * noise(ring_, .013, 1)); cut = np.zeros(len(i))
        for m, l, s in tongues: e = (an - m + np.pi) % (2 * np.pi) - np.pi; cut = np.maximum(cut, l * np.exp(-np.abs(e / s) ** 1.5))
        k = k * (1 - cut * (1 - step(-h, .008, .022))) * (1 + .34 * step(-h, .006, .045) - .80 * step(-h, .100, .160)); g = np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2); e = (g / k - 1) * r[0]; d[i] = np.minimum(d[i], np.maximum(e, -h - .160)); sink[i] = np.where((g < k * 1.25) & (h < .02), np.maximum(sink[i], -h), sink[i]); e = np.where(np.abs(h) < .10, g / np.clip(k, .6, 2), 9.); pl = noise(ring_ * .8, .0105, 5) * step(-np.abs(e - 1.35), -.75, -.10); pleat[i] = np.where(e < ring[i], (np.exp(-np.abs(pl) / .16) - .55) * np.exp(-((e - 1.25) / .42) ** 2), pleat[i]); ring[i] = np.minimum(ring[i], e)
    return d, sink, ring, pleat          # pleat: folds of hide drawn towards the nearest socket


def crack(P, D):
    """distance to the split in the forehead"""
    o = np.full(len(P), .05); i = np.flatnonzero((np.abs(P[:, 0] - .05) < .05) & (P[:, 2] > 2.25) & (P[:, 1] < -.15) & (np.abs(D) < .04))
    if len(i):
        z = np.clip(P[i, 2], CRACK[0][1], CRACK[-1][1]); c = np.array(CRACK); x = np.interp(z, c[:, 1], c[:, 0]) + .006 * noise(P[i] * (0, 0, 1), .020, 2); w = np.interp(z, c[:, 1], c[:, 2]) * (1 + .5 * noise(P[i] * (0, 0, 1), .014, 1)); o[i] = np.maximum(np.maximum(np.abs(P[i, 0] - x) - w, np.abs(P[i, 2] - z) - .002), -(D[i] + .020))
    return o


#        the jaw bone and the dried cords it hangs on, half buried in the cheeks
JAW = [[(-.094, -.118, 2.046, .018), (-.084, -.172, 1.966, .013), (-.052, -.236, 1.902, .011), (-.008, -.272, 1.872, .010)], [(.132, -.104, 2.050, .018), (.124, -.140, 1.996, .014), (.104, -.206, 1.922, .011), (.066, -.262, 1.876, .010)],
       [(-.088, -.165, 2.066, .017), (-.072, -.212, 1.995, .012), (-.044, -.258, 1.930, .012), (-.004, -.288, 1.888, .014), (.036, -.300, 1.872, .016), (.070, -.280, 1.894, .013), (.098, -.232, 1.955, .012), (.118, -.180, 2.030, .013), (.128, -.150, 2.074, .017)],
       [(-.080, -.288, 2.062, .011), (-.066, -.272, 2.000, .0055), (-.040, -.276, 1.930, .009)], [(.112, -.292, 2.060, .011), (.104, -.268, 1.990, .0060), (.076, -.282, 1.915, .009)], [(.124, -.232, 2.060, .010), (.116, -.226, 2.000, .0050), (.100, -.236, 1.955, .008)]]
def plate(back, front, n=2):
    """fills the space between two edges, so that they read as one flat bone"""
    a, b = np.array(back), np.array(front); k = np.linspace(0, 1, 5); r = lambda q: np.stack([np.interp(k, np.linspace(0, 1, len(q)), q[:, i]) for i in range(4)], 1); a, b = r(a), r(b)
    return [[tuple(p) for p in a + (b - a) * t] for t in np.linspace(0, 1, n + 2)[1:-1]]


JAW += plate(JAW[0], JAW[2][:5]) + plate(JAW[1], JAW[2][:3:-1])
GULLET = S.Tube([(.028, -.300, 1.985, .058), (.024, -.225, 1.992, .056), (.018, -.150, 1.975, .044), (.012, -.085, 1.930, .030)])
#        torn places in the cheeks, seen from the side: side, y, z, half width, half height, slant
TEARS = [(-1, -.272, 2.010, .0110, .040, .10), (-1, -.236, 1.992, .0085, .034, .16), (1, -.250, 2.012, .0130, .040, .08), (1, -.214, 1.985, .0090, .034, .20)]


def maw(P):
    """the opening of the mouth, the hollow behind it and the gullet; how deep a point lies in it"""
    d, deep = np.full(len(P), .05), np.zeros(len(P)); i = np.flatnonzero((np.abs(P - (.025, -.22, 1.97)) < (.16, .24, .16)).all(1))
    if not len(i): return d, deep
    p = P[i]; x, y, z = p.T; m = G['muzzle'](p); rag = .0050 * noise(p * (1, .3, 1), .024, 2) + .0035 * noise(p * (1, .3, 1), .010, 1); top = np.interp(x, (-.075, -.055, -.02, .03, .07, .10, .125), (2.010, 2.040, 2.066, 2.078, 2.072, 2.046, 2.006)); bot = np.interp(x, (-.05, -.02, .01, .04, .07, .10), (1.962, 1.926, 1.905, 1.901, 1.914, 1.952))
    l, r = np.interp(z, (1.89, 1.93, 1.98, 2.03, 2.07), (.008, -.016, -.036, -.050, -.056)), np.interp(z, (1.89, 1.93, 1.98, 2.03, 2.07), (.056, .074, .086, .098, .100)); o = np.maximum(np.maximum(np.maximum(l - x, x - r), np.maximum(z - top, bot - z)) + rag, y + .262)
    hollow = np.maximum(np.maximum(m + .0265 + .003 * noise(p, .03, 1), z - 2.086 - .010 * noise(p, .04, 3)), 1.893 - z); g = GULLET(p) + .004 * noise(p, .03, 2) + .003 * np.sin((y + .4 * z) * 2 * np.pi / .020)          # rings of the gullet
    c = np.minimum(smin(o, hollow, .006), g)
    for s, cy, cz, ry, rz, a in TEARS: b = y - cy - a * (z - cz); c = np.minimum(c, np.maximum((np.sqrt((b / ry) ** 2 + ((z - cz) / rz) ** 2) - 1) * ry + .6 * rag, -(s * (x - .024) - .030)))
    d[i] = c; deep[i] = step(y, -.335, -.265) * step(-c, -.012, .0) * step(-np.minimum(m, g), -.02, .0); return d, deep


def combine(P):
    """Q.combine with the new sockets, mouth and teeth; away from the head it gives the same surface"""
    D = S.look(P) + B.INSET; part = S.look(P, 'part', 0); n = S.grad(P); head = part == 5; low = head * step(-P[:, 2], -2.095, -2.055) * step(-P[:, 1], .10, .16)
    rip = np.exp(-np.abs(noise(P * (1, 1, .38), .042, 4, 6)) / .10); m = S.look(P, 'M') + .0045 * noise(P, .034, 1) + .0018 * noise(P, .013, 2) - .013 * rip * step(noise(P, .11, 2, 9), -.25, .25)
    c, sink, ring, pleat = sockets(P); rim = step(-ring, -1.95, -1.45); m = np.where(head & (rim > 0), np.maximum(m, -.030 + .060 * rim), m); m = np.maximum(m, np.where(low > 0, -.02 + .055 * low, -9)); m = np.where(head & (P[:, 2] > 2.06), np.maximum(m, .012), m)          # the skull keeps its hide; only sockets, split and mouth are open
    rec = np.where(head, .018, np.where(part >= 3, .022, .024)) * (1 + .25 * noise(P, .10, 3)); core = D + rec + .022 * step(-P[:, 2], -.05, -.005)
    cu = np.clip(.65 + .9 * noise(P, .13, 4), .15, 1.4); lift = (.0055 * cu) * np.exp(-(np.clip(m, 0, None) / .024) ** 2); f1, f2 = noise(P * (1, 1, .42), .080, 0, 4), noise(P * (1, 1, .55), .036, 3, 8); fold = np.exp(-np.abs(f1) / .13) * .0115 - .0035 + (np.exp(-np.abs(f2) / .15) * .0050 - .0018) * step(noise(P, .14, 1, 2), -.35, .2)
    bend = .008 * noise(P, .16, 5) * np.where(head, .5, 1) + fold * np.where(head, .62 - .12 * step(-P[:, 1], .24, .30), 1); str_ = noise(P * (1, 1, .20), .017, 2, 41); bend = bend + low * .0045 * (np.exp(-np.abs(str_) / .22) - .45) + np.where(head, .0062 * pleat, 0)          # the slack cheeks are stretched into cords, the hide round the sockets is drawn into them
    lu = B.lumps(P, n, part) * step(m, .0, .015) * np.where(head, .22, .85) * np.where(head, 1, .35 + .65 * step(np.maximum(np.abs(n[:, 1]), .8 * np.abs(n[:, 0])), .62, .85)); bend = bend + (.0080 + .004 * np.clip(n[:, 1], 0, 1)) * lu
    a = D - lift - bend; h = smax(smax(a, -m, .004), -(a + .0095 + 1.1 * np.clip(m - .006, 0, None)), .003)
    face = np.where(head, step(ring, 1.7, 2.4) * (1 - low) * (1 - step(-P[:, 1], .27, .33) * step(-P[:, 2], -2.33, -2.27)), 1); thin = np.where(head, .62 * (1 - .75 * step(n[:, 1], -.25, .30)), 1)
    s2 = B.shards(P, .125, .44, 23); s2[head] = B.shards(P[head], .074, .50, 5); e2 = np.minimum(s2, m - .010) - .05 * (1 - face); up2 = np.where(head, .0110, .0085) * thin
    h2 = smax(smax(D - bend - up2 - np.where(head, .0060, .0045) * thin * cu * np.exp(-(np.clip(e2, 0, None) / .02) ** 2), -e2, .004), -(D - bend + .004), .004)
    e4 = np.minimum(Q.mantle(P, part), m - .004); h4 = smax(smax(D - bend - .0030 - .0125 * np.exp(-np.clip(e4, 0, None) / .055) - .0035 * cu * np.exp(-(np.clip(e4, 0, None) / .018) ** 2), -e4, .004), -(D - bend + .002), .004)
    F = smin(core, h, .006); F = smin(F, h2, .005); F = smin(F, h4, .006); sw = B.near(G['sinews'], P, .06) + .0020 * noise(P * (1, 1, .5), .020, 1); sw = smax(sw, -(m - .004), .008); F = smin(F, sw, .012)
    F = smax(F, D - B.INSET - np.where(head, .014, .0115) - .0035 * noise(P, .050, 2), .008); m = np.where(sw < .004, np.maximum(m, .025), m)
    sp = crack(P, S.look(P)); F = smax(F, -sp, .004); F = smax(F, -c, .004); mo, deep = maw(P); F = smax(F, -mo, .004); F = smin(F, B.near(G['jaw'], P) + .0022 * noise(P, .020, 1) + .0012 * noise(P, .008, 2), .016); t = B.near(G['teeth'], P); F = smin(F, t, .004)
    sink = np.maximum(sink, np.where((sp < .003) & (S.look(P) < -.004), .022, -.1)); return F, m, np.maximum(np.where(e4 > -.03, e4, -9), np.where(e4 > .02, np.minimum(e2, .02), e2)), sink, deep


def join(P):
    F, m, e2, c, deep = combine(P); d, t, cov, cut = T.hand(P); return smin(F, d, .016), F, d, t, cov, cut, m, e2, c, deep


def _slab(j):
    lo, n, h = j; q = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) * h + lo; F = np.full(len(q), .03, np.float32); D = S.look(q); d = T.hand(q)[0]; F[D < 0] = -.03
    i = np.flatnonzero((np.abs(D) < .045) | (np.abs(d) < .05) | (d < 0) | ((q > HEAD[0] + .02) & (q < HEAD[1] - .02)).all(1) & (D < .05))
    for a in range(0, len(i), 250000): F[i[a:a + 250000]] = np.clip(join(q[i[a:a + 250000]])[0], -.03, .03)
    return F.reshape(n)


NAMES = T.NAMES + ('maw',)
def _vert(P):
    F, F0, d, t, cov, cut, m, e2, c, deep = join(P); on = step(F0 - d, -.004, .004); far = np.full(len(P), .05); return np.stack([S.look(P), m, e2, c, B.near(G['teeth'], P), far, far, S.look(P, 'part', 0), far, far, on, t, cov, cut, deep], 1).astype(np.float32)


def prepare():
    T.setup('twin'); T.bare(); anatomy(); Q.knit(); G['teeth'] = teeth(); G['jaw'] = [S.Tube(t) for t in JAW]; G['sinews'] = Q.sinews(); G['crest'] = []


if __name__ == '__main__':
    t0 = time.time(); out, h = sys.argv[1], float(sys.argv[2]); only = len(sys.argv) > 3 and sys.argv[3] == 'head'; prepare(); print('ready', f'{time.time() - t0:.0f} s, sockets start at y', np.round(G['rim'], 3), flush=True)
    with Pool(4) as p: Q.settle(p)
    S._G['M'] = G['M']; A, Z = (HEAD[0] + (0, .0, .0), HEAD[1]) if only else (Q.A, Q.Z); n = np.ceil((Z - A) / h).astype(int); w = max(3, n[2] // 64)
    with Pool(4) as p: F = np.concatenate(p.map(_slab, [(A + (0, 0, i * h), (n[0], n[1], min(w, n[2] - i)), h) for i in range(0, n[2], w)], chunksize=1), 2)
    print('field', F.shape, f'{time.time() - t0:.0f} s', flush=True); Q.A = A; F = F if only else Q.sturdy(F, h); np.save(out.replace('.npz', '_field.npy'), F.astype(np.float16)); v, f, N = T.surface(F, A, h); v = B.smooth(v, f, 5).astype(np.float32); N = B.normals(v, f)
    with Pool(4) as p: K = np.concatenate(p.map(_vert, np.array_split(v.astype(float), max(4, len(v) // 50000)), chunksize=1))
    np.savez(out, v=v, f=f.astype(np.int32), n=N.astype(np.float32), origin=np.array(A), voxel=h, **{k: K[:, i] for i, k in enumerate(NAMES)}); print('vertices', len(v), 'triangles', len(f), f'{time.time() - t0:.0f} s', v.min(0).round(3), v.max(0).round(3))

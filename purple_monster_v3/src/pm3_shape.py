"""Purple Monster V3: anatomy.

The concept's creature: upright and hunched, a peaked head sunk between broad shoulders, three blind sockets in a triangle, a long hanging mouth,
heavy forearms, clawed hands, two planted legs on flared feet. Positions come from the concept sheet (front view: 2.154 mm per pixel, body axis at
x = 350, floor at y = 1250). World frame: Z up, it faces -Y, its left is +X (the right-hand side of the front view). Units are metres.
"""
import numpy as np
from pm3_sdf import *

PX = .002154
def px(x, y): return (x - 350) * PX, (1250 - y) * PX

J = dict(pelvis=(0, .115, 1.24), waist=(0, .095, 1.42), chest=(0, .045, 1.72), neck=(0, .03, 1.98), head=(.012, -.18, 2.07),
         shoulder=(.400, .055, 1.870), elbow=(.530, .045, 1.405), wrist=(.585, -.165, .940), hand=(.592, -.245, .82),
         hip=(.150, .110, 1.215), knee=(.255, -.050, .700), ankle=(.345, .045, .215), foot=(.352, -.12, .075))
HO = np.array([.012, -.262, 2.118]); HR = rot(x=13)                 # the face looks slightly down
def H(p): return HR @ np.array(p, float) + HO
def HL(P): return (P - HO) @ HR

# the three blind eyes: centre of the opening, where it looks, half width, half height
EYES = dict(top=((.006, -.128, .080), (.02, -1, .34), .0355, .0440), right=((-.074, -.124, .000), (-.30, -1, -.02), .0370, .0425), left=((.078, -.120, .006), (.34, -1, -.02), .0325, .0400))


def body():
    c = Clay(); a = lambda f, k=.03, both=True: c.add(f, k, both)
    # ---- trunk: barrel of ribs over a hollow belly, bent forwards
    a(Tube([(0, .115, 1.20, .118), (0, .105, 1.34, .108), (0, .085, 1.48, .122), (0, .055, 1.62, .165), (0, .060, 1.78, .185), (0, .085, 1.92, .150)], 12), .05, False)
    a(Ell((0, .035, 1.725), (.232, .178, .225), rot(x=12)), .06, False); a(Ell((0, .135, 1.900), (.235, .150, .185), rot(x=22)), .08, False)
    for i, t in enumerate(np.linspace(0, 1, 7)):                                                  # ribs
        z = 1.80 - .30 * t; w = .222 - .050 * t ** 2; g = .9 + .25 * np.sin(4 * t)
        a(Tube([(.05, .195 - .05 * t, z + .05, .008), (w * .80, .130 - .03 * t, z + .02, .015 * g), (w, .02, z - .04, .016 * g), (w * .72, -.105 + .045 * t, z - .085, .015 * g), (.05 + .06 * t, -.145 + .07 * t, z - .06, .009)], 8), .020)
    a(muscle((.020, -.125, 1.66), (.375, .010, 1.850), .092, (.010, -.065, .010), .42), .035)     # breast
    a(muscle((.040, -.120, 1.80), (.360, .005, 1.900), .062, (0, -.050, .012), .5), .035)
    a(Tube([(.018, -.118, 1.900, .017), (.12, -.105, 1.935, .019), (.25, -.045, 1.960, .021), (.37, .035, 1.955, .024)], 10), .022)       # collarbones
    a(muscle((.03, .115, 2.03), (.385, .065, 1.935), .092, (.02, .010, .030), .40), .08)          # trapezius: high, sloping shoulders
    a(muscle((.05, .170, 1.40), (.310, .110, 1.80), .098, (.050, .020, -.01), .60), .06)          # latissimus
    a(Ell((.165, .215, 1.835), (.100, .050, .150), rot(x=16, z=-14)), .04)                        # shoulder blades
    a(muscle((.055, .185, 1.95), (.050, .205, 1.28), .058, (.006, .010, 0), .5), .035)            # long muscles of the back
    a(muscle((.040, -.095, 1.56), (.040, -.020, 1.16), .042, (.004, .036, 0), .45), .040)         # belly, sunken
    a(muscle((.165, .030, 1.55), (.120, .060, 1.24), .070, (.012, -.010, 0), .5), .035)
    a(Tube([(.055, .185, 1.300, .020), (.145, .130, 1.335, .026), (.180, .045, 1.300, .026), (.150, -.025, 1.235, .018)], 10), .030)       # crest of the pelvis
    a(Ell((.080, .170, 1.195), (.105, .092, .125), rot(x=8)), .07); a(Ell((0, .175, 1.20), (.07, .085, .12)), .06, False); a(Tube([(0, .02, 1.22, .085), (0, .045, 1.13, .060)], 6), .05, False)
    s = curve([(0, .118, 2.115), (0, .205, 2.050), (0, .282, 1.930), (0, .272, 1.780), (0, .238, 1.600), (0, .218, 1.440), (0, .232, 1.300)], 30); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]; q = .03
    while q < L[-1]:                                                                              # spine
        p, p2 = [np.array([np.interp(q + e, L, s[:, i]) for i in range(3)]) for e in (-.01, .01)]; a(Ell(p, (.021, .026, .027), aim(p, p2)), .024, False); q += .066
    # ---- neck: thick, thrust forwards
    a(Tube([(0, .095, 1.96, .125), (0, .020, 2.035, .112), (*H((0, .075, -.030)), .104)], 8), .06, False)
    a(muscle((.075, -.095, 1.930), H((.100, .060, -.030)), .032, (.012, -.010, 0), .5), .022); a(muscle((.21, .04, 2.00), H((.098, .110, .000)), .046, (-.012, .010, .012), .5), .035)
    # ---- arms: long, heaviest below the elbow
    sh, el, wr = [np.array(J[q]) for q in ('shoulder', 'elbow', 'wrist')]
    a(Tube([(*sh, .105), (.462, .050, 1.65, .086), (*el, .074)], 10), .06)
    a(muscle((.330, .055, 1.985), (.495, .040, 1.575), .094, (.046, .000, .010), .36), .034); a(muscle((.300, -.035, 1.945), (.480, .010, 1.590), .088, (.022, -.050, 0), .38), .028); a(muscle((.300, .150, 1.930), (.490, .080, 1.590), .085, (.030, .045, 0), .38), .028)
    a(muscle((.395, -.010, 1.810), (.530, .000, 1.395), .066, (-.004, -.045, 0), .55), .020)      # biceps
    a(muscle((.420, .110, 1.830), (.542, .100, 1.430), .070, (.020, .045, 0), .50), .020); a(muscle((.390, .080, 1.780), (.510, .090, 1.430), .060, (-.030, .030, 0), .52), .020)
    a(Ell((.540, .105, 1.400), (.042, .040, .060), rot(x=20)), .026)                              # point of the elbow
    a(Tube([(*el, .074), (.556, -.020, 1.270, .088), (.574, -.095, 1.100, .076), (*wr, .054)], 10), .04)
    a(muscle((.555, .035, 1.470), (.600, -.150, .985), .074, (.040, .000, .010), .36), .020); a(muscle((.545, .085, 1.400), (.585, -.125, .975), .070, (.000, .052, 0), .36), .020); a(muscle((.525, .000, 1.440), (.568, -.180, .985), .068, (-.028, -.028, 0), .38), .020)
    a(Ell((.622, -.150, .955), (.024, .028, .036)), .022); a(Ell((.552, -.150, .950), (.022, .028, .034)), .022)
    hand(a); leg(a); head(a, c)
    return c


# thumb and three long fingers, as in the concept: (root, joint, joint, tip of the flesh) and radii
DIGITS = dict(thumb=([(.548, -.215, .888), (.470, -.285, .845), (.424, -.318, .762), (.430, -.330, .700)], (.034, .027, .022, .016)),
              index=([(.545, -.260, .830), (.540, -.360, .742), (.528, -.392, .640), (.496, -.382, .568)], (.031, .027, .022, .016)),
              mid=([(.602, -.245, .822), (.648, -.325, .728), (.642, -.350, .618), (.604, -.330, .540)], (.032, .028, .023, .017)),
              outer=([(.640, -.195, .828), (.706, -.232, .735), (.708, -.236, .632), (.676, -.212, .560)], (.029, .025, .021, .015)))
CLAWS = []
TOES = [((-.095, -.250), .043), ((-.010, -.292), .050), ((.085, -.258), .047), ((.160, -.150), .040)]


def claw(a, p, d, bend, l, r, flat):
    d = np.array(d, float); d /= np.linalg.norm(d); b = np.array(bend, float); b -= d * (b @ d); b /= np.linalg.norm(b); p = np.array(p, float)
    f = Tube([(*(p - d * r * .6), r * .98), (*(p + d * l * .30 + b * l * .03), r * .86), (*(p + d * l * .66 + b * l * .17), r * .55), (*(p + d * l * .97 + b * l * .42), r * .10)], 8, squash=(flat, 1.28)); a(f, .005); CLAWS.append(f)


def hand(a):
    w = J['wrist']; a(Tube([(*w, .052), (.590, -.205, .880, .050), (.595, -.240, .835, .044)], 8, squash=((.3, -1, -.4), .82)), .025); a(Tube([(.560, -.215, .850, .034), (.630, -.190, .845, .032)], 4, False), .03)
    for k, (p, r) in DIGITS.items():
        p = [np.array(q) for q in p]; rows = [(*(p[0] * .35 + np.array((.588, -.200, .885)) * .65), r[0] * .72), (*p[0], r[0])]
        for i in range(3): rows += [(*((p[i] + p[i + 1]) / 2), (r[i] + r[i + 1]) / 2 * .80), (*p[i + 1], r[i + 1] * (1.10 if i < 2 else .92))]
        a(Tube(rows, 6), .014)
        for i in (0, 1, 2): a(Ell(p[i] + np.array([0, -.008, .006]) * (i < 2), (r[i] * 1.02, r[i] * 1.02, r[i] * .95)), .012)          # knuckles
        d = p[3] - p[2]; claw(a, p[3], d, (0 if k != 'thumb' else .3, .75, -.10), .098 if k != 'thumb' else .080, r[3] * .92, (1, 0, 0))


def leg(a):
    hip, kn, an = [np.array(J[q]) for q in ('hip', 'knee', 'ankle')]
    a(Tube([(*hip, .122), (.195, .045, .985, .112), (*kn, .080)], 10), .05)
    a(muscle((.185, .055, 1.27), (.285, -.065, .735), .082, (.034, -.020, .01), .45), .030); a(muscle((.145, .010, 1.23), (.245, -.105, .745), .090, (.004, -.062, .01), .48), .022); a(muscle((.070, .060, 1.14), (.215, -.060, .720), .080, (-.012, -.020, 0), .42), .026)
    a(muscle((.130, .185, 1.17), (.270, .050, .660), .092, (.020, .050, .0), .42), .026)
    a(Ell((.262, -.118, .705), (.048, .036, .060), rot(x=-8)), .020); a(Ell((.258, -.050, .690), (.074, .066, .070)), .03)              # knee
    a(Tube([(*kn, .086), (.292, -.006, .480, .082), (*an, .068)], 10), .04)
    a(Tube([(.262, -.100, .630, .020), (.292, -.075, .460, .020), (.338, -.015, .260, .018)], 8), .022)                                 # shin bone
    a(muscle((.275, .045, .690), (.345, .092, .270), .080, (.018, .040, .02), .36), .022); a(muscle((.235, .020, .660), (.330, .070, .280), .066, (-.024, .024, .02), .36), .022)
    a(Ell((.392, .035, .205), (.028, .034, .040)), .022); a(Ell((.302, .030, .215), (.026, .034, .040)), .022)
    a(Tube([(*an, .058), (.348, .070, .120, .070), (.345, .105, .062, .056)], 8), .04); a(Tube([(.346, .030, .170, .064), (.352, -.050, .120, .076), (.356, -.120, .075, .068)], 8), .045)      # foot
    for (dx, dy), r in TOES:                                                                      # four heavy toes, splayed
        n = np.array([dx, dy]); l = np.linalg.norm(n); n = n / l; b = np.array([.352, -.02]); at = lambda q, z, r_: (*(b + n * l * q), z, r_)
        a(Tube([at(.10, .115, r * .95), at(.42, .092, r * .92), at(.66, .078, r * 1.08), at(.84, .054, r * .88), at(1.0, .040, r * .92)], 8), .020)
        p = at(1.02, .040, 0)[:3]; claw(a, p, (*n, -.18), (0, 0, -1), .072, r * .66, (0, 0, 1))
    a(Tube([(.345, .110, .075, .046), (.350, .165, .050, .036)], 4, False), .02); claw(a, (.350, .175, .048), (.05, 1, -.25), (0, 0, -1), .055, .026, (0, 0, 1))


def mouth_line(t, up):
    """t -1..1 from its right corner to its left: the edge the teeth grow from (head frame)"""
    an = t * 1.22; s, c = np.sin(an), np.cos(an)
    return np.array([.079 * s / np.sin(1.22), -.040 - .108 * c, -.112 - .010 * c + .008 * np.sin(4 * t)]) if up else np.array([.074 * s / np.sin(1.22), -.030 - .108 * c, -.232 - .056 * c + .006 * np.sin(5 * t)])


def head(a, c):
    h = lambda p, r, R=None: Ell(H(p), r, HR if R is None else HR @ R); t = lambda rows, n=10, **k: Tube([(*H(q[:3]), q[3]) for q in rows], n, **k)
    m = lambda p, q, r, out=(0, 0, 0), *b: muscle(H(p), H(q), r, HR @ np.array(out, float), *b)
    # ---- skull: a broad low hood, drawn up into a blunt, uneven crown; the sockets lie flush in it
    a(h((0, .024, .040), (.170, .166, .138)), .04, False); a(t([(0, .034, .075, .150), (-.006, .042, .118, .142), (-.016, .050, .150, .116)]), .05, False); a(h((-.050, .050, .232), (.036, .044, .030), rot(y=-24)), .034, False); a(h((.046, .075, .205), (.040, .050, .032), rot(y=22)), .034, False)
    a(h((0, -.040, -.030), (.116, .110, .092)), .05, False)
    a(t([(-.026, .10, .205, .020), (-.006, .165, .110, .030), (0, .185, .0, .034), (0, .170, -.09, .03)]), .045, False)                    # keel down the back of the skull
    a(t([(-.030, .030, .225, .014), (-.075, -.030, .150, .020), (-.116, -.062, .085, .022), (-.142, -.020, .030, .018)]), .030, False)      # folds that run down from the peak
    a(t([(-.020, .020, .222, .014), (.040, -.040, .165, .018), (.100, -.076, .100, .022), (.140, -.025, .036, .018)]), .030, False)
    a(t([(-.050, .100, .190, .014), (-.115, .085, .110, .022), (-.160, .070, .010, .020)]), .030, False); a(t([(.0, .100, .195, .014), (.105, .090, .115, .022), (.158, .075, .010, .020)]), .030, False)
    a(t([(.030, -.128, -.048, .014), (.082, -.112, -.050, .024), (.118, -.060, -.036, .026), (.130, .020, -.020, .024), (.122, .090, .0, .014)]), .034)      # cheekbones
    a(h((0, -.074, -.088), (.086, .080, .046)), .034, False)                                                                               # upper jaw
    c.cut(h((.150, -.010, -.100), (.040, .070, .034)), .030, True)
    c.cut(t([(.012, -.170, -.030, .003), (.020, -.166, -.050, .007), (.015, -.164, -.068, .003)], 6), .010, False); c.cut(t([(-.010, -.170, -.036, .003), (-.018, -.166, -.052, .006), (-.012, -.164, -.066, .003)], 6), .010, False)      # nostrils, almost closed
    # ---- lower jaw: hangs open, too long
    M = [mouth_line(q, 0) for q in np.linspace(-1, 1, 13)]; r = [.013 + .003 * abs(q) for q in np.linspace(-1, 1, 13)]
    a(t([(-.116, .058, -.045, .030), (-.106, .028, -.130, .028)] + [(*(p + (0, .012, -.018)), q) for p, q in zip(M, r)] + [(.106, .028, -.130, .028), (.116, .058, -.045, .030)], 5), .022, False)
    a(t([(-.106, .040, -.150, .024)] + [(*(p * (1, .96, 1) + (0, .016, -.046)), .017) for p in M[1:-1]] + [(.106, .040, -.150, .024)], 5), .022, False)
    a(t([(0, -.115, -.335, .020), (.0, -.060, -.310, .022)]), .03, False); a(m((0, .06, -.12), (0, -.09, -.315), .050, (0, .02, -.02), .4), .035, False)                       # chin, floor of the mouth
    c.cut(h((0, -.085, -.178), (.066, .110, .062)), .018, False); c.cut(t([(0, -.10, -.18, .052), (0, .0, -.16, .050), (0, .075, -.135, .042)]), .012, False)                       # the mouth goes back into the throat
    for p, n, w, l in EYES.values():                                                              # sockets
        n = np.array(n, float) / np.linalg.norm(n); p = np.array(p); F = HR @ _fr(n)
        o = [(*(H(p - n * .010) + F @ np.array([w * 1.17 * np.cos(q), 0, l * 1.15 * np.sin(q)])), .0135 + .0035 * np.sin(q * 2 + w * 300) + .003 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 17)]; a(Tube(o, 3), .018, False)
    for p, n, w, l in EYES.values():
        n = np.array(n, float) / np.linalg.norm(n); c.cut(Ell(H(p), (w, .078, l), HR @ _fr(n)), .010, False)


def _fr(n):
    x = np.cross(n, (0, 0, 1)); x /= np.linalg.norm(x); return np.stack([x, n, np.cross(x, n)], 1)


def eyeballs():
    """dead and clouded, sunk deep, each filling its socket from side to side"""
    o = []
    for (p, n, w, l), d in zip(EYES.values(), (.072, .070, .068)):
        n = np.array(n, float) / np.linalg.norm(n); o.append(Ell(H(np.array(p) - n * d), (w * 1.06, .030, l * 1.06), HR @ _fr(n)))
    return o


# irregular: (place along the jaw, length, thickness, lean sideways, lean outwards, broken?)
UPPER = [(-.95, .030, .0068, .10, .1, 0), (-.76, .046, .0080, .16, .22, 0), (-.58, .026, .0074, -.12, .0, 1), (-.41, .070, .0098, .06, .10, 0), (-.23, .034, .0080, -.10, .22, 0), (-.05, .022, .0088, .05, .05, 1),
         (.12, .054, .0088, -.06, .16, 0), (.30, .082, .0102, .08, .06, 0), (.47, .030, .0076, .22, .20, 0), (.64, .050, .0084, -.10, .08, 0), (.82, .024, .0070, .14, .16, 1), (.96, .034, .0066, -.1, .1, 0)]
LOWER = [(-.90, .034, .0070, -.10, .1, 0), (-.70, .062, .0092, .10, .16, 0), (-.50, .024, .0082, -.16, .1, 1), (-.32, .044, .0084, .14, .24, 0), (-.12, .030, .0078, -.05, .10, 0), (.06, .058, .0092, -.16, .18, 0),
         (.25, .026, .0080, .10, .0, 1), (.44, .070, .0096, -.06, .12, 0), (.63, .032, .0076, .20, .22, 0), (.84, .044, .0074, -.12, .1, 0)]


def teeth():
    out = []
    for up, rows in ((1, UPPER), (0, LOWER)):
        s = -1 if up else 1
        for t, l, r, side, lean, broken in rows:
            p = mouth_line(t, up); q = mouth_line(t + .02, up) - mouth_line(t - .02, up); q /= np.linalg.norm(q); o = np.array([q[1], -q[0], 0]); o = o / np.linalg.norm(o)
            if o @ np.array([p[0], p[1] + .04, 0]) < 0: o = -o
            d = np.array([0, 0, s]) + q * side + o * lean; d /= np.linalg.norm(d); p = p - d * .016 - o * .002; b = -o * .10 * l; e = (l + .016)
            rows_ = [(*H(p), r * .92), (*H(p + d * e * .35 + b * .2), r), (*H(p + d * e * .70 + b * .6), r * (.72 if not broken else .92)), (*H(p + d * e + b * 1.4), r * (.16 if not broken else .62))]
            out.append(('upper' if up else 'lower', Tube(rows_, 6, squash=(HR @ o, .74))))
    return out


def bones():
    f = lambda p: np.array(p, float); o = dict(trunk=f([J['pelvis'], J['waist'], J['chest'], J['neck']]), head=f([H((0, .03, .20)), H((0, -.02, -.02)), H((0, -.05, -.30))]))
    for s, n in ((1, '_L'), (-1, '_R')):
        m = lambda *k: f([J[q] for q in k]) * (s, 1, 1)
        o['upperarm' + n] = m('shoulder', 'elbow'); o['forearm' + n] = m('elbow', 'wrist'); o['hand' + n] = f([J['wrist'], (.594, -.245, .82), (.600, -.330, .62)]) * (s, 1, 1)
        o['thigh' + n] = m('hip', 'knee'); o['shin' + n] = m('knee', 'ankle'); o['foot' + n] = m('ankle', 'foot')
    return o


if __name__ == '__main__':                                                                        # the bare anatomy, for a first look
    import sys
    c = body()
    for f in eyeballs(): c.add(f, .002)
    for _, f in teeth(): c.add(f, .003)
    h = float(sys.argv[2]); D, lo = c.field(h); v, f = mesh(D, lo, h); np.savez(sys.argv[1], v=v.astype(np.float32), f=f.astype(np.int32)); print(D.shape, len(f), v.min(0).round(3), v.max(0).round(3))

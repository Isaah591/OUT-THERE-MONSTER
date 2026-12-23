"""Livid (Purple Monster V2): anatomy.

Three limbs: two arms that carry it on clenched fists, and one hind limb made of two legs grown together.
The head hangs from an arched neck and is on upside down: chin and mouth on top, eyes underneath, crown towards the ground.
"""
import numpy as np
from pm2_sdf import *

J = dict(pelvis=(0, .90, 1.16), loin=(0, .60, 1.36), chest=(0, .16, 1.56), withers=(0, -.12, 1.74), neck=(0, -.40, 1.72), neck2=(0, -.62, 1.55), head=(0, -.66, 1.33),
         jaw=(.155, -.60, 1.17), shoulder=(.36, -.08, 1.58), elbow=(.60, .13, 1.00), wrist=(.53, -.10, .33), fist=(.525, -.15, .17),
         hip=(.085, .92, 1.12), knee=(.10, .56, .64), hock=(.075, .98, .26), foot=(.085, .93, .09))

# the head, in its own frame: x across, y out of the face (forwards is negative), z towards the chin (up in the world)
HO = np.array([0, -.70, 1.03]); HR = rot(x=7)                      # the face looks slightly downwards
def H(p): return HR @ np.array(p, float) + HO
def HL(P): return (P - HO) @ HR

# three eyes in one socket: three pointed lobes that meet at a single inner corner, parted only by a Y of stretched skin.
# centre of the lobe, where it looks, its long axis (from the shared corner outwards), half length, half width
EYES = dict(low=((.004, -.220, -.166), (.02, -1, -.24), (.05, 0, -1), .102, .061),
            left=((.086, -.206, -.028), (.42, -1, -.02), (1, .38, .42), .096, .053),
            right=((-.080, -.208, -.040), (-.42, -1, -.05), (-1, .38, .28), .089, .045))
MID = (.002, -.240, -.074)                                       # the inner corner they share


def tooth_line(t):
    """the line where the teeth meet, t from -1 (right hinge) to 1 (left hinge), in the head's frame: an arch across the face that runs
    back along both cheeks, its corners dropping towards the eyes"""
    a = np.abs(t); ang = np.clip(a / .62, 0, 1) * np.pi / 2
    x = np.sign(t) * (.150 * np.sin(ang) + .012 * np.clip((a - .62) / .38, 0, 1)); y = -.268 + .205 * (1 - np.cos(ang)) + .150 * np.clip((a - .62) / .38, 0, 1)
    return np.stack([x, y, .150 - .062 * a ** 1.7 + .006 * np.sin(5 * t + 1)], -1)


def tooth_out(t):
    """outward direction at t"""
    d = tooth_line(t + .01) - tooth_line(t - .01); n = np.stack([d[..., 1], -d[..., 0], 0 * d[..., 0]], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)


def body():
    c = Clay()
    a = lambda f, k=.03, both=True: c.add(f, k, both)
    # ---- trunk: deep keel of a rib cage, narrow loin
    a(Tube([(0, .98, 1.10, .125), (0, .80, 1.23, .145), (0, .56, 1.36, .165), (0, .26, 1.50, .220), (0, -.02, 1.58, .245), (0, -.22, 1.60, .215)], 14), .05, False)
    a(Ell((0, .06, 1.40), (.245, .38, .290), rot(x=-20)), .10, False)
    a(Ell((0, -.17, 1.38), (.19, .19, .24), rot(x=10)), .08, False)
    a(muscle((.05, .86, 1.20), (.16, .12, 1.42), .105, (.05, 0, -.01), .6), .06)                        # flank
    a(muscle((.07, 1.00, 1.18), (.075, .02, 1.78), .062, (.012, .02, .055),   .5), .045)              # long muscles of the back
    for i, t in enumerate(np.linspace(0, 1, 9)):                                                     # ribs
        y = .50 - .60 * t; z = 1.55 + .10 * t; g = .85 + .3 * np.sin(3 * t)
        a(Tube([(.09, y + .02, z, .006), (.222, y - .035, z - .12, .016 * g), (.232, y - .09, z - .25, .017 * g), (.15, y - .16, z - .38 + .07 * (1 - t), .006)], 10), .024)
    # ---- shoulder blades stand above the spine, as on a stalking cat
    a(Ell((.190, .035, 1.79), (.066, .215, .175), rot(x=26, y=20)), .06)
    a(Tube([(.150, .26, 1.66, .026), (.150, .12, 1.865, .036), (.165, -.03, 1.930, .042), (.225, -.12, 1.840, .046), (.30, -.13, 1.70, .050)], 14), .11)
    a(muscle((.10, .56, 1.34), (.42, .02, 1.40), .112, (.070, .02, .05), .60), .08)                     # latissimus, down to the arm
    for i in range(5): a(muscle((.235, .02 + .085 * i, 1.36 - .012 * i), (.205, -.10 + .085 * i, 1.20 + .018 * i), .026, (.022, 0, 0), .4), .014)      # slips of muscle between the ribs
    a(muscle((.06, .10, 1.80), (.36, -.10, 1.62), .085, (0, -.06, .09), .5), .05)                       # trapezius
    a(Tube([(.05, .10, 1.80, .04), (.085, -.18, 1.87, .080), (.10, -.42, 1.755, .078), (.08, -.60, 1.58, .05)], 12), .07)       # crest of the neck
    # ---- neck: a thick arch that drops the head in front of the chest
    a(Tube([(0, -.10, 1.66, .215), (0, -.32, 1.69, .190), (0, -.50, 1.62, .172), (0, -.62, 1.47, .158), (0, -.655, 1.28, .150)], 14), .08, False)
    a(muscle((.31, -.12, 1.68), (.150, -.66, 1.20), .040, (-.030, -.085, .185), .45), .045)          # cords from the jaw to the shoulder
    a(muscle((.24, -.16, 1.72), (.105, -.74, 1.26), .034, (-.012, -.100, .185), .45), .035)
    a(muscle((.085, -.16, 1.80), (.082, -.79, 1.27), .032, (.004, -.108, .150), .5), .026)
    a(Ell((0, -.36, 1.40), (.050, .200, .170), rot(x=-40)), .09, False)                                 # a web of slack skin in the hollow of the bend
    a(muscle((0, -.10, 1.80), (0, -.815, 1.27), .040, (0, -.130, .180), .5), .016, False)               # the windpipe: the throat faces the sky
    a(Ell((.315, .10, 1.42), (.10, .13, .14), rot(y=-20)), .09)                                         # closes the armpit
    # ---- arms: pillars
    sh, el, wr = [np.array(J[q]) for q in ('shoulder', 'elbow', 'wrist')]
    a(Tube([(*sh, .150), (.47, .02, 1.36, .128), (.555, .10, 1.14, .106), (*el, .092)], 12), .07)
    a(muscle((.27, -.10, 1.74), (.555, .06, 1.20), .125, (.030, -.020, .015), .40), .030)               # deltoid: outer head
    a(muscle((.22, -.20, 1.66), (.545, .03, 1.20), .105, (-.02, -.075, .0), .42), .030)                 # deltoid: front head
    a(muscle((.10, -.30, 1.40), (.50, .02, 1.36), .105, (0, -.04, .03), .5), .05)                       # breast to arm
    a(muscle((.37, .02, 1.55), (.60, .165, 1.03), .088, (.022, .075, .010), .48), .022)                 # triceps, outer
    a(muscle((.35, .02, 1.48), (.585, .165, 1.04), .080, (-.045, .070, -.010), .52), .022)              # triceps, inner
    a(muscle((.38, -.14, 1.50), (.592, .055, .96), .076, (-.005, -.060, -.010), .55), .022)             # biceps
    a(Ell((.606, .180, 1.010), (.046, .044, .068), rot(x=16)), .030)                                  # point of the elbow
    a(Tube([(*el, .092), (.596, .045, .80, .092), (.565, -.03, .57, .076), (*wr, .064)], 12), .04)
    a(muscle((.590, .08, 1.13), (.560, -.09, .40), .064, (.052, .010, .02), .36), .020)                # forearm, outer
    a(muscle((.575, .15, 1.02), (.515, -.05, .38), .062, (-.020, .040, 0), .34), .020)                 # forearm, back
    a(muscle((.555, .05, 1.08), (.525, -.13, .36), .062, (-.010, -.050, 0), .38), .020)                # forearm, front
    a(Ell((.582, -.072, .345), (.026, .032, .044)), .030); a(Ell((.482, -.072, .350), (.024, .030, .040)), .030)      # wrist bones
    fist(a)
    leg(a, c)
    # ---- spine: a row of knuckles down the back
    s = curve([(0, -.02, 1.800), (0, .16, 1.765), (0, .36, 1.670), (0, .56, 1.545), (0, .76, 1.400), (0, .97, 1.262), (0, 1.095, 1.13), (0, 1.112, .99), (0, 1.040, .84), (0, .930, .69), (0, .888, .575)], 40)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]; q = .02
    while q < L[-1]:
        p, p2 = [np.array([np.interp(q + e, L, s[:, i]) for i in range(3)]) for e in (-.01, .01)]; w = 1 + .25 * np.exp(-((q - 1.25) / .25) ** 2) - .35 * max(0, q - 1.45) / .4
        t = (p2 - p) / np.linalg.norm(p2 - p); p = p + np.array([0, t[2] * -1, t[1]]) * .012                       # a little proud of the back
        a(Ell(p, (.022 * w, .029 * w, .031 * w), aim(p, p2)), .022, False); q += .078 * (1 - .12 * (q > 1.4))
    head(a, c)
    return c


NAILS = []


def fist(a):
    """the hand is closed; three heavy fingers fold back under the knuckles it runs on, the thumb lies along the inside"""
    a(Tube([(*J['wrist'], .064), (.528, -.150, .24, .072), (.525, -.185, .165, .070)], 8), .03)
    for i, (x, r, l) in enumerate(((.612, .038, .92), (.527, .044, 1.0), (.444, .038, .93))):
        fx = (x - .527)
        p = [(.527 + fx * .62, -.115, .275, r * .74), (x, -.235 * l, .185, r * 1.10), (x + fx * .10, -.265 * l, .100, r * .92), (x + fx * .12, -.215 * l, .046, r * 1.02),
             (x + fx * .08, -.115, .044, r * .84), (x + fx * .04, -.045, .062, r * .66)]
        a(Tube(p, 8), .012)
        a(Ell((x, -.243 * l, .188), (r * 1.10, r * 1.02, r * 1.05)), .020)                            # knuckle
        a(Ell((x + fx * .12, -.243 * l, .052), (r * 1.06, r * .95, r * .98)), .018)                   # the joint it stands on
        n = Tube([(x + fx * .04, -.050, .062, r * .62), (x, .010, .074, r * .56), (x - fx * .05, .050, .058, r * .26)], 8, squash=((0, 0, 1), .62)); a(n, .008); NAILS.append(n)   # nail, trailing behind
    a(Tube([(.470, -.09, .285, .036), (.405, -.150, .200, .036), (.392, -.215, .125, .031), (.402, -.262, .078, .024)], 8), .014)


def leg(a, c):
    """two legs in one skin: paired muscles, two kneecaps, one seam; the spine does not stop at the pelvis but runs on down the back of it"""
    a(Tube([(0, .98, 1.16, .110), (0, 1.00, 1.03, .125), (0, .945, .88, .115), (0, .84, .70, .090), (0, .82, .58, .060)], 12), .07, False)
    a(Ell((.070, .93, 1.13), (.150, .165, .180), rot(x=24)), .07)                                     # rump
    a(Tube([(.10, .74, 1.36, .012), (.165, .86, 1.29, .026), (.150, 1.00, 1.22, .022), (.07, 1.07, 1.12, .010)], 10), .04)       # crest of the pelvis
    a(Tube([(.075, .90, 1.10, .150), (.095, .76, .90, .146), (.085, .62, .70, .104)], 12), .045)        # thighs
    a(muscle((.14, .92, 1.22), (.115, .56, .64), .092, (.062, -.02, .03), .45), .022)                  # outer thigh
    a(muscle((.05, .80, 1.18), (.070, .53, .68), .080, (.005, -.070, .02), .52), .020)                 # front of the thigh
    a(muscle((.11, 1.05, 1.10), (.120, .66, .60), .080, (.020, .055, .0), .42), .026)                  # back of the thigh
    a(Ell((.066, .515, .655), (.044, .036, .054), rot(x=-12)), .018)                                  # kneecaps
    a(Tube([(.080, .58, .64, .094), (.078, .73, .50, .092), (.060, .90, .34, .068), (.050, .99, .25, .060)], 12), .05)   # shins
    a(Tube([(0, .60, .56, .07), (0, .78, .42, .06), (0, .97, .24, .05)], 8), .06, False)                # the skin that binds them
    a(muscle((.100, .64, .66), (.052, 1.02, .28), .072, (.026, .030, .04), .36), .022)                 # calf
    a(Tube([(.056, .82, .50, .012), (.052, .97, .365, .022), (.046, 1.045, .240, .034)], 8), .028)      # heel tendon
    a(Ell((.050, 1.045, .215), (.046, .050, .058)), .022)
    a(Tube([(.055, .99, .245, .066), (.066, .95, .145, .072), (.085, .87, .085, .066)], 10), .045)      # foot
    for dx, dy, l, r in ((-.02, -1.0, .150, .045), (.52, -.88, .165, .045), (.97, -.36, .150, .041)):        # three toes to each side
        n = np.array([dx, dy]) / np.hypot(dx, dy); b = np.array([.075 + .045 * max(dx, 0), .87 + .06 * max(dx, 0)]); u = lambda q, z, r_: (*(b + n * l * q), z, r_)
        a(Tube([u(-.25, .085, r * 1.0), u(.12, .096, r * .86), u(.48, .094, r * 1.04), u(.72, .066, r * .84), u(.95, .044, r * .98), u(1.12, .032, r * .74)], 8), .014)
        n = Tube([u(1.02, .046, r * .62), u(1.30, .036, r * .56), u(1.50, .016, r * .26)], 8, squash=((0, 0, 1), .6)); a(n, .006); NAILS.append(n)
    c.cut(Tube([(0, .52, .98, .010), (0, .43, .80, .018), (0, .41, .70, .018), (0, .49, .60, .018), (0, .62, .45, .016), (0, .78, .30, .014), (0, .84, .16, .010)], 10), .05)       # the seam
    c.cut(Tube([(0, .86, .56, .008), (0, .93, .46, .012), (0, 1.06, .32, .012), (0, 1.10, .24, .010)], 10), .05)


def head(a, c):
    h = lambda p, r, R=None: Ell(H(p), r, HR if R is None else HR @ R)
    t = lambda rows, n=20, **k: Tube([(*H(q[:3]), q[3]) for q in rows], n, **k)
    m = lambda p, q, r, out=(0, 0, 0), *b: muscle(H(p), H(q), r, HR @ np.array(out, float), *b)
    # ---- skull: a long wedge, broad at the hinge of the jaw, narrowing to the crown it carries towards the ground
    a(t([(0, .045, .150, .150), (0, .020, .010, .168), (0, -.010, -.120, .164), (0, -.036, -.225, .146), (0, -.050, -.290, .118)], 12), .05, False)
    a(h((0, -.095, -.080), (.160, .130, .200)), .05, False)                                            # face
    a(t([(0, .150, .120, .03), (0, .165, -.02, .028), (0, .130, -.18, .032), (0, .050, -.33, .034), (0, -.050, -.402, .030), (0, -.130, -.360, .016)], 10), .05, False)    # keel along the back of the skull
    a(t([(.050, -.205, .060, .018), (.115, -.190, .052, .028), (.174, -.110, .034, .030), (.194, -.015, .030, .026), (.176, .085, .062, .018)]), .020)    # cheekbones
    a(t([(.178, -.080, -.060, .012), (.142, -.140, -.140, .028), (.098, -.160, -.240, .030), (.040, -.150, -.318, .016)]), .045)     # brows run down to the crown
    c.cut(h((.196, .005, -.095), (.052, .090, .100), rot(x=24)), .045, True)
    a(t([(.120, .125, .06, .012), (.135, .120, -.08, .018), (.120, .075, -.200, .020), (.085, .000, -.305, .018), (.045, -.080, -.365, .010)]), .032)                            # hollow temples
    # ---- upper jaw and lower jaw follow the row of teeth
    T = np.linspace(-1, 1, 21); L = tooth_line(T); O = tooth_out(T)
    a(t([(*(p - o * .040 - (0, 0, .078)), .027 - .004 * abs(q)) for p, o, q in zip(L, O, T)], 6), .070, False)
    a(t([(*(p - o * .046 + (0, 0, .090)), .030 + .008 * abs(q)) for p, o, q in zip(L, O, T)], 3), .045, False)
    a(h((0, -.04, .250), (.125, .165, .075)), .05, False)
    a(t([(.0, -.222, .272, .016), (.055, -.214, .270, .018), (.105, -.160, .262, .016), (.135, -.06, .262, .012)]), .040)                                       # a square chin
    a(m((.160, -.075, .005), (.140, .050, .290), .046, (.018, -.010, 0), .5), .040)                    # the muscle that holds it shut: two bellies
    a(m((.158, .010, -.010), (.135, .110, .270), .046, (.018, .010, 0), .5), .036)
    c.cut(h((0, -.085, .125), (.118, .150, .058)), .014, False)                                       # cavity
    c.cut(t([(*(p - o * .012), .030 - .010 * abs(q) ** 3) for p, o, q in zip(L, O, T) if abs(q) < .93], 3), .012, False)
    # ---- the nose has closed to two slits
    c.cut(t([(.014, -.285, .052, .004), (.024, -.268, .026, .009), (.016, -.250, .004, .004)], 6), .012, True)
    # ---- the shared socket
    for k, (p, n, u, l, w) in EYES.items():
        n, u = np.array(n, float), np.array(u, float)
        a(Almond(H(p) - HR @ n * .010, HR @ n, HR @ u, l * 1.03, w * 1.12, .015, 'lid', .10), .050, False)
    for k, (p, n, u, l, w) in EYES.items():
        c.cut(Almond(H(p), HR @ np.array(n, float), HR @ np.array(u, float), l, w, .046, 'cut', .10), .012, False)
    for f in drums().values(): a(f, .002, False)
    M = np.array(MID)                                                                                 # the Y of stretched skin
    for e, r in (((.004, -.222, .030), .017), ((.112, -.158, -.138), .026), ((-.104, -.160, -.142), .026)):
        e = np.array(e); a(t([(*M, .0065), (*(M * .62 + e * .38 + (0, -.010, 0)), .0062), (*(M * .25 + e * .75 + (0, -.004, 0)), .011), (*e, r)], 10), .014, False)


def drums():
    """the eyes: taut blisters of clouded membrane, no pupil, no iris"""
    o = {}
    for k, (p, n, u, l, w) in EYES.items():
        n = HR @ np.array(n, float); n /= np.linalg.norm(n); u = HR @ np.array(u, float)
        o[k] = Ell(H(p) - n * .030, (w * 1.10, .040, l * 1.02), _fr(n, u))
    return o


def _fr(n, u):
    u = u - n * np.dot(n, u); u /= np.linalg.norm(u); return np.stack([np.cross(n, u), n, u], 1)


def teeth():
    """long, flat, crowded, lipless; the rows are separate pieces of the head so that the jaw can open"""
    rng = np.random.default_rng(12); out = []
    for row, n in (('upper', 21), ('lower', 20)):
        s = 1 if row == 'upper' else -1                                                                # upper teeth point to the chin, which is up
        T = np.linspace(-.93, .93, n) + rng.normal(0, .005, n)
        for t in T:
            p, o = tooth_line(t), tooth_out(t); front = 1 - .45 * abs(t) ** 1.5
            ln = .067 * front * rng.uniform(.84, 1.06); w = .0182 * rng.uniform(.84, 1.06) * (1 - .12 * abs(t)); d = np.cross(o, (0, 0, 1))
            tip = p + o * (rng.normal(0, .002) - .003 * (s < 0)) + d * rng.normal(0, .003); tip[2] -= s * (.0024 + rng.uniform(0, .0045))
            root = p - o * .016; root[2] = tip[2] - s * (ln + .022)
            at = lambda q: H(root + (tip - root) * q); ax = HR @ rot(z=rng.normal(0, 7)) @ o
            out.append((row, Tooth(at(0), at(1), ax, w)))
    return out


def full():
    c = body()
    for _, f in teeth(): c.add(f, .0035)
    return c


# lines through the body, for the direction and place of everything on the skin: name -> points
def bones():
    f = lambda p: np.array(p, float); o = {}
    o['trunk'] = f([J['pelvis'], J['loin'], J['chest'], J['withers']]); o['neck'] = f([J['withers'], J['neck'], J['neck2'], J['head']])
    o['head'] = f([H((0, -.02, .26)), H((0, -.02, -.36))])
    for s, n in ((1, '_L'), (-1, '_R')):
        m = lambda *k: f([J[q] for q in k]) * (s, 1, 1)
        o['upperarm' + n] = m('shoulder', 'elbow'); o['forearm' + n] = m('elbow', 'wrist'); o['fist' + n] = m('wrist', 'fist')
        o['thigh' + n] = m('hip', 'knee'); o['shin' + n] = m('knee', 'hock'); o['foot' + n] = m('hock', 'foot')
    return o


if __name__ == '__main__':
    import sys
    out = sys.argv[1]; h = float(sys.argv[2]); c = full(); box = [np.array(eval(q)) for q in sys.argv[3:5]] or [None, None]
    D, lo = c.field(h, *box); v, f = mesh(D, lo, h)
    np.savez(out, v=v.astype(np.float32), f=f.astype(np.int32)); print(D.shape, len(f), v.min(0).round(3), v.max(0).round(3))

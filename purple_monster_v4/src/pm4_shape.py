"""Purple Monster V4: anatomy.

V3's body with a new head (pm4_head), three-taloned claws instead of hands, cloven stumps instead of feet, and hard growths that spread over it like roots. Positions come from the concept sheet (front view: 2.154 mm per pixel, body axis at
x = 350, floor at y = 1250). World frame: Z up, it faces -Y, its left is +X (the right-hand side of the front view). Units are metres.
"""
import numpy as np
from pm4_sdf import *

PX = .002154
def px(x, y): return (x - 350) * PX, (1250 - y) * PX

J = dict(pelvis=(0, .115, 1.24), waist=(0, .095, 1.42), chest=(0, .045, 1.72), neck=(0, .03, 1.98), head=(.012, -.18, 2.07),
         shoulder=(.400, .055, 1.870), elbow=(.530, .045, 1.405), wrist=(.585, -.165, .940), hand=(.592, -.245, .82),
         hip=(.150, .110, 1.215), knee=(.255, -.050, .700), ankle=(.345, .045, .215), foot=(.352, -.12, .075))
from pm4_head import H, HL, HO, HR, HOLLOW, _fr
import pm4_head as HEAD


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
    hand(a); leg(a, c); head(c); growths(c)
    return c


# three heavy talons: one that closes against the other two. (root, bend, end of the flesh) and radii; then the length of the claw and which way it hooks
DIGITS = dict(inner=([(.548, -.222, .872), (.468, -.300, .800), (.434, -.338, .705)], (.052, .050, .040), .150, (.55, .55, -.10)),
              mid=([(.572, -.262, .812), (.562, -.368, .700), (.546, -.400, .592)], (.058, .056, .044), .172, (.0, .80, -.10)),
              outer=([(.636, -.220, .822), (.698, -.290, .712), (.700, -.304, .610)], (.054, .053, .042), .160, (-.30, .75, -.10)))
CLAWS = []


def talon(a, p, d, bend, l, r, flat, side):
    """the end of the limb itself has hardened into a claw: no nail, no fingertip"""
    d = np.array(d, float); d /= np.linalg.norm(d); b = np.array(bend, float); b -= d * (b @ d); b /= np.linalg.norm(b); p = np.array(p, float)
    f = Tube([(*(p - d * r * .55), r * 1.02), (*(p + d * l * .22), r * .92), (*(p + d * l * .50 + b * l * .09), r * .68), (*(p + d * l * .78 + b * l * .26), r * .38), (*(p + d * l * .97 + b * l * .50), r * .10)], 8, squash=(side, flat)); a(f, .006); CLAWS.append(f)


def hand(a):
    w = J['wrist']; a(Tube([(*w, .060), (.592, -.208, .878, .076), (.600, -.238, .815, .066)], 8, squash=((.3, -1, -.4), .84)), .035); a(Ell((.612, -.170, .880), (.052, .044, .070), rot(x=30)), .03)
    for k, (p, r, l, bend) in DIGITS.items():
        p = [np.array(q) for q in p]; m1, m2 = (p[0] + p[1]) / 2, (p[1] + p[2]) / 2
        a(Tube([(*(p[0] * .4 + np.array((.592, -.195, .885)) * .6), r[0] * .85), (*p[0], r[0]), (*m1, r[0] * .90), (*p[1], r[1] * 1.10), (*m2, r[1] * .84), (*p[2], r[2] * 1.02)], 7), .022)
        a(Ell(p[1] + np.array([0, -.016, .014]), (r[1] * .98, r[1] * .98, r[1] * .92)), .018); d = p[2] - p[1]; talon(a, p[2], d, bend, l, r[2] * 1.0, .80, np.cross(d, bend))


def leg(a, c):
    hip, kn, an = [np.array(J[q]) for q in ('hip', 'knee', 'ankle')]
    a(Tube([(*hip, .122), (.195, .045, .985, .112), (*kn, .080)], 10), .05)
    a(muscle((.185, .055, 1.27), (.285, -.065, .735), .082, (.034, -.020, .01), .45), .030); a(muscle((.145, .010, 1.23), (.245, -.105, .745), .090, (.004, -.062, .01), .48), .022); a(muscle((.070, .060, 1.14), (.215, -.060, .720), .080, (-.012, -.020, 0), .42), .026)
    a(muscle((.130, .185, 1.17), (.270, .050, .660), .092, (.020, .050, .0), .42), .026)
    a(Ell((.262, -.118, .705), (.048, .036, .060), rot(x=-8)), .020); a(Ell((.258, -.050, .690), (.074, .066, .070)), .03)              # knee
    a(Tube([(*kn, .086), (.292, -.006, .480, .082), (*an, .068)], 10), .04)
    a(Tube([(.262, -.100, .630, .020), (.292, -.075, .460, .020), (.338, -.015, .260, .018)], 8), .022)                                 # shin bone
    a(muscle((.275, .045, .690), (.345, .092, .270), .080, (.018, .040, .02), .36), .022); a(muscle((.235, .020, .660), (.330, .070, .280), .066, (-.024, .024, .02), .36), .022)
    a(Ell((.392, .035, .205), (.028, .034, .040)), .022); a(Ell((.302, .030, .215), (.026, .034, .040)), .022)
    a(Tube([(*an, .066), (.348, .060, .125, .086), (.345, .085, .062, .080)], 8), .05); a(Tube([(.346, .030, .165, .076), (.350, -.045, .115, .090), (.352, -.100, .080, .084)], 8), .05)     # a broad stump
    for q, l in LOBES: a(Tube(q, 7), .030); d = np.array(q[-1][:3]) - q[-2][:3]; talon(a, q[-1][:3], (d[0], d[1], d[2] * .3), (0, 0, -1), l, q[-1][3] * .96, .80, (0, 0, 1))
    c.cut(Chunk([(x, y, z) for x in (.05, .70) for y in (-.60, .40) for z in (-.30, .0)], .004), .012, True)                                                                      # it stands flat


# the foot splits into two unequal wedges, like a cloven stump
LOBES = [([(.342, -.020, .108, .084), (.318, -.150, .084, .082), (.296, -.250, .058, .059)], .138), ([(.372, -.010, .104, .078), (.430, -.120, .074, .070), (.470, -.196, .050, .047)], .140)]


# hard knots that have grown out of the hide, and the ridges that run from them like roots: (centre, size), then the roots
KNOTS = [((.415, .010, 1.985), .070), ((.335, .085, 2.020), .050), ((.475, .070, 1.930), .046), ((.395, .120, 1.975), .040), ((-.610, -.010, 1.235), .050), ((-.600, .030, 1.310), .036), ((-.622, -.055, 1.165), .030),
         ((-.120, .285, 1.930), .056), ((-.040, .305, 1.850), .044), ((-.170, .265, 1.850), .034), ((.235, .150, 1.150), .042), ((.262, .110, 1.085), .030), ((-.275, -.128, .725), .042), ((-.235, -.130, .765), .026)]
ROOTS = [[(.400, -.030, 1.960, .030), (.430, -.075, 1.850, .025), (.470, -.085, 1.730, .021), (.520, -.070, 1.590, .016), (.560, -.075, 1.460, .010)], [(.345, .020, 2.010, .028), (.240, -.040, 1.965, .022), (.150, -.105, 1.900, .017), (.085, -.150, 1.810, .010)],
         [(.460, .110, 1.930, .026), (.500, .125, 1.800, .021), (.535, .120, 1.660, .015), (.565, .115, 1.540, .009)], [(.330, .140, 1.990, .027), (.230, .215, 1.940, .022), (.130, .262, 1.900, .019), (-.060, .295, 1.920, .024)],
         [(-.160, .275, 1.890, .025), (-.250, .235, 1.780, .020), (-.290, .180, 1.660, .015), (-.285, .120, 1.540, .009)], [(-.050, .300, 1.820, .024), (-.020, .285, 1.680, .018), (-.060, .255, 1.540, .012), (-.040, .235, 1.440, .008)], [(-.130, .260, 1.990, .026), (-.090, .200, 2.080, .024), (-.110, .100, 2.170, .020), (-.150, .000, 2.240, .013)],
         [(-.605, -.020, 1.290, .024), (-.585, .040, 1.420, .020), (-.560, .060, 1.560, .016), (-.520, .070, 1.720, .012), (-.470, .070, 1.870, .009)], [(-.620, -.060, 1.190, .022), (-.625, -.130, 1.080, .018), (-.630, -.180, .980, .013), (-.625, -.215, .890, .008)],
         [(.240, .150, 1.130, .022), (.285, .080, 1.020, .018), (.315, .010, .890, .013), (.320, -.060, .760, .009)], [(-.270, -.125, .690, .022), (-.300, -.095, .560, .018), (-.340, -.070, .420, .014), (-.370, -.060, .290, .010)], [(-.250, -.130, .770, .020), (-.225, -.120, .890, .015), (-.190, -.100, 1.010, .010)]]


GROWN = []


def growths(c):
    rng = np.random.default_rng(12); GROWN.clear(); grow = lambda f, k: (c.add(f, k, False), GROWN.append(f))
    for p, r in ROOTS_ON(c): grow(Tube(p, 6), .016)
    for p, r in KNOTS:
        r = r * 1.18; p = np.array(p); g = np.array([float(c.at(np.array([p + .01 * u], np.float32))[0] - c.at(np.array([p - .01 * u], np.float32))[0]) for u in np.eye(3)]); p = p - g / (np.linalg.norm(g) + 1e-9) * (float(c.at(np.array([p], np.float32))[0]) + r * .08)
        grow(Ell(p, (r, r * .86, r * .92), rot(*rng.uniform(-40, 40, 3))), .022)
        for _ in range(4): o = rng.normal(0, 1, 3); o /= np.linalg.norm(o); q = r * rng.uniform(.38, .62); grow(Ell(p + o * r * .72, (q, q * rng.uniform(.7, 1), q), rot(*rng.uniform(-40, 40, 3))), .009)


def ROOTS_ON(c):
    """the roots laid on the surface, half sunk in"""
    for rows in ROOTS:
        q = curve(rows, 5); P = q[:, :3].copy()
        for _ in range(12):
            d = c.at(P.astype(np.float32)); g = np.stack([c.at((P + .008 * u).astype(np.float32)) - c.at((P - .008 * u).astype(np.float32)) for u in np.eye(3)], 1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; P = P - g * np.clip(d - q[:, 3] * .22, -.02, .02)[:, None]
        yield np.c_[P, q[:, 3] * 1.12], 0


EYES, TEETH, MOUTH = {}, [], None


def head(c):
    """builds the head and leaves the measures of eyes and mouth behind"""
    global MOUTH
    MOUTH, eyes, U, L = HEAD.head(HEAD.Kit(c)); EYES.update(zip(('top', 'right', 'left'), eyes)); TEETH[:] = MOUTH.teeth(U, L); s = __import__('sys').modules[__name__]; s.UPPER, s.LOWER = U, L


def ready():
    """the measures of the head, for steps that do not need the body itself"""
    if not EYES: body()


def teeth(): ready(); return TEETH


def eyeballs():
    """dead and shrivelled, sunk deep"""
    ready(); return [Ell(H(np.array(p) - np.array(n) * d), (w * 1.05, .028, l * 1.05), HR @ _fr(np.array(n)) @ rot(y=tl)) for (p, n, w, l, tl), d in zip(EYES.values(), (.052, .061, .055))]


def bones():
    f = lambda p: np.array(p, float); o = dict(trunk=f([J['pelvis'], J['waist'], J['chest'], J['neck']]), head=f([H((0, .03, .20)), H((0, -.02, -.02)), H((0, -.05, -.30))]))
    for s, n in ((1, '_L'), (-1, '_R')):
        m = lambda *k: f([J[q] for q in k]) * (s, 1, 1)
        o['upperarm' + n] = m('shoulder', 'elbow'); o['forearm' + n] = m('elbow', 'wrist'); o['hand' + n] = f([J['wrist'], (.594, -.245, .82), (.580, -.350, .62)]) * (s, 1, 1)
        o['thigh' + n] = m('hip', 'knee'); o['shin' + n] = m('knee', 'ankle'); o['foot' + n] = m('ankle', 'foot')
    return o


if __name__ == '__main__':                                                                        # the bare anatomy, for a first look
    import sys
    c = body()
    for f in eyeballs(): c.add(f, .002)
    for _, f in teeth(): c.add(f, .003)
    h = float(sys.argv[2]); D, lo = c.field(h); v, f = mesh(D, lo, h); np.savez(sys.argv[1], v=v.astype(np.float32), f=f.astype(np.int32)); print(D.shape, len(f), v.min(0).round(3), v.max(0).round(3))

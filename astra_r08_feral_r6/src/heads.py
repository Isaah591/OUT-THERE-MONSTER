"""ASTRA R08, feral rework, sixth round: head C, the wrung skull, with a jaw that works.  The design as plain numbers.
Head space: u to his left, v forward, w up, metres, zero between the eyes.  The skull is drawn straight here and wrung afterwards (`wring`).
The order: his right half still wears the iron (brow, lip guard, cheek guard, jaw plate), his left half is the bare skull (dome, eye socket, cheekbone, upper jaw, lower jaw).  One row of teeth in each jaw, each tooth in its own socket.
Three parts that fit into one another: U the skull with everything that is fixed to it, L the lower jaw with everything that is fixed to it, S the muscles and the throat between them."""
import numpy as np
A = lambda *p: np.array(p, float)
R_ = lambda d: d / np.linalg.norm(d)


def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def wring(p):
    """C's movement: skull turned 17 degrees one way, lower jaw 7 the other, and the jaw torn 2 cm further open"""
    p = np.atleast_2d(np.array(p, float))[:, :3].copy(); drop = -.022 * step(-.22, -.42, p[:, 2]); t = np.radians(-17 * step(-.36, -.10, p[:, 2]) + 7 * step(-.22, -.42, p[:, 2])); c = -.06 + (-.34) * step(-.10, -.40, p[:, 2]); u, w = p[:, 0], p[:, 2] - c; p[:, 0], p[:, 2] = u * np.cos(t) + w * np.sin(t), -u * np.sin(t) + w * np.cos(t) + c + drop; return p


def along(p, d): """a direction at a place, carried along"""; d = np.array(d, float); e = wring(np.array(p) + .01 * d / np.linalg.norm(d))[0] - wring(p)[0]; return e / np.linalg.norm(e)


def arch(P, n=400):
    """a smooth curve through points; f(angle round the head, 0 = front, 90 = his left) -> place, outward direction (flat)"""
    import r_lib as R
    L = R.spline(np.array(P, float), n); a = np.degrees(np.arctan2(L[:, 0], L[:, 1] + .08)); o = np.argsort(a); a, L = a[o], L[o]
    def f(x): g = lambda y: np.array([np.interp(y, a, L[:, k]) for k in range(3)]); e = g(min(x + 1.5, a[-1])) - g(max(x - 1.5, a[0])) if a[0] < x < a[-1] else g(a[-1]) - g(a[-1] - 3) if x >= a[-1] else g(a[0] + 3) - g(a[0]); n_ = np.cross((0, 0, 1.), e); return g(x), n_ / np.linalg.norm(n_)
    return f


U = arch([(-.184, -.17, -.130), (-.174, -.03, -.136), (-.110, .108, -.138), (-.010, .188, -.142), (.096, .124, -.116), (.172, .002, -.076), (.186, -.18, -.056)])
LR, LL = arch([(-.202, -.195, -.285), (-.170, -.065, -.392), (-.106, .050, -.452), (-.030, .110, -.466)]), arch([(.036, .128, -.518), (.110, .078, -.506), (.180, -.050, -.432), (.212, -.190, -.304)])
JR, JL = (-.202, -.205, -.290), (.210, -.235, -.300)          # the two joints of the jaw (straight head); the jaw turns about the line through them and does nothing else
SHUT, WIDE = 34., 9.                                         # degrees from the pose he is modelled in: up until the mouth is shut, down until it is wide open
# the teeth, one by one: angle round the head, length, thickness, lean outwards, lean sideways, bend (+ out, - in), shape (see g_teeth.shape)
# first the row that gives the mouth its order: a few giants with room round them, and between them teeth that have grown wrong
UPPER = [(-115.644, 0.13, 0.018, 0.1401, -0.0429, -0.1057, 'hooked'), (-90.4031, 0.26, 0.0212, 0.2874, -0.6806, -0.0042, 'kinked'), (-53.3244, 0.1, 0.0229, 0.8, -0.397, 0.0163, 'slab'), (-30.4444, 0.39, 0.0311, 0.8358, 0.0185, 0.0367, 'sabre'), (-2.575, 0.215, 0.0149, 0.4827, -0.3146, 0.0596, 'cork'), (-15.8836, 0.33, 0.0248, 0.5588, -0.4055, -0.0402, 'blade'),
    (6.2213, 0.26, 0.0212, 0.6596, -0.1803, 0.0689, 'fork'), (18.4817, 0.46, 0.0338, 0.5653, -0.35, 0.0201, 'plain'), (33.4192, 0.235, 0.0171, 0.7572, -0.3471, -0.036, 'kinked'), (52.8922, 0.42, 0.0288, 0.958, -0.275, 0.0335, 'fused'), (74.7505, 0.125, 0.0238, 0.657, -0.0326, 0.0015, 'slab'), (94.3419, 0.31, 0.0221, 0.5767, -0.0669, 0.027, 'knot')]
LOWER_R = [(-92.1685, 0.13, 0.0165, -0.1901, -0.0239, 0.0491, 'hooked'), (-59.9337, 0.26, 0.0216, -0.383, -0.3749, -0.0606, 'kinked'), (-29.982, 0.1, 0.0201, -0.064, -0.1451, -0.0612, 'slab'), (-6.3589, 0.25, 0.0184, 0.0856, -0.2225, -0.0164, 'cork')]
LOWER_L = [(9.6536, 0.13, 0.025, 0.0945, 0.1395, 0.0037, 'snapped'), (41.5848, 0.385, 0.0322, -0.0756, -0.1745, -0.05, 'knot'), (62.2379, 0.19, 0.0184, 0.417, -0.1562, 0.079, 'hooked'), (81.9103, 0.3, 0.0243, 0.4608, 0.0053, 0.0662, 'fork'), (107.4, 0.095, 0.02, 0.0605, 0.1528, 0.0012, 'snapped'), (97.5396, 0.225, 0.0165, -0.1721, 0.3442, 0.0724, 'cork')]
# then the needles: long, thin, dark, in the gaps behind the row (the last number: how far behind it they come out of the gum)
NEEDLE_U = [(-102.225, 0.228, 0.0108, -0.1082, 0.2334, 0.0382, 0.0201), (-74.412, 0.2179, 0.0119, -0.3957, 0.2316, 0.1062, 0.0297), (-22.1188, 0.331, 0.013, -0.57, -0.0021, 0.0003, 0.034), (12.9338, 0.285, 0.0113, -0.3947, -0.3047, 0.15, 0.034),
    (16.1605, 0.228, 0.0103, 0.2754, 0.1583, 0.15, 0.0339), (26.0911, 0.295, 0.0135, -0.5617, -0.1831, 0.0893, 0.034), (35.8335, 0.274, 0.0113, 0.244, -0.0286, 0.0596, 0.034), (59.3015, 0.308, 0.0124, -0.1439, -0.5819, 0.14, 0.0324)]
NEEDLE_R = [(-80.5199, 0.205, 0.0108, -0.2888, 0.2178, 0.0548, 0.022), (-46.3681, 0.239, 0.0119, -0.499, -0.1777, 0.0044, 0.034), (-14.3766, 0.274, 0.0108, -0.6222, 0.0148, 0.0446, 0.034)]
NEEDLE_L = [(23.2955, 0.285, 0.0119, -0.2592, 0.3044, 0.047, 0.0219), (55.5493, 0.228, 0.0108, -0.3456, -0.1455, 0.1294, 0.0338), (74.2319, 0.262, 0.0119, -0.5432, -0.1287, -0.0155, 0.0319), (88.0165, 0.205, 0.0108, -0.3431, 0.1003, 0.0339, 0.0328)]
LEFT_OUT = (24, 26)                                          # two needles of the upper jaw that had no way past the lower teeth when the mouth shuts (numbered like all others, so that the rest keep their shapes)
# and the ones that came through where no tooth belongs and grew across the others: place, direction, length, thickness, bend, its direction, shape, jaw
STRAY = [(A(0.1460, 0.1160, -0.0631), A(-0.4015, 0.8946, -0.1962), 0.25, 0.0155, 0.03, A(0.0000, -0.3000, -1.0000), 'sabre', 'upper')]


def one(jaw, f, T, row, i):
    """a tooth of a row as it stands in the straight head; its chance numbers depend only on its own number"""
    a, L, r, ou, al, be = T[:6]; p, n = f(a); e = np.cross((0, 0, 1.), n); d = A(0, 0, -1. if jaw == 'upper' else 1.) + n * ou + e * al; needle = row == 'needle'
    return dict(p=p - n * (T[6] if needle else 0), d=d / np.linalg.norm(d), L=L, r=r, bend=be * L, bd=n + np.random.default_rng(300 + i).normal(0, .25, 3), jaw=jaw, kind='needle' if needle else T[6], ang=a, row=row, no=i)


def teeth():
    o = []
    for f, T, jaw, row in ((U, UPPER, 'upper', 'row'), (LR, LOWER_R, 'lower', 'row'), (LL, LOWER_L, 'lower', 'row'), (U, NEEDLE_U, 'upper', 'needle'), (LR, NEEDLE_R, 'lower', 'needle'), (LL, NEEDLE_L, 'lower', 'needle')):
        for t in T: o.append(one(jaw, f, t, row, len(o)))
    for p, d, L, r, be, bd, kind, jaw in STRAY: o.append(dict(p=p, d=d / np.linalg.norm(d), L=L, r=r, bend=be, bd=bd, jaw=jaw, kind=kind, ang=-200, row='stray', no=len(o)))
    # the one that does not fit: a tusk of the lower jaw, grown up past the outside of his cheek to the eye it has pierced
    o.append(dict(p=A(-0.2160, -0.0381, -0.4480), d=R_(A(-0.5264, 0.2194, 0.8214)), L=.405, r=.0318, bend=.10, bd=A(1, .1, 0), jaw='lower', kind='plain', ang=-100, row='tusk', no=len(o))); return [t for t in o if t['no'] not in LEFT_OUT]


def design(name='C'):
    S = dict(at=(-.058, -1.325, 2.470), turn=(7, 3, -5), seed=6, scale=.90)
    S['hull'] = [dict(P=[(0, .0, .066, .066), (0, -.12, .090, .092), (0, -.24, .085, .100), (0, -.34, .030, .092)]), dict(P=[(.080, -.005, .054, .064), (.100, -.11, .062, .088), (.075, -.26, .045, .095)]), dict(P=[(-.080, -.005, .042, .064), (-.100, -.11, .050, .088), (-.075, -.26, .040, .095)]),
        dict(P=[(-.180, -.005, .026, .030), (-.100, .055, .034, .034), (.0, .078, .044, .034), (.098, .060, .062, .036), (.184, -.005, .072, .033)], k=.022), dict(P=[(-.050, .01, -.05, .062), (.050, .01, -.04, .062)], k=.03), dict(P=[(.0, .045, -.005, .044), (-.002, .108, -.055, .046), (-.008, .158, -.100, .043)], k=.03),
        dict(P=[(-.182, -.14, -.100, .032), (-.162, -.01, -.104, .036), (-.100, .105, -.102, .038), (-.010, .180, -.106, .038), (.086, .120, -.082, .038), (.160, .005, -.044, .035), (.180, -.14, -.030, .030)], k=.022), dict(P=[(-.15, -.20, -.06, .062), (-.10, -.29, -.10, .078)]), dict(P=[(.145, -.20, -.02, .058), (.10, -.29, -.08, .078)]), dict(P=[(0, -.30, -.08, .10), (0, -.25, -.20, .09)]),
        dict(P=[(-.150, -.240, -.080, .034), (-.196, -.222, -.150, .028), (-.204, -.215, -.220, .027), (*JR, .0440)], k=.014), dict(P=[(.150, -.245, -.050, .034), (.198, -.240, -.120, .024), (.208, -.248, -.210, .022), (*JL, .0420)], k=.014)]          # a strut of the skull on each side carries the joint of the jaw, as in reptiles
    jr = [JR, (-.201, -.170, -.352), (-.166, -.070, -.424), (-.104, .040, -.482), (-.030, .098, -.494)]; jl = [(.034, .118, -.546), (.108, .070, -.536), (.178, -.055, -.464), (.209, -.175, -.376), JL]
    S['jaw'] = [dict(P=[(*p, r) for p, r in zip(jr, (.034, .033, .036, .036, .030))], k=.02), dict(P=[(*p, r) for p, r in zip(jl, (.030, .036, .036, .033, .033))], k=.02), dict(P=[(p[0] * .97, p[1] - .020, p[2] - .050, r) for p, r in zip(jr[1:], (.024, .032, .034, .027))], k=.02), dict(P=[(p[0] * .97, p[1] - .022, p[2] - .054, r) for p, r in zip(jl[:4], (.026, .033, .031, .026))], k=.02)]
    # the eye of round 4, number for number: ball, iris, socket, the ring of muscle round it
    er, el = A(-.096, .006, -.016), A(.104, .010, .006); S['eyes'] = [dict(c=tuple(wring(el)[0]), r=.049, iris=.44, look=(-.07, 1, -.05), kind=1)]
    S['cuts'] = [dict(c=(-.098, .085, -.016), r=(.052, .105, .034), turn=(0, 0, 18), iron=.0), dict(c=(.108, .082, .005), r=(.064, .105, .045), turn=(0, 0, -17), iron=-.004, rough=.003, dk=-.010), dict(c=(-.040, .165, -.056), r=(.014, .055, .030), turn=(0, 0, -16)), dict(c=(.047, .160, -.040), r=(.023, .060, .036), turn=(0, 0, 24), rough=.002, dk=-.012), dict(c=(0, .03, -.305), r=(.135, .255, .185), iron=-.05, rough=.004, dark=False, on='UL'), dict(c=(.0, .020, -.125), r=(.088, .105, .082), iron=-.05, rough=.004, dk=.012)]          # the last one: the roof of the mouth, high enough for the lower teeth
    S['teeth'] = teeth()
    # the bare half: where the skull itself is the surface
    S['bare'] = [dict(c=(.115, -.085, .125), r=(.115, .175, .085), on='up'), dict(c=(.130, .070, -.018), r=(.100, .130, .030), on='up'), dict(c=(.150, .03, .065), r=(.060, .070, .050), on='up'), dict(c=(.155, -.07, -.455), r=(.135, .245, .088), on='jaw')]
    S['bone'] = [dict(P=[(.092, .122, -.046, .014), (.158, .052, -.034, .021), (.198, -.030, -.014, .022), (.208, -.130, .004, .019), (.182, -.205, .012, .024)]), dict(P=[(.178, .020, .072, .017), (.196, .004, .022, .017), (.176, .035, -.026, .019)])]
    S['rings'] = [dict(P=[(.108 + .056 * np.cos(a) * (1 + .05 * np.sin(3 * a)), .046 - .024 * np.cos(a) + .008 * np.sin(2 * a), .006 + .016 * np.cos(a) + .038 * np.sin(a), .0070 + .0025 * np.sin(2 * a + 1)) for a in np.linspace(.3, 2 * np.pi + .3, 14)])]
    m = S['mus'] = []
    # temple muscle: one fan that runs together under the cheekbone
    for i, (a, b) in enumerate((((.150, .005, .100), .0), ((.168, -.045, .112), .25), ((.172, -.100, .112), .5), ((.164, -.155, .104), .75), ((.150, -.205, .088), 1.))): m.append(dict(P=[(*a, .016), (.188 - .006 * b, -.050 - .11 * b, .050, .020), (.186, -.082 - .070 * b, -.010, .016), (.187, -.140 - .035 * b, -.072, .013)], k=.005))
    # the cheek: short bundles between the cheekbone and the tooth sockets, one of them torn through; and the one that lifted the lip, along the iron of the nose
    for P in ([(.060, .140, -.030, .010), (.052, .156, -.070, .017), (.050, .152, -.118, .009)], [(.092, .118, -.050, .010), (.090, .128, -.076, .013), (.088, .124, -.104, .007)], [(.128, .084, -.046, .010), (.130, .090, -.066, .013), (.134, .078, -.088, .006)], [(.158, .046, -.040, .010), (.163, .046, -.058, .012), (.166, .036, -.070, .004)], [(.186, -.006, -.026, .010), (.190, -.012, -.044, .012), (.188, -.022, -.064, .006)]): m.append(dict(P=P, k=.003))
    # what is left of the cheek on the lower jaw: torn off along the bone
    for a in np.linspace(0, 1, 7): p = A(.075, .078, -.580) * (1 - a) + A(.208, -.170, -.430) * a; m.append(dict(P=[(*(p + A(-.010, -.03, -.030)), .016), (*(p + A(.004, .002, .0)), .014), (*(p + A(.006, .006, .024 + .016 * np.sin(9 * a))), .004)], k=.004, on='L'))
    # the chewing muscle that is torn in two: one stump stays on the skull, one on the jaw
    m.append(dict(P=[(.196, -.056, -.020, .011), (.203, -.068, -.058, .015), (.204, -.072, -.092, .010), (.209, -.074, -.118, .003)], k=.004)); m.append(dict(P=[(.205, -.118, -.420, .013), (.210, -.112, -.378, .018), (.211, -.104, -.344, .010), (.217, -.096, -.322, .003)], k=.004, on='L'))
    # S: what runs from the skull to the jaw and moves with both; each begins deep in the skull and ends deep in the jaw.  f, t: where along it the stretch begins and ends
    for P in ([(.190, -.150, .006, .014), (.205, -.176, -.110, .024), (.213, -.180, -.230, .022), (.214, -.165, -.335, .016), (.203, -.140, -.408, .014)], [(.190, -.200, .004, .014), (.212, -.212, -.110, .022), (.227, -.215, -.220, .019), (.227, -.200, -.310, .015), (.208, -.170, -.388, .014)], [(-.168, -.150, -.060, .018), (-.190, -.170, -.180, .019), (-.198, -.168, -.285, .018), (-.190, -.134, -.388, .016)], [(-.165, -.200, -.050, .018), (-.182, -.208, -.170, .019), (-.184, -.200, -.280, .018), (-.184, -.160, -.372, .016)]): m.append(dict(P=P, k=.004, on='S'))
    S['bone'].append(dict(P=[(.196, -.236, -.095, .021), (.206, -.250, -.200, .019), (.210, -.244, -.268, .028)])); S['bone'].append(dict(P=[(.200, -.140, -.410, .028), (.209, -.185, -.366, .027), (*JL, .032)], on='L'))
    for k in range(3): m.append(dict(P=[(-.036 + .004 * k, .088 - .034 * k, -.500 - .018 * k, .010), (.001, .098 - .034 * k, -.530 - .014 * k, .0050 + .0012 * k), (.040, .102 - .032 * k, -.554 - .014 * k, .010)], on='L'))          # what still spans the broken chin
    for sd in (-1, 1):
        for k, t in enumerate(np.linspace(0, 1, 6)): m.append(dict(P=[(sd * (.150 - .05 * t), -.26 - .05 * t, .07 - .02 * t, .022), (sd * (.150 - .05 * t), -.315, -.05, .026), (sd * (.155 - .03 * t), -.30, -.20, .024)]))
    # the throat: a closed dark wall behind the teeth, so that every tooth stands against black and the far row is not seen through the near one; it runs from the skull to the floor of the mouth and folds as the jaw moves
    S['throat'] = [dict(P=[(x, -.215 + .1 * abs(x), -.10, .045), (x * 1.05, -.232, -.22, .046), (x * 1.0, -.212, -.33, .046), (x * .92, -.165, -.445, .044)], on='S') for x in np.linspace(-.13, .13, 7)] + [dict(P=[(0, -.18, -.445, .066), (.005, -.05, -.520, .052), (.010, .040, -.548, .032)], k=.03, on='L'), dict(P=[(-.135, -.05, -.485, .026), (0, .0, -.548, .030), (.135, -.05, -.500, .026)], on='L')]
    S['gum'] = []; i = S['iron'] = []; pl = lambda name_, P, **k: i.append(dict(n_=name_, P=P, **k))
    # the iron he still wears: few, large pieces with one clear outline each
    pl('crownR', [(.006, .070, .130), (-.060, .070, .120), (-.150, .025, .100), (-.196, -.055, .085), (-.198, -.150, .075), (-.135, -.190, .140), (-.030, -.165, .190), (.012, -.060, .188)], off=.015, th=.012, flat=.35, on='up', tilt=(-.05, -.16, 0), peel=.008, jag=.8)
    pl('backR', [(-.012, -.130, .185), (-.110, -.150, .150), (-.190, -.170, .060), (-.180, -.290, .030), (-.110, -.360, .060), (-.020, -.320, .150)], off=.018, th=.011, flat=.5, on='up', tilt=(0, -.30, 0), peel=.012)
    pl('backL', [(.020, -.190, .186), (.090, -.200, .150), (.150, -.225, .100), (.140, -.290, .080), (.080, -.350, .090), (.022, -.300, .160)], off=.022, th=.011, flat=.55, on='up', tilt=(.05, -.42, 0), peel=.012)
    pl('crownL', [(.050, -.070, .180), (.100, -.060, .160), (.140, -.110, .135), (.130, -.190, .125), (.080, -.210, .165), (.040, -.150, .190)], off=.016, th=.011, flat=.5, on='up', tilt=(.05, -.30, 0), peel=.010, jag=.9)
    pl('napeR', [(.0, -.300, .150), (-.100, -.300, .100), (-.160, -.310, .0), (-.100, -.385, -.010), (-.010, -.395, .060)], off=.020, th=.011, flat=.5, on='up', tilt=(0, -.35, 0), peel=.015)
    pl('napeL', [(.010, -.290, .150), (.090, -.290, .110), (.150, -.305, .030), (.090, -.375, .020), (.010, -.385, .070)], off=.026, th=.011, flat=.5, on='up', tilt=(0, -.45, 0), peel=.018)
    pl('browR', [(.004, .125, .066), (-.040, .120, .084), (-.066, .110, .122), (-.120, .075, .104), (-.170, .030, .118), (-.226, -.020, .096), (-.222, -.010, .030), (-.165, .050, .020), (-.098, .100, .006), (-.040, .128, -.014), (.004, .132, .010)], off=.004, th=.019, flat=.92, on='up', n=(-.34, .86, .38), loose=True, whole=True, jag=.55)
    pl('browL', [(.000, .128, .070), (.030, .122, .104), (.084, .095, .116), (.120, .070, .146), (.180, .025, .150), (.236, -.025, .150), (.226, -.018, .104), (.172, .040, .070), (.118, .082, .052), (.080, .108, .026), (.036, .128, .008), (.006, .135, .000)], off=.008, th=.019, flat=.92, on='up', n=(.42, .84, .34), loose=True, whole=True, jag=.55)
    e_ = lambda u, t: (u, .140 + .140 * t, .070 - .340 * t); pl('blade', [e_(*x) for x in ((-.036, -.02), (.034, -.02), (.026, .16), (.030, .34), (.018, .50), (.006, .66), (-.010, .80), (-.022, .62), (-.032, .46), (-.030, .30), (-.038, .14))], off=0., th=.016, flat=1., n=(0, .925, .381), loose=True, whole=True, jag=.35)
    un = lambda *v: A(*v) / np.linalg.norm(v); flat = lambda P, n, c: [(u, c[1] - (n[0] * (u - c[0]) + n[2] * (w - c[2])) / n[1], w) for u, w in P]          # outlines drawn from the front on a flat sheet
    pl('lipR1', flat([(-.012, -.040), (-.006, -.090), (-.020, -.128), (-.046, -.112), (-.066, -.130), (-.092, -.112), (-.116, -.128), (-.138, -.110), (-.146, -.056), (-.118, -.036), (-.066, -.048)], un(-.68, .73, .03), A(-.07, .176, -.08)), off=.0, th=.017, flat=1., n=un(-.68, .73, .03), loose=True, whole=True, jag=.40)
    pl('lipR2', flat([(-.122, -.046), (-.126, -.100), (-.150, -.126), (-.172, -.108), (-.192, -.122), (-.206, -.060), (-.196, -.018), (-.160, -.030)], un(-.88, .46, .08), A(-.165, .035, -.075)), off=.010, th=.015, flat=1., n=un(-.88, .46, .08), loose=True, whole=True, jag=.45)
    pl('guardR', [(-.196, -.045, .070), (-.206, -.100, .092), (-.200, -.195, .078), (-.198, -.245, -.030), (-.205, -.245, -.170), (-.206, -.205, -.290), (-.204, -.140, -.318), (-.198, -.095, -.240), (-.192, -.082, -.130), (-.196, -.060, -.040)], off=.026, th=.013, flat=.60, on='up', n=(-1, .10, .05), peel=.006, jag=.6, tilt=(0, 0, -.045))
    pl('jawR2', [(-.206, -.196, -.338), (-.206, -.130, -.362), (-.182, -.055, -.408), (-.150, -.018, -.424), (-.146, -.028, -.535), (-.180, -.085, -.500), (-.204, -.185, -.420)], off=.010, th=.013, flat=.75, on='jaw', n=un(-.93, .32, -.10), jag=.45)
    pl('jawR1', [(-.168, -.018, -.420), (-.146, .010, -.446), (-.120, .040, -.442), (-.096, .068, -.466), (-.070, .092, -.460), (-.046, .108, -.482), (-.024, .124, -.472), (-.034, .110, -.580), (-.072, .070, -.604), (-.120, .012, -.588), (-.160, -.030, -.545)], off=.014, th=.016, flat=.75, on='jaw', n=un(-.66, .73, -.12), jag=.45)
    pl('jawL', [(.070, .078, -.586), (.112, .046, -.572), (.160, -.020, -.530), (.196, -.100, -.462), (.206, -.150, -.440), (.196, -.120, -.505), (.160, -.050, -.590), (.110, .012, -.632), (.074, .050, -.640)], off=.012, th=.013, flat=.45, on='jaw', jag=.8)
    c = wring(er)[0]; S['rods'] = [dict(a=tuple(c + A(.02, -.06, -.02)), b=tuple(c + A(-.135, .225, .105)), r=.0205, k='rebar')] + [dict(a=tuple(wring(a)[0]), b=tuple(wring(b)[0]), r=r, k=k) for a, b, r, k in (((.050, -.16, .150), (.085, -.260, .290), .0210, 'pipe'), ((.165, -.060, .085), (.255, .000, .190), .0185, 'rebar'))]
    S['cracks'] = [[(-.07, .13, .05), (-.085, .11, .08), (-.06, .08, .12)], [(.12, .11, .07), (.13, .08, .10), (.11, .06, .13)], [(-.06, .02, .17), (-.10, -.08, .15), (-.07, -.16, .17)], [(-.20, -.06, .04), (-.20, -.12, .0), (-.20, -.17, -.12)], [(-.11, .03, -.455), (-.10, .01, -.55), 'L']]
    S['splits'] = [[(.03, -.02, .18), (.07, -.06, .175), (.10, -.05, .16), (.15, -.09, .12)], [(.07, -.06, .175), (.06, -.13, .18), (.09, -.18, .165)], [(.15, .02, -.05), (.13, .05, -.07), (.14, .03, -.09)], [(.17, -.05, -.47), (.15, -.03, -.50), (.16, -.06, -.53), 'L']]          # cracks in the bare skull
    return S

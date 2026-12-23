"""Purple Monster V1: anatomy.

Everything here is measured from the concept sheet (front panel: 2.154 mm per pixel for a 2.40 m creature, body axis at
x = 350 px, floor at y = 1250 px; the side and back panels give the depth and the stance).
World frame: Z up, the creature faces -Y, its left is +X. Units are metres.

`body(P)` returns the distance to the inner body (the charcoal flesh under the torn tissue), `segment(P)` says which bone a
point belongs to and which way the tissue flows there, `cavities(P)` is the hollow of the sockets and the mouth.
"""
import numpy as np

HEIGHT = 2.40
S = (1, -1)

# ------------------------------------------------------------------------------------------------ joints (left side, +X)
JOINT = {
    'pelvis': (0, .115, 1.24), 'waist': (0, .095, 1.42), 'chest': (0, .035, 1.72), 'neck': (0, .02, 1.97),
    'head': (0, -.165, 2.055),
    'shoulder': (.405, .055, 1.875), 'elbow': (.535, .035, 1.40), 'wrist': (.582, -.175, .935),
    'hip': (.155, .110, 1.225), 'knee': (.262, -.055, .70), 'ankle': (.340, .040, .215),
}
J = {k: np.array(v, float) for k, v in JOINT.items()}


def side(v, s):
    v = np.array(v, float)
    return v * (s, 1, 1)


# ------------------------------------------------------------------------------------------------ head frame
HEAD_O = np.array([0, -.262, 2.122])
PITCH = np.radians(13.0)                         # the face looks slightly down
_c, _s = np.cos(PITCH), np.sin(PITCH)
HEAD_R = np.array([[1, 0, 0], [0, _c, -_s], [0, _s, _c]])   # local -> world: tips the brow forward, the jaw back


def head_world(q):
    return np.asarray(q, float) @ HEAD_R.T + HEAD_O


def head_local(P):
    return (P - HEAD_O) @ HEAD_R


# ------------------------------------------------------------------------------------------------ primitives
def smin(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - h * h * k * .25


class Cone:
    def __init__(self, a, b, ra, rb, flat=None):
        self.a, self.b, self.ra, self.rb = np.array(a, float), np.array(b, float), ra, rb
        self.c = (self.a + self.b) / 2
        self.R = np.linalg.norm(self.b - self.a) / 2 + max(ra, rb)

    def __call__(self, P):
        ab = self.b - self.a
        t = np.clip(((P - self.a) @ ab) / (ab @ ab), 0, 1)
        q = P - self.a - t[:, None] * ab
        return np.sqrt((q * q).sum(1)) - (self.ra + (self.rb - self.ra) * t)


class Ell:
    def __init__(self, c, r, rot=None):
        self.c, self.r = np.array(c, float), np.array(r, float)
        self.M = np.eye(3) if rot is None else rot
        self.R = max(r)

    def __call__(self, P):
        q = (P - self.c) @ self.M
        k0 = np.sqrt(((q / self.r) ** 2).sum(1))
        k1 = np.sqrt(((q / self.r ** 2) ** 2).sum(1)) + 1e-9
        return k0 * (k0 - 1) / k1


def rotx(a):
    a = np.radians(a)
    return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])


def chain(pts, rad):
    return [Cone(pts[i], pts[i + 1], rad[i], rad[i + 1]) for i in range(len(pts) - 1)]


# ------------------------------------------------------------------------------------------------ hands and feet
# thumb and three long fingers: the digits the concept shows on both hands. Each is (root, joint, joint, tip).
DIGITS = {
    'thumb': [(.545, -.232, .888), (.462, -.300, .852), (.412, -.316, .762), (.446, -.302, .668)],
    'index': [(.534, -.294, .815), (.538, -.374, .706), (.536, -.374, .586), (.456, -.330, .516)],
    'mid':   [(.600, -.264, .800), (.656, -.326, .682), (.634, -.330, .552), (.544, -.272, .486)],
    'outer': [(.642, -.200, .815), (.708, -.214, .700), (.690, -.206, .574), (.618, -.158, .514)],
}
DIGIT_R = {'thumb': (.0225, .0185, .0140, .0045), 'index': (.0215, .0185, .0145, .0045),
           'mid': (.0225, .0195, .0155, .0050), 'outer': (.0210, .0175, .0135, .0045)}
# measured in the concept's front view the fingertips end about 0.56 m above the floor
DIGITS = {k: [(x, y, z if z > .83 else .83 - (.83 - z) * .78) for x, y, z in p] for k, p in DIGITS.items()}
# the feet flare into ragged, root-like toes
TOES = {
    't_in':   [(.310, -.050, .125), (.246, -.165, .082), (.214, -.262, .018)],
    't_mid':  [(.350, -.070, .130), (.346, -.215, .086), (.338, -.335, .018)],
    't_out':  [(.392, -.050, .130), (.462, -.178, .080), (.496, -.276, .018)],
    's_out':  [(.400, .010, .140), (.500, -.018, .078), (.568, -.050, .016)],
    's_in':   [(.300, .010, .135), (.224, .020, .076), (.172, .004, .016)],
    'heel_a': [(.330, .070, .125), (.292, .160, .070), (.268, .232, .016)],
    'heel_b': [(.380, .070, .125), (.440, .152, .070), (.466, .214, .016)],
}
TOE_R = (.046, .031, .010)

_rj = np.random.default_rng(31)
JIT = {(s, k): _rj.normal(0, 1, (4, 3)) for s in S for k in list(DIGITS) + list(TOES)}


def digit(name, s):
    p = np.array(DIGITS[name], float)
    j = JIT[(s, name)] * np.array([0, .006, .008, .010])[:, None]
    return (p + j) * (s, 1, 1)


def knuckled(p, r):
    """thinner between the joints, so that the joints stand out"""
    P, R = [p[0]], [r[0]]
    for i in range(3):
        P += [(p[i] + p[i + 1]) / 2, p[i + 1]]; R += [(r[i] + r[i + 1]) / 2 * (.76 if i < 2 else .90), r[i + 1]]
    q = p[3] - (p[2] + p[3]) / 2                             # every digit runs out to a crooked point
    P.append(p[3] + q / np.linalg.norm(q) * .026 + np.array([0, .004, -.006])); R.append(.0012)
    return P, R


def toe(name, s):
    p = np.array(TOES[name], float)
    j = JIT[(s, name)][:3] * np.array([0, .010, .016])[:, None]
    p = p + j
    p[2, 2] = .016
    return p * (s, 1, 1)


# ------------------------------------------------------------------------------------------------ jaw
JAW = [(-.098, .020, -.105), (-.088, -.030, -.185), (-.060, -.082, -.258), (-.030, -.122, -.296), (.002, -.136, -.310),
       (.030, -.120, -.294), (.060, -.078, -.256), (.088, -.026, -.182), (.098, .020, -.105)]
JAW_R = [.026, .017, .0140, .013, .013, .013, .0140, .017, .026]


def gape(p):
    """opens the mouth: everything that hangs from the jaw goes down and slightly outwards (head frame)"""
    p = np.array(p, float); k = np.clip((-p[2] - .175) / .065, 0, 1)
    return np.array([p[0] * (1 + .10 * k), p[1] - .004 * k, p[2] - .024 * k])


JAW = [tuple(gape(p)) for p in JAW]


# ------------------------------------------------------------------------------------------------ the inner body
def groups():
    """[(name, blend inside the group, blend to the body so far, primitives)]"""
    g = []
    g.append(('torso', .055, .05, [
        Ell((0, .035, 1.735), (.222, .178, .235), rotx(12)),
        Ell((0, .125, 1.885), (.235, .150, .170), rotx(20)),                     # hunched upper back
        Ell((.095, -.085, 1.790), (.135, .062, .105), rotx(10)), Ell((-.095, -.085, 1.790), (.135, .062, .105), rotx(10)),
        Ell((0, -.070, 1.660), (.165, .070, .110)),
        Cone((.03, .075, 2.000), (.335, .062, 1.950), .088, .070), Cone((-.03, .075, 2.000), (-.335, .062, 1.950), .088, .070),
        Cone((-.030, .055, 1.585), (-.026, .100, 1.345), .126, .120), Cone((.030, .055, 1.585), (.026, .100, 1.345), .126, .120),
        Ell((0, .112, 1.245), (.158, .128, .120)),
        Cone((0, .055, 1.265), (0, .062, 1.115), .088, .050),
        Ell((.072, .155, 1.235), (.104, .088, .110)), Ell((-.072, .155, 1.235), (.104, .088, .110)),
    ]))
    for s in S:
        n = 'L' if s > 0 else 'R'
        w = lambda v: side(v, s)
        hip, knee, ankle = w(J['hip']), w(J['knee']), w(J['ankle'])
        g.append(('leg_' + n, .05, .05, [
            Cone(hip, knee, .094, .066), Ell(w((.200, .000, 1.010)), (.080, .080, .190), None),
            Ell(w((.222, .068, .940)), (.066, .066, .170)),
            Ell(w((.262, -.068, .700)), (.082, .080, .098)),
            Cone(knee, ankle, .066, .064), Ell(w((.292, .056, .520)), (.066, .068, .150)),
            Ell(w((.350, .000, .150)), (.076, .092, .085)),
        ] + sum((chain(toe(k, s), TOE_R) for k in TOES), [])))
        sh, el, wr = w(J['shoulder']), w(J['elbow']), w(J['wrist'])
        g.append(('arm_' + n, .045, .055, [
            Ell(w((.418, .055, 1.868)), (.088, .100, .120), None),
            Cone(w((.425, .055, 1.850)), el, .070, .054), Ell(w((.476, .020, 1.640)), (.058, .064, .130)),
            Ell(w((.538, .045, 1.395)), (.062, .068, .078)),
            Cone(el, wr, .066, .044), Ell(w((.556, -.032, 1.250)), (.068, .072, .140), None),
        ]))
        g.append(('hand_' + n, .012, .026, [
            Cone(wr, w((.585, -.225, .845)), .046, .050), Cone(w((.555, -.245, .845)), w((.618, -.205, .845)), .040, .038),
        ] + sum((chain(*knuckled(digit(k, s), DIGIT_R[k])) for k in DIGITS), [])))
    H = head_world
    R = HEAD_R
    g.append(('neck', .04, .06, [Cone((0, .055, 1.960), H((0, .055, -.045)), .108, .098)]))
    g.append(('head', .045, .035, [
        Ell(H((-.006, .024, .036)), (.129, .138, .126), R), Ell(H((-.016, .000, .122)), (.056, .066, .042), R), Ell(H((0, .010, -.014)), (.150, .128, .090), R),
        Ell(H((0, -.052, -.088)), (.094, .092, .060), R),
        Ell(H((.052, -.102, .022)), (.070, .040, .058), R), Ell(H((-.052, -.102, .022)), (.070, .040, .058), R),
    ]))
    g.append(('jaw', .018, .016, chain([H(p) for p in JAW], JAW_R)))
    return g


GROUPS = groups()
GI = {g[0]: i for i, g in enumerate(GROUPS)}


HOLLOWS = [Ell((-.165, -.095, 1.950), (.074, .130, .082)), Ell((.200, -.095, 1.935), (.068, .130, .082)),
           Ell((.0, -.095, 1.500), (.130, .055, .042)), Ell((-.09, -.06, 1.385), (.060, .060, .035)),
           Ell((.10, -.06, 1.395), (.050, .060, .035))]


def body(P, want_group=False, margin=.16):
    """distance to the inner body; far primitives are skipped per call, so pass compact blocks of points."""
    c = P.mean(0)
    rad = np.sqrt(((P - c) ** 2).sum(1).max())
    d = np.full(len(P), .5)
    gid = np.zeros(len(P), np.int8)
    for i, (name, k, kb, prims) in enumerate(GROUPS):
        dg = None
        for p in prims:
            if np.linalg.norm(p.c - c) - p.R - rad > margin:
                continue
            v = p(P)
            dg = v if dg is None else smin(dg, v, k)
        if dg is None:
            continue
        if want_group:
            gid = np.where(dg < d, i, gid)
        d = smin(d, dg, kb)
        if name == 'torso':
            for e in HOLLOWS:
                if np.linalg.norm(e.c - c) - e.R - rad < .05:
                    d = -smin(-d, e(P), .035)
    return (d, gid) if want_group else d


def apart(P, wobble, gap=.011, margin=.16):
    """keeps every arm free of the trunk and the legs below the armpit, so that it can swing: positive inside the gap"""
    c = P.mean(0); rad = np.sqrt(((P - c) ** 2).sum(1).max())
    if c[2] - rad > 1.56: return None
    D = []
    for names in (('arm_', 'hand_'), ('torso', 'leg_')):
        d = [p(P) for n, _, _, prims in GROUPS if n.startswith(names) for p in prims if np.linalg.norm(p.c - c) - p.R - rad <= margin]
        if not d: return None
        D.append(np.min(d, 0))
    g = gap * np.clip((1.56 - P[:, 2]) / .08, 0, 1)
    return np.where(g > 0, (g - np.abs(D[0] - D[1] + wobble)) / 2, -.05)


# ------------------------------------------------------------------------------------------------ hollows
#          centre (head frame)     half width x, depth, half height z
SOCKETS = [((.000, -.150, .062), (.0355, .110, .0465)),      # upper, central
           ((-.0850, -.128, -.014), (.0360, .110, .0420)),   # lower, the creature's right (image left)
           ((.0810, -.128, -.016), (.0320, .110, .0425))]    # lower, the creature's left
SOCKET_AIM = [(0, 1, -.10), (.16, 1, .02), (-.16, 1, .02)]


JAWC = chain(JAW, JAW_R)


def cavities(P, n1, n2, n3):
    """positive outside, negative inside. n1, n2: two smooth noise values in -1..1 at P (they make the rims organic)."""
    q = head_local(P)
    out = np.full(len(P), .5)
    near = (np.abs(q) < (.24, .30, .36)).all(1)
    if not near.any():
        return out, out.copy()
    q, a, b = q[near], n1[near], n2[near]
    sock = np.full(len(q), .5)
    for (c, r), aim in zip(SOCKETS, SOCKET_AIM):
        A = np.array(aim, float); A /= np.linalg.norm(A)
        v = q - np.array(c)
        t = v @ A                                             # depth along the socket's own axis
        X = v[:, 0] - t * A[0]; Z = v[:, 2] - t * A[2]
        rx = r[0] * (1 + .11 * a) * np.clip(1 + 1.0 * (t - .02), .9, 1.12)
        rz = r[2] * (1 + .11 * b) * np.clip(1 + 1.0 * (t - .02), .9, 1.12)
        e = np.sqrt((X / rx) ** 2 + (Z / rz) ** 2 + .10 * (X / rx) * (Z / rz) * np.sign(c[0] + 1e-9))
        e = (e - 1) * np.minimum(rx, rz) + .0050 * n3[near]
        sock = np.minimum(sock, np.maximum(e, np.maximum(t - .115, -t - .12)))
    # one dark hollow behind all three sockets: there is nothing in there
    sock = smin(sock, Ell((0, .012, .030), (.098, .088, .078))(q), .02)
    # the mouth: tall, open at the front and sides, its upper edge torn into hanging points
    x, y, z = q.T
    saw = np.abs(((x / .0265 + .35 * a) % 1) * 2 - 1)
    top = -.150 + .020 * (saw - .5) + .008 * a + .30 * np.clip(np.abs(x) - .050, 0, None)
    hw = .138 + .25 * np.clip(z + .20, -.1, .1)
    floor = np.where(y < -.105, .284, .308) - .006 * b
    m = np.maximum.reduce([z - top, -(z + floor), np.abs(x) - hw, y - (.006 + .012 * b), -.30 - y])
    tm = np.maximum.reduce([z + .150, -(z + floor), np.abs(x) - (.082 + .16 * np.clip(z + .20, -.06, .05)), y - .020, -.30 - y])
    m = np.minimum(m, tm)
    jw = np.min([c(q) for c in JAWC], 0)                      # the jaw keeps its tissue: nothing is cut out of it
    m = np.maximum(m, .0095 + .003 * b + .003 * n3[near] - jw)
    s2 = out.copy(); s2[near] = m
    out[near] = sock
    return out, s2


# ------------------------------------------------------------------------------------------------ segments and tissue flow
def _seg(a, b, za, zb, wa, wb):
    return dict(a=np.array(a, float), b=np.array(b, float), za=za, zb=zb, wa=wa, wb=wb)


SEG = {
    'torso': _seg((0, .06, 1.97), (0, .08, 1.44), 1.970, 1.400, .323, .205),
    'pelvis': _seg((0, .10, 1.36), (0, .10, 1.14), 1.454, 1.130, .205, .095),
}
for _s1 in S:
    _n = 'L' if _s1 > 0 else 'R'
    SEG['upperarm_' + _n] = _seg(side(J['shoulder'], _s1), side(J['elbow'], _s1), 1.980, 1.400, .165, .108)
    SEG['forearm_' + _n] = _seg(side(J['elbow'], _s1), side(J['wrist'], _s1), 1.454, .915, .140, .090)
    SEG['hand_' + _n] = _seg(side(J['wrist'], _s1), side((.585, -.27, .56), _s1), .93, .53, .10, .08)
    SEG['thigh_' + _n] = _seg(side(J['hip'], _s1), side(J['knee'], _s1), 1.346, .720, .145, .128)
    SEG['shin_' + _n] = _seg(side(J['knee'], _s1), side(J['ankle'], _s1), .775, .215, .150, .134)
    SEG['foot_' + _n] = _seg(side((.345, .02, .20), _s1), side((.355, -.03, .03), _s1), .300, .0, .165, .205)
SEG['head'] = _seg(head_world((0, .03, .16)), head_world((0, -.02, -.10)), 2.35, 1.95, .19, .12)
SEG['neck'] = _seg((0, .05, 1.97), (0, -.10, 2.04), 2.05, 1.95, .12, .12)
SEGN = list(SEG)
SEGR = dict(torso=.24, pelvis=.17, upperarm=.09, forearm=.085, hand=.06, thigh=.115, shin=.09, foot=.11, head=.15, neck=.09)
PART = np.array([SEGR[n.split('_')[0]] for n in SEGN])


def segment(P):
    """index into SEGN, t (0..1 down the segment, by height as in the concept), u (-1..1 across, towards +X), flow."""
    D = []
    for n, r in zip(SEGN, PART):
        s = SEG[n]
        ab = s['b'] - s['a']
        t = np.clip(((P - s['a']) @ ab) / (ab @ ab), 0, 1)
        q = P - s['a'] - t[:, None] * ab
        D.append(np.sqrt((q * q).sum(1)) - r)
    k = np.argmin(D, 0)
    za = np.array([SEG[n]['za'] for n in SEGN])[k]; zb = np.array([SEG[n]['zb'] for n in SEGN])[k]
    wa = np.array([SEG[n]['wa'] for n in SEGN])[k]; wb = np.array([SEG[n]['wb'] for n in SEGN])[k]
    A = np.array([SEG[n]['a'] for n in SEGN])[k]; B = np.array([SEG[n]['b'] for n in SEGN])[k]
    t = np.clip((za - P[:, 2]) / (za - zb), 0, 1)
    tb = np.clip((A[:, 2] - P[:, 2]) / (A[:, 2] - B[:, 2]), 0, 1)
    xc = A[:, 0] + (B[:, 0] - A[:, 0]) * tb
    u = np.clip((P[:, 0] - xc) / (wa + (wb - wa) * t), -1, 1)
    F = B - A
    F /= np.linalg.norm(F, axis=1)[:, None]
    # on the head the tissue is swept back and down from the crown; on the trunk it hangs, and spreads over the shoulders
    h = k == SEGN.index('head')
    if h.any():
        q = P[h] - head_world((0, -.02, .20))
        q[:, 2] -= .10
        F[h] = q / (np.linalg.norm(q, axis=1)[:, None] + 1e-9)
    tr = k == SEGN.index('torso')
    if tr.any():
        q = np.c_[P[tr, 0] * 1.3, np.zeros(tr.sum()), -np.ones(tr.sum()) * .45]
        F[tr] = q / np.linalg.norm(q, axis=1)[:, None]
    nk = k == SEGN.index('neck')
    F[nk] = (0, .35, -.94)
    return k, t, u, F

"""Four directions to make the creature more frightening. Each breaks one thing that is taken for granted about every living body.

    python pm5_horror.py KIND [cell in metres]          KIND: husk, passenger, stoop, drag  -> model/work/s_h_KIND.npz
"""
import sys, time
import numpy as np
from pm5_horror_base import *
# the limbs of the approved sculpt as paths: x, y, z
ARM = {1: ((-.44, .02, 2.10), (-.46, .01, 1.92), (-.50, .01, 1.70), (-.56, .0, 1.54), (-.60, -.04, 1.42), (-.635, -.17, 1.30), (-.66, -.32, 1.20), (-.66, -.47, 1.12), (-.65, -.62, 1.02), (-.60, -.72, .88)), 2: ((.37, -.02, 2.10), (.40, -.04, 1.90), (.43, -.09, 1.73), (.475, -.17, 1.57), (.505, -.25, 1.44), (.535, -.33, 1.34), (.575, -.43, 1.22), (.60, -.51, 1.11), (.61, -.60, .99), (.58, -.70, .82))}
LEG = {3: ((-.22, .12, 1.45), (-.24, .09, 1.20), (-.25, .03, .95), (-.31, -.03, .70), (-.36, -.05, .45), (-.40, -.09, .20), (-.42, -.10, .0)), 4: ((.18, .10, 1.45), (.22, .09, 1.20), (.235, .05, .95), (.235, .04, .70), (.26, .08, .45), (.32, .15, .20), (.34, .17, .0))}

# the approved face is never remodelled: it is only moved, and in two directions tilted as a whole (degrees)
HEAD = dict(husk=((0, 0, .20), 0), passenger=((.21, -.04, .40), 11), stoop=((-.10, -.47, .18), -9), drag=((.02, -.52, -1.40), 0)); FACE = (0, -.33, 2.10)
face = lambda q, kind: q.move(HEAD[kind][0], turn((0, 1, 0), HEAD[kind][1]), FACE)


class Kit:
    """the approved sculpt in pieces"""
    def __init__(s):
        s.all, s.part = baseline(); n = len(s.all.v); s.all = s.all.cut(np.ones(n, bool)); s.part = np.r_[s.part, np.zeros(len(s.all.v) - n, int)]; s.trunk, s.armr, s.arml, s.legr, s.legl, s.head = (s.all.cut(s.part == i) for i in range(6)); s.rope = {**{k: Rope(r, (0, -1, 0)) for k, r in ARM.items()}, **{k: Rope(r, (0, -1, 0)) for k, r in LEG.items()}}
    def limb(s, i): return (s.trunk, s.armr, s.arml, s.legr, s.legl)[i].copy()
    def lay(s, i, rows, more=None, ref=(0, -1, 0), soft=.05, start=None):
        """a whole limb along new rows; start: leaves out what lies above this place, where a muscle of its own takes over"""
        q = s.limb(i)
        if start is not None: q = q.cut(s.rope[i].find(q.v)[0] > start)
        return q.along(s.rope[i], Rope(rows, ref, soft), more)
    def strand(s, rows, i=1, a=1.0, b=3.6, ref=(0, -1, 0), soft=.04):
        """new tissue: a stretch of the arm's own hide, from place a to b on it, laid along any path"""
        r = s.rope[i]; u = r.find(s.limb(i).v)[0]; q = s.limb(i).cut((u > a) & (u < b)); t = np.interp(np.linspace(a, b, len(rows)), r.u, np.arange(len(r.u))).astype(int); return q.along(Rope([tuple(r.p[j]) for j in t], (0, -1, 0)), Rope(rows, ref, soft))


def around(v, c, deg, size=1.):
    t = np.radians(deg); x, y = (v[:, 0] - c[0]) * size, (v[:, 1] - c[1]) * size; return np.c_[c[0] + x * np.cos(t) - y * np.sin(t), c[1] + x * np.sin(t) + y * np.cos(t), v[:, 2]]


def cable(K, rows, r, turns, w, n=3, start=0., ref=(0, -1, 0), flat=.9):
    """n strands of hide wound round each other along a path. rows: x, y, z and how thick (1 = as given)"""
    m = Rope([q[:3] + (q[3] if len(q) > 3 else 1.,) for q in rows], ref); u = np.linspace(0, len(rows) - 1, 9); out = []
    for j in range(n): b = np.radians(start + 360 * j / n + turns * 360 * u / u[-1]); g = np.interp(u, m.u, m.w); c = m.put(u, r * np.cos(b), r * np.sin(b) * flat, 0 * u); out.append(K.strand([(*p, w * h) for p, h in zip(c, g)], 1 + j % 2, 1.0 + .2 * j, 3.4 + .1 * j, ref, .03))
    return out


def bridge(K, rows, i=1):
    """a muscle that ties a limb to the trunk"""
    return K.strand(rows, i, 1.0, 3.6, (0, -.3, 1), .03)



def ground(q, e=.025):
    """what would sink into the ground is pressed flat on it"""
    z = q.v[:, 2]; q.v[:, 2] = np.where(z < e, e + e * np.tanh((z - e) / e), z); return q


def root(a, b, p, w): """where a point of the trunk goes when the trunk is laid from rope a onto rope b"""; return (*b.put(*a.find(np.array([p], float)))[0], w)


SPINE = ((0, .12, 1.05), (0, .10, 1.30), (0, .06, 1.52), (0, .03, 1.80), (0, .0, 2.02), (0, -.06, 2.18))


def stoop(K, h):
    """far too tall, a joint too many in every limb; the shoulders are the highest point, the face hangs in front of its own chest, and from behind there is no head"""
    A, B = Rope(SPINE), Rope(((0, .20, 1.84, .86), (0, .27, 2.04, .98), (0, .33, 2.28, .92), (0, .27, 2.62, 1.), (0, .10, 2.84, 1.02), (0, -.08, 2.92, .85))); P = [K.trunk.along(A, B)]
    P.append(K.lay(1, ((-.38, .10, 2.98, 1.12), (-.53, .14, 2.82, .92), (-.70, .24, 2.50, .76), (-.81, .33, 2.20, .76), (-.80, .30, 2.06, .84), (-.67, .02, 1.70, .64), (-.58, -.24, 1.34, .74), (-.58, -.22, 1.00, .70), (-.62, -.13, .76, .88), (-.61, -.17, .53, .95)), soft=.028))
    P.append(K.lay(2, ((.37, .08, 2.92, 1.25), (.48, .10, 2.74, 1.05), (.63, .20, 2.42, .90), (.76, .28, 2.08, .90), (.76, .24, 1.94, .96), (.69, -.06, 1.58, .74), (.61, -.35, 1.20, .86), (.60, -.32, .88, .80), (.65, -.22, .66, .95), (.64, -.28, .42, 1.0)), soft=.028))
    P.append(K.lay(3, ((-.13, .22, 2.14, 1.05), (-.22, .10, 1.86, .94), (-.33, -.17, 1.54, .82), (-.35, -.20, 1.34, .90), (-.34, .22, .80, .66), (-.37, .17, .30, .66), (-.39, .10, .0, .84)), soft=.028))
    P.append(K.lay(4, ((.11, .22, 2.14, 1.05), (.19, .12, 1.86, .94), (.29, -.11, 1.50, .82), (.31, -.14, 1.30, .90), (.28, .32, .76, .66), (.32, .28, .28, .66), (.35, .22, .0, .84)), soft=.028))
    P.append(face(K.head, 'stoop')); neck = ((0, .12, 2.70, 2.0), (0, -.08, 2.90, 1.7), (-.01, -.27, 2.99, 1.25), (-.02, -.43, 2.95, 1.02), (-.05, -.525, 2.82, 1.06), (-.07, -.545, 2.67, .92), (-.09, -.525, 2.53, 1.02), (-.10, -.515, 2.41, 1.0), (-.10, -.56, 2.32, 1.1), (-.10, -.66, 2.27, 1.2)); P += cable(K, neck, .036, 1.1, .43)
    C = Clay((-1.0, -1.20, -.10), (.98, .62, 3.16), h).add(join(*P)); fill(C, ((0, .0, 2.78, .34), (-.36, .12, 2.90, .24), (.36, .10, 2.86, .24), (0, .22, 2.02, .36), (-.10, -.58, 2.34, .16)), .034); q = C.skin(); dark(q); v = q.v; far = np.linalg.norm(v - (-.10, -.80, 2.28), axis=1); limb = step(np.abs(v[:, 0]), .20, .34) * step(v[:, 2], .30, .55) * (1 - step(v[:, 2], 2.55, 2.85)); m = Rope([r[:3] for r in neck[2:8]]); j, x, y, o = m.find(v); r = np.hypot(x, y); on = (r < .12) & (np.abs(o) < .01); knot = np.where(on, np.cos(2 * np.pi * j * 1.7 + 1.1 * np.sin(j * 2.3) + 1.6 * noise(v, .09, 3)), 0) * step(j, 0, .5) * (1 - step(j, 4.4, 5))
    crease(q, C, np.clip(limb + .8 * on, 0, 1) * step(far, .26, .36), .0055); q.v = q.v + q.n * (.0095 * knot * (1 + .7 * noise(v, .12, 5)) * step(far, .22, .30))[:, None]; return ground(q), C


def drag(K, h):
    """a thing this size should stand up: it lies low, the legs are dead, the pincers are the hooks it hauls itself along with, and the face is at the height of your knees"""
    A, B = Rope(SPINE), Rope(((0, .70, .27, 1.05), (.01, .52, .31, 1.02), (.02, .34, .40, .96), (.01, .08, .66, 1.12), (0, -.12, .84, 1.12), (0, -.26, .92, 1.)), (0, -.2, -1)); P = [K.trunk.along(A, B)]; d = dict(soft=.03)
    P.append(K.lay(1, (root(A, B, (-.42, .02, 2.04), 1.02), (-.55, .10, 1.03, 1.0), (-.70, .17, 1.22, .94), (-.82, .17, 1.38, .92), (-.85, .07, 1.38, 1.02), (-.84, -.18, 1.08, .82, -20), (-.81, -.40, .76, .82, -45), (-.76, -.56, .50, .86, -70), (-.70, -.66, .28, 1.02, -80), (-.60, -.72, .06, 1.08, -80)), ref=(-.3, -1, .2), start=.75, **d))
    P.append(K.lay(2, (root(A, B, (.37, -.02, 2.04), 1.02), (.49, .13, 1.06, 1.12), (.61, .22, 1.30, 1.06), (.71, .23, 1.50, 1.02), (.75, .12, 1.52, 1.10), (.77, -.16, 1.22, .88, 20), (.76, -.42, .86, .92, 45), (.72, -.62, .55, .98, 70), (.66, -.75, .29, 1.10, 80), (.56, -.82, .06, 1.12, 80)), ref=(.3, -1, .2), start=.75, **d))
    P.append(K.lay(3, ((-.11, .66, .27, 1.0), (-.19, .82, .22, .80), (-.27, 1.00, .17, .62), (-.31, 1.19, .13, .62), (-.41, 1.34, .10, .50), (-.54, 1.45, .07, .40), (-.66, 1.51, .05, .10)), ref=(0, 0, -1), start=.4, **d)); P.append(K.lay(4, ((.10, .66, .27, 1.0), (.18, .82, .21, .80), (.23, .99, .16, .62), (.21, 1.17, .13, .62), (.13, 1.34, .10, .50), (.10, 1.50, .07, .40), (.13, 1.63, .05, .10)), ref=(0, 0, -1), start=.4, **d))
    P += [bridge(K, q, i) for i, q in ((1, ((-.02, .02, .74, 1.1), (-.18, .02, .84, 1.15), (-.34, .04, .93, 1.12), (-.50, .08, 1.0, 1.10), (-.64, .14, 1.14, .85))), (2, ((.02, .00, .74, 1.1), (.17, .01, .85, 1.12), (.31, .05, .95, 1.10), (.45, .10, 1.03, 1.12), (.57, .19, 1.21, .88))), (2, ((-.05, .22, .52, .8), (-.20, .16, .66, .85), (-.36, .12, .82, .80), (-.52, .12, .98, .66))), (1, ((.07, .22, .52, .8), (.20, .16, .67, .85), (.33, .13, .84, .80), (.47, .15, 1.02, .66))), (1, ((.02, .44, .33, 1.0), (-.04, .58, .30, 1.1), (-.12, .72, .26, 1.0), (-.20, .88, .20, .72))), (2, ((.0, .44, .33, 1.0), (.05, .58, .30, 1.1), (.12, .72, .25, 1.0), (.19, .88, .19, .72))))]
    P += [bridge(K, q, i) for i, q in ((1, ((-.12, .20, .52, .7), (-.20, .36, .42, 1.0), (-.21, .52, .34, 1.05), (-.21, .70, .27, .95), (-.24, .92, .20, .55))), (2, ((-.10, .24, .42, .7), (-.17, .40, .31, .95), (-.18, .56, .24, .9), (-.20, .76, .19, .6))), (2, ((.12, .20, .52, .7), (.20, .36, .42, 1.0), (.21, .52, .34, 1.05), (.20, .70, .27, .95), (.21, .92, .20, .55))), (1, ((.10, .24, .42, .7), (.17, .40, .31, .95), (.18, .56, .24, .9), (.19, .76, .19, .6))))]          # from the waist over the dead hips
    P.append(face(K.head, 'drag')); P += cable(K, ((0, .0, .74, 2.3), (0, -.20, .88, 1.9), (0, -.38, .92, 1.35), (.01, -.54, .86, 1.12), (.02, -.68, .77, 1.12), (.02, -.76, .72, 1.12)), .042, .6, .50)
    # what reaches below the ground is cut off there: the claws are dug in
    C = Clay((-1.05, -1.18, -.12), (.98, 1.78, 1.70), h).add(join(*P)); fill(C, ((0, -.14, .84, .40), (-.36, .05, .90, .30), (.34, .05, .92, .30), (0, .66, .26, .34), (.02, -.72, .74, .16)), .036); C.carve(lambda p: p[:, 2], (-1.05, -1.18, -.12), (.98, 1.78, .03)); q = C.skin(); dark(q); v = q.v; far = np.linalg.norm(v - (.02, -.85, .70), axis=1); crease(q, C, (step(np.abs(v[:, 0]), .30, .48) * step(v[:, 2], .30, .50) + .8 * step(v[:, 1], .75, .95)) * step(far, .30, .42), .0055, (0, .5, .87)); q.v[:, 2] = np.maximum(q.v[:, 2], 0); return q, C


def passenger(K, h):
    """two bodies: what walks is a carrier without a head; what holds on to its back, higher up, owns the face and looks at you over its shoulder"""
    A = [K.trunk, K.legr, K.legl]; A.append(K.lay(1, ((-.44, .02, 2.10), (-.47, .02, 1.92), (-.51, .03, 1.70), (-.54, .03, 1.52), (-.55, .02, 1.40), (-.55, -.02, 1.24), (-.54, -.06, 1.08), (-.53, -.08, .92), (-.52, -.09, .74), (-.49, -.10, .58)))); A.append(K.lay(2, ((.37, -.02, 2.10), (.41, -.02, 1.90), (.45, -.02, 1.73), (.48, -.02, 1.55), (.49, -.03, 1.42), (.50, -.05, 1.30), (.50, -.08, 1.14), (.50, -.10, 1.0), (.49, -.11, .83), (.46, -.12, .66)))); R = []
    a, b = Rope(SPINE), Rope(((0, .20, 1.40, .30), (0, .33, 1.60, .52), (.0, .42, 1.84, .72), (.02, .41, 2.18, .90), (.05, .30, 2.42, .92), (.09, .17, 2.56, .84))); R.append(K.trunk.along(a, b)); up = dict(ref=(0, 0, 1), soft=.030)
    R.append(K.lay(1, (root(a, b, (-.40, .02, 2.05), .92), (-.49, .36, 2.40, .86), (-.63, .30, 2.31, .76), (-.71, .19, 2.26, .74), (-.69, .06, 2.24, .78), (-.56, -.10, 2.17, .66), (-.42, -.23, 2.06, .68), (-.29, -.32, 1.96, .76), (-.16, -.37, 1.84, 1.0), (.0, -.35, 1.72, 1.05)), start=.8, **up)); R.append(K.lay(2, (root(a, b, (.35, -.02, 2.02), .92), (.50, .40, 2.24, .90), (.63, .35, 2.03, .82), (.71, .21, 1.86, .78), (.70, .05, 1.77, .80), (.61, -.13, 1.71, .68), (.48, -.25, 1.66, .70), (.34, -.33, 1.62, .78), (.19, -.37, 1.55, 1.0), (.04, -.35, 1.46, 1.05)), start=.8, **up))
    R += [bridge(K, q, i) for i, q in ((1, ((.0, .27, 2.40, 1.15), (-.16, .28, 2.46, 1.32), (-.32, .32, 2.45, 1.12), (-.47, .35, 2.40, .92), (-.57, .32, 2.35, .70))), (2, ((.05, .27, 2.40, 1.15), (.20, .28, 2.45, 1.30), (.34, .35, 2.42, 1.12), (.46, .40, 2.28, .97), (.56, .38, 2.15, .75))), (2, ((-.05, .40, 1.95, .7), (-.18, .40, 2.12, .75), (-.33, .37, 2.28, .66), (-.46, .36, 2.38, .5))), (1, ((.05, .40, 1.90, .7), (.18, .42, 2.03, .75), (.33, .42, 2.16, .66), (.46, .41, 2.22, .5))))]
    R += [bridge(K, q, i) for i, q in ((1, ((.28, .30, 2.45, .90), (.45, .33, 2.41, 1.02), (.59, .34, 2.25, .92), (.65, .31, 2.10, .66), (.69, .25, 1.93, .25))), (1, ((-.10, .40, 2.02, .75), (-.17, .38, 1.84, .98), (-.20, .29, 1.66, .95), (-.20, .16, 1.48, .72), (-.18, .05, 1.34, .4))), (2, ((-.04, .42, 1.98, .7), (-.10, .40, 1.78, .85), (-.14, .33, 1.60, .85), (-.13, .22, 1.40, .55))), (2, ((.10, .40, 2.00, .75), (.17, .38, 1.82, .98), (.19, .29, 1.64, .95), (.18, .16, 1.44, .70), (.15, .05, 1.30, .4))), (1, ((.04, .42, 1.96, .7), (.10, .40, 1.76, .85), (.13, .33, 1.58, .85), (.10, .22, 1.36, .55))))]          # its shoulder; and its lower end, which has grown into the flanks of the carrier like roots
    R.append(face(K.head, 'passenger')); neck = ((.05, .34, 2.30, 2.5), (.08, .22, 2.50, 2.1), (.13, .09, 2.63, 1.45), (.18, -.03, 2.66, 1.12), (.21, -.14, 2.60, 1.05), (.21, -.24, 2.52, 1.05)); R += cable(K, neck, .040, .7, .47)
    a, b = join(*A), join(*R); a.tint((.50, .46, .47), .15); b.tint((2.0, 2.0, 1.72), .40); C = Clay((-.88, -.86, -.02), (.90, .80, 3.0), h); C.add(a); o = np.array((.012, -.225, 2.03)); C.carve(lambda p: (np.linalg.norm((p - o) / (1.02, 1.10, 1.45), axis=1) - .122 - .018 * noise(p, .05, 2) - .010 * noise(p * (1, 1, .3), .018, 1)), o - .30, o + .30); C.add(b); fill(C, ((0, .26, 1.60, .30), (0, .22, 1.95, .28), (.03, .20, 2.32, .34), (.18, -.02, 2.62, .20), (-.32, .34, 2.38, .22), (.34, .36, 2.32, .22), (-.05, -.10, 2.04, .22)), .028); q = C.skin(); dark(q); return q, C


def husk(K, h):
    """something climbed out of its back long ago: what walks is the empty skin, and you see the forest through it"""
    a = K.all.copy(); up = HEAD['husk'][0][2]; C = Clay((-.86, -.88, -.02), (.80, .48, 2.46), h).add(a)
    w = C.wide(C.F, 2); i = np.argwhere(w < -.012); x = C.lo + 2 * h * i; t = .019 + .008 * noise(x, .07, 1) + .007 * noise(x * (1, 1, .3), .025, 2) + .034 * step(x[:, 2], 1.38, 1.56) * np.clip(np.cos(2 * np.pi * (x[:, 2] + .45 * np.abs(x[:, 0]) - .30 * x[:, 1] + .012 * noise(x, .10, 4)) / .088) - .25, 0, 1) * (np.abs(x[:, 0]) < .30); body = step(x[:, 2], .30, .50) * step(np.minimum(x[:, 1] + .36, .5), 0, .06) * (1 - step(x[:, 2], 2.02, 2.12)); cav = np.full(w.shape, .1, np.float32); cav[tuple(i.T)] = np.where(body > .5, w[tuple(i.T)] + t, .1); C.F = np.maximum(C.F, np.clip(-C.up(cav), -4 * h, 4 * h))
    mid = lambda z: .012 * np.sin(5 * z + 1) - .012
    def back(p): z = p[:, 2]; r = np.interp(z, (1.02, 1.12, 1.35, 1.60, 1.85, 2.02, 2.13), (-.03, .03, .085, .115, .135, .085, -.03)); sd = np.where(p[:, 0] < mid(z), 0., 7.); y = np.c_[0 * z + sd, 0 * z, z + .35 * np.abs(p[:, 0])]; e = .040 * noise(y, .085, 0) + .075 * np.clip(noise(y, .036, 5) - .35, 0, 1) - .045 * np.clip(noise(y, .030, 1, 3.) - .35, 0, 1) + .012 * noise(p, .016, 2); return np.where(p[:, 1] > .06, np.abs(p[:, 0] - mid(z)) - r - e, 1.)
    def front(p): z = p[:, 2]; rib = .030 * (np.abs(((z + .25 * np.abs(p[:, 0]) + .004 * np.sin(40 * z)) / .066) % 1 - .5) * 2 - .5) * step(z, 1.52, 1.62); r = np.interp(z, (1.20, 1.28, 1.42, 1.56, 1.72, 1.88, 1.98), (-.03, .035, .080, .105, .125, .080, -.03)); e = .014 * noise(p * (.3, .3, 1), .05, 3) + .007 * noise(p, .016, 2); return np.where(p[:, 1] <= .06, np.abs(p[:, 0] - mid(z) - .010) - r - e - rib, 1.)
    C.carve(back, (-.32, .05, 1.0), (.32, .47, 2.16)); C.carve(front, (-.32, -.30, 1.18), (.32, .07, 2.0)); q = C.skin(); m = dark(q, .005, .012)
    v = q.v; z = v[:, 2]; g = np.interp(z, (1.02, 1.12, 1.35, 1.60, 1.85, 2.02, 2.13), (0, .03, .085, .115, .135, .085, 0)); d = np.clip(np.abs(v[:, 0] - mid(z)) - g, 0, None); o = np.exp(-(d / .085) ** 1.5) * step(v[:, 1], .02, .16) * step(z, 1.02, 1.20) * (1 - step(z, 1.98, 2.14)) * (np.abs(v[:, 0]) < .36); v = v + np.c_[np.sign(v[:, 0] - mid(z)) * .095 * o, .19 * o * (.75 + .35 * noise(np.c_[0 * z, 0 * z, z], .22, 1)), .02 * o]; v[:, 2] += up * step(v[:, 2], 1.36, 1.72); q.v = v; return q, C


if __name__ == '__main__':
    t = time.time(); kind = sys.argv[1]; h = float(sys.argv[2]) if len(sys.argv) > 2 else .0035; q, C = globals()[kind](Kit(), h); save('h_' + kind + ('' if h < .005 else '_rough'), q); print(kind, f'{len(q.v):,} points, {C.pieces} piece(s), {C.lost} loose points dropped; from', q.v.min(0).round(2), 'to', q.v.max(0).round(2), f'{time.time() - t:.0f} s')

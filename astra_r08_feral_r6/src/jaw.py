"""ASTRA R08, feral rework, sixth round: the joint of the jaw.  The lower jaw turns about the line through its two joints and does nothing else.
Everything here is in head space (u to his left, v forward, w up), after the skull has been wrung.  Angles are degrees from the pose he is modelled in: + shuts the mouth, - opens it."""
import numpy as np
import heads as HD
A_, B_ = HD.wring(HD.JR)[0], HD.wring(HD.JL)[0]; K_ = (B_ - A_) / np.linalg.norm(B_ - A_)
SHUT, WIDE = HD.SHUT, HD.WIDE
SWEEP = np.arange(-WIDE, SHUT + .01, 1.5)


def rot(deg): t = np.radians(deg); k = K_; X = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * X + (1 - np.cos(t)) * X @ X


def turn(p, deg): return (np.asarray(p) - A_) @ rot(deg).T + A_


def straight(p, n=30):
    """the way back from the wrung head to the straight one it is drawn in"""
    p = np.atleast_2d(np.asarray(p, float)); q = p.copy()
    for _ in range(n): w = q[:, 2]; drop = -.022 * HD.step(-.22, -.42, w); t = np.radians(-17 * HD.step(-.36, -.10, w) + 7 * HD.step(-.22, -.42, w)); c = -.06 + (-.34) * HD.step(-.10, -.40, w); x, z = p[:, 0], p[:, 2] - c - drop; q = np.stack([x * np.cos(t) - z * np.sin(t), p[:, 1], x * np.sin(t) + z * np.cos(t) + c], 1)
    return q


class Field:
    """a solid of the straight head, looked up by places in the wrung head (inside negative)"""
    def __init__(s, D, lo, h, step=.006, pad=.06):
        from scipy import ndimage as ND
        s.ND = ND; hi = lo + (np.array(D.shape) - 1) * h; c = np.stack(np.meshgrid(*[np.linspace(a, b, 9) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3); c = HD.wring(c); s.lo = c.min(0) - .01; n = np.ceil((c.max(0) + .01 - s.lo) / step).astype(int) + 1; s.h = step; P = np.stack(np.meshgrid(*[s.lo[i] + step * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
        s.D = np.concatenate([ND.map_coordinates(D, ((straight(q) - lo) / h).T, order=1, mode='nearest') for q in np.array_split(P, max(1, len(P) // 400000))]).reshape(n).astype(np.float32); s.P = None
    def at(s, p): sh = np.shape(p)[:-1]; return s.ND.map_coordinates(s.D, ((np.reshape(p, (-1, 3)) - s.lo) / s.h).T, order=1, mode='constant', cval=.1).reshape(sh)


def paths(t, n=26, fat=1.12):
    """a tooth (as in heads.teeth(), straight head) as a row of balls in the wrung head: [(places, radii)], one entry per point it has"""
    import g_teeth as T
    M = T.frame(dict(d=HD.along(t['p'], t['d']), bd=HD.along(t['p'], t['bd']))); p0 = HD.wring(t['p'])[0] - M[0] * .014; o = []
    for P, w, fl, _ in T.shape(t, 52): i = np.linspace(0, 51, n).round().astype(int); o.append(((p0 + P @ M)[i], (w * fat / np.sqrt(.5 + .5 * fl ** 2))[i]))
    return o

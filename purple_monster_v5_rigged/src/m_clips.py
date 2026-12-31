"""Purple Monster V5, rigged: the three movements, worked out without Blender (30 frames per second).

Idle    6.0 s, loops   laboured breathing; it is blind, so the head listens: a slow sweep, then a sudden jerk towards a sound; the pincers clack
Walk    1.2 s, loops   on the spot, a heavy limp: the right foot lands late and drags low. The feet stay still on ground that moves at SPEED
Attack  1.5 s, once    rears back with both pincers spread, lunges a step, both pincers snap shut (HIT), it bites, tears and steps back. Starts and ends as Idle starts

clip(name) -> [(pose, move)] for every frame, in the terms of ../purple_monster_v5_r5_rig/src/k_pose.py. Degrees and metres; its left is +x, it faces -y
"""
import os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
RIG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'purple_monster_v5_r5_rig')); sys.path.insert(0, RIG + '/src')
import k_mesh as M, k_pose as P, k_rig as R  # noqa: E402
FPS = 30; LOOP = dict(Idle=True, Walk=True, Attack=False); SECONDS = dict(Idle=6.0, Walk=1.2, Attack=1.5); HIT = .60
STANCE, FRONT, BACK = .62, .34, .50                                    # share of the cycle a foot stands; how far before and behind its hip it does (metres)
SPEED = (FRONT + BACK) / (STANCE * SECONDS['Walk'])                    # metres per second
_m, _r = M.load(), np.load(f'{M.WORK}/rig.npz'); _w = _r['w']; _n = [str(x) for x in _r['names']]; ANKLE, TOE, HEEL, SOLE, HULL = {}, {}, {}, {}, {}
for _s in ('Left', 'Right'):
    k = np.flatnonzero((_w[:, _n.index(_s + 'Foot')] > .999) & ~np.isin(np.arange(len(_w)), _m['f'][_m['cap']])); z = _m['v'][k]; lo = z[:, 2].min(); k = k[z[:, 2] < lo + .025]; q = _m['v'][k]; SOLE[_s] = k; ANKLE[_s] = P.REST[_s + 'Foot'][:3, 3]; h = _m['v'][np.flatnonzero(_w[:, _n.index(_s + 'Foot')] > .999)]; h = h[ConvexHull(h).vertices]; HULL[_s] = h; F_ = P.REST[_s + 'Foot'][:3, :3]
    def _touch(pitch): z = (h @ (F_ @ P.euler(pitch) @ F_.T).T)[:, 2]; w_ = np.exp(-(z - z.min()) / .003); return np.append((h[:, :2] * w_[:, None]).sum(0) / w_.sum(), lo)          # the point the foot stands on when it is turned that far
    TOE[_s], HEEL[_s] = _touch(14), _touch(-6)
smooth = lambda t: (lambda x: x * x * (3 - 2 * x))(np.clip(t, 0, 1)); wave = lambda u, at=0.: np.cos(2 * np.pi * (u - at))


def keys(t, table, loop=None):
    """smooth curve through (time, value) without overshoot; loop: the period"""
    k = np.array(table, float)
    if loop: k = np.concatenate([k - (loop, 0), k, k + (loop, 0)])
    return float(PchipInterpolator(k[:, 0], k[:, 1])(t))


def leg(pose, mv, s, at=(0, 0, 0), pitch=0., guess=(-10, 0, 20)):
    """hip and knee so that the foot stands `at` metres from its rest place. pitch > 0 lifts the heel and turns the foot over its toe, < 0 lifts the toe over the heel, so the part that stays down does not slide"""
    F = P.REST[s + 'Foot'][:3, :3]; T = F @ P.euler(pitch) @ F.T; piv = TOE[s] if pitch > 0 else HEEL[s]; low = (piv + (HULL[s] - piv) @ T.T)[:, 2].min(); goal = piv + T @ (ANKLE[s] - piv) + np.asarray(at, float) - (0, 0, low - _m['v'][:, 2].min()); fr = P.frames(pose, mv); base = fr['LowerTorso'] @ np.linalg.inv(P.REST['LowerTorso']); H, K, A = (P.REST[s + n] for n in ('UpperLeg', 'LowerLeg', 'Foot')); hk, ka = np.linalg.inv(H) @ K, np.linalg.inv(K) @ A; four = lambda r: np.block([[r, np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]]); chain = lambda q: base @ H @ four(P.euler(q[0], 0, q[1])) @ hk @ four(P.euler(q[2]))
    r = least_squares(lambda q: np.r_[((chain(q) @ ka)[:3, 3] - goal) * 100, q[1] * .002, min(q[2] + 10, 0) * .3], guess, xtol=1e-10, ftol=1e-10); q = r.x; shin = chain(q); par = shin[:3, :3] @ K[:3, :3].T @ F; pose[s + 'UpperLeg'], pose[s + 'LowerLeg'], pose[s + 'Foot'] = (q[0], 0., q[1]), (q[2], 0., 0.), par.T @ T @ F; return q, float(np.linalg.norm((shin @ ka)[:3, 3] - goal))


def body(pelvis=(0, 0, 0), sit=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0., left={}, right={}, claw=(0, 0)):
    """sit: the pelvis' shift in metres; chest, neck, head: (forward, to its left, to its right side); claw: how far each small claw closes"""
    o = {'LowerTorso': pelvis, 'UpperTorso': chest, 'Neck': neck, 'Head': head, 'Jaw': (jaw, 0, 0), 'LeftClaw': (0, 0, -claw[0]), 'RightClaw': (0, 0, claw[1])}; o.update(P.arm('Left', **left)); o.update(P.arm('Right', **right)); return o, {'LowerTorso': np.array(sit, float)}


def idle(t):
    L = 6.; breath = lambda x: keys(x % 3, [(0, 0), (1.15, 1), (1.45, 1), (2.75, .04)], 3); b, c, d = breath(t), breath(t - .10), breath(t - .22); s = np.sin(2 * np.pi * t / L)            # chest first, shoulders and arms after it
    turn = keys(t, [(0, 0), (1.5, 11), (2.45, 13), (2.62, -19), (2.74, -16.5), (4.3, -18), (5.6, -.5)], L); tilt = keys(t, [(0, 0), (1.4, -3), (2.45, -4), (2.63, 17), (2.76, 14), (4.2, 16), (5.6, .3)], L); nod = keys(t, [(0, 0), (1.5, 3), (2.45, 4), (2.6, -5), (2.75, -3.5), (4.3, -4), (5.6, 0)], L)
    clack = keys(t, [(0, 0), (2.9, 0), (3.55, -20), (3.65, 14), (3.75, 6), (3.95, -10), (4.05, 13), (4.2, 5), (5., 0)], L); other = keys(t, [(0, 0), (.5, -8), (1.6, -14), (2.62, -12), (2.72, 8), (3.1, 3), (4.4, 0)], L)
    return body((1.0 * (1 - b) - .5, 1.5 * s, .8 * s), (.016 * s, 0, -.022 - .010 * (1 - b)), (-3.4 * b, turn * .22, -1.2 * s), (1.2 * b + nod * .3, turn * .40, tilt * .25), (1.0 * c + nod * .7, turn * .60, tilt * .75), 4.5 * c + keys(t, [(0, 0), (2.5, 0), (2.62, -6), (2.9, -3), (4.3, 0)], L), dict(fwd=1.5 * c - 1., out=2.4 * c, elbow=3 * d, wrist=-2 * d), dict(fwd=1.2 * c - 1., out=2.0 * c, elbow=2.5 * d, wrist=-2 * d), (clack, other)), dict(Left=((0, 0, 0), 0), Right=((0, 0, 0), 0))


LATE = 20 / 36                                                                 # the right foot lands a little after half the cycle: the limp


def step(s, u):
    """where a foot is, u = 0 as it lands: (shift, pitch)"""
    hip = P.REST[s + 'UpperLeg'][1, 3]; home = hip - ANKLE[s][1]; good = s == 'Left'; peel, toe = (30, -11) if good else (26, -3); off = -.018 if good else .015
    if u < STANCE:
        k = u / STANCE; return (off, home - FRONT + (FRONT + BACK) * k, 0), toe * (1 - smooth(k / .16)) + peel * smooth((k - .66) / .34)
    k = (u - STANCE) / (1 - STANCE); y = home + BACK - (FRONT + BACK) * k + (FRONT + BACK) * .135 * (-np.sin(2 * np.pi * k)) * -1; v = (FRONT + BACK) / STANCE * (1 - STANCE); h = np.array([(0, home + BACK), (1, home - FRONT)]); a, b_ = h[0, 1], h[1, 1]; y = a * (2 * k ** 3 - 3 * k ** 2 + 1) + v * .75 * (k ** 3 - 2 * k ** 2 + k) + b_ * (-2 * k ** 3 + 3 * k ** 2) + v * (k ** 3 - k ** 2)
    lift = (.115 if good else .045) * np.sin(np.pi * k ** .85) ** 1.2; arc = off + (.03 if good else -.045) * np.sin(np.pi * k); return (arc, y, lift), peel * (1 - smooth(k / .55)) + toe * smooth((k - .55) / .40)


def walk(t):
    u = t / SECONDS['Walk'] % 1; w = lambda at, n=1: wave(n * u, n * at); fl, fr = step('Left', u), step('Right', (u - LATE) % 1)
    drop = -.052 + .020 * w(.33, 2) - .014 * w(LATE + .12)                  # lowest just after each foot lands, and deeper on the bad leg
    return body((4 + 1.2 * w(.10, 2), -6.5 * w(.02), 2.6 * w(.78)), (.036 * w(.27), .015 * w(.05, 2), drop), (8 + 1.6 * w(.16, 2), 9 * w(.05), -3.2 * w(.80)), (-8 - 1.2 * w(.20, 2), -1.5 * w(.08), 1.2 * w(.84)), (-12 - 1.8 * w(.24, 2), -2 * w(.12) + 3 * w(.40), 4 * w(.88)), 5 + 3.2 * w(.16, 2) - 1.5 * w(.66), dict(fwd=4 - 17 * w(.04), out=5 - 2 * w(.30), elbow=10 - 9 * w(.10), wrist=2 - 7 * w(.18)), dict(fwd=8 + 11 * w(.07), out=8 + 2 * w(.30), elbow=8 + 7 * w(.14), wrist=2 + 5 * w(.22)), (-5 - 6 * w(.25), -6 + 6 * w(.25))), dict(Left=fl, Right=fr)


# time: 0 stand, .30 reared back, .48 held, HIT the pincers shut, then the bite, the tearing jerk, and back
A = dict(pp=[(0, 0), (.30, -5), (.47, -6), (.58, 11), (.70, 12), (.95, 7), (1.45, 0)], py=[(0, 0), (.30, -5), (.47, -6), (.60, 5), (.80, -3), (1.05, 2), (1.45, 0)], dx=[(0, 0), (.30, -.015), (.47, -.02), (.6, .02), (1., .01), (1.45, 0)], dy=[(0, 0), (.30, .06), (.47, .07), (.60, -.42), (.72, -.44), (.95, -.38), (1.45, 0)], dz=[(0, 0), (.30, -.055), (.47, -.065), (.60, -.045), (.72, -.055), (.95, -.05), (1.45, 0)],
         cp=[(0, 0), (.30, -11), (.47, -13), (.60, 18), (.71, 19), (.82, 12), (.98, 13), (1.45, 0)], cy=[(0, 0), (.30, -7), (.47, -8), (.60, 5), (.72, 2), (.82, 17), (.97, -9), (1.12, -4), (1.45, 0)], ct=[(0, 0), (.30, 2), (.60, -3), (.82, 5), (.97, -4), (1.45, 0)],
         np=[(0, 0), (.32, -4), (.48, -5), (.60, -10.5), (.70, -8.5), (.95, -6), (1.45, 0)], hp=[(0, 0), (.32, -10), (.48, -12), (.60, -22), (.69, -2), (.80, 0), (.98, -4), (1.45, 0)], hy=[(0, 0), (.70, 0), (.84, 9), (.99, -9), (1.14, 0), (1.45, 0)], ht=[(0, 0), (.32, 5), (.48, 6), (.62, -4), (.84, -9), (.99, 8), (1.2, 0), (1.45, 0)], jaw=[(0, 0), (.10, -6), (.36, 15), (.50, 16), (.63, 16), (.70, -13), (.98, -11), (1.25, 0), (1.45, 0)],
         lf=[(0, 0), (.30, -8), (.48, -10), (.60, 53), (.72, 52), (.95, 43), (1.45, 0)], lo=[(0, 0), (.30, 37), (.48, 42), (.55, 28), (.62, 4), (.80, 2), (1., 6), (1.45, 0)], le=[(0, 0), (.30, 48), (.48, 55), (.60, 10), (.72, 20), (.95, 38), (1.45, 0)], lw=[(0, 0), (.32, -12), (.49, -15), (.60, 14), (.72, 18), (.95, 12), (1.45, 0)], lc=[(0, 0), (.34, -42), (.50, -50), (.58, -46), (.625, 22), (.69, 16), (1., 18), (1.3, 0), (1.45, 0)],
         rf=[(0, 0), (.30, -4), (.48, -5), (.60, 56), (.72, 55.5), (.95, 45), (1.45, 0)], ro=[(0, 0), (.30, 40), (.48, 45), (.55, 29), (.62, 5), (.80, 5), (1., 8), (1.45, 0)], re=[(0, 0), (.30, 40), (.48, 46), (.60, 0), (.72, 8), (.95, 22), (1.45, 0)], rw=[(0, 0), (.32, -10), (.49, -13), (.60, 12), (.72, 16), (.95, 10), (1.45, 0)], rc=[(0, 0), (.34, -44), (.50, -52), (.58, -48), (.625, 30), (.69, 22), (1., 24), (1.3, 0), (1.45, 0)],
         sy=[(0, 0), (.42, 0), (.60, -.66), (1.02, -.66), (1.34, 0)], sz=[(0, 0), (.42, 0), (.51, .10), (.60, 0), (1.02, 0), (1.18, .08), (1.34, 0)], sp=[(0, 0), (.40, 0), (.47, 14), (.57, -9), (.64, 0), (1.00, 0), (1.09, 14), (1.27, -5), (1.36, 0)], rp=[(0, 0), (.44, 0), (.60, 11), (.95, 10), (1.28, 0)])


def attack(t):
    k = lambda n: keys(t, [(-.3, 0)] + A[n] + [(1.8, 0)])
    return body((k('pp'), k('py'), 0), (k('dx'), k('dy'), k('dz')), (k('cp'), k('cy'), k('ct')), (k('np'), k('hy') * .4, 0), (k('hp'), k('hy') * .6, k('ht')), k('jaw'), dict(fwd=k('lf'), out=k('lo'), elbow=k('le'), wrist=k('lw')), dict(fwd=k('rf'), out=k('ro'), elbow=k('re'), wrist=k('rw')), (k('lc'), k('rc'))), dict(Left=((0, k('sy'), k('sz')), k('sp')), Right=((0, 0, 0), k('rp')))


def clip(name):
    """every frame, the last one the same as the first where it loops -> list of (pose, move), and the worst distance by which a foot misses its place (metres)"""
    f = dict(Idle=idle, Walk=walk, Attack=attack)[name]; n = round(SECONDS[name] * FPS); out = []; g = dict(Left=(-10, 0, 20), Right=(-10, 0, 20)); miss = 0.
    p0, m0 = idle(0.)[0]
    for i in range(n + 1):
        t = 0. if LOOP[name] and i == n else i / FPS; (p, mv), feet = f(t)
        if name == 'Attack':          # the attack is laid over the first frame of Idle, so that one flows into the other
            for b in p: p[b] = tuple(np.add(p[b], p0[b]))
            mv = {b: mv[b] + m0[b] for b in mv}
        for s in ('Left', 'Right'): g[s], e = leg(p, mv, s, *feet[s], guess=g[s]); miss = max(miss, e)
        out.append((p, mv))
    if LOOP[name]: out[-1] = out[0]
    return out, miss


if __name__ == '__main__':
    print('walking speed', round(SPEED, 3), 'm/s,', round(SPEED / M.STUD, 2), 'studs/s')
    for n in SECONDS: c, e = clip(n); print(n, len(c), 'frames, foot misses its place by at most', round(e * 1000, 2), 'mm')

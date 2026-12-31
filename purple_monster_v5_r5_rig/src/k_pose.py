"""Purple Monster V5 R5, rig: the test poses, worked out without Blender (the same sums Blender and Roblox use: linear blend skinning)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k_rig as R  # noqa: E402


def euler(x=0, y=0, z=0):
    """degrees about the bone's own axes, Blender's XYZ order"""
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z); X = np.array([(1, 0, 0), (0, cx, -sx), (0, sx, cx)]); Y = np.array([(cy, 0, sy), (0, 1, 0), (-sy, 0, cy)]); Z = np.array([(cz, -sz, 0), (sz, cz, 0), (0, 0, 1)]); return Z @ Y @ X


REST = R.rest(); PARENT = {b[0]: b[1] for b in R.BONES}


def frames(pose, move=None):
    """each bone's posed frame. pose: {bone: (x, y, z) degrees or a 3 x 3 rotation in its own axes}; move: {bone: metres in world axes, from rest}"""
    out = {}
    for n, p, *_ in R.BONES:
        l = np.linalg.inv(REST[p]) @ REST[n] if p else REST[n]; q = np.eye(4); r = pose.get(n); q[:3, :3] = np.eye(3) if r is None else (r if np.ndim(r) == 2 else euler(*r))
        if move and n in move: q[:3, 3] = REST[n][:3, :3].T @ np.asarray(move[n], float)
        out[n] = (out[p] @ l if p else l) @ q
    return out


def skin(v, w, fr):
    M = np.stack([fr[n] @ np.linalg.inv(REST[n]) for n in [b[0] for b in R.BONES]]); m = np.einsum('ij,jkl->ikl', w, M[:, :3]); return np.einsum('ikl,il->ik', m[:, :, :3], v) + m[:, :, 3]


def arm(s, fwd=0, out=0, twist=0, elbow=0, wrist=0, side=0): o = 1 if s == 'Left' else -1; return {s + 'UpperArm': (-fwd, o * twist, -o * out), s + 'LowerArm': (-elbow, 0, 0), s + 'Hand': (-wrist, 0, -o * side)}


def claws(close): return {'LeftClaw': (0, 0, -close), 'RightClaw': (0, 0, close)}


def leg(s, fwd=0, out=0, knee=0, toe=0): o = 1 if s == 'Left' else -1; return {s + 'UpperLeg': (-fwd, 0, -o * out), s + 'LowerLeg': (knee, 0, 0), s + 'Foot': (toe, 0, 0)}


def plant(pose, move, s, step=(0, 0, 0), pitch=0):
    """bends hip and knee so that the foot stands `step` metres from its rest place, level (pitch: toe down), whatever the pelvis does"""
    from scipy.optimize import least_squares
    goal = REST[s + 'Foot'][:3, 3] + np.asarray(step, float)
    def go(q): p = dict(pose); p[s + 'UpperLeg'] = (q[0], 0, q[1]); p[s + 'LowerLeg'] = (q[2], 0, 0); return p
    r = least_squares(lambda q: np.r_[(frames(go(q), move)[s + 'Foot'][:3, 3] - goal) * 100, q[1] * .002, min(q[2] + 12, 0)], (-20, 0, 30)); pose = go(r.x); f = frames(pose, move); par = f[s + 'LowerLeg'][:3, :3] @ REST[s + 'LowerLeg'][:3, :3].T @ REST[s + 'Foot'][:3, :3]; pose[s + 'Foot'] = par.T @ REST[s + 'Foot'][:3, :3] @ euler(pitch); pose['_miss'] = float(np.linalg.norm(f[s + 'Foot'][:3, 3] - goal)); return pose


def mix(*d): o = {}; [o.update(x) for x in d]; return o


def stand(pose, drop=0, shift=(0, 0), left=(0, 0, 0), right=(0, 0, 0), lp=0, rp=0): mv = {'LowerTorso': (shift[0], shift[1], -drop)}; pose = plant(pose, mv, 'Left', left, lp); a = pose.pop('_miss'); pose = plant(pose, mv, 'Right', right, rp); b = pose.pop('_miss'); return pose, mv, max(a, b)


def poses():
    P = {}
    def add(n, p, mv=None): P[n] = (p, mv)
    add('Rest', {})
    add('HeadTurnLeft', {'Neck': (0, 15, 0), 'Head': (0, 25, 0)}); add('HeadTurnRight', {'Neck': (0, -15, 0), 'Head': (0, -25, 0)}); add('HeadDown', {'Neck': (8, 0, 0), 'Head': (14, 0, 0)}); add('HeadUp', {'Neck': (-10, 0, 0), 'Head': (-18, 0, 0)}); add('HeadTilt', {'Neck': (0, 0, 6), 'Head': (0, 0, 16)}); add('JawHalf', {'Jaw': (10, 0, 0)}); add('JawOpen', {'Jaw': (19, 0, 0)})
    add('WaistForward', {'UpperTorso': (25, 0, 0)}); add('WaistBack', {'UpperTorso': (-15, 0, 0)}); add('WaistTurn', {'UpperTorso': (0, 25, 0)}); add('WaistLean', {'UpperTorso': (0, 0, 15)})
    for s in ('Left', 'Right'): add(s + 'ArmForward', arm(s, fwd=68)); add(s + 'ArmBack', arm(s, fwd=-40)); add(s + 'ArmOut', arm(s, out=50)); add(s + 'ArmHigh', arm(s, fwd=70, out=8, elbow=40)); add(s + 'ArmTwist', arm(s, twist=40)); add(s + 'Elbow', arm(s, elbow=80)); add(s + 'ElbowStraight', arm(s, elbow=-25)); add(s + 'WristIn', arm(s, wrist=35)); add(s + 'WristOut', arm(s, wrist=-30))
    add('ClawsClosed', claws(22)); add('ClawsOpen', claws(-22))
    for s in ('Left', 'Right'): add(s + 'LegForward', leg(s, fwd=52, knee=20)); add(s + 'LegBack', leg(s, fwd=-30)); add(s + 'LegOut', leg(s, out=25)); add(s + 'Knee', leg(s, fwd=30, knee=68)); add(s + 'AnkleDown', leg(s, toe=20)); add(s + 'AnkleUp', leg(s, toe=-18))
    p, mv, _ = stand(mix({'LowerTorso': (8, 0, 0), 'UpperTorso': (14, 8, 0), 'Neck': (-8, 4, 0), 'Head': (-12, 10, 0), 'Jaw': (16, 0, 0)}, arm('Left', fwd=55, elbow=15, wrist=10), arm('Right', fwd=-25, out=12, elbow=55), claws(-18)), .10, (0, -.08), (0, -.40, 0), (0, .20, .05), 0, 14); add('LungeReach', p, mv)
    p, mv, _ = stand(mix({'LowerTorso': (12, 0, 0), 'UpperTorso': (16, 0, 0), 'Neck': (-10, 0, 0), 'Head': (-14, 0, 8), 'Jaw': (17, 0, 0)}, arm('Left', fwd=28, out=28, elbow=60), arm('Right', fwd=28, out=35, elbow=50), claws(-15)), .16, (0, .04)); add('CrouchMenace', p, mv)
    add('ArmsRaised', mix({'UpperTorso': (-8, 0, 0), 'Head': (-8, 0, 0), 'Jaw': (18, 0, 0)}, arm('Left', fwd=38, out=30, elbow=50), arm('Right', fwd=40, out=40, elbow=35), claws(-20)))
    p, mv, _ = stand(mix({'LowerTorso': (5, -6, 0), 'UpperTorso': (7, 10, 0), 'Neck': (-4, 0, 0), 'Head': (-6, -4, 0)}, arm('Left', fwd=-22, elbow=15), arm('Right', fwd=30, elbow=20)), .05, (0, -.03), (0, -.30, 0), (0, .28, .08), 0, 20); add('StalkingStride', p, mv)
    return P

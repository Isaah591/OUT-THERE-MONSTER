"""ASTRA R08, skeleton for the Roblox model of round 6: the test poses, worked out without Blender (the same sums Blender and Roblox use: linear blend skinning)."""
import os, sys
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_bones as R          # noqa
REST, PARENT = R.REST, R.PARENT; INV = {n: np.linalg.inv(x) for n, x in REST.items()}; SHUT, WIDE = -34, 9          # the jaw: he is modelled 34 degrees open.  Right thigh and both elbows are already well bent as he stands, so those poses stop sooner


def euler(x=0, y=0, z=0):
    """degrees about the bone's own axes, Blender's XYZ order"""
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z); X = np.array([(1, 0, 0), (0, cx, -sx), (0, sx, cx)]); Y = np.array([(cy, 0, sy), (0, 1, 0), (-sy, 0, cy)]); Z = np.array([(cz, -sz, 0), (sz, cz, 0), (0, 0, 1)]); return Z @ Y @ X


def frames(pose, move=None):
    """each bone's posed frame.  pose: {bone: (x, y, z) degrees or a 3 x 3 rotation in its own axes}; move: {bone: metres in world axes, from rest}"""
    out = {}
    for n, p, *_ in R.BONES:
        l = INV[p] @ REST[n] if p else REST[n]; q = np.eye(4); r = pose.get(n); q[:3, :3] = np.eye(3) if r is None else (r if np.ndim(r) == 2 else euler(*r))
        if move and n in move: q[:3, 3] = REST[n][:3, :3].T @ np.asarray(move[n], float)
        out[n] = (out[p] @ l if p else l) @ q
    return out


def skin(v, w, fr): M = np.stack([fr[n] @ INV[n] for n in R.NAMES]); m = np.einsum('ij,jkl->ikl', w, M[:, :3]); return np.einsum('ikl,il->ik', m[:, :, :3], v) + m[:, :, 3]


def arm(s, fwd=0, out=0, twist=0, elbow=0, wrist=0, hand=0, lift=0, reach=0):
    """lift, reach: the shoulder bone carries the whole arm up or forwards"""
    o = 1 if s == 'Left' else -1; p = {s + 'Shoulder': (lift, 0, -o * reach), s + 'UpperArm': (-fwd, o * twist, -o * out), s + 'LowerArm': (-elbow, 0, 0)}
    if s == 'Right': p.update(RightWrist=(-wrist, 0, 0), RightHand=(-hand, 0, 0))
    return p


def claws(close, each=(1, 1, .45, 1, 1)): return {f'RightClaw{i + 1}': (close * k, 0, 0) for i, k in enumerate(each)}


def leg(s, fwd=0, out=0, knee=0, foot=0, toes=0): o = 1 if s == 'Left' else -1; return {s + 'UpperLeg': (-fwd, 0, -o * out), s + 'LowerLeg': (knee, 0, 0), s + 'Foot': (foot, 0, 0), s + 'Toes': (toes, 0, 0)}


def plant(pose, move, s, step=(0, 0, 0), pitch=0):
    """bends hip and knee so that the foot stands `step` metres from its rest place, level (pitch: heel up), whatever the pelvis does"""
    from scipy.optimize import least_squares
    goal = REST[s + 'Foot'][:3, 3] + np.asarray(step, float)
    def go(q): p = dict(pose); p[s + 'UpperLeg'] = (q[0], 0, q[1]); p[s + 'LowerLeg'] = (q[2], 0, 0); return p
    r = least_squares(lambda q: np.r_[(frames(go(q), move)[s + 'Foot'][:3, 3] - goal) * 100, q[1] * .002, min(q[2] + 45, 0)], (-15, 0, 15)); pose = go(r.x); f = frames(pose, move); par = f[s + 'LowerLeg'][:3, :3] @ REST[s + 'LowerLeg'][:3, :3].T @ REST[s + 'Foot'][:3, :3]; pose[s + 'Foot'] = par.T @ REST[s + 'Foot'][:3, :3] @ euler(pitch); pose[s + 'Toes'] = (-pitch, 0, 0); pose['_miss'] = float(np.linalg.norm(f[s + 'Foot'][:3, 3] - goal)); return pose


def mix(*d): o = {}; [o.update(x) for x in d]; return o


def stand(pose, drop=0, shift=(0, 0), left=(0, 0, 0), right=(0, 0, 0), lp=0, rp=0): mv = {'Pelvis': (shift[0], shift[1], -drop)}; pose = plant(pose, mv, 'Left', left, lp); a = pose.pop('_miss'); pose = plant(pose, mv, 'Right', right, rp); b = pose.pop('_miss'); return pose, mv, max(a, b)


def poses():
    P = {}
    def add(n, p, mv=None): P[n] = (p, mv)
    add('Rest', {}); add('JawShut', {'Jaw': (SHUT, 0, 0)}); add('JawHalf', {'Jaw': (-17, 0, 0)}); add('JawWide', {'Jaw': (WIDE, 0, 0)})
    add('HeadTurnLeft', {'Neck': (0, 0, -12), 'Head': (0, 0, -20)}); add('HeadTurnRight', {'Neck': (0, 0, 12), 'Head': (0, 0, 20)}); add('HeadDown', {'Neck': (10, 0, 0), 'Head': (15, 0, 0)}); add('HeadUp', {'Neck': (-10, 0, 0), 'Head': (-15, 0, 0)}); add('HeadTilt', {'Neck': (0, 6, 0), 'Head': (0, 18, 0)})
    add('WaistForward', mix({'Spine': (14, 0, 0), 'Chest': (14, 0, 0)}, arm('Right', fwd=20, elbow=45))); add('WaistBack', {'Spine': (-12, 0, 0), 'Chest': (-12, 0, 0)}); add('WaistTurn', mix({'Spine': (0, 14, 0), 'Chest': (0, 14, 0)}, arm('Right', elbow=22))); add('WaistLean', mix({'Spine': (0, 0, 9), 'Chest': (0, 0, 9)}, arm('Right', elbow=32)))
    for s in ('Left', 'Right'): add(s + 'ArmForward', arm(s, fwd=55)); add(s + 'ArmBack', arm(s, fwd=-35, elbow=30 if s == 'Right' else 0)); add(s + 'ArmOut', arm(s, out=40)); add(s + 'ArmHigh', arm(s, fwd=55, out=10, elbow=30, lift=15)); add(s + 'ArmTwist', arm(s, twist=30, elbow=35 if s == 'Right' else 0)); add(s + 'Elbow', arm(s, elbow=45 if s == 'Left' else 70)); add(s + 'ElbowStraight', arm(s, elbow=-35) if s == 'Left' else arm(s, fwd=30, elbow=-20)); add(s + 'ShoulderUp', arm(s, lift=18)); add(s + 'ShoulderForward', arm(s, reach=15))
    add('WristIn', arm('Right', wrist=35, hand=20)); add('WristOut', arm('Right', fwd=25, wrist=-30, hand=-15)); add('ClawsClosed', claws(14)); add('ClawsOpen', claws(-18))
    for s in ('Left', 'Right'): add(s + 'LegForward', leg(s, fwd=45 if s == 'Left' else 35, knee=25)); add(s + 'LegBack', leg(s, fwd=-30, knee=25 if s == 'Right' else 0)); add(s + 'LegOut', leg(s, out=22)); add(s + 'Knee', leg(s, fwd=25, knee=40 if s == 'Right' else 55)); add(s + 'AnkleDown', leg(s, fwd=55 if s == 'Left' else 22, knee=48 if s == 'Left' else 36, foot=18)); add(s + 'AnkleUp', leg(s, fwd=14, knee=14, foot=-18)); add(s + 'ToesUp', leg(s, toes=-28))
    p, mv, _ = stand(mix({'Pelvis': (6, 0, 0), 'Spine': (6, 8, 0), 'Chest': (6, 10, 0), 'Neck': (-8, 0, 0), 'Head': (-10, 0, 8), 'Jaw': (WIDE, 0, 0)}, arm('Right', fwd=62, out=14, elbow=-12, wrist=-10, hand=-10, reach=12), claws(-16), arm('Left', fwd=-25, out=12, elbow=15)), .10, (0, -.12), (0, -.35, 0), (0, .25, .066), 0, 18); add('ClawStrike', p, mv)
    p, mv, _ = stand(mix({'Pelvis': (10, 0, 0), 'Spine': (8, 0, 0), 'Chest': (8, 0, 0), 'Neck': (-12, 0, 0), 'Head': (-14, 8, 0), 'Jaw': (WIDE, 0, 0)}, arm('Right', fwd=30, out=22, elbow=45, wrist=10), claws(-14), arm('Left', fwd=20, out=20, elbow=35)), .22, (0, .05)); add('CrouchMenace', p, mv)
    p, mv, _ = stand(mix({'Pelvis': (-8, 0, 0), 'Spine': (-10, 0, 0), 'Chest': (-10, 0, 0), 'Neck': (-6, 0, 0), 'Head': (-8, 0, 0), 'Jaw': (WIDE, 0, 0)}, arm('Right', fwd=46, out=42, elbow=38, lift=12), claws(-18), arm('Left', fwd=30, out=20, elbow=10, lift=5)), -.02, (0, .06)); add('RearUp', p, mv)
    p, mv, _ = stand(mix({'Pelvis': (3, -5, 0), 'Spine': (2, 5, 0), 'Chest': (3, 6, 0), 'Neck': (-3, 0, 0), 'Head': (-4, 0, 5), 'Jaw': (-20, 0, 0)}, arm('Right', fwd=18, elbow=14), arm('Left', fwd=-18, elbow=8)), .05, (0, -.03), (0, -.45, 0), (0, .45, .072), 0, 20); add('StalkingStride', p, mv)
    return P


if __name__ == '__main__': print(len(poses()), 'poses')

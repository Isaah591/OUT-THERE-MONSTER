"""ASTRA R08, skeleton for the Roblox model of round 6: the bones.

    Root                                                    on the floor at the origin, carries no skin
    └ Pelvis
      ├ Spine > Chest
      │   ├ Neck > Head > Jaw
      │   ├ RightShoulder > RightUpperArm > RightLowerArm > RightWrist > RightHand > RightClaw1 .. RightClaw5
      │   └ LeftShoulder > LeftUpperArm > LeftLowerArm                                       (the arm ends in the torn stump)
      ├ RightHip > RightUpperLeg > RightLowerLeg > RightFoot > RightToes
      └ LeftHip > LeftUpperLeg > LeftLowerLeg > LeftFoot > LeftToes

Names, order and axes are those of the ASTRA in the game (experimental_02); gone are LeftWrist and LeftHand, new are the five long claws of the long arm.  metres, Z up, he faces -Y, his left is +X; "Right" and "Left" are his own sides.
Each joint sits in the middle of the limb as measured on this model.  Local Y runs along the bone, local X points to his left: -X swings an arm or a leg forward, elbows bend with -X, knees with +X; +X bends trunk, neck and head forward and opens the jaw.
The jaw's X axis is the hinge of the approved jaw test.  Each claw's X axis lies so that +X closes it towards the middle of the hand.  Shoulder and hip bones run sideways and keep local Z pointing up, as before."""
import os, pickle, sys
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_mesh as M          # noqa
A = lambda *p: np.array(p, float)
_a, _b = (A(*x) for x in pickle.load(open(M.SC + 'info_head_C.pkl', 'rb'))['joint']); HINGE = (_b - _a) / np.linalg.norm(_b - _a)          # from his right to his left
J = dict(Pelvis=A(.03, -.02, 1.42), Spine=A(.01, -.14, 1.62), Chest=A(0, -.34, 1.88), Neck=A(-.01, -.62, 2.28), Head=A(-.03, -1.06, 2.38), HeadEnd=A(-.02, -1.60, 2.46), Jaw=(_a + _b) / 2, JawEnd=A(-.06, -1.43, 1.92),
         RightShoulder=A(-.19, -.55, 2.17), RightUpperArm=A(-.53, -.69, 2.07), RightLowerArm=A(-.945, -.775, 1.50), RightWrist=A(-1.035, -1.10, .84), RightHand=A(-1.048, -1.28, .59), RightHandEnd=A(-1.05, -1.42, .33),
         LeftShoulder=A(.20, -.55, 2.22), LeftUpperArm=A(.54, -.69, 2.11), LeftLowerArm=A(.69, -.55, 1.71), LeftLowerArmEnd=A(.687, -1.056, 1.132),
         RightUpperLeg=A(-.18, -.03, 1.33), RightLowerLeg=A(-.235, -.45, .89), RightFoot=A(-.25, -.10, .28), RightToes=A(-.25, -.34, .08), RightToesEnd=A(-.25, -.52, .05),
         LeftUpperLeg=A(.26, .06, 1.33), LeftLowerLeg=A(.365, .06, .89), LeftFoot=A(.465, .43, .28), LeftToes=A(.465, .18, .08), LeftToesEnd=A(.465, 0., .05))
J['JawEnd'] = J['JawEnd'] - ((J['JawEnd'] - J['Jaw']) @ HINGE) * HINGE          # square to the hinge, so that the bone turns about exactly that line
# the long claws of the right hand: which piece of the model, from his thumb side round the front to the outside
CLAWS = {1: 6, 2: 5, 3: 0, 4: 1, 5: 4}


def claws():
    """root, tip and the middle of the hand between them, for every long claw"""
    m = M.load(); ids = M.PARTS.index('RightArm'); out = {}
    for n, c in CLAWS.items():
        t = (m['part'][m['f'][:, 0]] == ids) & (m['kind'] == 3) & (m['piece'] == c); q = m['v'][np.unique(m['f'][t])]; d = np.linalg.svd(q - q.mean(0), full_matrices=False)[2][0]; d = d * np.sign(-d[2]); s = (q - q.mean(0)) @ d; tip = q[s.argmax()]; root = q[s < s.min() + .10 * np.ptp(s)].mean(0) + d * .05; out[n] = (root, tip)
    return out


def bones():
    L = [('Root', None, A(0, 0, 0), A(0, 0, .3)), ('Pelvis', 'Root', J['Pelvis'], J['Spine']), ('Spine', 'Pelvis', J['Spine'], J['Chest']), ('Chest', 'Spine', J['Chest'], J['Neck']), ('Neck', 'Chest', J['Neck'], J['Head']), ('Head', 'Neck', J['Head'], J['HeadEnd']), ('Jaw', 'Head', J['Jaw'], J['JawEnd'])]
    L += [('RightShoulder', 'Chest', J['RightShoulder'], J['RightUpperArm']), ('RightUpperArm', 'RightShoulder', J['RightUpperArm'], J['RightLowerArm']), ('RightLowerArm', 'RightUpperArm', J['RightLowerArm'], J['RightWrist']), ('RightWrist', 'RightLowerArm', J['RightWrist'], J['RightHand']), ('RightHand', 'RightWrist', J['RightHand'], J['RightHandEnd'])]
    L += [(f'RightClaw{n}', 'RightHand', a, b) for n, (a, b) in claws().items()]
    L += [('LeftShoulder', 'Chest', J['LeftShoulder'], J['LeftUpperArm']), ('LeftUpperArm', 'LeftShoulder', J['LeftUpperArm'], J['LeftLowerArm']), ('LeftLowerArm', 'LeftUpperArm', J['LeftLowerArm'], J['LeftLowerArmEnd'])]
    for s in ('Right', 'Left'): L += [(s + 'Hip', 'Pelvis', J['Pelvis'], J[s + 'UpperLeg']), (s + 'UpperLeg', s + 'Hip', J[s + 'UpperLeg'], J[s + 'LowerLeg']), (s + 'LowerLeg', s + 'UpperLeg', J[s + 'LowerLeg'], J[s + 'Foot']), (s + 'Foot', s + 'LowerLeg', J[s + 'Foot'], J[s + 'Toes']), (s + 'Toes', s + 'Foot', J[s + 'Toes'], J[s + 'ToesEnd'])]
    return L


def unit(v): return np.asarray(v, float) / np.linalg.norm(v)


BONES = bones(); NAMES = [b[0] for b in BONES]; B = {n: i for i, n in enumerate(NAMES)}; PARENT = {b[0]: b[1] for b in BONES}


def rest():
    """each bone's rest frame (4 x 4)"""
    out = {}; mid = (J['RightHand'] + J['RightHandEnd']) / 2; ax = unit(J['RightHandEnd'] - J['RightHand'])
    for n, _, h, t in BONES:
        y = unit(t - h)
        if n.endswith(('Shoulder', 'Hip')): z = A(0, 0, 1); z = unit(z - (z @ y) * y); x = np.cross(y, z)
        else:
            X = A(1, 0, 0)
            if n == 'Jaw': X = HINGE
            if 'Claw' in n: inward = mid + ax * ((h - mid) @ ax) - h; X = np.cross(y, unit(inward))          # a turn about +X carries the tip inwards
            x = unit(X - (X @ y) * y)
            z = np.cross(x, y)
        m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, h; out[n] = m
    return out


REST = rest()
if __name__ == '__main__':
    print(len(BONES), 'bones'); [print(f'{n:15s} {str(p):14s}', h.round(3), t.round(3), 'x', REST[n][:3, 0].round(2)) for n, p, h, t in BONES]

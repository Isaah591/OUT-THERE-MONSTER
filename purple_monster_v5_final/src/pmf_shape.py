"""Purple Monster V5 final: which MeshPart each place of the approved sculpt belongs to, and the shared paths."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); V5 = os.path.join(ROOT, '..', 'purple_monster_v5'); sys.path.insert(0, os.path.join(V5, 'src'))
WORK = os.path.join(ROOT, 'model', 'work'); TEX = os.path.join(ROOT, 'textures'); MASTER = os.path.join(TEX, 'source')
SCULPT = os.path.join(V5, 'model', 'work', 's_x_arms.npz'); MARKS = os.path.join(V5, 'model', 'work', 'q_dread.npz')
MD5 = '7e09be3c340371f9d85807885c8af07c'                 # the approved sculpt and nothing else
NAME = 'PurpleMonsterV5'; STUD = .28
PARTS = ['Head', 'Jaw', 'Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg']; NP = len(PARTS)


def sculpt():
    import hashlib
    if hashlib.md5(open(SCULPT, 'rb').read()).hexdigest() != MD5: raise SystemExit('this is not the approved sculpt')
    return np.load(SCULPT)


def labels(v):
    """MeshPart of every point of the sculpt: the parts it was sculpted from; the claws go with their arm"""
    q = np.load(MARKS); p = q['part'].astype(int); out = np.array([2, 4, 3, 6, 5, 0])[p]; x, z = v[:, 0], v[:, 2]
    claw = (p == 0) & (np.abs(x) > .34) & (z < 1.15); out[claw] = np.where(x > 0, 3, 4)[claw]; return out


def jaw(P):
    """the lower jaw with its teeth: what hangs below a plane between the two rows of teeth that rises to the hinge"""
    return P[:, 2] < 1.924 + .20 * (P[:, 1] + .45)

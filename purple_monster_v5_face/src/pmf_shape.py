"""Purple Monster V5, corrected face: which MeshPart each place of the corrected sculpt belongs to, and the shared paths."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); V5 = os.path.join(ROOT, '..', 'purple_monster_v5'); sys.path.insert(0, os.path.join(V5, 'src'))
WORK = os.path.join(ROOT, 'model', 'work'); TEX = os.path.join(ROOT, 'textures'); MASTER = os.path.join(TEX, 'source')
APPROVED = os.path.join(V5, 'model', 'work', 's_x_arms.npz'); SCULPT = os.path.join(WORK, 's_x_face.npz'); MARKS = os.path.join(V5, 'model', 'work', 'q_dread.npz')
CONTENT = 'ca0ca8782ae784415216ff1357afd7728f510cdc21022edb01c31ee2028eeb14'          # the approved sculpt with the corrected mouth and sockets (src/face)
NAME = 'PurpleMonsterV5'; STUD = .28
PARTS = ['Head', 'Jaw', 'Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg']; NP = len(PARTS)


def content(d):
    import hashlib
    h = hashlib.sha256()
    for k in ('v', 'f', 'c', 'r', 'micro', 'src'): h.update(d[k].tobytes())
    return h.hexdigest()


def sculpt():
    d = np.load(SCULPT)
    if content(d) != CONTENT: raise SystemExit('this is not the corrected sculpt')
    return d


def labels(v):
    """MeshPart of every point of the sculpt: the parts it was sculpted from; the claws go with their arm"""
    q = np.load(MARKS); src = np.load(SCULPT)['src']; p = np.where(src >= 0, q['part'].astype(int)[np.maximum(src, 0)], 5);          # new points are all inside the head
    out = np.array([2, 4, 3, 6, 5, 0])[p]; x, z = v[:, 0], v[:, 2]
    claw = (p == 0) & (np.abs(x) > .34) & (z < 1.15); out[claw] = np.where(x > 0, 3, 4)[claw]; return out


def jaw(P):
    """the lower jaw with its teeth: what hangs below a plane between the two rows of teeth that rises to the hinge"""
    return P[:, 2] < 1.924 + .20 * (P[:, 1] + .45)

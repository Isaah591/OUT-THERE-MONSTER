"""Purple Monster V5 R3 (scarred hide, borrowed teeth): which MeshPart each place of the sculpt belongs to, and the shared paths."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); V5 = os.path.join(ROOT, '..', 'purple_monster_v5'); sys.path.insert(0, os.path.join(V5, 'src'))
WORK = os.path.join(ROOT, 'model', 'work'); TEX = os.path.join(ROOT, 'textures'); MASTER = os.path.join(TEX, 'source')
CORRECTED = os.path.join(ROOT, '..', 'purple_monster_v5_face', 'model', 'work', 's_x_face.npz'); SCULPT = os.path.join(WORK, 's_r3.npz'); MARKS = os.path.join(V5, 'model', 'work', 'q_dread.npz')
CONTENT = 'c040d20b913964c48361722df2a6cedf5cee6853c9bfa8b08f060409e4fb675a'          # the corrected sculpt with the scarred hide and the borrowed teeth (purple_monster_v5_study)
NAME = 'PurpleMonsterV5'; STUD = .28; R3 = 'PurpleMonsterV5_R3'
PARTS = ['Head', 'Jaw', 'Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg']; NP = len(PARTS)


def content(d):
    import hashlib
    h = hashlib.sha256()
    for k in ('v', 'f', 'c', 'r', 'micro', 'src'): h.update(d[k].tobytes())
    return h.hexdigest()


def sculpt():
    d = np.load(SCULPT)
    if content(d) != CONTENT: raise SystemExit('this is not the chosen sculpt')
    return d


def corrected_labels():
    """MeshPart of every point of the corrected sculpt, exactly as in R2: the parts it was sculpted from; the claws go with their arm"""
    o = np.load(CORRECTED); v, src = o['v'], o['src']; p = np.where(src >= 0, np.load(MARKS)['part'].astype(int)[np.maximum(src, 0)], 5); out = np.array([2, 4, 3, 6, 5, 0])[p]; x, z = v[:, 0], v[:, 2]
    claw = (p == 0) & (np.abs(x) > .34) & (z < 1.15); out[claw] = np.where(x > 0, 3, 4)[claw]; return v, out


def labels(v):
    """MeshPart of every point of this sculpt: approved points keep theirs, the new hide takes that of the nearest approved point, new teeth and gum belong to the head"""
    from scipy.spatial import cKDTree
    d = np.load(SCULPT); src = d['src']; w, lab = corrected_labels(); out = np.zeros(len(v), int); k = src >= 0; out[k] = lab[src[k]]; tooth = d['tooth']; q = ~k & ~tooth; out[q] = lab[cKDTree(w).query(v[q], workers=4)[1]]; return out


def jaw(P):
    """the lower jaw with its teeth: what hangs below a plane between the two rows of teeth that rises to the hinge; no tooth crosses it"""
    return P[:, 2] < 1.924 + .20 * (P[:, 1] + .45)

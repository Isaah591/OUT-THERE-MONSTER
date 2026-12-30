"""Purple Monster V5 R4 (one hide from head to claws, long teeth): which MeshPart each place of the sculpt belongs to, and the shared paths."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); V5 = os.path.join(ROOT, '..', 'purple_monster_v5'); sys.path.insert(0, os.path.join(V5, 'src'))
WORK = os.path.join(ROOT, 'model', 'work'); TEX = os.path.join(ROOT, 'textures'); MASTER = os.path.join(TEX, 'source')
CORRECTED = os.path.join(ROOT, '..', 'purple_monster_v5_face', 'model', 'work', 's_x_face.npz'); SCULPT = os.path.join(WORK, 's_r4.npz'); MARKS = os.path.join(V5, 'model', 'work', 'q_dread.npz')
CONTENT = 'a847de7fa66ab0dbe4f5161e67b4420c2ead6f1fc915d5016f3fd529e11dc3e9'          # the approved look: purple_monster_v5_one_hide with the teeth A: Long
NAME = 'PurpleMonsterV5'; STUD = .28; R4 = 'PurpleMonsterV5_R4'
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
    """the flesh of the lower jaw: what hangs below a plane between the two rows of roots that rises to the hinge. The long teeth reach across it: whole_teeth()"""
    return P[:, 2] < 1.924 + .20 * (P[:, 1] + .45)


def whole_teeth(v, f, lab):
    """every tooth is a closed shape of its own and goes whole to the part its root sits in, Head (0) or Jaw (1), even when its tip reaches across the cut; no tooth is ever divided. Also returns which triangles are teeth"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    c = connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v), len(v))), directed=False)[1]; of = c[f[:, 0]]; lab = lab.copy(); said = []; tooth = of != np.bincount(of).argmax()
    for i in np.setdiff1d(of, np.bincount(of).argmax()):
        k = of == i; p = v[np.unique(f[k])]; mid = (p.min(0) + p.max(0)) / 2; was = np.bincount(lab[k], minlength=NP)[:2]; lab[k] = int(jaw(mid[None])[0]); said.append((PARTS[lab[k][0]], f'{k.sum()} triangles at x {mid[0]:.3f}, z {p[:, 2].min():.3f} to {p[:, 2].max():.3f}', f'{was.min()} of them across the cut'))
    return lab, said, tooth


def teeth_of(f):
    """which triangles of a part belong to teeth: everything that does not hang together with its largest piece"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = f.max() + 1; c = connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)), directed=False)[1][f[:, 0]]; return c != np.bincount(c).argmax()

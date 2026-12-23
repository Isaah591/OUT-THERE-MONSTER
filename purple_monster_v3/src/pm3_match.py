"""Purple Monster V3: how closely does the outline follow the concept?   python pm3_match.py CONCEPT_IMAGE [SKIN.npz [PICTURE.png]]

Both outlines are laid over each other in the pixels of the concept's front view (2.154 mm each). Only numbers are stored; the image itself is
never copied into the project. For comparison the same is measured for Purple Monster V1 and V2.   -> analysis/concept_match.json
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ni
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
BOX = (0, 130, 668, 1262)                                              # left, top, right, bottom of the front view


def big(m, least): l, n = ni.label(m); k = np.bincount(l.ravel()) >= least; k[0] = False; return k[l]


def concept(p):
    g = np.asarray(Image.open(p).convert('RGB')).astype(float); x = g.max(2) * .4 + (g[..., 0] + g[..., 2] - 2 * g[..., 1]) * 1.2                  # the purple tissue stands out by colour more than by light
    x = ni.gaussian_filter(x, 1.6)[BOX[1]:BOX[3], BOX[0]:BOX[2]]; t = np.percentile(x, 40); m = x > t + .30 * (np.percentile(x, 97) - t); m[:240, 630:] = False; m = big(ni.binary_opening(m, iterations=1), 350); return big(ni.binary_closing(np.pad(m, 20), iterations=9)[20:-20, 20:-20], 4000)


def outline(v, turn=1):
    x, y = 350 + v[:, 0] / .002154 - BOX[0], 1250 - v[:, 2] / .002154 - BOX[1]; m = np.zeros((BOX[3] - BOX[1], BOX[2] - BOX[0]), bool); i, j = np.round(y).astype(int), np.round(x).astype(int); k = (i >= 0) & (j >= 0) & (i < m.shape[0]) & (j < m.shape[1]); m[i[k], j[k]] = 1
    return ni.binary_closing(m, iterations=2)


def compare(a, b):
    """a: the concept's visible tissue. Its dark gaps cannot be told from its dark background, so besides the plain overlap: how much of that tissue the model
    covers, how much of the model lies outside the concept once its gaps are bridged, and how far its tissue sticks out beyond the model where it does"""
    a, b = [np.pad(q, 60) for q in (a, b)]; b = ni.binary_fill_holes(ni.binary_closing(b, iterations=3)); hull = ni.distance_transform_edt(ni.distance_transform_edt(~a) <= 38) > 38; out = a & ~b
    return dict(overlap=round(float((a & b).sum() / (a | b).sum()), 3), concept_covered=round(float((a & b).sum() / a.sum()), 3), model_outside_concept=round(float((b & ~hull).sum() / b.sum()), 3), median_overhang_mm=round(float(np.median(ni.distance_transform_edt(~b)[out])) * 2.154, 1))


if __name__ == '__main__':
    c = concept(sys.argv[1]); out = {}
    skin = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'model', 'work', 'skin.npz'); m = outline(np.load(skin)['v']); out['V3'] = compare(c, m)
    for k, p in (('V1', '../../purple_monster_v1/model/work/sculpt.npz'), ('V2', '../../purple_monster_v2/model/work/skin.npz')):
        p = os.path.join(HERE, p)
        if os.path.exists(p): out[k] = compare(c, outline(np.load(p)['v']))
    print(out)
    if len(sys.argv) > 3: Image.fromarray((np.stack([c, m, c & m], -1) * 255).astype(np.uint8)).save(sys.argv[3])
    if len(sys.argv) <= 2: json.dump(dict(note='outline against the front view of the concept sheet; 1 = identical', **out), open(os.path.join(ROOT, 'analysis', 'concept_match.json'), 'w'), indent=1)

"""Body refinement: before-and-after sheets (pictures from pm5_body_view.py dread / body) and the outlines laid over each other.    python pm5_body_sheets.py [number,number]"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import pm5_sheets as T
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); O, W = ROOT + '/renders', ROOT + '/model/work'; N = 'PURPLE MONSTER V5  -  BODY REFINEMENT'; S = 'Same camera and same light in each pair. '
pair = lambda *v: [(f'body_{k}_{n}', f'{t}: {w}') for n, w in v for k, t in (('dread', 'Before'), ('body', 'After'))]


def outline(v, f, az, s=.002):
    """solid outline of a model seen from one side"""
    t = np.radians(az); w = v[:, 0] * np.cos(t) - v[:, 1] * np.sin(t); m = np.zeros((1250, 1000), bool); c = v[f[::1]].mean(1)
    for a, z in ((w, v[:, 2]), (c[:, 0] * np.cos(t) - c[:, 1] * np.sin(t), c[:, 2])): m[np.clip((2.46 - z) / s, 0, 1249).astype(int), np.clip((a - mid(az)) / s + 500, 0, 999).astype(int)] = True
    return ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=2)) & ndimage.binary_closing(m, iterations=6)
mid = lambda az: {0: 0, 36: .20, 90: .36, 180: 0}[az]


def outlines():
    out = []; M = [np.load(f'{W}/s_{k}.npz') for k in ('dread', 'body')]
    for az, n in ((0, 'front'), (36, 'three-quarter'), (90, 'side'), (180, 'back')):
        a, b = [outline(m['v'], m['f'], az) for m in M]; p = np.empty(a.shape + (3,), np.uint8); p[:] = (24, 23, 27); p[a] = (150, 62, 58); p[b] = (128, 108, 190); e = a & ~ndimage.binary_erosion(a, iterations=3); p[e] = (232, 120, 100); out.append((Image.fromarray(p), n[0].upper() + n[1:]))
    return out


if __name__ == '__main__':
    do = sys.argv[1].split(',') if len(sys.argv) > 1 else list('1234567')
    if '1' in do: T.sheet(f'{O}/body_1_front_and_three_quarter.png', N + ': front and three-quarter', S + 'High-detail sculpt, preview for approval; not the game model yet', [(1000, pair(('front', 'front'), ('q34', 'three-quarter')))])
    if '2' in do: T.sheet(f'{O}/body_2_side_and_back.png', N + ': side and back', S, [(1000, pair(('side', 'side'), ('back', 'back')))])
    if '3' in do: T.sheet(f'{O}/body_3_outlines.png', N + ': the outlines on top of each other', 'Violet: the new outline. Red: what the old body had beyond it, with its edge drawn as a line', [(900, outlines())])
    if '4' in do: T.sheet(f'{O}/body_4_hips_and_shoulders.png', N + ': hips and shoulders', S, [(760, pair(('hips', 'hips from the side'), ('hipb', 'hips from behind'))), (760, pair(('topb', 'shoulders and back'), ('q34b', 'back three-quarter')))])
    if '5' in do: T.sheet(f'{O}/body_5_night.png', N + ': at night', S + 'Forest, lit by a hand torch from about 5 m', [(820, pair(('torch', 'from the front'))), (820, pair(('nside', 'from the side'))), (820, pair(('nback', 'from behind')))])
    if '6' in do: T.sheet(f'{O}/body_6_head_unchanged.png', N + ': the head is the approved one', 'The approved head, moved as one piece; only the lower edge of the neck was changed to meet the new body', [(720, pair(('face', 'front'), ('face34', 'three-quarter')))])
    if '7' in do: T.sheet(f'{O}/body_7_shape_in_clay.png', N + ': the shape alone', 'The same sculpts in plain light clay, so that the forms are easier to judge than in the dark hide', [(820, pair(('clay_front', 'front'), ('clay_q34', 'three-quarter'))), (820, pair(('clay_side', 'side'), ('clay_back', 'back')))])

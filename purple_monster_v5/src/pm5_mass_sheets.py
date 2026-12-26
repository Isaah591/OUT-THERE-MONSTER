"""Heavier body: sheets with all three bodies side by side (pictures from pm5_body_view.py dread / body and pm5_mass_view.py mass) and the outlines laid over each other.    python pm5_mass_sheets.py [number,number]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
import pm5_sheets as T
from pm5_body_sheets import outline, O, W
N = 'PURPLE MONSTER V5  -  HEAVIER BODY'; S = 'Same camera and same light for all three. '; KINDS = (('dread', 'Heavy body, reference for volume'), ('body', 'Slim body, last version'), ('mass', 'NEW'))
row = lambda n, w: [(f'body_{k}_{n}', f'{t}: {w}') for k, t in KINDS]


def outlines(old, colour, edge):
    out = []; M = [np.load(f'{W}/s_{k}.npz') for k in (old, 'mass')]
    for az, n in ((0, 'Front'), (36, 'Three-quarter'), (90, 'Side'), (180, 'Back')):
        a, b = [outline(m['v'], m['f'], az) for m in M]; p = np.empty(a.shape + (3,), np.uint8); p[:] = (24, 23, 27); p[a] = colour; p[b] = (128, 108, 190); p[a & ~ndimage.binary_erosion(a, iterations=3)] = edge; out.append((Image.fromarray(p), n))
    return out


if __name__ == '__main__':
    do = sys.argv[1].split(',') if len(sys.argv) > 1 else list('1234567')
    if '1' in do: T.sheet(f'{O}/mass_1_front_and_three_quarter.png', N + ': front and three-quarter', S + 'High-detail sculpt, preview for approval; not the game model yet', [(1000, row('front', 'front')), (1000, row('q34', 'three-quarter'))])
    if '2' in do: T.sheet(f'{O}/mass_2_side_and_back.png', N + ': side and back', S, [(1000, row('side', 'side')), (1000, row('back', 'back'))])
    if '3' in do: T.sheet(f'{O}/mass_3_outlines.png', N + ': the outlines on top of each other', 'Violet: the new body. Top row against the heavy body (red, edge drawn as a line), bottom row against the slim body (edge drawn in yellow)', [(860, outlines('dread', (150, 62, 58), (232, 120, 100))), (860, outlines('body', (120, 104, 40), (238, 208, 90)))])
    if '4' in do: T.sheet(f'{O}/mass_4_hips_and_shoulders.png', N + ': hips and shoulders', S, [(700, row('hips', 'hips, side')), (700, row('hipb', 'hips, behind')), (700, row('topb', 'shoulders and back'))])
    if '5' in do: T.sheet(f'{O}/mass_5_shape_in_clay.png', N + ': the shape alone', 'The same three sculpts in plain light clay, so that the forms are easier to judge than in the dark hide', [(900, row('clay_front', 'front')), (900, row('clay_side', 'side')), (900, row('clay_back', 'back'))])
    if '6' in do: T.sheet(f'{O}/mass_6_head_unchanged.png', N + ': the head is the approved one', 'The approved head, moved as one piece. Only the lower edge of the neck was changed to meet the new body', [(720, row('face', 'front')), (720, row('face34', 'three-quarter'))])
    if '7' in do: T.sheet(f'{O}/mass_7_night.png', N + ': at night', S + 'Forest, lit by a hand torch from about 5 m', [(760, row('torch', 'front')), (760, row('nside', 'side')), (760, row('nback', 'back'))])

"""Exploration: the original heavy body beside the four approaches (pictures from pm5_mass_view.py dread and pm5_explore_view.py).    python pm5_explore_sheets.py [number,number]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
import pm5_sheets as T
from pm5_body_sheets import outline, O, W
N = 'PURPLE MONSTER V5  -  FOUR APPROACHES'; S = 'Same camera, same light, same brightness everywhere. '; KINDS = (('dread', 'Original heavy body'), ('x_frame', 'A  Bone'), ('x_sunk', 'B  Sunken flesh'), ('x_hulk', 'C  Hump'), ('x_bound', 'D  Shrunken tissue')); TELL = dict(x_frame='Broad bones push through from inside: collar bones, ribs, hip bones, tail bone', x_sunk='Dried out and sunk into deep hollows between thick folds, the outside as wide as before', x_hulk='The outline is out of line: right shoulder grown into a hump, left one dropped, pelvis tilted', x_bound='Dried bands pull towards two old scars and tie torso, hips and limbs together')
LIGHT = 1.45          # every coloured picture is brightened by the same amount, the original too
def pic(k, n): i = Image.open(f'{W}/renders/body_{k}_{n}.png').convert('RGB'); return i if 'clay' in n else Image.fromarray(np.clip(255 * (np.asarray(i, float) / 255 * LIGHT) ** .92, 0, 255).astype(np.uint8))
row = lambda n: [(pic(k, n), t) for k, t in KINDS]


def outlines(az):
    out = []; a = np.load(f'{W}/s_dread.npz'); a = outline(a['v'], a['f'], az)
    for k, t in KINDS[1:]: m = np.load(f'{W}/s_{k}.npz'); b = outline(m['v'], m['f'], az); p = np.empty(a.shape + (3,), np.uint8); p[:] = (24, 23, 27); p[a] = (150, 62, 58); p[b] = (128, 108, 190); p[a & ~ndimage.binary_erosion(a, iterations=3)] = (232, 120, 100); out.append((Image.fromarray(p), t))
    return out


if __name__ == '__main__':
    do = sys.argv[1].split(',') if len(sys.argv) > 1 else list('1234567ABCD')
    if '1' in do: T.sheet(f'{O}/explore_1_front_and_three_quarter.png', N + ': front and three-quarter', S + 'Sculpts to choose from; nothing has been applied to a game model', [(820, row('front')), (820, row('q34'))])
    if '2' in do: T.sheet(f'{O}/explore_2_side_and_back.png', N + ': side and back', S, [(820, row('side')), (820, row('back'))])
    if '3' in do: T.sheet(f'{O}/explore_3_shape_in_clay.png', N + ': the shapes alone', 'The same sculpts in plain light clay, so that the forms are easier to judge than in the dark hide', [(760, row('clay_front')), (760, row('clay_side')), (760, row('clay_back'))])
    if '4' in do: T.sheet(f'{O}/explore_4_hips_and_shoulders.png', N + ': hips from the side and behind, shoulders from behind', S, [(640, row('hips')), (640, row('hipb')), (640, row('topb'))])
    if '5' in do: T.sheet(f'{O}/explore_5_outlines.png', N + ': the outlines against the original', 'Violet: the approach. Red line: edge of the original heavy body. Front, side, back', [(760, outlines(0)), (760, outlines(90)), (760, outlines(180))])
    if '6' in do: T.sheet(f'{O}/explore_6_head_unchanged.png', N + ': the approved head in all of them', 'Point for point the approved head, at the same place. Only the lower edge of the neck meets a different body', [(560, row('face')), (560, row('face34'))])
    if '7' in do: T.sheet(f'{O}/explore_7_night.png', N + ': at night', S + 'Forest, lit by a hand torch from about 5 m', [(640, row('torch')), (640, row('nback'))])
    for c, (k, t) in zip('ABCD', KINDS[1:]):
        if c in do: T.sheet(f'{O}/explore_{c}_{k[2:]}.png', f'{N[:17]}  -  APPROACH {t.upper()}', TELL[k] + '. Top: the original heavy body. Bottom: this approach', [(1000, [(pic(q, v), f'{u}: {w}') for v, w in (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back'))]) for q, u in (('dread', 'Original'), (k, 'Approach ' + t[0]))])

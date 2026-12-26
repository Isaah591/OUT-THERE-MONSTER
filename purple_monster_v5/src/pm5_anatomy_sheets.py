"""The original heavy body beside the new body with an anatomy, Approach A for study (pictures from pm5_mass_view.py dread and pm5_explore_view.py).    python pm5_anatomy_sheets.py [number,number]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
import pm5_sheets as T
from pm5_explore_sheets import pic, O, W
from pm5_body_sheets import outline
N = 'PURPLE MONSTER V5  -  NEW BODY'; S = 'Same camera, same light, same brightness everywhere. '; OLD, NEW, A = ('dread', 'Original'), ('x_anatomy', 'New body'), ('x_frame', 'Approach A'); VIEWS = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back'))
row = lambda n, w='', K=(OLD, NEW): [(pic(k, n), t + (': ' + w if w else '')) for k, t in K]
line = lambda k, V: [(pic(k[0], v), f'{k[1]}: {w}') for v, w in V]


def outlines():
    a, b = (np.load(f'{W}/s_{k}.npz') for k in (OLD[0], NEW[0])); out = []
    for az, t in ((0, 'front'), (36, 'three-quarter'), (90, 'side'), (180, 'back')):
        o, n = outline(a['v'], a['f'], az), outline(b['v'], b['f'], az); p = np.empty(o.shape + (3,), np.uint8); p[:] = (24, 23, 27); p[o] = (150, 62, 58); p[n] = (128, 108, 190); p[o & ~ndimage.binary_erosion(o, iterations=3)] = (232, 120, 100); out.append((Image.fromarray(p), f'{t}: area {n.sum() / o.sum() - 1:+.0%}, lost {(o & ~n).sum() / o.sum():.1%}'))
    return out


if __name__ == '__main__':
    do = sys.argv[1].split(',') if len(sys.argv) > 1 else list('123456789'); V = tuple(('clay_' + v, w) for v, w in VIEWS if v != 'q34')
    if '1' in do: T.sheet(f'{O}/anatomy_1_front_and_three_quarter.png', N + ': front and three-quarter', S + 'A sculpt to judge; nothing has been applied to a game model', [(1150, row('front', 'front') + row('q34', 'three-quarter'))])
    if '2' in do: T.sheet(f'{O}/anatomy_2_side_and_back.png', N + ': side and back', S, [(1150, row('side', 'side') + row('back', 'back'))])
    if '3' in do: T.sheet(f'{O}/anatomy_3_shape_in_clay.png', N + ': the shapes alone', 'Plain light clay, so that the anatomy is easier to judge than in the dark hide. Top: original. Bottom: new body', [(1000, line(OLD, V)), (1000, line(NEW, V))])
    if '4' in do: T.sheet(f'{O}/anatomy_4_outlines.png', N + ': the outline against the original', 'Violet: new body. Red line: edge of the original. Dark red is where it became narrower: a little at the ankles', [(1000, outlines())])
    if '5' in do: T.sheet(f'{O}/anatomy_5_hips_and_shoulders.png', N + ': hips from the side and behind, shoulders from behind', S, [(860, row('hips', 'hips from the side') + row('hipb', 'hips from behind')), (860, row('topb', 'shoulders and back'))])
    if '6' in do: T.sheet(f'{O}/anatomy_6_with_approach_A.png', N + ': the original, Approach A and the new body', S, [(820, row('front', '', (OLD, A, NEW))), (820, row('side', '', (OLD, A, NEW))), (820, row('back', '', (OLD, A, NEW)))])
    if '7' in do: T.sheet(f'{O}/anatomy_7_head_unchanged.png', N + ': the approved head', 'Point for point the approved head, at the same place. Only the lower edge of the neck meets a different body', [(800, row('face', 'front') + row('face34', 'three-quarter'))])
    if '8' in do: T.sheet(f'{O}/anatomy_8_night.png', N + ': at night', S + 'Forest, lit by a hand torch from about 5 m', [(800, row('torch') + row('nback', 'back'))])

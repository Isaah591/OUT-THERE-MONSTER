"""The approved refined body beside the one with fuller upper arms (pictures from pm5_explore_view.py x_refine and x_arms).    python pm5_arms_sheets.py [number,number]"""
import sys
import numpy as np
from PIL import Image
import pm5_sheets as T
from pm5_explore_sheets import pic, O, W
from pm5_body_sheets import outline
N = 'PURPLE MONSTER V5  -  FULLER UPPER ARMS'; S = 'Same camera, same light, same brightness everywhere. '; OLD, NEW = ('x_refine', 'Current refined version'), ('x_arms', 'Fuller upper arms'); VIEWS = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')); CLAY = [('clay_' + v, w) for v, w in VIEWS]
line = lambda k, V: [(pic(k[0], v), f'{k[1]}: {w}') for v, w in V]
part = lambda n, w, box: [((lambda i: i.crop([int(q * s) for q, s in zip(box, i.size * 2)]))(pic(k, n)), f'{t}: {w}') for k, t in ((OLD[0], 'Current'), (NEW[0], 'Fuller'))]


def outlines():
    a, b = (np.load(f'{W}/s_{k}.npz') for k in (OLD[0], NEW[0])); out = []
    for az, t in ((0, 'front'), (36, 'three-quarter'), (90, 'side'), (180, 'back')):
        o, n = outline(a['v'], a['f'], az), outline(b['v'], b['f'], az); p = np.empty(o.shape + (3,), np.uint8); p[:] = (24, 23, 27); p[o & n] = (104, 96, 128); p[n & ~o] = (90, 170, 255); p[o & ~n] = (240, 130, 60); out.append((Image.fromarray(p), f'{t}: area {n.sum() / o.sum() - 1:+.1%}'))
    return out


if __name__ == '__main__':
    do = sys.argv[1].split(',') if len(sys.argv) > 1 else list('12345')
    if '1' in do: T.sheet(f'{O}/arms_1_front_three_quarter_side_back.png', N + ': front, three-quarter, side, back', S + 'Top: the current refined version. Bottom: the same with fuller upper arms. A sculpt to judge; nothing has been applied to a game model', [(1000, line(OLD, VIEWS)), (1000, line(NEW, VIEWS))])
    if '2' in do: T.sheet(f'{O}/arms_2_shape_in_clay.png', N + ': the shapes alone', 'Plain light clay, so that the shape is easier to judge than in the dark hide. Top: current refined version. Bottom: fuller upper arms', [(1000, line(OLD, CLAY)), (1000, line(NEW, CLAY))])
    if '3' in do: T.sheet(f'{O}/arms_3_close.png', N + ': the arms from close by', 'The mass sits at the front and at the back of the arm, at different heights; it starts under the shoulder cap and has run out before the elbow', [(820, part('clay_front', 'its right arm, front', (.04, .13, .40, .60)) + part('clay_side', 'its right arm, side', (.05, .08, .62, .62))), (820, part('clay_front', 'its left arm, front', (.60, .13, .96, .60)) + part('clay_sidel', 'its left arm, side', (.38, .08, .95, .62)))])
    if '4' in do: T.sheet(f'{O}/arms_4_outlines.png', N + ': what changed in the outline', 'Grey: both the same. Blue: added. Orange: taken away (nothing was)', [(1000, outlines())])
    if '5' in do: T.sheet(f'{O}/arms_5_night.png', N + ': at night', S + 'Forest, lit by a hand torch from about 5 m', [(800, [(pic(k, n), t + w) for n, w in (('torch', ''), ('nback', ': back')) for k, t in (OLD, NEW)])])

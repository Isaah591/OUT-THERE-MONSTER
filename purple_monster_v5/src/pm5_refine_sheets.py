"""The original heavy body beside the refined original (pictures from pm5_explore_view.py dread and x_refine).    python pm5_refine_sheets.py [number,number]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
import pm5_sheets as T
from pm5_explore_sheets import pic, O, W
from pm5_body_sheets import outline
N = 'PURPLE MONSTER V5  -  REFINED ORIGINAL'; S = 'Same camera, same light, same brightness everywhere. '; OLD, NEW = ('dread', 'Original'), ('x_refine', 'Refined original'); VIEWS = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')); CLAY = [('clay_' + v, w) for v, w in VIEWS]
row = lambda n, w='': [(pic(k, n), t + (': ' + w if w else '')) for k, t in (OLD, NEW)]
line = lambda k, V: [(pic(k[0], v), f'{k[1]}: {w}') for v, w in V]
part = lambda n, w, box: [((lambda i: i.crop([int(q * s) for q, s in zip(box, i.size * 2)]))(pic(k, n)), f'{t}: {w}') for k, t in (OLD, NEW)]


def outlines():
    a, b = (np.load(f'{W}/s_{k}.npz') for k in (OLD[0], NEW[0])); out = []
    for az, t in ((0, 'front'), (36, 'three-quarter'), (90, 'side'), (180, 'back')):
        o, n = outline(a['v'], a['f'], az), outline(b['v'], b['f'], az); p = np.empty(o.shape + (3,), np.uint8); p[:] = (24, 23, 27); p[o & n] = (104, 96, 128); p[n & ~o] = (90, 170, 255); p[o & ~n] = (240, 130, 60); out.append((Image.fromarray(p), f'{t}: area {n.sum() / o.sum() - 1:+.1%}'))
    return out


if __name__ == '__main__':
    do = sys.argv[1].split(',') if len(sys.argv) > 1 else list('12345678')
    if '1' in do: T.sheet(f'{O}/refined_1_front_three_quarter_side_back.png', N + ': front, three-quarter, side, back', S + 'Top: original. Bottom: refined. A sculpt to judge; nothing has been applied to a game model', [(1000, line(OLD, VIEWS)), (1000, line(NEW, VIEWS))])
    if '2' in do: T.sheet(f'{O}/refined_2_shape_in_clay.png', N + ': the shapes alone', 'Plain light clay, so that the anatomy is easier to judge than in the dark hide. Top: original. Bottom: refined', [(1000, line(OLD, CLAY)), (1000, line(NEW, CLAY))])
    if '3' in do: T.sheet(f'{O}/refined_3_outlines.png', N + ': the outline is the original\'s', 'Grey: both the same. Orange: only the original (square hip corners, ball of the seat). Blue: only the refined one', [(1000, outlines())])
    if '4' in do: T.sheet(f'{O}/refined_4_chest_and_back.png', N + ': chest, shoulders and back', 'Collar bone and breast muscle run into the arm; ribs and their arch over the sunken belly; spine, shoulder blades and the muscles from them into the arm', [(860, row('clay_topf', 'chest and shoulders')), (860, row('clay_topb', 'shoulders and back'))])
    if '5' in do: T.sheet(f'{O}/refined_5_pelvis_and_seat.png', N + ': waist, pelvis, hips and seat', 'One slope from the waist to the thigh instead of a box; the seat runs down into the thigh instead of ending as a ball', [(860, row('clay_hipb', 'from behind') + row('clay_hips', 'from the side'))])
    if '6' in do: T.sheet(f'{O}/refined_6_legs.png', N + ': thigh, knee and calf', 'Long muscle in front of the thigh, kneecap with its hollows, shin bone, hollow behind the knee, two uneven heads of the calf, heel cord', [(860, part('clay_front', 'front', (.12, .52, .74, .97)) + part('clay_back', 'back', (.12, .52, .74, 1)))])
    if '7' in do: T.sheet(f'{O}/refined_7_head_unchanged.png', N + ': the approved head', 'Every point of the head and of the pincers is exactly where it was', [(800, row('face', 'front') + row('face34', 'three-quarter'))])
    if '8' in do: T.sheet(f'{O}/refined_8_night.png', N + ': at night', S + 'Forest, lit by a hand torch from about 5 m', [(800, row('torch') + row('nback', 'back'))])

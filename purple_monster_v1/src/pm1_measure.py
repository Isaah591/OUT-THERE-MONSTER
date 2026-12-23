"""Purple Monster V1, step 0: read the patch layout out of the concept sheet.

For every body segment this stores a coarse table of "how much lit tissue is here" (0 = black hollow, 1 = lit sheet),
in the segment's own coordinates (t along the bone, u across it). Only these small tables are kept: the concept image
itself is never copied. The build uses them to decide which cells of the tissue membrane stay and which are torn away,
so the torn sheets and the dark gaps fall where the concept has them.

    python pm1_measure.py CONCEPT_IMAGE
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ni

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'analysis', 'coverage.json')
NT, NU = 28, 12

# (point a, point b, half width at a, half width at b), in pixels of the 1215 x 1295 sheet. Keys end in the creature's
# own side: _R is the creature's right, which is the image's left in the front view and the image's right in the back view.
FRONT = {
    'torso':      ((350, 335), (352, 600), 150, 95),
    'pelvis':     ((354, 575), (392, 725), 95, 40),
    'upperarm_R': ((178, 330), (118, 600), 80, 48), 'upperarm_L': ((520, 330), (578, 605), 80, 52),
    'forearm_R':  ((112, 575), (76, 825), 66, 42),  'forearm_L':  ((580, 585), (624, 830), 66, 42),
    'thigh_R':    ((268, 625), (258, 915), 66, 58), 'thigh_L':    ((452, 640), (478, 915), 72, 62),
    'shin_R':     ((256, 890), (180, 1150), 70, 62), 'shin_L':    ((474, 905), (506, 1130), 78, 70),
    'foot_R':     ((176, 1110), (166, 1258), 78, 96), 'foot_L':   ((508, 1090), (516, 1236), 72, 108),
}


def _b(x, y):
    return (941 + x / 3, 446 + y / 3)


BACK = {
    'torso':      (_b(397, 235), _b(385, 600), 53, 30),
    'pelvis':     (_b(385, 600), _b(385, 830), 32, 20),
    'upperarm_L': (_b(165, 290), _b(120, 640), 28, 20), 'upperarm_R': (_b(615, 290), _b(655, 640), 28, 20),
    'forearm_L':  (_b(112, 620), _b(62, 930), 24, 14),  'forearm_R':  (_b(655, 620), _b(705, 930), 24, 14),
    'thigh_L':    (_b(285, 740), _b(255, 1010), 24, 22), 'thigh_R':   (_b(490, 740), _b(525, 1000), 24, 22),
    'shin_L':     (_b(252, 980), _b(200, 1240), 26, 28), 'shin_R':    (_b(528, 970), _b(572, 1240), 26, 28),
    'foot_L':     (_b(200, 1200), _b(190, 1360), 30, 33), 'foot_R':   (_b(572, 1200), _b(577, 1360), 30, 33),
}


def table(L, a, b, wa, wb, flip):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])                 # d is roughly down (+y), so -n points to image right
    n = -n
    t = (np.arange(NT) + .5) / NT
    u = ((np.arange(NU) + .5) / NU * 2 - 1) * (-1 if flip else 1)   # u runs to world +X in both views
    T, U = np.meshgrid(t, u, indexing='ij')
    W = wa + (wb - wa) * T
    P = a + (b - a) * T[..., None] + n * (U * W)[..., None]
    return ni.map_coordinates(L, [P[..., 1], P[..., 0]], order=1)


def main():
    img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float).mean(2)
    out = {'note': 'lit-tissue amount per segment, rows t (0 at the upper joint), columns u (towards world +X)',
           'front': {}, 'back': {}}
    for name, segs, s, flip in (('front', FRONT, 5.0, False), ('back', BACK, 2.2, True)):
        L = ni.gaussian_filter(img, s)
        tabs = {k: table(L, *v, flip) for k, v in segs.items()}
        allv = np.concatenate([v.ravel() for v in tabs.values()])
        order = np.sort(allv)
        for k, v in tabs.items():               # rank within the panel: 0 darkest, 1 brightest
            out[name][k] = np.round(np.searchsorted(order, v) / len(order), 3).tolist()
    json.dump(out, open(OUT, 'w'))
    print('wrote', os.path.normpath(OUT), {k: len(v) for k, v in out.items() if k != 'note'})


if __name__ == '__main__':
    main()

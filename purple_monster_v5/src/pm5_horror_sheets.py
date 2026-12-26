"""Horror directions beside the approved creature, on labelled sheets.   python pm5_horror_sheets.py [part of a sheet's name ...]        model/work/renders/hor_*.png -> renders/horror_*.png"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from pm5_sheets import sheet, R, ROOT
NAMES = dict(x_arms='Approved baseline', h_husk='1  The Husk', h_passenger='2  The Passenger', h_stoop='3  The Stoop', h_drag='4  The Drag')
VIEWS = dict(front='Front', q34='Three-quarter', side='Side', back='Back')
IDEA = dict(h_husk='Breaks "there is something inside". It climbed out of its own back. What walks is the empty skin, and you see the forest through it',
            h_passenger='Breaks "that is one creature". The body that walks has no head. The face belongs to the thing holding on to its back',
            h_stoop='Breaks "the head is at the top". 3 m tall, a joint too many in every limb, the face hung out in front. From behind it has no head',
            h_drag='Breaks "a thing this size stands up". The legs are dead. It hauls itself along with its pincers, dug into the ground here. The face is at your knees')


def shape(kind, az, s=.004, w=2.9):
    """black outline of a sculpt seen from far away; whatever can be seen through it stays open"""
    d = np.load(os.path.join(ROOT, 'model', 'work', f's_{kind}.npz')); v, f = d['v'], d['f']; t = np.radians(az); X, Y = int(w / s), int(3.3 / s); m = np.zeros((Y, X), bool)
    for p in (v, v[f].mean(1)): x = p[:, 0] * np.cos(t) - p[:, 1] * np.sin(t) + (.20 if az == 90 else 0); m[np.clip(((3.2 - p[:, 2]) / s).astype(int), 0, Y - 1), np.clip((x / s + X / 2).astype(int), 0, X - 1)] = True
    return ndimage.binary_closing(m, iterations=1)


def lit(name):
    """a studio picture, lifted by the same amount for every creature so that dark hide can be judged on any screen"""
    a = np.asarray(Image.open(os.path.join(R, name + '.png')).convert('RGB'), float) / 255; return Image.fromarray((np.clip(a * 1.5, 0, 1) ** .90 * 255).astype(np.uint8))


def black(kind, az, far=False):
    m = shape(kind, az); i = Image.fromarray(np.where(m, 14, 176).astype(np.uint8))
    if far: i = i.filter(ImageFilter.GaussianBlur(9))          # what is left of it at the edge of the light
    return i


if __name__ == '__main__':
    want = sys.argv[1:]; on = lambda n: not want or any(q in n for q in want); P = 'PURPLE MONSTER V5  -  HORROR DIRECTIONS'; same = 'Same cameras, same light, same scale for every picture'
    for n, (v, t) in enumerate(VIEWS.items(), 1):
        if on(f'horror_{n}'): sheet(f'horror_{n}_{t.lower().replace("-", "_")}.png', f'{P}: {t.upper()}', f'{same}. The face is the approved one, moved but never remodelled', [(820, [(lit(f'hor_{k}_{v}'), l) for k, l in NAMES.items()])])
    for n, k in enumerate(list(NAMES)[1:], 5):
        if on(f'horror_{n}'): sheet(f'horror_{n}_{k[2:]}.png', f'{P}: {NAMES[k][3:].upper()}', IDEA[k], [(860, [(lit(f'hor_{q}_{v}'), f'{NAMES[q] if q == "x_arms" else NAMES[q][3:]}: {t.lower()}') for v, t in VIEWS.items()]) for q in ('x_arms', k)])
    if on('horror_9'): sheet('horror_9_silhouettes.png', f'{P}: OUTLINES ONLY', 'Front, side, and the front out of focus: what is left of it at the edge of the light', [(520, [(black(k, 0), l) for k, l in NAMES.items()]), (520, [(black(k, 90), l + ', side') for k, l in NAMES.items()]), (520, [(black(k, 0, True), l + ', far away') for k, l in NAMES.items()])])
    if on('horror_10'): sheet('horror_10_night.png', f'{P}: AT NIGHT', 'Hand torch in the forest, for the Husk a second one behind it. Each from where its own idea works best, so cameras and torch strength differ here', [(900, [(f'hor_{k}_hero', l) for k, l in list(NAMES.items())[:3]]), (900, [(f'hor_{k}_hero', l) for k, l in list(NAMES.items())[3:]])])
    if on('horror_11'): sheet('horror_11_clay.png', f'{P}: PLAIN CLAY', f'{same}. No colour, to judge the forms alone', [(620, [(lit(f'hor_{k}_clay_{v}'), l) for k, l in NAMES.items()]) for v in ('q34', 'back')])

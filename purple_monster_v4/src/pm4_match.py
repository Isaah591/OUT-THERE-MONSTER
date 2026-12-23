"""Purple Monster V4: is it still V3's body?   python pm4_match.py      -> analysis/body_vs_v3.json

Lays the outlines of V3 and V4 over each other (front and side, 2 mm per pixel) and compares the measures that make up the proportions.
The head, hands and feet were redesigned on purpose, so the overlap is also given for the body between them.
"""
import json, os
import numpy as np
from scipy import ndimage as ni
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); H = .002


def outline(v, a):
    m = np.zeros((1300, 900), bool); i, j = np.round(v[:, 2] / H).astype(int) + 10, np.round(v[:, a] / H).astype(int) + 450; m[i, j] = 1; return ni.binary_fill_holes(ni.binary_closing(m, iterations=3))


def measures(v, claw):
    ax = np.abs(v[:, 0]); w = lambda z, lim=9: float(np.ptp(v[(np.abs(v[:, 2] - z) < .02) & (ax < lim), 0]))
    return dict(height=float(np.ptp(v[:, 2])), across_the_arms=float(np.ptp(v[:, 0])), shoulders=w(1.86), waist=w(1.40, .30), forearm=float(np.ptp(v[(np.abs(v[:, 2] - 1.22) < .02) & (v[:, 0] > .40), 0])), fingertips_above_floor=float(v[(claw < .002) & (v[:, 2] > .30), 2].min()))


if __name__ == '__main__':
    new, old = [np.load(os.path.join(HERE, p, 'model/work/skin.npz'))['v'].astype(float) for p in ('..', '../../purple_monster_v3')]; out = {}; cl, co = [np.load(os.path.join(HERE, p, 'model/work/sculpt.npz'))['d_claw'] for p in ('..', '../../purple_monster_v3')]; a, b = measures(old, co), measures(new, cl); iou = lambda p, q: round(float((p & q).sum() / (p | q).sum()), 3)
    out['metres'] = {k: dict(V3=round(a[k], 2), V4=round(b[k], 2)) for k in a}; body = slice(int(.95 / H), int(1.78 / H)); legs = slice(int(.25 / H), int(.60 / H))
    for n, i in (('front', 0), ('side', 1)): p, q = outline(old, i), outline(new, i); out[f'overlap_{n}'] = dict(whole=iou(p, q), trunk_and_arms=iou(p[body], q[body]), legs=iou(p[legs], q[legs]))
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(ROOT, 'analysis', 'body_vs_v3.json'), 'w'), indent=1)

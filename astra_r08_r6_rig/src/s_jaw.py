"""ASTRA R08, skeleton for the Roblox model of round 6: the jaw test once more, now moved by the full skeleton.    python s_jaw.py -> analysis/jaw.json

1  shut (0) to wide open (43), every degree, head still: does every point land where the approved jaw test put it, and does anything touch?
2  the same pairs of surfaces, and teeth, jaw and skull against shoulders, chest and arms, with head and neck turned, raised, lowered, tilted and in the whole-body poses, each at eight jaw angles"""
import json, os, sys, time
import numpy as np, scipy.spatial          # noqa
from multiprocessing import get_context
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import s_mesh as M, s_pose as P, s_test as T          # noqa
sys.path.insert(0, M.GAME + '/src'); import a_jaw as Q          # noqa
from mathutils.bvhtree import BVHTree          # noqa
m, w = T.load(); v, f, part, kind = m['v'], m['f'], m['part'], m['kind']; I = M.PARTS.index; tp = part[f[:, 0]]; G = dict(skull=(tp == I('Head')) & (kind == 0), jaw=(tp == I('Jaw')) & (kind == 0), muscles=tp == I('Muscles'), upper=(tp == I('Head')) & (kind == 1), lower=(tp == I('Jaw')) & (kind == 1), rods=(tp == I('Head')) & (kind == 2), eyes=tp == I('Eyes'), neck=(tp == I('Neck')) & ~m['cap'], chest=(tp == I('Torso')) & ~m['cap'], right_arm=tp == I('RightArm'), left_arm=tp == I('LeftArm'))
PAIRS = Q.PAIRS + [(a, b) for a in ('upper', 'lower') for b in ('chest', 'right_arm', 'left_arm')] + [('jaw', b) for b in ('neck', 'chest', 'right_arm', 'left_arm')] + [('skull', b) for b in ('chest', 'right_arm', 'left_arm')]


def touch(q, pairs):
    """how many pairs of triangles cut one another, and how deep the points of the first surface lie behind the second (mm)"""
    B = {n: (BVHTree.FromPolygons(q.tolist(), f[G[n]].tolist(), all_triangles=True)) for n in {x for p in pairs for x in p}}; out = {}
    for a, b in pairs:
        o = B[a].overlap(B[b])
        if o:
            k = np.unique(f[G[a]][np.unique([x[0] for x in o])]); d = [B[b].find_nearest(q[i].tolist()) for i in k]; deep = max([x[3] for i, x in zip(k, d) if (q[i] - np.array(x[0])) @ np.array(x[1]) < 0], default=0); out[f'{a} | {b}'] = [len(o), round(deep * 1000, 1)]
    return out


WJ = {p: Q.weights(p, v[part == I(p)]) for p in ('Head', 'Jaw', 'Muscles', 'Eyes', 'Neck', 'Torso')}


def still(a):
    q = P.skin(v, w, P.frames({'Jaw': (a - 34, 0, 0)})); d = {p: round(float(np.linalg.norm(q[part == I(p)] - Q.turn(v[part == I(p)], x, a), axis=1).max() * 1000), 3) for p, x in WJ.items()}; return dict(angle=a, off_the_approved_mm=d, touching=touch(q, Q.PAIRS))


def moved(j): n, p, mv, a = j; p = dict(p); p['Jaw'] = (a - 34, 0, 0); return dict(pose=n, angle=a, touching=touch(P.skin(v, w, P.frames(p, mv)), PAIRS))


if __name__ == '__main__':
    t0 = time.time(); PO = P.poses(); H = {n: PO[n] for n in ('HeadTurnLeft', 'HeadTurnRight', 'HeadDown', 'HeadUp', 'HeadTilt', 'WaistForward', 'ClawStrike', 'CrouchMenace', 'RearUp', 'StalkingStride')}; H['HeadTiltOther'] = ({'Neck': (0, -6, 0), 'Head': (0, -18, 0)}, None); J = [(n, *x, a) for n, x in H.items() for a in (0, 6, 12, 18, 24, 30, 36, 43)]
    with get_context('fork').Pool(4) as p: A = p.map(still, range(44), 1); C = p.map(moved, J, 1)
    root = touch(v, [('jaw', 'neck')])['jaw | neck']          # the jaw's root grows into the flesh of the throat, as he stands; only more than that would count
    for x in C:
        r = x['touching'].get('jaw | neck')
        if r and r[1] <= root[1] + 1: del x['touching']['jaw | neck']
    worst = {p: max(x['off_the_approved_mm'][p] for x in A) for p in WJ}; hit = {x['angle']: x['touching'] for x in A if x['touching']}; bad = [x for x in C if x['touching']]; json.dump(dict(angles=44, jaw_root_in_the_throat_at_rest=root, off_the_approved_mm=worst, touching_head_still=hit, moved_tests=len(C), touching_moved=bad), open(M.ROOT + '/analysis/jaw.json', 'w'), indent=1)
    print('off the approved jaw test, at most, mm:', worst); print('head still: touching', hit or 'nothing'); print(f'head and body moved, {len(C)} tests: touching in {len(bad)}'); [print('  ', x) for x in bad]; print(f'{time.time() - t0:.0f} s')

"""Purple Monster V5 R5, rig: the full pose audit. Needs embreex.    python k_audit.py poses|ranges -> analysis/poses.json, analysis/ranges.json

Beside k_test's measures, for every pose: from 42 directions around the creature, how much of the picture looks into the body through the back of the skin or lands on a hidden closing piece (share of the rays that hit it, in thousandths, and
how much more than at rest), and how deep one part of the body sinks into another (cm; points beyond the bending skin only, and only what the pose adds to the rest pose)
limits, the Green Stalker's: skin between 0.45 and 1.6 times its length (all but the outermost thousandth), at most 4 cm2 turned over, sinking at most 3 cm
"""
import json, os, sys
import numpy as np
from multiprocessing import Pool
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k_mesh as M, k_pose as P, k_rig as R, k_test as T  # noqa: E402
m, w = T.load(); names = [b[0] for b in R.BONES]; PAIRS = [('LeftArm', 'Torso'), ('RightArm', 'Torso'), ('LeftArm', 'Head'), ('RightArm', 'Head'), ('LeftArm', 'LeftLeg'), ('RightArm', 'RightLeg'), ('LeftLeg', 'Torso'), ('RightLeg', 'Torso'), ('LeftLeg', 'RightLeg'), ('LeftArm', 'Jaw'), ('RightArm', 'Jaw'), ('Jaw', 'Torso'), ('Head', 'Torso'), ('Jaw', 'Head')]


def scene(q, f):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    s = rs.EmbreeScene(); return s, TriangleMesh(s, q[f].astype(np.float32))


def seen(q, px=150):
    s, _k = scene(q, m['f']); f = m['f']; n = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); c = (q.min(0) + q.max(0)) / 2; r = np.linalg.norm(q - c, axis=1).max(); i = np.arange(42) + .5; z = 1 - 2 * i / 42; t = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.sqrt(1 - z * z) * np.cos(t), np.sqrt(1 - z * z) * np.sin(t), z], 1); tot = back = cap = 0
    for d in D:
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); g = (np.arange(px) + .5) / px * 2 * r - r; x, y = np.meshgrid(g, g); O = (c + d * (r + 1) + x[..., None] * a + y[..., None] * b).reshape(-1, 3).astype(np.float32); h = s.run(O, np.tile((-d).astype(np.float32), (len(O), 1))); k = h[h >= 0]; tot += len(k); front = (n[k] @ d) > 0; back += (~front).sum(); cap += (front & m['cap'][k]).sum()
    return back / tot * 1000, cap / tot * 1000


def inside(q, part, pts):
    """which points lie inside a MeshPart (each is a closed body)"""
    f = m['f'][m['part'][m['f'][:, 0]] == part]; s, _k = scene(q, f); n = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); v = np.zeros(len(pts))
    for d in ((.31, .52, .79), (-.71, .22, -.67), (.55, -.78, .3)): d = np.array(d) / np.linalg.norm(d); h = s.run(pts.astype(np.float32), np.tile(d.astype(np.float32), (len(pts), 1))); ok = h >= 0; b = np.zeros(len(pts), bool); b[ok] = (n[h[ok]] @ d) > 0; v += b
    return v >= 2


def free(part):
    """points of a part that move with it whole (beyond the bending skin at its root)"""
    p = m['part'] == part; k = M.PARTS[part]; i = [names.index(x) for x in names if (x.startswith(k[:-3]) and any(y in x for y in (('Arm', 'Hand', 'Claw') if 'Arm' in k else ('Leg', 'Foot'))))] if k[-3:] in ('Arm', 'Leg') else [names.index(k)] if k in ('Head', 'Jaw') else [names.index('UpperTorso'), names.index('LowerTorso')]; return p & (w[:, i].sum(1) > .995)


FREE = {i: free(i) for i in range(7)}; ON = np.zeros(len(m['v']), bool); ON[m['f'][~m['cap']]] = True


def sink(q):
    o = {}
    for a, b in PAIRS:
        i, j = M.PARTS.index(a), M.PARTS.index(b); best = 0
        for x, y in ((i, j), (j, i)):
            k = np.flatnonzero(FREE[x]); lo, hi = q[m['part'] == y].min(0), q[m['part'] == y].max(0); k = k[((q[k] > lo) & (q[k] < hi)).all(1)]
            if len(k): k = k[inside(q, y, q[k])]
            if len(k): d, h = cKDTree(q[(m['part'] == y) & ON]).query(q[k]); best = max(best, float(np.quantile(d, .98)) if len(k) > 20 else 0)
        o[f'{a} in {b}'] = round(best * 100, 2)
    return o


REST_SINK = sink(m['v']); REST_SEEN = seen(m['v'])


def one(a):
    n, p, mv, full = a; r = T.measure(m, w, p, mv); s = sink(r['q']); s = {k: round(x - REST_SINK[k], 2) for k, x in s.items() if x - REST_SINK[k] > .3}; o = dict(pose=n, shortest=round(r['low'], 3), longest=round(r['high'], 3), turned_cm2=round(r['turned'], 2), gap_mm=round(r['gap'], 5), sinks_cm=s)
    if full: b, c = seen(r['q']); o.update(back_permille=round(b, 3), closing_permille=round(c, 3), back_more=round(b - REST_SEEN[0], 3), closing_more=round(c - REST_SEEN[1], 3))
    o['ok'] = bool(o['shortest'] >= .45 and o['longest'] <= 1.6 and o['turned_cm2'] <= 4 and max(s.values(), default=0) <= 3); return o


L = lambda f: [f('Left'), f('Right')]
SWEEP = dict(neck_turn=lambda a: {'Neck': (0, a, 0)}, neck_nod=lambda a: {'Neck': (a, 0, 0)}, head_turn=lambda a: {'Head': (0, a, 0)}, head_nod=lambda a: {'Head': (a, 0, 0)}, head_tilt=lambda a: {'Head': (0, 0, a)}, jaw=lambda a: {'Jaw': (a, 0, 0)}, waist_bend=lambda a: {'UpperTorso': (a, 0, 0)}, waist_turn=lambda a: {'UpperTorso': (0, a, 0)}, waist_lean=lambda a: {'UpperTorso': (0, 0, a)},
             left_shoulder_swing=lambda a: P.arm('Left', fwd=a), right_shoulder_swing=lambda a: P.arm('Right', fwd=a), left_shoulder_out=lambda a: P.arm('Left', out=a), right_shoulder_out=lambda a: P.arm('Right', out=a), left_shoulder_twist=lambda a: P.arm('Left', twist=a), right_shoulder_twist=lambda a: P.arm('Right', twist=a), left_elbow=lambda a: P.arm('Left', elbow=a), right_elbow=lambda a: P.arm('Right', elbow=a), left_wrist=lambda a: P.arm('Left', wrist=a), right_wrist=lambda a: P.arm('Right', wrist=a), left_claw=lambda a: {'LeftClaw': (0, 0, -a)}, right_claw=lambda a: {'RightClaw': (0, 0, a)},
             left_hip_swing=lambda a: P.leg('Left', fwd=a), right_hip_swing=lambda a: P.leg('Right', fwd=a), left_hip_out=lambda a: P.leg('Left', out=a), right_hip_out=lambda a: P.leg('Right', out=a), left_knee=lambda a: P.leg('Left', knee=a), right_knee=lambda a: P.leg('Right', knee=a), left_ankle=lambda a: P.leg('Left', toe=a), right_ankle=lambda a: P.leg('Right', toe=a))


def sweep(a):
    k, s = a; f = SWEEP[k]; last = 0; why = 'the range tested'; go = lambda d: one((k, f(s * d), None, False)); bad = None
    for d in range(10, 125, 10):
        r = go(d)
        if not r['ok']: h = go(d - 5); last, bad = (d - 5, r) if h['ok'] else (d - 10, h); break
        last = d
    if bad: r = bad; why = ', '.join(x for x in (f"sinks {max(r['sinks_cm'], key=r['sinks_cm'].get)} {max(r['sinks_cm'].values())} cm" if max(r['sinks_cm'].values(), default=0) > 3 else '', f"turned {r['turned_cm2']} cm2" if r['turned_cm2'] > 4 else '', f"longest {r['longest']}" if r['longest'] > 1.6 else '', f"shortest {r['shortest']}" if r['shortest'] < .45 else '') if x)
    return k, s * last, why


if __name__ == '__main__':
    os.makedirs(f'{M.ROOT}/analysis', exist_ok=True)
    if sys.argv[1] == 'poses':
        with Pool(3) as p: r = p.map(one, [(n, *x, True) for n, x in P.poses().items()], 1)
        json.dump(dict(rest_sinks_cm=REST_SINK, rest_seen_permille=[round(x, 3) for x in REST_SEEN], poses=r), open(f'{M.ROOT}/analysis/poses.json', 'w'), indent=1); print('rest: back of the skin seen', round(REST_SEEN[0], 3), 'closing pieces', round(REST_SEEN[1], 3), 'per thousand; overlaps at rest', {k: v for k, v in REST_SINK.items() if v}); [print(f"{x['pose']:18s} {'ok ' if x['ok'] else 'LOOK'} {x['shortest']:5.2f} {x['longest']:5.2f} turned {x['turned_cm2']:6.2f} gap {x['gap_mm']} back +{x['back_more']:.3f} closing +{x['closing_more']:.3f} {x['sinks_cm'] or ''}") for x in r]
    else:
        with Pool(4) as p: r = p.map(sweep, [(k, s) for k in SWEEP for s in (1, -1)], 1)
        o = {}; [o.setdefault(k, {}).update({'+' if a > 0 or (a == 0 and '+' not in o.get(k, {})) else '-': [a, y]}) for k, a, y in r]; json.dump(o, open(f'{M.ROOT}/analysis/ranges.json', 'w'), indent=1); [print(f'{k:22s} {x}') for k, x in o.items()]

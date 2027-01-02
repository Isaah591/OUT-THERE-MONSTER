"""ASTRA R08, skeleton for the Roblox model of round 6: the full audit of the test poses. Needs embreex.    python s_audit.py poses|ranges [name ...] -> analysis/poses.json, analysis/ranges.json

Beside s_test's measures, for every pose: from 42 directions around him, how much of the picture looks into the body through the back of the skin or lands on a hidden closing piece (share of the rays that hit him, in thousandths, and how much
more than at rest), and how deep one part of the body sinks into another (cm; only points beyond the bending skin, and only what the pose adds to the rest pose; rods apart, they are iron sticking out and are listed on their own)
limits, those of the Green Stalker and the Purple Monster: skin between 0.45 and 1.6 times its length (all but the outermost thousandth), sinking at most 3 cm.  Skin turned over: at most 10 cm2, out of about 20 m2 of torn sheet.
The jaw alone moves the throat exactly as in the approved jaw test (shut: 1.80 times its length, 10.8 cm2); that is left as it is"""
import json, os, sys
import numpy as np
from multiprocessing import get_context
from scipy.spatial import cKDTree
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_mesh as M, s_pose as P, s_bones as R, s_test as T          # noqa
m, w = T.load(); names = R.NAMES; f = m['f']; rodp = np.zeros(len(m['v']), bool); rodp[f[m['kind'] == 2]] = True; ON = np.zeros(len(m['v']), bool); ON[f[~m['cap']]] = True; LIMIT = dict(short=.45, long=1.6, turned=10, sink=3, jaw_long=1.85, jaw_turned=12)
PAIRS = [('RightArm', 'Torso'), ('LeftArm', 'Torso'), ('RightArm', 'Neck'), ('LeftArm', 'Neck'), ('RightArm', 'Head'), ('LeftArm', 'Head'), ('RightArm', 'Jaw'), ('LeftArm', 'Jaw'), ('RightArm', 'LeftArm'), ('RightArm', 'RightLeg'), ('RightArm', 'LeftLeg'), ('LeftArm', 'LeftLeg'), ('LeftArm', 'RightLeg'), ('RightLeg', 'Torso'), ('LeftLeg', 'Torso'), ('LeftLeg', 'RightLeg'), ('Head', 'Neck'), ('Jaw', 'Neck'), ('Head', 'Torso'), ('Jaw', 'Torso')]


def scene(t):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    s = rs.EmbreeScene(); return s, TriangleMesh(s, t.astype(np.float32))


def normal(t): return np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])


def seen(q, px=150):
    t = q[f]; s, _k = scene(t); n = normal(t); c = (q.min(0) + q.max(0)) / 2; r = np.linalg.norm(q - c, axis=1).max(); i = np.arange(42) + .5; z = 1 - 2 * i / 42; a = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1); tot = back = cap = 0
    for d in D: x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); g = (np.arange(px) + .5) / px * 2 * r - r; X, Y = np.meshgrid(g, g); O = (c + d * (r + 1) + X[..., None] * x + Y[..., None] * y).reshape(-1, 3).astype(np.float32); h = s.run(O, np.tile((-d).astype(np.float32), (len(O), 1))); k = h[h >= 0]; tot += len(k); front = (n[k] @ d) > 0; back += (~front).sum(); cap += (front & m['cap'][k]).sum()
    return back / tot * 1000, cap / tot * 1000


def inside(t, pts):
    s, _k = scene(t); n = normal(t); v = np.zeros(len(pts))
    for d in ((.31, .52, .79), (-.71, .22, -.67), (.55, -.78, .3)): d = np.array(d) / np.linalg.norm(d); h = s.run(pts.astype(np.float32), np.tile(d.astype(np.float32), (len(pts), 1))); ok = h >= 0; b = np.zeros(len(pts), bool); b[ok] = (n[h[ok]] @ d) > 0; v += b
    return v >= 2


def free(part):
    """points of a part beyond the bending skin at its root"""
    k = M.PARTS[part]; own = lambda *x: [names.index(n) for n in names if any(n.startswith(y) for y in x)]; s = k[:-3]; i = own(s + 'UpperArm', s + 'LowerArm', s + 'Wrist', s + 'Hand', s + 'Claw') if k.endswith('Arm') else own(s + 'UpperLeg', s + 'LowerLeg', s + 'Foot', s + 'Toes') if k.endswith('Leg') else own('Head') if k == 'Head' else own('Jaw') if k == 'Jaw' else own('Pelvis', 'Spine', 'Chest', 'RightShoulder', 'LeftShoulder') if k == 'Torso' else own('Neck', 'Chest', 'Head'); return (m['part'] == part) & (w[:, i].sum(1) > .995)


FREE = {i: free(i) for i in range(10)}; TRI = {i: f[(m['part'][f[:, 0]] == i) & (m['kind'] != 2)] for i in range(10)}


def sink(q):
    o = {}; rod = {}
    for a, b in PAIRS:
        i, j = M.PARTS.index(a), M.PARTS.index(b); best = [0, 0]
        for x, y in ((i, j), (j, i)):
            for u in (0, 1):
                k = np.flatnonzero(FREE[x] & (rodp == bool(u))); tgt = q[(m['part'] == y) & ON & ~rodp]; lo, hi = tgt.min(0), tgt.max(0); k = k[((q[k] > lo) & (q[k] < hi)).all(1)]
                if len(k): k = k[inside(q[TRI[y]], q[k])]
                if len(k) > (12 if not u else 2): d = cKDTree(tgt).query(q[k])[0]; best[u] = max(best[u], float(np.quantile(d, .98)))
        o[f'{a} in {b}'] = round(best[0] * 100, 2); rod[f'{a} in {b}'] = round(best[1] * 100, 2)
    return o, rod


def one(a):
    n, p, mv, full = a; r = T.measure(m, w, p, mv); s, rod = sink(r['q']); s = {k: round(x - REST_SINK[0][k], 2) for k, x in s.items() if x - REST_SINK[0][k] > .3}; rod = {k: round(x - REST_SINK[1][k], 2) for k, x in rod.items() if x - REST_SINK[1][k] > .5}; o = dict(pose=n, shortest=round(r['low'], 3), longest=round(r['high'], 3), turned_cm2=round(r['turned'], 2), gap_mm=round(r['gap'], 5), sinks_cm=s, rods_cm=rod)
    if full: b, c = seen(r['q']); o.update(back_permille=round(b, 3), closing_permille=round(c, 3), back_more=round(b - REST_SEEN[0], 3), closing_more=round(c - REST_SEEN[1], 3))
    approved = n.startswith('Jaw') or n == 'jaw'; o['ok'] = bool(o['shortest'] >= LIMIT['short'] and o['longest'] <= (LIMIT['jaw_long'] if approved else LIMIT['long']) and o['turned_cm2'] <= (LIMIT['jaw_turned'] if approved else LIMIT['turned']) and max(s.values(), default=0) <= LIMIT['sink']); return o


S2 = ('left', 'Left'), ('right', 'Right')
SWEEP = dict(neck_turn=lambda a: {'Neck': (0, 0, a)}, neck_nod=lambda a: {'Neck': (a, 0, 0)}, neck_tilt=lambda a: {'Neck': (0, a, 0)}, head_turn=lambda a: {'Head': (0, 0, a)}, head_nod=lambda a: {'Head': (a, 0, 0)}, head_tilt=lambda a: {'Head': (0, a, 0)}, jaw=lambda a: {'Jaw': (a, 0, 0)}, spine_bend=lambda a: {'Spine': (a, 0, 0)}, spine_turn=lambda a: {'Spine': (0, a, 0)}, spine_lean=lambda a: {'Spine': (0, 0, a)}, chest_bend=lambda a: {'Chest': (a, 0, 0)}, chest_turn=lambda a: {'Chest': (0, a, 0)}, chest_lean=lambda a: {'Chest': (0, 0, a)}, right_wrist=lambda a: P.arm('Right', wrist=a), right_hand=lambda a: P.arm('Right', hand=a), right_claws=lambda a: P.claws(a))
for l, S in S2: SWEEP.update({f'{l}_{k}': (lambda a, S=S, x=x: P.arm(S, **{x: a})) for k, x in (('shoulder_up', 'lift'), ('shoulder_forward', 'reach'), ('arm_swing', 'fwd'), ('arm_out', 'out'), ('arm_twist', 'twist'), ('elbow', 'elbow'))}); SWEEP.update({f'{l}_{k}': (lambda a, S=S, x=x: P.leg(S, **{x: a})) for k, x in (('leg_swing', 'fwd'), ('leg_out', 'out'), ('knee', 'knee'), ('ankle', 'foot'), ('toes', 'toes'))})


def sweep(a):
    k, s = a; g = SWEEP[k]; last = 0; why = 'the range tested'; go = lambda d: one((k, g(s * d), None, False)); bad = None
    for d in range(10, 95, 10):
        r = go(d)
        if not r['ok']: h = go(d - 5); last, bad = (d - 5, r) if h['ok'] else (d - 10, h); break
        last = d
    if bad: r = bad; why = ', '.join(x for x in (f"sinks {max(r['sinks_cm'], key=r['sinks_cm'].get)} {max(r['sinks_cm'].values())} cm" if max(r['sinks_cm'].values(), default=0) > LIMIT['sink'] else '', f"turned {r['turned_cm2']} cm2" if r['turned_cm2'] > LIMIT['turned'] else '', f"longest {r['longest']}" if r['longest'] > LIMIT['long'] else '', f"shortest {r['shortest']}" if r['shortest'] < LIMIT['short'] else '') if x)
    return k, s * last, why


REST_SINK = sink(m['v'])
if __name__ == '__main__':
    os.makedirs(M.ROOT + '/analysis', exist_ok=True); REST_SEEN = seen(m['v']); some = sys.argv[2:]
    if sys.argv[1] == 'poses':
        with get_context('fork').Pool(int(os.environ.get('POOL', 4))) as p: r = p.map(one, [(n, *x, True) for n, x in P.poses().items() if not some or any(y in n for y in some)], 1)
        if not some: json.dump(dict(rest_sinks_cm=REST_SINK[0], rest_rods_cm=REST_SINK[1], rest_seen_permille=[round(x, 3) for x in REST_SEEN], limits=LIMIT, poses=r), open(M.ROOT + '/analysis/poses.json', 'w'), indent=1)
        print('rest: back of the skin seen', round(REST_SEEN[0], 3), 'closing pieces', round(REST_SEEN[1], 3), 'per thousand; overlaps at rest', {k: v for k, v in REST_SINK[0].items() if v}); [print(f"{x['pose']:20s} {'ok  ' if x['ok'] else 'LOOK'} {x['shortest']:5.2f} {x['longest']:5.2f} turned {x['turned_cm2']:6.2f} back {x['back_more']:+.3f} closing {x['closing_more']:+.3f} {x['sinks_cm'] or ''} {'rods ' + str(x['rods_cm']) if x['rods_cm'] else ''}") for x in r]
    else:
        with get_context('fork').Pool(int(os.environ.get('POOL', 4))) as p: r = p.map(sweep, [(k, s) for k in SWEEP for s in (1, -1) if not some or any(y in k for y in some)], 1)
        o = {}; [o.setdefault(k, {}).update({'+' if a > 0 or (a == 0 and '+' not in o.get(k, {})) else '-': [a, y]}) for k, a, y in r]; some or json.dump(o, open(M.ROOT + '/analysis/ranges.json', 'w'), indent=1); [print(f'{k:22s} {x}') for k, x in o.items()]

"""Purple Monster V5, rigged: measures every frame of the clips. Needs embreex.    python m_test.py [CLIP ...] -> analysis/clips.json

The limits of the approved skeleton (../purple_monster_v5_r5_rig): skin between 0.45 and 1.6 times its length, at most 4 cm2 turned over, parts sinking at most 3 cm into each other, no opening into the body. And: standing feet do not slide,
nothing goes through the floor, no bone jumps (largest turn from one frame to the next, and how suddenly it changes), and a looping clip closes without a jolt
"""
import json, os, sys
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m_clips as C  # noqa: E402
import k_audit as A  # noqa: E402
REST = {s: C._m['v'][C.SOLE[s]] for s in C.SOLE}; LOW = C._m['v'][:, 2].min()


def frame(a):
    n, i, p, mv = a; r = A.T.measure(A.m, A.w, p, mv); q = r['q']; s = A.sink(q); s = {k: round(x - A.REST_SINK[k], 2) for k, x in s.items() if x - A.REST_SINK[k] > .3}; b = A.seen(q, 110)
    return dict(i=i, low=r['low'], high=r['high'], turned=r['turned'], gap=r['gap'], sink=s, back=b[0], cap=b[1], floor=(q[:, 2].min() - LOW) * 100, sole={k: q[v] for k, v in C.SOLE.items()})


def turn(a, b): return np.degrees(np.arccos(np.clip((np.trace(a.T @ b) - 1) / 2, -1, 1)))


def report(n, c, R, base):
    f = C.FPS; mat = lambda p, b: (lambda r: np.eye(3) if r is None else (r if np.ndim(r) == 2 else C.P.euler(*r)))(p.get(b)); bones = [b[0] for b in C.R.BONES if b[0] != 'Root']; loop = C.LOOP[n]; T = {b: [mat(p, b) for p, _ in c] for b in bones}; sp = {b: np.array([turn(x, y) for x, y in zip(T[b], T[b][1:])]) for b in bones}
    log = lambda x: (lambda v, t: v * (t / (2 * np.sin(t)) if t > 1e-6 else .5))(np.array((x[2, 1] - x[1, 2], x[0, 2] - x[2, 0], x[1, 0] - x[0, 1])), np.arccos(np.clip((np.trace(x) - 1) / 2, -1, 1))); w = {b: np.degrees([log(y @ x.T) for x, y in zip(T[b], T[b][1:])]) for b in bones}; jolt = {b: np.linalg.norm(np.diff(np.concatenate([v[-1:], v]) if loop else v, axis=0), axis=1) for b, v in w.items()}
    ground = C.SPEED / f if n == 'Walk' else 0.; slide = 0.; slip = []; lift = {s: [] for s in C.SOLE}
    for s in C.SOLE:
        for x, y in zip(R, R[1:]):
            a, b = x['sole'][s], y['sole'][s]; down = (a[:, 2] - LOW < .004) & (b[:, 2] - LOW < .004)
            if down.sum() > 3: v = float(np.quantile(np.linalg.norm((b - a)[down, :2] - (0, ground), axis=1), .9)); slip.append((round(v * 1000, 1), s[0], x['i'])); slide = max(slide, v)
        lift[s] = [float(r['sole'][s][:, 2].min() - LOW) for r in R]
    k = lambda d: max(d, key=lambda b: d[b].max()); a, b = k(sp), k(jolt); worst = {}
    for r in R:
        for q, x in r['sink'].items(): worst[q] = max(worst.get(q, 0), x)
    bad = [r['i'] for r in R if r['low'] < .45 or r['high'] > 1.6 or r['turned'] > 4 or max(r['sink'].values(), default=0) > 3]; angle = lambda b: [round(float(x), 1) for x in (lambda e: (*e.min(0), *e.max(0)))(np.array([p[b] if np.ndim(p.get(b)) == 1 else (0, 0, 0) for p, _ in c], float))]
    o = dict(clip=n, frames=len(c), seconds=round((len(c) - 1) / f, 3), loops=loop, shortest=round(min(r['low'] for r in R), 3), longest=round(max(r['high'] for r in R), 3), turned_cm2=round(max(r['turned'] for r in R), 2), gap_mm=round(max(r['gap'] for r in R), 4), sinks_cm=worst, opening_more_permille=round(max(r['back'] for r in R) - base[0], 3), closing_more_permille=round(max(r['cap'] for r in R) - base[1], 3), frames_outside_limits=bad, floor_cm=round(min(r['floor'] for r in R), 2), foot_slide_mm_per_frame=round(slide * 1000, 2), foot_slide_where=sorted(slip)[::-1][:4], one_foot_down_always=bool(max(min(x) for x in zip(*lift.values())) < .006), fastest_turn=dict(bone=a, degrees_per_frame=round(float(sp[a].max()), 1), frame=int(sp[a].argmax())), sharpest_change=dict(bone=b, degrees=round(float(jolt[b].max()), 1), frame=int(jolt[b].argmax())), angles_min_max={x: angle(x) for x in bones if np.ndim(c[0][0].get(x)) == 1})
    if loop: o['loop_jolt_degrees'] = round(max(float(v[0]) for v in jolt.values()), 2)
    return o


if __name__ == '__main__':
    os.makedirs(os.path.dirname(os.path.abspath(__file__)) + '/../analysis', exist_ok=True); out = os.path.dirname(os.path.abspath(__file__)) + '/../analysis/clips.json'; J = json.load(open(out)) if os.path.exists(out) else {}; base = A.seen(C._m['v'], 110)
    with Pool(4) as pool:
        for n in sys.argv[1:] or C.SECONDS:
            c, miss = C.clip(n); R = pool.map(frame, [(n, i, p, mv) for i, (p, mv) in enumerate(c)], chunksize=3); o = report(n, c, R, base); o['foot_misses_mm'] = round(miss * 1000, 3); J[n] = o; print(json.dumps({k: v for k, v in o.items() if k != 'angles_min_max'}), flush=True)
            for r in R:
                if r['i'] in o['frames_outside_limits']: print('   frame', r['i'], round(r['low'], 2), round(r['high'], 2), round(r['turned'], 2), r['sink'])
    json.dump(J, open(out, 'w'), indent=1)

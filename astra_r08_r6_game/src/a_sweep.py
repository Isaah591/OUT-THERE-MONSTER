"""ASTRA R08, Roblox model from the approved sixth round: the 44-angle jaw test of the game mesh put into one file and judged, beside the sculpt's own results.

    python a_sweep.py gaps ANGLE ...     the true narrowest gaps, surface to surface, from points every half millimetre -> work/jaw/gaps_ANGLE.json
    python a_sweep.py      work/jaw/sweep_*.json (g_jaw.py on work/jaw_test.blend) -> analysis/jaw.json"""
import glob, json, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
def gaps(angles):
    import numpy as np, a_jaw as J
    from mathutils.bvhtree import BVHTree
    z = np.load(W + 'parts_jaw.npz'); G = J.groups(z); w = {p: z['w_' + p] for p in ('Head', 'Jaw', 'Muscles', 'Eyes', 'Neck')}; rng = np.random.default_rng(3)
    def cover(t, step=.0007):
        n = np.maximum(3, (np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2 / step ** 2).astype(int)); k = np.repeat(np.arange(len(t)), n); u = rng.random((len(k), 2)); u[u.sum(1) > 1] = 1 - u[u.sum(1) > 1]; return k, np.c_[1 - u.sum(1), u]
    def near(a, b):          # both ways, only where the boxes of the two surfaces come within 3 cm
        best = 9.
        for (ta, _), (tb, treeb) in ((a, b), (b, a)):
            lo, hi = tb.min((0, 1)) - .03, tb.max((0, 1)) + .03; q = ((ta.max(1) > lo) & (ta.min(1) < hi)).all(1); t = ta[q]
            if not len(t): continue
            c = t.mean(1); r = np.linalg.norm(t - c[:, None], axis=2).max(1); d = np.array([treeb.find_nearest(x)[3] for x in c]); t = t[d - r < min(best, d.min())]; k, e = cover(t); x = (e[:, :, None] * t[k]).sum(1); best = min(best, min(treeb.find_nearest(p)[3] for p in x))
        return best
    for a in angles:
        S = {}
        for n, (p, sel) in G.items(): v = J.turn(z[p + '_v'], w[p], a); f = z[p + '_f'][sel]; S[n] = v[f], BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)
        r = {f'{x} to {y}': round(1000 * near(S[x], S[y]), 2) for x, y in J.PAIRS if y != 'neck'}; json.dump(r, open(f'{W}jaw/gaps_{a:g}.json', 'w')); print(a, r, flush=True)


if __name__ == '__main__':
    if sys.argv[1:2] == ['gaps']: gaps([float(a) for a in sys.argv[2:]]); raise SystemExit
    load = lambda f: (lambda q: q if isinstance(q, list) else list(q.values())[0] if isinstance(list(q.values())[0], list) else list(q.values()))(json.load(open(f)))
    R = sorted((r for f in glob.glob(W + 'jaw/sweep_*.json') for r in load(f)), key=lambda r: r['angle']); assert [r['angle'] for r in R] == [float(a) for a in range(44)]
    pairs = [k for k in R[0] if '|' in k or k in ('upper_lower', 'upper_upper', 'lower_lower')]; hits = {r['angle']: {k: r[k] for k in pairs if r[k]} for r in R}; hits = {a: h for a, h in hits.items() if h}; known = R[0]
    small = {k: min((r[k], r['angle']) for r in R if k in r) for k in sorted(known) if k.startswith('gap_')}; out = dict(angles_tested=len(R), pairs_of_surfaces_tested=len(pairs), collisions=hits, smallest_gap_mm_and_angle=small, joint_gap_mm=[min(r['joint_gap_mm'][0] for r in R), max(r['joint_gap_mm'][1] for r in R)], rigid_worst_mm=max(max(r['rigid_mm'].values()) for r in R), muscle_edges=[min(r['muscle_edges'][0] for r in R), max(r['muscle_edges'][-1] for r in R)], muscle_turned_over=max(r['muscle_turned_over'] for r in R), neck_edges=[min(r['neck_edges'][0] for r in R), max(r['neck_edges'][-1] for r in R)])
    g = {float(os.path.basename(f)[5:-5]): json.load(open(f)) for f in glob.glob(W + 'jaw/gaps_*.json')}; out['true_gap_surface_to_surface_mm_and_angle'] = {k: min((g[a][k], a) for a in g) for k in (next(iter(g.values())) if g else ())}; out['true_gap_angles'] = len(g)
    print(json.dumps(out)); json.dump(dict(summary=out, every_angle=R), open(ROOT + '/analysis/jaw.json', 'w'), indent=1)

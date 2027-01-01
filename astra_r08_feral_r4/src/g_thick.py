"""ASTRA R08, feral rework, fourth round: how thick he is, each part cut square to its own length: the diameter of a circle with the area of the cut (its convex outline), middle of nine cuts.    python g_thick.py -> analysis/thickness.json"""
import importlib.util as U, json, os, sys
import numpy as np
import scipy  # noqa: F401
from scipy.spatial import ConvexHull
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import g_check as C  # noqa: E402


def plan(p): s = U.spec_from_file_location('p' + str(abs(hash(p))), p); m = U.module_from_spec(s); s.loader.exec_module(m); return {q['n']: q['P'] for q in m.M}


def cut(V, a, b, reach):
    u = (b - a) / np.linalg.norm(b - a); x = np.cross(u, (1, 0, 0) if abs(u[0]) < .7 else (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(u, x); o = []
    for t in np.linspace(.2, .8, 9):
        c = a + (b - a) * t; q = V - c; q = q[(np.abs(q @ u) < .012)]; p = np.c_[q @ x, q @ y]
        p = p[np.linalg.norm(p, axis=1) < reach]                          # leaves out the other limbs and far rod ends
        if len(p) > 20: o.append(2 * np.sqrt(ConvexHull(p).volume / np.pi))
    return float(np.median(o))


P, b, n, ends, h = C.game(); J = lambda k: (ends[n.index(k), :3], ends[n.index(k), 3:]); out = {}
GA = dict(torso=('Pelvis', 'Spine', 'Chest'), long_upper=('RightUpperArm',), long_lower=('RightLowerArm',), short_upper=('LeftUpperArm',), short_lower=('LeftLowerArm',), thigh_right=('RightUpperLeg',), thigh_left=('LeftUpperLeg',), shin_right=('RightLowerLeg',), shin_left=('LeftLowerLeg',))
MU = dict(torso=('pelvis', 'neck'), long_upper=('triR', 'bicR'), long_lower=('foreRa', 'foreRb', 'foreRc'), short_upper=('bicL', 'triL'), short_lower=('foreLa', 'foreLb'), thigh_right=('quadRa', 'quadRb', 'hamR'), thigh_left=('quadLa', 'quadLb', 'hamL'), shin_right=('calfR', 'shinR'), shin_left=('calfL', 'shinL'))
for k in GA:
    g = P[np.isin(b, [n.index(x) for x in GA[k]])]; a0, a1 = (J('Pelvis')[0], J('Chest')[1]) if k == 'torso' else J(GA[k][0]); r = .62 if k == 'torso' else .28; row = dict(game=round(100 * cut(g, a0, a1, r)))
    for w, d in (('last_version', REPO + '/astra_r08_feral_r3'), ('new', ROOT)): M = plan(d + '/src/g_plan.py'); V = np.load(d + '/work/skin_body.npz')['V'].astype(float); q = (M['pelvis'].mean(0), np.array([.01, -.63, 2.22])) if k == 'torso' else (np.mean([M[x][0] for x in MU[k]], 0), np.mean([M[x][-1] for x in MU[k]], 0)); row[w] = round(100 * cut(V[::2], *q, .46 if k == 'torso' else r))
    out[k + '_cm'] = row
json.dump(out, open(ROOT + '/analysis/thickness.json', 'w'), indent=1); [print(k, v) for k, v in out.items()]

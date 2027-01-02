"""ASTRA R08, Roblox model from the approved sixth round: step 3, the mouth of the simplified head.

    python a_jaw.py repair     work/parts.npz -> work/parts_jaw.npz     turns the jaw from shut to wide open; where simplified surfaces touch, they are drawn back a little, until nothing does
    python a_jaw.py spread     work/parts_jaw.npz, in place             points that lie on top of one another are drawn apart by a fraction of a millimetre: no triangle without area
    python a_jaw.py blend      -> work/jaw_test.blend                   the simplified head as the approved round's own test (g_jaw.py) wants it, which then judges it

Simplifying moves every surface by about a millimetre, and the narrowest gap in the approved mouth is under two."""
import math, os, pickle, sys, time
import numpy as np
from scipy.spatial import cKDTree
import bpy
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
REST = 34.; LEAST = .0006          # the angle he was modelled at; gap aimed at while repairing (m)
A_, B_ = (np.array(x) for x in pickle.load(open(SC + 'info_head_C.pkl', 'rb'))['joint']); AX = (B_ - A_) / np.linalg.norm(B_ - A_); MID = (A_ + B_) / 2


def weights(name, v):
    """how far a point follows the jaw (0 .. 1), from the nearest point of the sculpt"""
    if name == 'Jaw': return np.ones(len(v))
    if name == 'Muscles': z = np.load(SC + 'skin_head_S.npz'); return near(z['V'], z['wj'], v)
    if name in ('Neck', 'Torso'): z = np.load(SC + 'skin_body.npz'); V = z['V'].astype(float); n = np.load(SC + 'neck.npz'); V[n['i']] = n['V']; w = np.zeros(len(V)); w[n['i']] = n['wj']; lo, hi = V[n['i']].min(0) - .05, V[n['i']].max(0) + .05; k = ((V > lo) & (V < hi)).all(1); q = ((v > lo + .02) & (v < hi - .02)).all(1); out = np.zeros(len(v)); out[q] = near(V[k], w[k], v[q]); return out
    return np.zeros(len(v))


def near(P, w, v):
    d, i = cKDTree(P).query(v, k=6, workers=4); k = 1 / (d + 1e-4) ** 2; return (w[i] * k).sum(1) / k.sum(1)


def turn(v, w, angle):
    """Blender's and Roblox's own way to move a point that follows two bones"""
    t = math.radians(angle - REST); c, s = math.cos(t), math.sin(t); q = v - MID; r = q * c + np.cross(AX, q) * s + np.outer(q @ AX, AX) * (1 - c) + MID; return v + (r - v) * w[:, None]


def groups(z):
    """surfaces that must not touch: name -> (part, which triangles)"""
    k = {p: z[p + '_kind'] for p in PARTS}; return dict(skull=('Head', k['Head'] == 0), jaw=('Jaw', k['Jaw'] == 0), muscles=('Muscles', k['Muscles'] == 0), upper=('Head', k['Head'] == 1), lower=('Jaw', k['Jaw'] == 1), rods=('Head', k['Head'] == 2), eyes=('Eyes', k['Eyes'] >= 0), neck=('Neck', k['Neck'] >= 0))


PAIRS = [('upper', 'lower'), ('upper', 'jaw'), ('upper', 'muscles'), ('upper', 'neck'), ('lower', 'skull'), ('lower', 'muscles'), ('lower', 'rods'), ('lower', 'eyes'), ('lower', 'neck'), ('jaw', 'skull'), ('jaw', 'rods'), ('jaw', 'eyes')]


def normals(v, f): n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N = np.zeros_like(v); [np.add.at(N, f[:, i], n) for i in range(3)]; return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-20)


def touching(z, w, G, angle, fat=0.):
    """pairs of triangles that cut one another at one angle; fat: every surface swollen by so much"""
    P = {}
    for n, (p, sel) in G.items():
        if n not in P: v = z[p + '_v'] + (normals(z[p + '_v'], z[p + '_f']) * fat if fat else 0.); f = z[p + '_f'][sel]; P[n] = BVHTree.FromPolygons(turn(v, w[p], angle).tolist(), f.tolist(), all_triangles=True), f
    return {(a, b): np.array(P[a][0].overlap(P[b][0]), int).reshape(-1, 2) for a, b in PAIRS}


def repair():
    """a point of bone, gum or muscle that is in a tooth's way moves straight away from the tooth's surface; teeth themselves are never changed"""
    t0 = time.time(); z = {k: x for k, x in np.load(W + 'parts.npz').items()}; w = {p: weights(p, z[p + '_v']) for p in ('Head', 'Jaw', 'Muscles', 'Eyes', 'Neck')}; G = groups(z); v0 = {p: z[p + '_v'].copy() for p in w}; angles = [0, .5, 1, 1.5, 2, 3, 4.5, 6, 8, 11, 14, 17, 20, 24, 28, 31, 34, 37, 40, 43]
    for turn_ in range(40):
        total = 0; clear = LEAST + .0003 * turn_
        for a in angles:
            for (x, y), p in touching(z, w, G, a, LEAST / 2).items():
                if not len(p): continue
                total += len(p); print(f'round {turn_}, {a} degrees: {x} and {y}, {len(p)}', flush=True); part, sel = G[y]; q, s2 = G[x]; near_ = np.unique(z[part + '_f'][sel][p[:, 1]]); f = z[q + '_f'][s2]; T = BVHTree.FromPolygons(turn(z[q + '_v'], w[q], a).tolist(), f.tolist(), all_triangles=True); V = turn(z[part + '_v'], w[part], a); c = V[near_]; ring = np.flatnonzero(cKDTree(c).query(V)[0] < .005); ring = np.intersect1d(ring, np.unique(z[part + '_f'][sel]))
                for i in ring:
                    loc, n, _, d = T.find_nearest(V[i].tolist()); e = V[i] - np.array(loc); side = float(e @ np.array(n)); d = d if side > 0 else -d
                    if d < clear: back = np.array(n) * (clear - d); t = math.radians(REST - a) * w[part][i]; z[part + '_v'][i] += back * math.cos(t) + np.cross(AX, back) * math.sin(t) + AX * (AX @ back) * (1 - math.cos(t))
        if not total: break
    print('nothing touches' if not total else 'STILL TOUCHING', f'after {turn_} rounds, {time.time() - t0:.0f} s')
    for p in w: d = np.linalg.norm(z[p + '_v'] - v0[p], axis=1); print(p, 'points moved:', int((d > 0).sum()), 'of', len(d), f'by {1000 * d[d > 0].mean() if (d > 0).any() else 0:.1f} mm, at most {1000 * d.max():.1f}')
    np.savez(W + 'parts_jaw.npz', **z, **{'w_' + p: x for p, x in w.items()})


def spread(least=1e-6, most=.0015):
    """least: smallest area in square studs; most: how far a point may move (m).  Points on the border between two parts stay where they are, so the parts still meet"""
    z = {k: x for k, x in np.load(W + 'parts_jaw.npz').items()}
    for p in PARTS:
        v, f = z[p + '_v'], z[p + '_f']; v0 = v.copy(); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); u, c = np.unique(np.sort(e, 1), axis=0, return_counts=True); rim = np.zeros(len(v), bool); rim[u[c == 1].ravel()] = True; area = lambda: np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2 / STUD ** 2; n0 = int((area() < least).sum()); nb = {}
        for r in range(60):
            bad = f[area() < least]
            if not len(bad): break
            for i in np.unique(bad):
                if rim[i]: continue
                if i not in nb: nb[i] = np.setdiff1d(u[(u == i).any(1)], i)
                d = v[nb[i]].mean(0) - v[i]; L = np.linalg.norm(d); v[i] += d / (L + 1e-12) * min(.00015, .25 * L); m = v[i] - v0[i]; k = np.linalg.norm(m); v[i] = v0[i] + m * min(1, most / (k + 1e-12))
        d = np.linalg.norm(v - v0, axis=1) * 1000; print(f'{p}: {n0} triangles without area, now {int((area() < least).sum())}; {int((d > 0).sum())} points moved, at most {d.max():.2f} mm')
    np.savez(W + 'parts_jaw.npz', **z)


def blend():
    """the names, attributes and bones g_jaw.py expects"""
    z = np.load(W + 'parts_jaw.npz'); G = groups(z); sys.path.insert(0, R6 + '/src'); import g_build as B; arm = B.rig(); a = np.load(SC + 'teeth_C.npz'); tree = cKDTree(a['V'])
    for n, k in dict(HeadSkull='skull', HeadJaw='jaw', HeadMuscles='muscles', TeethUpper='upper', TeethLower='lower', Eyes='eyes', HeadRods='rods', Body='neck').items():
        p, sel = G[k]; f = z[p + '_f'][sel]; u, j = np.unique(f, return_inverse=True); j = j.reshape(-1, 3); o = B.mesh('AstraFeral_' + n, z[p + '_v'][u].astype(np.float32), np.c_[j, j[:, 2]].astype(np.int32)); w = z['w_' + p][u]; put = lambda m, x: o.data.attributes.new(m, 'FLOAT', 'POINT').data.foreach_set('value', x.astype(np.float32)); put('wj', w)
        if 'Teeth' in n: i = np.zeros(len(u)); i[j.ravel()] = z[p + '_piece'][sel].repeat(3); put('id', i); put('t', a['t'][tree.query(z[p + '_v'][u])[1]])
        g = [o.vertex_groups.new(name='Head'), o.vertex_groups.new(name='Jaw')]; q = np.round(w * 250).astype(int)
        for v in np.unique(q): i = np.flatnonzero(q == v).tolist(); v < 250 and g[0].add(i, 1 - v / 250, 'REPLACE'); v > 0 and g[1].add(i, v / 250, 'REPLACE')
        d = o.modifiers.new('Rig', 'ARMATURE'); d.object = arm; o.parent = arm
    bpy.ops.wm.save_as_mainfile(filepath=W + 'jaw_test.blend', compress=False)


if __name__ == '__main__': bpy.ops.wm.read_factory_settings(use_empty=True); dict(repair=repair, spread=spread, blend=blend)[sys.argv[1]]()

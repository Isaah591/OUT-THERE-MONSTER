"""ASTRA R08, Roblox model from the approved sixth round: names, limits and which part everything belongs to.  Metres, Z up, he faces -Y; his long arm is his right (-X)."""
import os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; R6 = os.path.abspath(os.path.join(ROOT, '..', 'astra_r08_feral_r6')); SC = R6 + '/work/'; TEX = ROOT + '/textures/'; MASTER = TEX + 'source/'
NAME, STUD, RES = 'AstraR08', .28, 1024
PARTS = ('Head', 'Jaw', 'Muscles', 'Eyes', 'Neck', 'Torso', 'RightArm', 'LeftArm', 'RightLeg', 'LeftLeg')
# triangles each kind of surface may have in each part (Roblox: under 20,000 per MeshPart)
SKIN = dict(Head=12500, Jaw=7500, Muscles=6500, Neck=11000, Torso=14300, RightArm=13500, LeftArm=11000, RightLeg=14500, LeftLeg=14500)
TOOTH, HROD, STUMP = 210, 130, 5500          # per tooth, per rod in the head, the raw end of the short arm


def bones():
    sys.path.insert(0, R6 + '/src'); import g_plan as G; out = []
    for m in G.M:
        p = m['part']; x = m['P'][0][0]; part = 'Neck' if p == 'neck' else 'RightArm' if p in ('armR', 'foreR') else 'LeftArm' if p in ('armL', 'foreL') else ('RightLeg' if x < .1 else 'LeftLeg') if p in ('legR', 'legL', 'foot') else 'Torso'
        for a, b, r, s in zip(m['P'][:-1], m['P'][1:], m['R'][:-1], m['R'][1:]): out.append((PARTS.index(part), a, b, r, s))
    return out


def labels(X):
    """body part of every point: that of the muscle it lies nearest to, measured from the muscle's own surface"""
    best = np.full(len(X), 9., np.float32); lab = np.zeros(len(X), int)
    for p, a, b, r, s in bones():
        d = b - a; t = np.clip((X - a) @ d / (d @ d), 0, 1); q = np.linalg.norm(X - a - t[:, None] * d, axis=1) - (r + (s - r) * t); k = q < best; best[k] = q[k]; lab[k] = p
    return lab

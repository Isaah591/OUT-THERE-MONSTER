"""ASTRA R08, feral rework, fifth round: do the teeth keep clear of one another?  Leaving out the lowest fifth, where they stand side by side in the gum.  For every pair the smallest gap between their surfaces, from the axes and thickness of the finished teeth.
    python g_fit.py FOLDER_OF_WORK NAME      (also reads round 3's files, for comparison)"""
import os, pickle, sys
import numpy as np
from scipy.spatial import cKDTree


def gaps(w, name):
    z = np.load(f'{w}/teeth_{name}.npz'); rec = pickle.load(open(f'{w}/teeth_{name}.pkl', 'rb')); free = z['t'] > .22; V, i = z['V'][free], z['id'].astype(int)[free]; n = i.max() + 1; P = [V[i == k] for k in range(n)]; c = [p.mean(0) for p in P]; T = [cKDTree(p) for p in P]; G = np.full((n, n), 9.)
    for a in range(n):
        for b in range(a + 1, n):
            if np.linalg.norm(c[a] - c[b]) < .45: G[a, b] = G[b, a] = T[a].query(P[b])[0].min()
    return G, rec, P


if __name__ == '__main__':
    G, rec, P = gaps(sys.argv[1], sys.argv[2]); n = len(G); m = G.min(1); print(n, 'teeth; touching or closer than 4 mm to another:', int((m < .004).sum()), '; closer than 8 mm:', int((m < .008).sum()), '; middle gap mm', round(float(np.median(m)) * 1000, 1))
    if 'list' in sys.argv:
        for a in range(n):
            b = G[a].argmin(); print(a, rec[a]['row'], rec[a]['kind'], round(rec[a]['L'], 3), 'nearest', b, rec[b]['row'], 'gap mm', round(G[a, b] * 1000, 1))

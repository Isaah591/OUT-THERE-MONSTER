"""ASTRA R08, skeleton for the Roblox model of round 6: measures the test poses.    python s_test.py [part of a pose name ...]

shortest, longest: the skin's edges against their length at rest (all but the outermost thousandth), turned: skin that flips over against its surroundings (cm2), gap: widest opening between two MeshParts (mm)"""
import os, sys
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_mesh as M, s_bones as R, s_pose as P          # noqa


def load(): return M.load(), np.load(M.WORK + '/rig.npz')['w'].astype(float)


def measure(m, w, pose, mv=None):
    v, f, weld = m['v'], m['f'], m['weld']; fr = P.frames(pose, mv); q = P.skin(v, w, fr); g = f[np.isin(m['kind'], (0, 5))]; e = np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]); L = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); l = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1); ok = L > .004; r = l[ok] / L[ok]; c = np.zeros((weld.max() + 1, 3)); c[weld] = q; gap = np.linalg.norm(c[weld] - q, axis=1).max()
    n0 = np.cross(v[g[:, 1]] - v[g[:, 0]], v[g[:, 2]] - v[g[:, 0]]); n1 = np.cross(q[g[:, 1]] - q[g[:, 0]], q[g[:, 2]] - q[g[:, 0]]); T = np.stack([(fr[n] @ P.INV[n])[:3, :3] for n in R.NAMES]); nr = np.einsum('ij,jkl,il->ik', w[g].mean(1), T, n0); turned = (nr * n1).sum(1) < 0
    return dict(q=q, low=float(np.quantile(r, .001)), high=float(np.quantile(r, .999)), out=float(((r < .5) | (r > 1.8)).mean() * 100), turned=float(np.linalg.norm(n1[turned], axis=1).sum() / 2 * 1e4), gap=float(gap * 1000), floor=float(q[:, 2].min() * 100), e=e[ok], r=r, flip=g[turned])


def line(a):
    n, p, mv = a; m, w = DATA; a = measure(m, w, p, mv); j = np.argsort(-a['r'])[:len(a['r']) // 1000]; c = np.median(m['v'][a['e'][j, 0]], 0).round(2); return f"{n:20s} {a['low']:8.2f} {a['high']:8.2f} {a['out']:10.2f} {a['turned']:12.2f} {a['gap']:9.4f} {a['floor']:9.2f}   {c}"


if __name__ == '__main__':
    import multiprocessing as mp
    DATA = load(); k = sys.argv[1:]; L = [(n, p, mv) for n, (p, mv) in P.poses().items() if not k or any(x in n for x in k)]; print('pose                 shortest  longest   outside %   turned cm2   gap mm   lowest cm   worst stretch at')
    with mp.get_context('fork').Pool(4) as pool: print('\n'.join(pool.map(line, L, chunksize=2)))

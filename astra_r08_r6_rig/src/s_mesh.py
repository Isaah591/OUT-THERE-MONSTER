"""ASTRA R08, skeleton for the Roblox model of round 6: reads the game model once (never changes it) and keeps its numbers for the other scripts.    python s_mesh.py -> work/mesh.npz

metres, Z up, he faces -Y, his left is +X (the long arm is his right).  One list of points for all ten MeshParts: part = which one, weld = points of different parts on the same spot share a number,
kind = what a triangle is (0 skin, 1 teeth, 2 rods, 3 claws and bones, 4 straps, 5 stump, 6 eye, 9 hidden closing piece), piece = which tooth, rod, claw or strap."""
import json, os, sys
import numpy as np, scipy.spatial          # noqa
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); WORK = ROOT + '/work'; GAME = REPO + '/astra_r08_r6_game'; SC = REPO + '/astra_r08_feral_r6/work/'; NAME, STUD = 'AstraR08', .28
SRC = GAME + '/model/astra_r08_r6_game.blend'
PARTS = ['Head', 'Jaw', 'Muscles', 'Eyes', 'Neck', 'Torso', 'RightArm', 'LeftArm', 'RightLeg', 'LeftLeg']


def load(): return dict(np.load(WORK + '/mesh.npz'))


if __name__ == '__main__':
    import bpy
    os.makedirs(WORK, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=SRC); z = np.load(GAME + '/work/parts_jaw.npz'); V, F, P, K, I = [], [], [], [], []; n0 = 0
    for i, p in enumerate(PARTS):
        o = bpy.data.objects[f'{NAME}_{p}']; me = o.data; v = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get('co', v); m = np.array(o.matrix_world); v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; me.calc_loop_triangles(); f = np.zeros(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3)
        n = len(z[p + '_f']); assert (f[:n] == z[p + '_f']).all(), p; k = np.full(len(f), 9); k[:n] = z[p + '_kind']; j = np.full(len(f), -1); j[:n] = z[p + '_piece']; V.append(v * STUD); F.append(f + n0); P.append(np.full(len(v), i)); K.append(k); I.append(j); n0 += len(v); print(p, len(v), len(f), 'closing triangles', (k == 9).sum())
    V, F, P, K, I = map(np.concatenate, (V, F, P, K, I)); w = np.unique(np.round(V / 2e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); np.savez(WORK + '/mesh.npz', v=V, f=F, part=P, kind=K, piece=I, cap=K == 9, weld=w); print('points', len(V), 'welded', w.max() + 1, 'triangles', len(F), 'height', np.ptp(V[:, 2]).round(3))
    for i in range(10):
        for j in range(i):
            k = np.intersect1d(w[P == i], w[P == j])
            if len(k): print('  ', PARTS[j], PARTS[i], len(k), 'points shared')

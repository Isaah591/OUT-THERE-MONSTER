"""Purple Monster V5 R5, rig: reads R5's game model once (never changes it) and keeps its numbers for the other scripts.    python k_mesh.py -> model/work/mesh.npz

metres, Z up, the creature faces -Y, its left is +X. One list of points for all seven MeshParts: part = which one, weld = points of different parts that lie on the same spot share a number.
"""
import os
import numpy as np, scipy.spatial  # noqa
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); REPO = os.path.dirname(ROOT); WORK = f'{ROOT}/model/work'; R5 = f'{REPO}/purple_monster_v5_r5'; NAME = 'PurpleMonsterV5'; STUD = .28
PARTS = ['Head', 'Jaw', 'Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg']


def load(): return dict(np.load(f'{WORK}/mesh.npz'))


if __name__ == '__main__':
    import bpy
    bpy.ops.wm.open_mainfile(filepath=f'{R5}/model/purple_monster_v5_r5_game.blend'); V, F, P, C, n0 = [], [], [], [], 0; caps = np.load(f'{REPO}/purple_monster_v5_r4/model/work/caps.npz')
    for i, p in enumerate(PARTS):
        o = bpy.data.objects[f'{NAME}_{p}']; me = o.data; v = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); m = np.array(o.matrix_world); v = v @ m[:3, :3].T + m[:3, 3]; me.calc_loop_triangles(); f = np.zeros(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3); c = np.zeros(len(f), bool); c[len(f) - len(caps[p]):] = True; V.append(v); F.append(f + n0); P.append(np.full(len(v), i)); C.append(c); n0 += len(v); print(p, len(v), len(f), 'closing triangles', c.sum(), 'box', v.min(0).round(2), v.max(0).round(2), [x.name for x in o.modifiers], o.parent)
    V, F, P, C = map(np.concatenate, (V, F, P, C)); V = V * STUD; w = np.unique(np.round(V / 2e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); np.savez(f'{WORK}/mesh.npz', v=V, f=F, part=P, cap=C, weld=w); print('points', len(V), 'welded', w.max() + 1, 'triangles', len(F), 'height', np.ptp(V[:, 2]).round(3))
    for i in range(7):
        for j in range(i): k = np.intersect1d(w[P == i], w[P == j]); print(PARTS[i], PARTS[j], len(k), V[np.isin(w, k) & (P == i)].mean(0).round(3) if len(k) else '') if len(k) else None

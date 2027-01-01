"""ASTRA R08, refinement: the size of every body part, station by station, against the model that is in the game.
    python a_limbs.py SKIN.npz [NAME]  -> analysis/limbs_NAME.json   (widths across and front to back, as a share of the in-game model's)"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import scipy  # noqa: F401,E402
from scipy.spatial import cKDTree  # noqa: E402
CACHE = f'{ROOT}/work/game_points.npz'


def game():
    """points spread evenly over the in-game model, in metres, each with its bone; and the bones' two ends"""
    if not os.path.exists(CACHE):
        import bpy
        bpy.ops.wm.open_mainfile(filepath=f'{REPO}/experimental_02/model/astra_r08_exp02_game.blend'); a = bpy.data.objects['ASTRA_R08']; k = 1 / 3.54; names = [b.name for b in a.data.bones]; P = []; W = []; rng = np.random.default_rng(1)
        for o in (bpy.data.objects['ASTRA_R08_Body'], bpy.data.objects['ASTRA_R08_Head']):
            m = o.data; m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); g = {x.index: names.index(x.name) for x in o.vertex_groups if x.name in names}; b = np.array([max(((q.weight, g[q.group]) for q in x.groups if q.group in g), default=(0, 0))[1] for x in m.vertices])
            T = v[t]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; i = rng.choice(len(t), 400000, p=ar / ar.sum()); r = rng.random((len(i), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; P.append(T[i, 0] + r[:, :1] * (T[i, 1] - T[i, 0]) + r[:, 1:] * (T[i, 2] - T[i, 0])); W.append(b[t[i, 0]])
        np.savez(CACHE, P=(np.concatenate(P) * k).astype(np.float32), b=np.concatenate(W).astype(np.int16), names=np.array(names), ends=np.array([[*(a.matrix_world @ b.head_local), *(a.matrix_world @ b.tail_local)] for b in a.data.bones]) * k)
    return np.load(CACHE)


PARTS = {'right thigh': ['RightUpperLeg'], 'right shin': ['RightLowerLeg'], 'right foot': ['RightFoot', 'RightToes'], 'left thigh': ['LeftUpperLeg'], 'left shin': ['LeftLowerLeg'], 'left foot': ['LeftFoot', 'LeftToes'],
         'long arm, upper': ['RightUpperArm'], 'long arm, lower': ['RightLowerArm', 'RightWrist', 'RightHand'], 'short arm, upper': ['LeftShoulder', 'LeftUpperArm'], 'short arm, lower': ['LeftLowerArm', 'LeftWrist', 'LeftHand'], 'torso': ['Pelvis', 'Spine', 'Chest'], 'neck': ['Neck'], 'skull': ['Head']}


def sizes(P, b, g, n=7):
    names = list(g['names']); out = {}
    for part, bones in PARTS.items():
        i = [names.index(x) for x in bones]; p = P[np.isin(b, i)]; q = g['P'][np.isin(g['b'], i)]; e = g['ends'][i]; ax = e[-1, 3:] - e[0, :3]
        if 'foot' in part: ax = ax * (1, 1, 0)
        if part in ('skull',): ax = np.array([0, 0, 1.])
        if part == 'jaw': ax = np.array([0, -.5, -1.])
        if part == 'torso': ax = e[-1, 3:] - e[0, :3]
        ax = ax / np.linalg.norm(ax); u = np.cross(ax, (0, 0, 1.) if abs(ax[2]) < .9 else (0, 1., 0)); u = u / np.linalg.norm(u) if 'foot' in part else np.array([1, 0, 0]) - ax[0] * ax; u /= np.linalg.norm(u); v = np.cross(ax, u); c = q.mean(0); t = (q - c) @ ax; lo, hi = np.percentile(t, [6, 94]); rows = []
        for s in np.linspace(lo, hi, n):
            f = lambda X: [float(np.ptp(np.percentile((X[np.abs((X - c) @ ax - s) < .022] - c) @ w, [1, 99]))) if (np.abs((X - c) @ ax - s) < .022).sum() > 30 else np.nan for w in (u, v)]
            rows.append([*f(q), *f(p)])
        out[part] = np.array(rows)
    return out


def main(skin, name):
    g = game(); z = np.load(skin); P = z['V'] if 'V' in z.files else z['P']; d, j = cKDTree(g['P']).query(P[::7], workers=-1); out = sizes(P[::7], g['b'][j], g)
    print(f'{name}: part, then across / front to back at 7 stations (share of the in-game model), middle value'); J = {}
    for k, r in out.items():
        x = r[:, 2] / r[:, 0]; y = r[:, 3] / r[:, 1]; J[k] = dict(across=[round(float(a), 2) for a in x], depth=[round(float(a), 2) for a in y], middle=[round(float(np.nanmedian(x)), 2), round(float(np.nanmedian(y)), 2)], game_cm=[[round(100 * float(a), 1) for a in q[:2]] for q in r]); print(f'{k:18s}', ' '.join(f'{a:.2f}' for a in x), ' | ', ' '.join(f'{a:.2f}' for a in y), ' | ', *J[k]['middle'])
    json.dump(J, open(f'{ROOT}/analysis/limbs_{name}.json', 'w'), indent=1)


if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'refined')

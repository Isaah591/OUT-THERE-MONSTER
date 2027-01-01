"""ASTRA R08, feral rework, sixth round: does the mouth work?  Opens the finished Blender file, turns the jaw bone to one angle after the other and measures the surfaces as Blender moves them.
    python g_jaw.py FILE.blend OUT.json ANGLE [ANGLE ...]      (degrees of opening: 0 = shut)
For every angle: triangles that cut through one another (upper against lower teeth, teeth against their neighbours, against the other jaw, muscles, rods, eye and neck; skull against jaw), the narrowest gaps, the joint, the seat of every tooth, the stretch and folding of the muscles."""
import json, math, os, pickle, sys, time
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import heads as HD  # noqa: E402
NAMES = ('HeadSkull', 'HeadJaw', 'HeadMuscles', 'TeethUpper', 'TeethLower', 'Eyes', 'HeadRods', 'Body')


def co(me): v = np.empty(3 * len(me.vertices), np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)


def quads(me): q = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', q); return q.reshape(-1, 4)


def tris(Q): T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); return T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]


def tree(V, T, keep=None):
    T = T if keep is None else T[keep[T].any(1)]; u, j = np.unique(T, return_inverse=True); return BVHTree.FromPolygons(V[u].astype(float).tolist(), j.reshape(-1, 3).tolist(), epsilon=0.), T


def depth(P, V, T, which):
    """how deep the deepest point of the named teeth lies inside a closed surface: inside or outside by counting how often a line to the far side passes through it"""
    t = BVHTree.FromPolygons(V.tolist(), T.tolist(), epsilon=0.); d = 0.
    for p in P[which][::3]:
        o, n = p.copy(), 0
        while n < 60:
            h = t.ray_cast(o, (.57, .31, .76))
            if h[0] is None: break
            n += 1; o = np.array(h[0]) + np.array((.57, .31, .76)) * 1e-6
        if n % 2: d = max(d, t.find_nearest(p)[3])
    return d


def run(path, out, angles):
    t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=path); sc = bpy.context.scene; arm = bpy.data.objects['AstraFeral_Rig']; jaw = arm.pose.bones['Jaw']; ob = {n: bpy.data.objects['AstraFeral_' + n] for n in NAMES if 'AstraFeral_' + n in bpy.data.objects}; T = {n: tris(quads(o.data)) for n, o in ob.items()}; R0 = {n: co(o.data) for n, o in ob.items()}; E = {n: np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]) for n, t in T.items()}; ids = {}
    for n in ('TeethUpper', 'TeethLower'): a = np.empty(len(R0[n]), np.float32); ob[n].data.attributes['id'].data.foreach_get('value', a); ids[n] = a.astype(int)
    ft = {}
    for n in ('TeethUpper', 'TeethLower'): a = np.empty(len(R0[n]), np.float32); ob[n].data.attributes['t'].data.foreach_get('value', a); ft[n] = a
    wj = np.empty(len(R0['HeadMuscles']), np.float32); ob['HeadMuscles'].data.attributes['wj'].data.foreach_get('value', wj); pivot = np.array(jaw.bone.head_local); ax = np.array(jaw.bone.x_axis)
    near = {n: np.ones(len(R0[n]), bool) for n in ob}; lo, hi = R0['HeadJaw'].min(0) - .45, R0['HeadJaw'].max(0) + .45
    if 'Body' in ob: near['Body'] = ((R0['Body'] > lo) & (R0['Body'] < hi)).all(1)
    res = []
    for an in angles:
        jaw.rotation_euler.x = math.radians(an - HD.SHUT); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V = {}
        for n, o in ob.items(): e = o.evaluated_get(dg); m = e.to_mesh(); V[n] = co(m).astype(float); e.to_mesh_clear()
        q = dict(angle=an); tr, tt = {}, {}
        for n in ob: tr[n], tt[n] = tree(V[n], T[n], near[n] if n == 'Body' else None)
        def cut(a, b, skip=None):
            p = np.array(tr[a].overlap(tr[b]), int).reshape(-1, 2)
            if len(p) and skip is not None: p = p[~skip(p)]
            return p
        # teeth against teeth
        p = cut('TeethUpper', 'TeethLower'); q['upper_lower'] = len(p); q['upper_lower_which'] = sorted({(int(ids['TeethUpper'][tt['TeethUpper'][i, 0]]), int(ids['TeethLower'][tt['TeethLower'][j, 0]])) for i, j in p})
        for n, o in (('TeethUpper', 'upper'), ('TeethLower', 'lower')):
            i_ = ids[n][tt[n][:, 0]]; f_ = ft[n][tt[n]].min(1); p = np.array(tr[n].overlap(tr[n]), int).reshape(-1, 2); p = p[(i_[p[:, 0]] < i_[p[:, 1]])]; fr = p[(f_[p[:, 0]] > .16) | (f_[p[:, 1]] > .16)]; q[f'{o}_{o}'] = len(fr); q[f'{o}_{o}_which'] = sorted({(int(i_[a]), int(i_[b])) for a, b in fr})
        # teeth against everything they are not rooted in
        for t, others in (('TeethUpper', ('HeadJaw', 'HeadMuscles', 'HeadRods', 'Eyes', 'Body')), ('TeethLower', ('HeadSkull', 'HeadMuscles', 'HeadRods', 'Eyes', 'Body'))):
            for n in others:
                if n not in ob: continue
                p = cut(t, n); q[f'{t}|{n}'] = len(p)
                if len(p): q[f'{t}|{n}|which'] = sorted({int(x) for x in ids[t][tt[t][p[:, 0], 0]]}); q[f'{t}|{n}|mm'] = round(1000 * depth(V[t], V[n], T[n], np.isin(ids[t], q[f'{t}|{n}|which'])), 1)
        for a, b in (('HeadJaw', 'HeadSkull'), ('HeadJaw', 'HeadRods'), ('HeadJaw', 'Eyes')):
            p = cut(a, b); q[f'{a}|{b}'] = len(p)
            if len(p): c = V[a][tt[a][p[:, 0]]].mean(1); q[f'{a}|{b}|where'] = c[:: max(1, len(c) // 4)].round(3).tolist()
        # narrowest gaps
        kd = {n: cKDTree(V[n]) for n in ('HeadSkull', 'HeadJaw', 'TeethUpper')}; q['gap_teeth_mm'] = round(1000 * float(kd['TeethUpper'].query(V['TeethLower'], workers=2)[0].min()), 1); q['gap_upper_teeth_jaw_mm'] = round(1000 * float(kd['HeadJaw'].query(V['TeethUpper'])[0].min()), 1); q['gap_lower_teeth_skull_mm'] = round(1000 * float(kd['HeadSkull'].query(V['TeethLower'])[0].min()), 1)
        # the joint: on each side the jaw's ball in the skull's socket
        J = [np.array(x) for x in pickle.load(open(W + 'info_head_C.pkl', 'rb'))['joint']]; q['joint_gap_mm'] = []
        for c in J: b = V['HeadJaw'][np.linalg.norm(V['HeadJaw'] - c, axis=1) < .045]; q['joint_gap_mm'].append(round(1000 * float(kd['HeadSkull'].query(b)[0].min()), 1))
        # rigid parts stay rigid, and the jaw turns about the line through its joints
        q['rigid_mm'] = {n: round(1000 * float(np.abs(np.linalg.norm(V[n][E[n][:, 0]] - V[n][E[n][:, 1]], axis=1) - np.linalg.norm(R0[n][E[n][:, 0]] - R0[n][E[n][:, 1]], axis=1)).max()), 4) for n in ('HeadJaw', 'TeethLower', 'TeethUpper', 'HeadSkull')}; q['upper_moved_mm'] = round(1000 * float(np.abs(V['TeethUpper'] - R0['TeethUpper']).max()), 4)
        # muscles: how far their triangles are stretched, squeezed or folded over, and whether both ends still sit in the bone
        L0 = np.linalg.norm(R0['HeadMuscles'][E['HeadMuscles'][:, 0]] - R0['HeadMuscles'][E['HeadMuscles'][:, 1]], axis=1); L1 = np.linalg.norm(V['HeadMuscles'][E['HeadMuscles'][:, 0]] - V['HeadMuscles'][E['HeadMuscles'][:, 1]], axis=1); k = L1 / np.maximum(L0, 1e-9); q['muscle_edges'] = [round(float(x), 2) for x in np.percentile(k, [0, .1, 1, 50, 99, 99.9, 100])]
        fn = lambda P: (lambda n: n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12))(np.cross(P[T['HeadMuscles'][:, 1]] - P[T['HeadMuscles'][:, 0]], P[T['HeadMuscles'][:, 2]] - P[T['HeadMuscles'][:, 0]])); w = wj[T['HeadMuscles']].mean(1); th = np.radians(an - HD.SHUT) * w; n0 = fn(R0['HeadMuscles']); c, s = np.cos(th)[:, None], np.sin(th)[:, None]; n0 = n0 * c + np.cross(ax, n0) * s + ax * (n0 @ ax)[:, None] * (1 - c); q['muscle_turned_over'] = int(((fn(V['HeadMuscles']) * n0).sum(1) < 0).sum())
        if 'Body' in ob:                                                        # the neck: the same for the part of the body that goes with the jaw
            if 'nE' not in ids: m = near['Body']; ids['nE'] = E['Body'][m[E['Body']].all(1)]
            e = ids['nE']; l0 = np.linalg.norm(R0['Body'][e[:, 0]] - R0['Body'][e[:, 1]], axis=1); l1 = np.linalg.norm(V['Body'][e[:, 0]] - V['Body'][e[:, 1]], axis=1); ok = l0 > 1e-5; q['neck_edges'] = [round(float(x), 2) for x in np.percentile(l1[ok] / l0[ok], [0, .1, 1, 50, 99, 99.9, 100])]
            mv = np.linalg.norm(V['Body'] - R0['Body'], axis=1); q['neck_moves_mm'] = round(1000 * float(mv.max()), 1)
        q['jaw_front_mm'] = round(1000 * float(V['HeadJaw'][:, 2].min()), 1); res.append(q); print(json.dumps({k: v for k, v in q.items() if k == 'angle' or v not in (0, [], {})}), round(time.time() - t0, 1), flush=True)
    json.dump(res, open(out, 'w'))


if __name__ == '__main__': run(sys.argv[1], sys.argv[2], [float(a) for a in sys.argv[3:]])

"""Purple Monster V5 R5, rig: checks the rigged Blender file itself and writes the bone list.    python k_check.py -> analysis/check.json, docs/RIG_HIERARCHY.md, docs/bones.csv"""
import json, os, sys
import numpy as np, scipy.spatial  # noqa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k_mesh as M, k_rig as R, k_pose as P, k_build as B  # noqa: E402
import bpy  # noqa: E402
out = []


def ok(t, c, x=''): out.append(dict(check=t, passed=bool(c), measured=str(x))); print('PASS' if c else 'FAIL', t, x)


bpy.ops.wm.open_mainfile(filepath=B.SRC); want = B.stamp(); bpy.ops.wm.open_mainfile(filepath=B.OUT); have = B.stamp(); [ok(f'{p}: points, faces, UV, normals and material bit for bit as in R5', want[p] == have[p]) for p in M.PARTS]
ao = bpy.data.objects[M.NAME]; bones = ao.data.bones; names = [b.name for b in bones]; ok('20 bones, one root', len(names) == 20 and [b.name for b in bones if not b.parent] == ['Root'], len(names)); ok('Root on the floor at the origin, skeleton not turned or scaled', max(abs(x) for x in bones['Root'].head_local) < 1e-6 and np.abs(np.array(ao.matrix_world) - np.eye(4)).max() < 1e-9); ok('parents as planned', all((b.parent.name if b.parent else None) == dict((n, p) for n, p, *_ in R.BONES)[b.name] for b in bones)); gs = {'Root', 'LowerTorso', 'UpperTorso', 'Neck', 'Head', 'Jaw'} | {s + x for s in ('Left', 'Right') for x in ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot')}; ok("the Green Stalker's bone names, plus LeftClaw and RightClaw", gs | {'LeftClaw', 'RightClaw'} == set(names))
m = M.load(); W = np.zeros((len(m['v']), 20)); n0 = 0
for p in M.PARTS:
    o = bpy.data.objects[f'{M.NAME}_{p}']; g = [names.index(x.name) for x in o.vertex_groups]
    for v in o.data.vertices:
        for e in v.groups: W[n0 + v.index, g[e.group]] = e.weight
    n0 += len(o.data.vertices)
    ok(f'{p}: skinned to the one skeleton, plain linear skinning as Roblox uses', [x.object for x in o.modifiers if x.type == 'ARMATURE'] == [ao] and not o.modifiers[0].use_deform_preserve_volume)
ok('at most 4 bones on every point', (W > 0).sum(1).max() <= 4, (W > 0).sum(1).max()); ok('weights add up to 1', np.abs(W.sum(1) - 1).max() < 1e-5, f'{np.abs(W.sum(1) - 1).max():.1e}'); ok('nothing hangs on Root', W[:, names.index('Root')].max() == 0); top = {n: round(float(W[:, i].max()), 2) for i, n in enumerate(names) if n != 'Root'}; ok('every other bone leads some of the skin (the neck is a short passage between chest and skull, so it always shares)', min(top.values()) > .5, 'least: ' + ' '.join(map(str, min(top.items(), key=lambda x: x[1])))); c = np.zeros((m['weld'].max() + 1, 20)); c[m['weld']] = W; ok('points shared by two MeshParts carry identical weights', np.abs(c[m['weld']] - W).max() < 1e-6, f"{np.abs(c[m['weld']] - W).max():.1e}")
s = R.Skin(); t = 0; h, j = names.index('Head'), names.index('Jaw')
for q in np.unique(s.piece[~s.main]): k = np.isin(m['weld'], np.flatnonzero(s.piece == q)); t += W[k, h].min() > .9999 or W[k, j].min() > .9999
ok('16 teeth, each whole on the skull or the jaw', t == 16, t); a = json.load(open(f'{M.ROOT}/analysis/poses.json')); ok('test poses inside every limit', all(x['ok'] for x in a['poses']), f"{sum(x['ok'] for x in a['poses'])} of {len(a['poses'])}"); ok('no gap between MeshParts in any pose', max(x['gap_mm'] for x in a['poses']) < 1e-4, f"{max(x['gap_mm'] for x in a['poses'])} mm"); ok('no opening into the body in any pose', max(x['back_more'] for x in a['poses']) < .1, f"at most {max(x['back_more'] for x in a['poses'])} per thousand of the picture more than at rest")
json.dump(out, open(f'{M.ROOT}/analysis/check.json', 'w'), indent=1); print(sum(x['passed'] for x in out), 'passed', sum(not x['passed'] for x in out), 'failed')
WHAT = dict(Root='on the floor; moves the whole creature, carries no skin', LowerTorso='pelvis', UpperTorso='chest, from the waist', Neck='base of the neck', Head='skull, 9 upper teeth', Jaw='lower jaw, 7 lower teeth; throat and cheeks follow part of the way', UpperArm='shoulder', LowerArm='elbow', Hand='wrist; the pincer with its big claw', Claw='knuckle of the small claw', UpperLeg='hip', LowerLeg='knee', Foot='ankle')
os.makedirs(f'{M.ROOT}/docs', exist_ok=True); L = ['# Purple Monster V5 R5: the skeleton', '', '20 bones. "Left" and "Right" are the creature\'s own sides. Positions in studs in the Blender file: x to its left, y backwards, z up; the Root is on the floor at 0, 0, 0.', '', '```']
def tree(n, d=0): k = [b[0] for b in R.BONES if b[1] == n]; L.append('  ' * d + n); [tree(x, d + 1) for x in k]
tree('Root'); L += ['```', '', '| Bone | Parent | Joint (studs) | Points it moves | What it is |', '|---|---|---|---|---|']; csv = ['bone,parent,x_studs,y_studs,z_studs,tail_x,tail_y,tail_z,points']
for i, (n, p, hd, tl) in enumerate(R.BONES): q = hd / M.STUD; u = tl / M.STUD; k = n.replace('Left', '').replace('Right', ''); cnt = int((W[:, names.index(n)] > 0).sum()); L.append(f"| {n} | {p or '-'} | {q[0]:.2f}, {q[1]:.2f}, {q[2]:.2f} | {cnt:,} | {WHAT[k]} |"); csv.append(f'{n},{p or ""},' + ','.join(f'{x:.5f}' for x in (*q, *u)) + f',{cnt}')
L += ['', '## Which way they turn', '', "The axes are the Green Stalker's: Y runs along the bone, X points to the creature's left.", '', '- Arms and legs swing forward with -X. Elbows and wrists bend with -X, knees with +X.', '- Arms and legs go outwards with -Z on the left, +Z on the right.', '- Torso, neck and head bend forward with +X, turn to its left with +Y, tilt to its right with +Z.', '- The jaw opens with +X; the toes go down with +X.', '- The small claw closes with -Z on the left, +Z on the right.']
open(f'{M.ROOT}/docs/RIG_HIERARCHY.md', 'w').write('\n'.join(L) + '\n'); open(f'{M.ROOT}/docs/bones.csv', 'w').write('\n'.join(csv) + '\n')

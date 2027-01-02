"""ASTRA R08, rigged for Roblox: pictures of the exported file itself, read back from export/ and put into poses of the Studio pose test.    python b_shots.py shot PART/PARTS -> work/shots, then python b_shots.py sheet -> renders/*.jpg"""
import os, sys
import numpy as np, scipy.spatial  # noqa
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path[:0] = [HERE, f'{REPO}/astra_r08_r6_rig/src']
import s_shots as S, s_build as B, s_mesh as M, s_pose as P  # noqa: E402
import bpy, addon_utils  # noqa: E402
OUT = f'{ROOT}/work/shots'; Z = S.Z
SETS = dict(body=[Z('Rest', 'w34', h=760), Z('StalkingStride', 'w34', h=760), Z('ClawStrike', 'w34', h=760), Z('CrouchMenace', 'wc34', h=760), Z('RearUp', 'hi34', h=760)], jaw=[Z('Rest', 'jq', h=760, jaw=a) for a in (0, 17, 34, 43)], night=[Z('Rest', 'wf', 'night', 760), Z('StalkingStride', 'w34', 'night', 760), Z('ClawStrike', 'wfS', 'night', 760), Z('CrouchMenace', 'wn34', 'night', 760)])
JOBS = [j for s in SETS.values() for j in s]


def shots(part, parts):
    sc, ao = S.open_rig(); mats = {p: bpy.data.objects[f'{M.NAME}_{p}'].data.materials[0] for p in M.PARTS}; empty = ao.parent
    for p in M.PARTS: bpy.data.objects.remove(bpy.data.objects[f'{M.NAME}_{p}'])
    bpy.data.objects.remove(ao); addon_utils.enable('io_scene_fbx'); old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{ROOT}/export/AstraR08_R6_Rigged.fbx', use_anim=False, ignore_leaf_bones=False, automatic_bone_orientation=False); new = [o for o in bpy.data.objects if o not in old]; ao = [o for o in new if o.type == 'ARMATURE'][0]; me = [o for o in new if o.type == 'MESH']; assert len(me) == 10 and len(ao.data.bones) == 30
    for o in me: p = o.name.split('_')[1].split('.')[0]; o.data.materials.clear(); o.data.materials.append(mats[p])          # the same maps as inside the file (b_same.py), on the material of the approved pictures
    ao.parent = empty; ao.hide_render = True; bpy.context.view_layer.update(); PO = P.poses(); os.makedirs(OUT, exist_ok=True)
    for j in JOBS[part::parts]:
        p, v, li, h, a = j; ps, mv = PO[p]; ps = dict(ps)
        if a is not None: ps['Jaw'] = (a - 34, 0, 0)
        if v in S.FOLLOW: b = S.FOLLOW[v]; k = list(S.VIEW[v]); k[2] = tuple(np.array(k[2]) + P.frames(ps, mv)[b][:3, 3] - P.REST[b][:3, 3]); S.A.V[v] = tuple(k)
        B.pose(ao, ps, mv); S.A.shoot(sc, li, v, h, 24 if li == 'day' else 40, f'{OUT}/{S.key(j)}', 1)


if __name__ == '__main__':
    if sys.argv[1] == 'shot': shots(*[int(x) for x in sys.argv[2].split('/')])
    else:
        sys.argv = sys.argv[:1]; import s_sheets as T; S.OUT = OUT; T.O = f'{ROOT}/renders/'; C = lambda J, caps: [(T.pic(j), c) for j, c in zip(J, caps)]; n = ['as he stands', 'stalking step', 'claw strike', 'crouched, threatening', 'rearing up']; T.sheet('1_file_for_studio.jpg', 'ASTRA R08: the exported Roblox file, read back and posed', 'Bright studio light, only to judge him. Test poses, not animations; the pose test shows the same ones in Studio.', [('', C(SETS['body'], n))]); T.sheet('2_jaw.jpg', 'ASTRA R08: the jaw of the exported file', 'The pose test in Studio starts with these. Bright studio light, only to judge him.', [('', C(SETS['jaw'], ['shut', 'partly open', 'as he stands', 'wide open']))]); T.sheet('3_night.jpg', 'ASTRA R08: the exported file by torch at night', 'My own night scene with torch and moon, nothing brightened; not Roblox itself.', [('', C(SETS['night'], n))])

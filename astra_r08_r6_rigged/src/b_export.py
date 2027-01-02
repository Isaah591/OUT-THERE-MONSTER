"""ASTRA R08, rigged for Roblox: the file with the approved skeleton, written and read back with the same exporter as the Green Stalker and the Purple Monster (../green_stalker_v17_final/src/gs17f_export.py, not changed).

    python b_export.py write     -> export/AstraR08_R6_Rigged.fbx: ten MeshParts, 30 bones, weights, 40 maps inside, no animation.  Source: the approved rig (../astra_r08_r6_rig/model), only read
    python b_export.py check     -> analysis/fbx_verification.json: the raw file, then two separate FBX readers against the approved rig; on each re-imported character all 53 approved test poses are played (from a test file in work/, not delivered)
"""
import json, os, sys
import numpy as np, scipy.spatial  # noqa
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path[:0] = [HERE, f'{REPO}/astra_r08_r6_rig/src', f'{REPO}/green_stalker_v17_final/src']
import s_build as B, s_mesh as M, s_pose as P  # noqa: E402
import bpy  # noqa: E402
import gs17f_anim as GA  # noqa: E402
import gs17f_export as X  # noqa: E402
RIG = B.OUT; TEST = f'{ROOT}/work/test_poses.blend'; N = M.NAME; FILE = 'AstraR08_R6_Rigged.fbx'; LAST = len(P.poses()) - 1
GA.CLIPS = []; GA.PARTIAL = {}; X.ROOT = ROOT; X.EXP = f'{ROOT}/export'; X.ANIM_DIR = f'{ROOT}/work'; X.BASE_NAME = FILE; X.ARMATURE = X.PRE = N; X.TEXTURED = list(M.PARTS); X.MESHES = [f'{N}_{p}' for p in M.PARTS]; X.N_BONES = 30


def test_file():
    """all test poses as one clip, a pose per frame"""
    bpy.ops.wm.open_mainfile(filepath=RIG); ao = bpy.data.objects[N]; ao.animation_data_create(); act = bpy.data.actions.new('TestPoses'); act.use_fake_user = True; ao.animation_data.action = act; last = {}
    for f, (p, mv) in enumerate(P.poses().values()):
        B.pose(ao, p, mv)
        for b in ao.pose.bones:
            if b.name in last and b.rotation_quaternion.dot(last[b.name]) < 0: b.rotation_quaternion.negate()
            last[b.name] = b.rotation_quaternion.copy(); b.keyframe_insert('rotation_quaternion', frame=f); b.keyframe_insert('location', frame=f)
    act.frame_range = (0, LAST); act.use_frame_range = True; ao.animation_data.action = None; B.pose(ao, {}); sc = bpy.context.scene; sc.render.fps = 30; sc.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=TEST, compress=True, relative_remap=True)


if __name__ == '__main__':
    base = f'{X.EXP}/{FILE}'
    if sys.argv[1] == 'write':
        bpy.ops.wm.open_mainfile(filepath=RIG); s = B.stamp(); X.export_all(RIG); assert B.stamp() == s
    else:
        test_file(); GA.CLIPS = [('TestPoses', LAST / 30, False, None)]; X.test_frames = lambda n: range(n + 1); keep = X.BASE_NAME; X.EXP = f'{ROOT}/work'; X.BASE_NAME = 'copy_with_test_poses.fbx'; X.export_all(TEST); clip = f'{ROOT}/work/{N}_TestPoses.fbx'
        files = dict(base=base, clips=dict(TestPoses=clip)); R = X.reference(TEST); st = X.fbx_structure(base); sc = dict(TestPoses=X.fbx_structure(clip)); im = {w: X.verify_importer(w, files, R) for w in ('python', 'ufbx')}; ch = X.conformance(st, sc, im)
        # the eye has a smaller set of maps by plan (512 px), and the exporter's last material line is about the Green Stalker's untextured eyes
        eye = [i for i in st['embedded_images'] if '_Eyes_' in i['name']]; ch = [c for c in ch if not (c['check'].startswith('texture') and '_Eyes_' in c['check']) and 'colour only' not in c['check']]; ch.append(dict(check='the four maps of the eye: embedded, 512 px', passed=len(eye) == 4 and all(i['size'] == [512, 512] and i['embedded_bytes'] > 0 and i['mode'] == ('L' if 'Roughness' in i['name'] or 'Metalness' in i['name'] else 'RGB') for i in eye), detail=[(i['name'], i['size'], i['mode']) for i in eye]))
        ch.append(dict(check='no animation in the delivered file', passed=not st['animation_stacks'], detail=st['animation_stacks'])); bad = [c for c in ch if not c['passed']]; poses = list(P.poses())
        for r in im.values():
            for c in r['clips'].values(): c['deformation_error_mm'] = {poses[int(f)]: round(e * .28 * 1000, 3) for f, e in c.pop('deformation_error_studs', {}).items()}
        json.dump(dict(checks=ch, passed=len(ch) - len(bad), failed=len(bad), importers={w: {k: v for k, v in r.items() if k != 'objects'} for w, r in im.items()}, placement=st['placement'], megabytes=round(os.path.getsize(base) / 1e6, 1)), open(f'{ROOT}/analysis/fbx_verification.json', 'w'), indent=1, default=str)
        for c in bad: print('FAIL', c['check'], str(c['detail'])[:400])
        print(len(ch) - len(bad), 'passed', len(bad), 'failed; largest distance in the test poses, mm:', {w: {k: c.get('max_error_mm') for k, c in r['clips'].items()} for w, r in im.items()}, 'height', st['placement']['highest_point'])

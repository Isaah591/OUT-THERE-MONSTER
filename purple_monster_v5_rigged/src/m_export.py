"""Purple Monster V5, rigged: the Roblox files, written and read back with the Green Stalker's own exporter (../green_stalker_v17_final/src/gs17f_export.py, not changed), so all three monsters are exported the same way.

    python m_export.py write      -> export/PurpleMonsterV5.fbx (seven MeshParts, skeleton, weights, 28 maps inside, no animation), export/animations/PurpleMonsterV5_<Clip>.fbx (one clip each)
    python m_export.py check      -> analysis/fbx_verification.json: the raw files, then both of Blender's importers (two separate FBX readers) against the .blend, every clip played back on the re-imported character
"""
import json, os, sys
import numpy as np, scipy.spatial  # noqa
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(ROOT, '..', 'green_stalker_v17_final', 'src')]
import gs17f_anim as GA  # noqa: E402
import gs17f_export as X  # noqa: E402
CLIPS = [('Idle', 6.0, True, None), ('Walk', 1.2, True, None), ('Attack', 1.5, False, None)]; GA.CLIPS = CLIPS; GA.PARTIAL = {}; N = 'PurpleMonsterV5'; X.ROOT = ROOT; X.GAME = f'{ROOT}/model/purple_monster_v5_rigged.blend'; X.EXP = f'{ROOT}/export'; X.ANIM_DIR = f'{ROOT}/export/animations'; X.BASE_NAME = N + '.fbx'; X.ARMATURE = X.PRE = N; X.TEXTURED = ['Head', 'Jaw', 'Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg']; X.MESHES = [f'{N}_{p}' for p in X.TEXTURED]; X.N_BONES = 20
if __name__ == '__main__':
    files = dict(base=f'{X.EXP}/{X.BASE_NAME}', clips={c[0]: f'{X.ANIM_DIR}/{N}_{c[0]}.fbx' for c in CLIPS})
    if sys.argv[1] == 'write': X.export_all(X.GAME)
    else:
        R = X.reference(X.GAME); st = X.fbx_structure(files['base']); sc = {k: X.fbx_structure(p) for k, p in files['clips'].items()}; im = {w: X.verify_importer(w, files, R) for w in ('python', 'ufbx')}; ch = [c for c in X.conformance(st, sc, im) if '_Eyes' not in c['check']]; bad = [c for c in ch if not c['passed']]
        json.dump(dict(checks=ch, passed=len(ch) - len(bad), failed=len(bad), importers={w: {k: v for k, v in r.items() if k != 'objects'} for w, r in im.items()}, placement=st['placement'], bytes={os.path.relpath(p, ROOT): os.path.getsize(p) for p in [files['base'], *files['clips'].values()]}), open(f'{ROOT}/analysis/fbx_verification.json', 'w'), indent=1, default=str)
        for c in bad: print('FAIL', c['check'], str(c['detail'])[:300])
        print(len(ch) - len(bad), 'passed', len(bad), 'failed;', {w: {k: c.get('max_error_mm') for k, c in r['clips'].items()} for w, r in im.items()}, 'height', st['placement']['highest_point'])

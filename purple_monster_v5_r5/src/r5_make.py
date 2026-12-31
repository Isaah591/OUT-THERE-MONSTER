"""Purple Monster V5 R5: R4 with the chosen colours (test C). Nothing is modelled here.

    python r5_make.py    -> export/PurpleMonsterV5_R5_Static.fbx      byte for byte the test file C that was compared in the game
                            textures/                                 its 28 maps: colour and metalness from test C, normal and roughness from R4
                            model/purple_monster_v5_r5_game.blend     R4's game model using these maps, ready for the skeleton
"""
import hashlib, os, shutil, zipfile
import numpy as np, scipy.spatial  # noqa
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); REPO = os.path.dirname(ROOT); R4 = f'{REPO}/purple_monster_v5_r4'; COL = f'{REPO}/purple_monster_v5_r4_colour'; NAME = 'PurpleMonsterV5'; PARTS = ('Head', 'Jaw', 'Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg')
if __name__ == '__main__':
    with zipfile.ZipFile(f'{COL}/download/PurpleMonsterV5_R4_ColourTests.zip') as z: b = z.read('PurpleMonsterV5_R4_ColourTests/PurpleMonsterV5_R4_Test_C.fbx')
    open(f'{ROOT}/export/{NAME}_R5_Static.fbx', 'wb').write(b); print('export', round(len(b) / 1e6, 1), 'MB', hashlib.md5(b).hexdigest())
    for p in PARTS:
        for q in ('Color', 'Metalness', 'Normal', 'Roughness'): shutil.copyfile(f'{COL}/maps/C/{NAME}_{p}_{q}.png' if q in ('Color', 'Metalness') else f'{R4}/textures/{NAME}_{p}_{q}.png', f'{ROOT}/textures/{NAME}_{p}_{q}.png')
    bpy.ops.wm.open_mainfile(filepath=f'{R4}/model/purple_monster_v5_r4_game.blend'); out = f'{ROOT}/model/purple_monster_v5_r5_game.blend'; n = 0
    for im in bpy.data.images:
        f = os.path.basename(im.filepath.replace('\\', '/'))
        if f.startswith(NAME):
            if im.packed_file: im.unpack(method='REMOVE')
            im.filepath = f'{ROOT}/textures/{f}'; im.reload(); n += 1
    assert n == 28, n; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); print('model', round(os.path.getsize(out) / 1e6, 1), 'MB', sorted({im.filepath for im in bpy.data.images if im.filepath})[0])

"""Purple Monster V5 R4, colour tests: R4's own game model, only its colour and metalness maps exchanged.    python c_export.py TEST  -> export/PurpleMonsterV5_R4_Test_TEST.fbx

Same meshes, same settings, same names as R4's import file; R4's files are only read.
"""
import os, sys
import numpy as np, scipy.spatial  # noqa
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); R4 = os.path.abspath(os.path.join(ROOT, '..', 'purple_monster_v5_r4')); sys.path.insert(0, os.path.join(R4, 'src'))
import bpy
import r4_shape as S
from r4_export import COMMON


def main(t):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(R4, 'model', 'purple_monster_v5_r4_game.blend')); obs = [bpy.data.objects[f'{S.NAME}_{p}'] for p in S.PARTS]; swapped = kept = 0
    for im in bpy.data.images:
        n = os.path.basename(im.filepath.replace('\\', '/'))
        if not n.startswith(S.NAME): continue
        p = os.path.join(ROOT, 'maps', t, n); own = os.path.exists(p); q = p if own else os.path.join(R4, 'textures', n); assert os.path.exists(q), q
        if im.packed_file: im.unpack(method='REMOVE')
        im.filepath = q; im.reload(); swapped += own; kept += not own
    assert (swapped, kept) == (14, 14), (swapped, kept)
    for o in bpy.data.objects: o.select_set(o in obs)
    bpy.context.view_layer.objects.active = obs[0]; os.makedirs(os.path.join(ROOT, 'export'), exist_ok=True); p = os.path.join(ROOT, 'export', f'PurpleMonsterV5_R4_Test_{t}.fbx')
    bpy.ops.export_scene.fbx(filepath=p, object_types={'MESH'}, bake_anim=False, path_mode='COPY', embed_textures=True, **COMMON); print('WROTE', os.path.basename(p), round(os.path.getsize(p) / 1e6, 1), 'MB')


if __name__ == '__main__': main(sys.argv[1])

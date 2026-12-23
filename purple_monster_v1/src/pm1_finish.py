"""Purple Monster V1, step 2: colour the sculpt and save the high-detail model.

    python pm1_finish.py colour   -> model/work/sculpt_colour.npz (one colour and roughness per vertex of the sculpt)
    python pm1_finish.py blend    -> model/purple_monster_v1_highdetail.blend (sculpt reduced to fit GitHub's file limit,
                                     colours and materials kept, joints marked with empties for a later rig)
"""
import json, os, sys, time
import numpy as np, scipy.spatial  # noqa
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm1_color as C
import pm1_shape as S

ROOT = os.path.join(HERE, '..'); WORK = os.path.join(ROOT, 'model', 'work')
VOXEL = float(os.environ.get('PM_VOXEL', '.0028')); HD_TRIS = 2_000_000


def load():
    d = np.load(os.path.join(WORK, 'sculpt.npz'))
    return d['v'], d['f'], {k[2:]: d[k] for k in d.files if k.startswith('a_')}


def colour():
    v, f, at = load()
    c, r, n, dark = C.colours(v, f, at, VOXEL)
    np.savez(os.path.join(WORK, 'sculpt_colour.npz'), c=c, r=r, n=n.astype(np.float32), dark=dark.astype(np.float32))
    print('coloured', len(v))


def blend():
    import bpy
    import pm1_view as V
    t0 = time.time()
    v, f, at = load(); col = np.load(os.path.join(WORK, 'sculpt_colour.npz'))
    V.reset()
    ob = V.mesh_from(v, f, 'PurpleMonsterV1_HD')
    me = ob.data
    a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT')
    a.data.foreach_set('color', np.c_[col['c'], np.ones(len(v))].astype(np.float32).ravel())
    if len(f) > HD_TRIS:
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = HD_TRIS / len(f)
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='d')
    print('reduced to', len(ob.data.polygons), f'{time.time() - t0:.0f} s', flush=True)
    # colours again from the full sculpt, so that the reduction does not smear them
    me = ob.data
    w = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', w); w = w.reshape(-1, 3)
    _, i = cKDTree(v).query(w, workers=4)
    for x in list(me.color_attributes): me.color_attributes.remove(x)
    V.tissue(ob, col['c'][i], col['r'][i], kind='BYTE_COLOR')
    g = bpy.data.collections.new('Joints (guide for the rig)'); bpy.context.scene.collection.children.link(g)
    for k, p in S.JOINT.items():
        for s, suf in ((1, '_L'), (-1, '_R')) if p[0] else ((1, ''),):
            e = bpy.data.objects.new('joint_' + k + suf, None); e.empty_display_size = .05; e.location = (p[0] * s, p[1], p[2]); g.objects.link(e)
    e = bpy.data.objects.new('joint_jaw', None); e.empty_display_size = .05; e.location = S.head_world([0, .02, -.105]); g.objects.link(e)
    V.world((.0011, .0011, .0013)); V.lights('front', .19); V.camera('front', 1400)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    p = os.path.abspath(os.path.join(ROOT, 'model', 'purple_monster_v1_highdetail.blend'))
    bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
    if os.path.exists(p + '1'): os.remove(p + '1')
    print('saved', os.path.getsize(p) / 1e6, 'MB', f'{time.time() - t0:.0f} s')


if __name__ == '__main__':
    {'colour': colour, 'blend': blend}[sys.argv[1]]()

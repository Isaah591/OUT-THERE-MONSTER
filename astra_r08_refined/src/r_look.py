"""quick clay pictures of the working files.    python r_look.py HEIGHT SAMPLES FILE[,FILE...] VIEW [VIEW ...]   (work/FILE.npz with V, Q and perhaps col) -> work/view/clay_VIEW.png"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import a_view as A  # noqa: E402
import bpy  # noqa: E402


def mesh(name, V, Q, col=None, smooth=True):
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.astype(np.int32).ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(len(Q), dtype=np.int32) * Q.shape[1]); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(Q), smooth))
    if col is not None: a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); h, n = int(sys.argv[1]), int(sys.argv[2])
    for f in sys.argv[3].split(','):
        z = np.load(f'{ROOT}/work/{f}.npz'); o = mesh(f, z['V'], z['Q'], z['col'] if 'col' in z else None); m = bpy.data.materials.new(f); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .75; b.inputs['Base Color'].default_value = (.30, .28, .26, 1); o.data.materials.append(m)
        if 'col' in z: a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'col'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
    os.makedirs(ROOT + '/work/view', exist_ok=True)
    for v in sys.argv[4:]: A.shoot(bpy.context.scene, os.environ.get('LIGHT', 'day'), v, h, n, f'{ROOT}/work/view/clay_{v}', int(os.environ.get('THREADS', 4)))

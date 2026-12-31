"""ASTRA R08, refinement: puts everything into one Blender file.    python r_build.py -> model/astra_r08_refined.blend"""
import os, pickle, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy  # noqa: E402
from r_paint import NAMES, W  # noqa: E402
TITLE = dict(skin_body='Body', skin_head='Head', gums='Gums', throat='Throat', teeth='Teeth', rods='Rods', sinew='Sinews', cable='Cables', shards='TornEdges', spine='Spine')
#             fine grain: (size per metre, strength) x2, coat, spread of roughness
FINE = dict(skin_body=((160, .55), (620, .35), 0), skin_head=((190, .5), (700, .35), 0), shards=((190, .45), (700, .3), 0), spine=((210, .5), (750, .35), 0), rods=((230, .6), (800, .35), 0), cable=((300, .3), (900, .2), 0), gums=((130, .7), (420, .5), .16), throat=((110, .4), (400, .2), .4), sinew=((170, .35), (600, .25), .5), teeth=((210, .22), (900, .16), .10))


def material(n):
    m = bpy.data.materials.new('R08R_' + TITLE[n]); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; N = lambda k, **q: (lambda x: ([setattr(x, a, v) for a, v in q.items()], x)[1])(t.nodes.new(k)); L = t.links.new; col = N('ShaderNodeVertexColor', layer_name='col'); a = N('ShaderNodeAttribute', attribute_name='surf'); s = N('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'], s.inputs[0]); co = N('ShaderNodeTexCoord'); (f1, h1), (f2, h2), coat = FINE[n]
    n1, n2 = N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise')
    for x, f in ((n1, f1), (n2, f2)): x.inputs['Scale'].default_value = f; x.inputs['Detail'].default_value = 4; x.inputs['Roughness'].default_value = .62; L(co.outputs['Object'], x.inputs['Vector'])
    r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .28; r.inputs['From Max'].default_value = .72; r.inputs['To Min'].default_value = .72 if coat else .52; r.inputs['To Max'].default_value = 1.24 if coat else 1.42; L(n1.outputs['Fac'], r.inputs['Value']); mx = N('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs['Factor'].default_value = 1; L(col.outputs[0], mx.inputs['A']); L(r.outputs[0], mx.inputs['B']); L(mx.outputs['Result'], b.inputs['Base Color']); L(s.outputs[0], b.inputs['Metallic']); ro = N('ShaderNodeMath', operation='MULTIPLY_ADD'); L(n2.outputs['Fac'], ro.inputs[0]); ro.inputs[1].default_value = .22; L(s.outputs[1], ro.inputs[2]); ro2 = N('ShaderNodeMath', operation='SUBTRACT', use_clamp=True); L(ro.outputs[0], ro2.inputs[0]); ro2.inputs[1].default_value = .11; L(ro2.outputs[0], b.inputs['Roughness'])
    b1, b2 = N('ShaderNodeBump'), N('ShaderNodeBump'); b1.inputs['Strength'].default_value = h1; b1.inputs['Distance'].default_value = .004; b2.inputs['Strength'].default_value = h2; b2.inputs['Distance'].default_value = .0015; L(n1.outputs['Fac'], b1.inputs['Height']); L(n2.outputs['Fac'], b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal']); L(b2.outputs[0], b.inputs['Normal']); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .16; sp = N('ShaderNodeMath', operation='MULTIPLY'); L(s.outputs[2], sp.inputs[0]); sp.inputs[1].default_value = .5 if coat else .35; L(sp.outputs[0], b.inputs['Specular IOR Level'])
    if n in ('gums', 'sinew', 'teeth'): b.inputs['Subsurface Weight'].default_value = .0
    return m


def build():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); from r_look import mesh; I = pickle.load(open(W + 'info.pkl', 'rb')); col = bpy.context.scene.collection
    for n in NAMES:
        z, p = np.load(f'{W}{n}.npz'), np.load(f'{W}paint_{n}.npz'); o = mesh('AstraR08R_' + TITLE[n], z['V'], z['Q']); me = o.data; a = me.attributes.new('col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[p['col'], np.ones(len(p['col']))].astype(np.float32).ravel()); a = me.attributes.new('surf', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.stack([p['met'], p['rgh'], p['spec']], 1).astype(np.float32).ravel()); me.materials.append(material(n))
    m = bpy.data.materials.new('R08R_Pupil'); m.use_nodes = True; t = m.node_tree; e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .06, .008, 1); e.inputs[1].default_value = 3.2; t.links.new(e.outputs[0], t.nodes['Material Output'].inputs['Surface'])          # the same light as the original's eyes
    import head as HD; import kernel as K
    for i, c in enumerate(I['pupils']): V, Q, T = K.spindle(c, HD.Hd(0, 1, 0), HD.PUPIL_R * 2, HD.PUPIL_R, HD.PUPIL_R, HD.Hd(0, 0, 1), segs=10, rings=6); me = bpy.data.meshes.new(f'AstraR08R_Pupil{i}'); me.from_pydata(V.tolist(), [], Q.tolist() + (T.tolist() if len(T) else [])); me.materials.append(m); o = bpy.data.objects.new(me.name, me); col.objects.link(o)
    os.makedirs(ROOT + '/model', exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/work/astra_r08_refined.blend', compress=False); print('built', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'quads', round(time.time() - t0, 1))


if __name__ == '__main__': sys.path.append(f'{os.path.dirname(ROOT)}/experimental_02/src'); build()

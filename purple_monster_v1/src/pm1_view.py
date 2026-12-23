"""Purple Monster V1: rendering helpers. Every view is framed like the matching panel of the concept sheet."""
import math, os
import numpy as np, scipy.spatial  # noqa  (scipy before bpy)
import bpy
from mathutils import Vector

# name: (camera position, look-at, height of the frame in metres at the look-at distance, aspect w/h)
VIEWS = {
    'front': ((-.02, -7.2, 1.30), (-.011, 0, 1.172), 2.477, 650 / 1150),
    'side':  ((-7.2, -.10, 1.30), (0, -.139, 1.24), 2.584, 249 / 463),
    'back':  ((.02, 7.2, 1.30), (.0, 0, 1.24), 2.657, 253 / 463),
    'head':  ((-.42, -2.35, 2.17), (-.015, -.30, 2.045), .672, 355 / 415),
    'headf': ((0, -2.4, 2.12), (0, -.30, 2.07), .62, 355 / 415),
    'heads': ((-2.4, -.35, 2.10), (0, -.22, 2.06), .74, 355 / 415),
    'q34':   ((-4.6, -5.4, 1.55), (0, -.03, 1.20), 2.55, .62),
    'q34b':  ((4.4, 5.6, 1.75), (0, -.03, 1.20), 2.55, .62),
    'hand':  ((.95, -2.3, .95), (.555, -.25, .73), .56, .9),
    'feet':  ((-.7, -3.0, .75), (0, -.02, .25), .80, 1.5),
    'chest': ((-.15, -3.2, 1.75), (0, -.05, 1.62), 1.05, .9),
}


def reset(samples=48, width_h=1100, gpu=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .03
    sc.cycles.max_bounces = 4
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    return sc


def world(col=(.012, .012, .014), strength=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
    w.use_nodes = True
    b = w.node_tree.nodes['Background']
    b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = strength


def area(name, loc, target, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def lights(view, gain=1.0):
    """soft key from the upper left of the picture, weak fill, faint rim: the light of the concept panels."""
    p, t, hgt, _ = VIEWS[view]
    f = Vector(t) - Vector(p); f.z = 0; f.normalize()
    r = f.cross(Vector((0, 0, 1)))
    T = Vector((0, 0, 1.3)) if hgt > 1.3 else Vector(t)
    k = 1.0 if hgt > 1.3 else .72
    area('key', T - f * 3.2 * k - r * 2.0 * k + Vector((0, 0, 2.6 * k)), T, 1.6 * k, 330 * gain * k * k, (1, .97, .95))
    area('fill', T - f * 3.6 * k + r * 2.6 * k + Vector((0, 0, .5)), T, 2.5 * k, 60 * gain * k * k, (.86, .88, 1))
    area('rim', T + f * 2.6 * k + r * 1.6 * k + Vector((0, 0, 2.2 * k)), T, 1.2 * k, 130 * gain * k * k, (.88, .88, 1))


def camera(view, height):
    p, t, hgt, asp = VIEWS[view]
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c)
    bpy.context.scene.collection.objects.link(o)
    p, t = Vector(p), Vector(t)
    o.location = p; o.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 24
    c.lens = 24 * (t - p).length / hgt
    c.clip_start = .05; c.clip_end = 100
    sc = bpy.context.scene
    sc.camera = o
    sc.render.resolution_y = height; sc.render.resolution_x = int(round(height * asp))
    return o


def mesh_from(v, f, name='body', smooth=True):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    n = f.shape[1]
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', np.asarray(f, np.int32).ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.arange(0, f.size, n, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(f), n, np.int32))
    me.update(calc_edges=True)
    if smooth:
        me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def clay(ob, col=(.32, .32, .33)):
    m = bpy.data.materials.new('clay'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .85
    ob.data.materials.clear(); ob.data.materials.append(m)


def clear_view():
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o)


def shoot(view, path, height=900, gain=1.0):
    clear_view(); lights(view, gain); camera(view, height)
    bpy.context.scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


def tissue(ob, col, rough, bump=1.0, detail=True, kind='FLOAT_COLOR'):
    """vertex colours on a matte skin with fine cracks; col linear rgb per vertex"""
    me = ob.data
    a = me.color_attributes.new('Col', kind, 'POINT')
    a.data.foreach_set('color', np.c_[col, rough].astype(np.float32).ravel())
    m = bpy.data.materials.new('PM_Tissue'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'Col'
    L.new(at.outputs['Alpha'], b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = .10
    if detail:
        tc = N.new('ShaderNodeTexCoord')
        vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 190
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; nz.inputs['Detail'].default_value = 3
        wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 60
        ad = N.new('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (.012,) * 3
        L.new(tc.outputs['Object'], wn.inputs['Vector']); L.new(wn.outputs['Color'], ad.inputs[0]); L.new(tc.outputs['Object'], ad.inputs[2])
        L.new(ad.outputs[0], vo.inputs['Vector']); L.new(tc.outputs['Object'], nz.inputs['Vector'])
        cr = N.new('ShaderNodeMapRange'); cr.inputs['From Max'].default_value = .10
        L.new(vo.outputs['Distance'], cr.inputs['Value'])
        mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = .55
        L.new(cr.outputs[0], mx.inputs[0]); L.new(nz.outputs['Fac'], mx.inputs[2])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .40 * bump; bp.inputs['Distance'].default_value = .0016
        L.new(mx.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .80; mr.inputs['To Max'].default_value = 1.06
        L.new(cr.outputs[0], mr.inputs['Value'])
        mul = N.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
        L.new(at.outputs['Color'], mul.inputs[0]); L.new(mr.outputs[0], mul.inputs['Scale'])
        L.new(mul.outputs[0], b.inputs['Base Color'])
    else:
        L.new(at.outputs['Color'], b.inputs['Base Color'])
    me.materials.clear(); me.materials.append(m)
    return m

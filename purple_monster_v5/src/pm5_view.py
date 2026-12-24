"""Purple Monster V5: material, light and camera for every picture."""
import math, os
import numpy as np, scipy.spatial  # noqa  (scipy before bpy)
import bpy
from mathutils import Vector

# angle round the creature (0 = from the front, 90 = its right side), camera height angle, point looked at, frame height in metres, width / height
BODY = (-.03, -.08, 1.22)
VIEWS = dict(shoulderr=(28, 10, (-.36, -.02, 1.86), .86, 1.15), shoulderl=(-28, 10, (.32, -.02, 1.84), .86, 1.15), shoulderrb=(150, 12, (-.34, .05, 1.84), .86, 1.15), shoulderlb=(-150, 12, (.30, .05, 1.84), .86, 1.15),
             handsf=(0, 0, (-.045, -.35, .80), .80, 2.05), clawr=(0, 0, (-.60, -.30, .78), .72, .80), clawl=(0, 0, (.56, -.45, .82), .72, .80), clawrs=(90, 0, (-.60, -.24, .78), .72, .80), clawls=(-90, 0, (.56, -.43, .82), .72, .80), clawr3=(40, 6, (-.60, -.28, .78), .72, .80), clawl3=(-40, 6, (.56, -.44, .82), .72, .80),
             front=(0, 0, BODY, 2.62, .62), q34=(36, 4, BODY, 2.66, .74), q34l=(-36, 4, BODY, 2.66, .74), side=(90, 0, BODY, 2.62, .56), sidel=(-90, 0, BODY, 2.62, .56), back=(180, 0, BODY, 2.62, .62), q34b=(145, 6, BODY, 2.66, .74),
             face=(0, 0, (.01, -.30, 2.13), .72, .86), face34=(32, 2, (0, -.24, 2.13), .76, .92), face34l=(-32, 0, (0, -.24, 2.13), .76, .92), faces=(90, 0, (0, -.18, 2.12), .80, 1.0), bust=(-12, 0, (0, -.05, 1.90), 1.25, 1.2), hand=(-14, 3, (.58, -.45, .82), .74, .80), handr=(14, 3, (-.62, -.25, .82), .74, .80),
             feet=(-6, 10, (-.02, -.05, .26), 1.25, 1.6), back2=(168, 14, (0, .10, 1.86), 1.25, 1.2), chest=(-4, 0, (-.05, -.30, 1.62), .70, 1.15), shin=(-4, 2, (.24, -.10, .55), .70, 1.0), arm=(30, 2, (-.56, 0, 1.40), 1.35, .62), leg=(10, 2, (-.33, 0, .62), 1.35, .60))


def scene(samples=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); return setup(samples)


def setup(samples):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.max_bounces = 4; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.use_persistent_data = True
    return sc


def world(col):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*col, 1)


def mesh_from(v, f, name):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', np.asarray(f, np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def hide(ob, c, r, micro, eye, kind='FLOAT_COLOR'):
    """vertex colours (roughness in alpha) with a leathery grain; `micro` says where the grain belongs (not on teeth and eyes)"""
    me = ob.data
    a = me.color_attributes.new('Col', kind, 'POINT'); a.data.foreach_set('color', np.c_[c, r].astype(np.float32).ravel())
    b = me.attributes.new('Micro', 'FLOAT', 'POINT'); b.data.foreach_set('value', np.asarray(micro, np.float32))
    e = me.attributes.new('Eye', 'FLOAT', 'POINT'); e.data.foreach_set('value', np.asarray(eye, np.float32))
    m = bpy.data.materials.new('PurpleV5_Hide'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N['Principled BSDF']
    def nd(t, **k):
        o = N.new('ShaderNode' + t)
        for q, x in k.items():
            if q in o.bl_rna.properties: setattr(o, q, x)
            else: o.inputs[q.replace('_', ' ')].default_value = x
        return o
    def mth(op, x, y):
        o = nd('Math', operation=op)
        for i, q in enumerate((x, y)):
            if isinstance(q, (int, float)): o.inputs[i].default_value = q
            else: L.new(q, o.inputs[i])
        return o.outputs[0]
    col = nd('VertexColor'); col.layer_name = 'Col'; mi = nd('Attribute'); mi.attribute_name = 'Micro'; tc = nd('TexCoord')
    wn = nd('TexNoise', Scale=45.0, Detail=2.0); L.new(tc.outputs['Object'], wn.inputs['Vector']); ad = nd('VectorMath', operation='MULTIPLY_ADD'); ad.inputs[1].default_value = (.010,) * 3
    L.new(wn.outputs['Color'], ad.inputs[0]); L.new(tc.outputs['Object'], ad.inputs[2])
    v1 = nd('TexVoronoi', feature='DISTANCE_TO_EDGE', Scale=155.0); v2 = nd('TexVoronoi', feature='DISTANCE_TO_EDGE', Scale=390.0); n1 = nd('TexNoise', Scale=700.0, Detail=2.0)
    for q in (v1, v2, n1): L.new(ad.outputs[0], q.inputs['Vector'])
    g1 = nd('MapRange'); g1.inputs['From Max'].default_value = .09; L.new(v1.outputs['Distance'], g1.inputs['Value']); g2 = nd('MapRange'); g2.inputs['From Max'].default_value = .14; L.new(v2.outputs['Distance'], g2.inputs['Value'])
    h = mth('ADD', mth('MULTIPLY', g1.outputs[0], 1.0), mth('ADD', mth('MULTIPLY', g2.outputs[0], .45), mth('MULTIPLY', n1.outputs['Fac'], .25)))
    bp = nd('Bump', Distance=.0011); L.new(h, bp.inputs['Height']); L.new(mth('MULTIPLY', mi.outputs['Fac'], .55), bp.inputs['Strength']); L.new(bp.outputs[0], B.inputs['Normal'])
    dk = mth('SUBTRACT', 1.0, mth('MULTIPLY', mth('SUBTRACT', 1.0, g1.outputs[0]), mth('MULTIPLY', mi.outputs['Fac'], .22)))
    sc = nd('VectorMath', operation='SCALE'); L.new(col.outputs['Color'], sc.inputs[0]); L.new(dk, sc.inputs['Scale']); 
    # vessels in the eye membranes, thickest where they enter at the rim ('Eye' is .2 in the middle of a membrane and 1 at its rim)
    ea = nd('Attribute'); ea.attribute_name = 'Eye'; vs = []
    for sca, wd in ((26.0, .045), (70.0, .060)):
        q = nd('TexNoise', Scale=sca, Detail=3.0, Roughness=.6); L.new(tc.outputs['Object'], q.inputs['Vector']); vs.append(mth('SUBTRACT', 1.0, mth('MINIMUM', 1.0, mth('DIVIDE', mth('ABSOLUTE', mth('SUBTRACT', q.outputs['Fac'], .5), 0), mth('ADD', .004, mth('MULTIPLY', ea.outputs['Fac'], wd))))))
    vv = mth('MULTIPLY', mth('MAXIMUM', vs[0], mth('MULTIPLY', vs[1], .8)), mth('MINIMUM', 1.0, mth('MULTIPLY', ea.outputs['Fac'], 2.4)))
    mx = nd('Mix', data_type='RGBA'); mx.inputs[7].default_value = (.10, .020, .055, 1); L.new(mth('MULTIPLY', vv, .85), mx.inputs[0]); L.new(sc.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], B.inputs['Base Color'])
    L.new(col.outputs['Alpha'], B.inputs['Roughness']); L.new(mth('ADD', .05, mth('MULTIPLY', mi.outputs['Fac'], .20)), B.inputs['Specular IOR Level'])          # the gaps stay dull and dark
    me.materials.clear(); me.materials.append(m); return m


def area(loc, target, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def basis(view):
    """viewing direction, sideways direction, target, frame height, width / height, camera place"""
    a, e, t, hgt, asp = VIEWS[view]; a, e = math.radians(a), math.radians(e); fw = Vector((math.sin(a), math.cos(a), 0)); T = Vector(t); D = 7.5 if hgt > 1.2 else 3.6
    return fw, fw.cross(Vector((0, 0, 1))), T, hgt, asp, T - fw * D * math.cos(e) + Vector((0, 0, D * math.sin(e))), D


def camera(view, height):
    fw, r, T, hgt, asp, p, D = basis(view); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc = bpy.context.scene; sc.collection.objects.link(o)
    o.location = p; o.rotation_euler = (T - p).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 24 * D / hgt; c.clip_start = .05
    sc.camera = o; sc.render.resolution_y = height; sc.render.resolution_x = int(round(height * asp))


def studio(view, gain=1.0):
    fw, r, T, hgt, *_ = basis(view); k = 1 if hgt > 1.2 else .55; up = Vector((0, 0, 1))
    area(T + k * (-fw * 3.0 - r * 2.3 + up * 2.6), T, 1.3 * k, 250 * gain * k * k, (1, .97, .93)); area(T + k * (-fw * 3.4 + r * 2.8 + up * .3), T, 2.4 * k, 55 * gain * k * k, (.80, .86, 1))
    area(T + k * (fw * 2.6 + r * 1.9 + up * 2.1), T, 1.1 * k, 230 * gain * k * k, (.86, .90, 1))


def clear():
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)


def shoot(view, path, height, gain=1.0):
    clear(); studio(view, gain); camera(view, height); bpy.context.scene.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)


def bark(col):
    m = bpy.data.materials.new('bark'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N['Principled BSDF']; B.inputs['Roughness'].default_value = .92; B.inputs['Specular IOR Level'].default_value = .2
    t = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, 1.3); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 7
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = (*[q * .18 for q in col], 1); r.color_ramp.elements[1].color = (*col, 1)
    b = N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .05; L.new(t.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector']); L.new(n.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], B.inputs['Base Color']); L.new(n.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], B.inputs['Normal']); return m


def forest(seed=4, clearpath=1.35):
    """a night wood round the creature: uneven ground, bare trunks, haze between them"""
    rng = np.random.default_rng(seed); n = 160; g = np.linspace(-14, 14, n); X, Y = np.meshgrid(g, g, indexing='ij')
    from pm5_noise import fbm
    Z = .22 * fbm(np.c_[X.ravel(), Y.ravel(), 0 * X.ravel()], 3.1, 0) + .05 * fbm(np.c_[X.ravel(), Y.ravel(), 0 * X.ravel()], .7, 2); R = np.hypot(X.ravel(), Y.ravel()); Z *= np.clip((R - 1.2) / 2.5, 0, 1); i = np.arange(n * n).reshape(n, n)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new('g'); me.from_pydata(np.c_[X.ravel(), Y.ravel(), Z - .004].tolist(), [], q.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
    o = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(o); me.materials.append(bark((.050, .042, .034))); mb = bark((.060, .052, .046)); k = 0
    while k < 85:
        x, y = rng.uniform(-12, 12), rng.uniform(-6, 14)
        if abs(x) < clearpath + .10 * abs(y) and y < 4 or np.hypot(x, y) < 2.1: continue
        k += 1; r = rng.uniform(.09, .26); H = 9; m = 26; th = np.linspace(0, 2 * np.pi, 18, endpoint=False); zz = np.linspace(-.3, H, m); lean = rng.normal(0, .045, 2); ph = rng.random(4) * 9; V, F = [], []
        for zi in zz:
            rr = r * (1 - .045 * zi) * (1 + .9 * np.exp(-max(zi, 0) / .22)); cx = x + lean[0] * zi + .07 * np.sin(zi * .8 + ph[0]); cy = y + lean[1] * zi + .07 * np.sin(zi * .7 + ph[1]); w = 1 + .10 * np.sin(3 * th + ph[2] + zi * .4) + .06 * np.sin(7 * th + ph[3] - zi)
            V += np.c_[cx + rr * w * np.cos(th), cy + rr * w * np.sin(th), np.full(18, zi)].tolist()
        for a in range(m - 1): F += [(a * 18 + b, a * 18 + (b + 1) % 18, (a + 1) * 18 + (b + 1) % 18, (a + 1) * 18 + b) for b in range(18)]
        me = bpy.data.meshes.new('t'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.materials.append(mb); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o)
    bpy.ops.mesh.primitive_cube_add(size=30, location=(0, 0, 8)); c = bpy.context.object; m = bpy.data.materials.new('haze'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); v = N.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = .045; v.inputs['Anisotropy'].default_value = .35; v.inputs['Color'].default_value = (.62, .72, .85, 1)
    L.new(v.outputs[0], N['Material Output'].inputs['Volume']); c.data.materials.append(m); bpy.context.scene.cycles.volume_bounces = 0


def night(cam, target, hgt, asp, path, height, torch=0.0, moon=1.0, haze=.012):
    """moonlight from behind and to one side; `torch`: strength of a hand torch held at the camera"""
    clear(); p, T = Vector(cam), Vector(target); D = (T - p).length; world((.0010, .0014, .0021)); area((3.6, 7.5, 7.0), (0, 0, 1.0), 1.6, 900 * moon, (.62, .76, 1)); area((-6.5, -2.0, 6.0), (0, 0, 1.0), 2.6, 120 * moon, (.60, .72, 1))
    for m in bpy.data.materials:
        if m.name.startswith('haze'): m.node_tree.nodes['Volume Scatter'].inputs['Density'].default_value = .045 if torch < .5 else haze
    if torch:   # held out to one side, so that it does not light the haze in front of the lens
        l = bpy.data.lights.new('torch', 'SPOT'); l.energy = 900 * torch; l.spot_size = math.radians(36); l.spot_blend = .7; l.shadow_soft_size = .03; l.color = (1, .95, .88); o = bpy.data.objects.new('torch', l); bpy.context.scene.collection.objects.link(o); o.location = p + Vector((-1.9, .7, .55)); o.rotation_euler = (T - o.location).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc = bpy.context.scene; sc.collection.objects.link(o); o.location = p; o.rotation_euler = (T - p).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 24 * D / hgt; c.clip_start = .05
    sc.camera = o; sc.render.resolution_y = height; sc.render.resolution_x = int(height * asp); sc.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)

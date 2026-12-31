"""Purple Monster V5 R4, colour tests: a night scene at a normal exposure, with NO brightening afterwards.

    python c_look.py ACTOR LIGHT VIEW HEIGHT SAMPLES [SKY]      -> work/look/ACTOR_LIGHT_VIEW[_SKY].exr (linear) and .png

ACTOR   r4 (the imported file as it is) | a test from maps/ (B, C, D ...) | r4-nospec (R4 without any reflection, only to take its look apart) | gs (Green Stalker V17) | astra (ASTRA R08) | card (18 % grey card)
VIEW    wide shows all three monsters whole, with the grey card beside them; body, face, bust, hand, back, q34
LIGHT   torch     a player's torch from the camera, plus moon and ambient. Calibrated on a photographer's 18 % grey card: it shows exactly as 18 % grey where the monster stands
        dim       the same torch with a quarter of the light (further away or weaker), same moon and ambient
        moon      no torch: moonlight and night ambient only; the card then shows as 3 %
SKY     share of the sky's reflection, as Lighting.EnvironmentSpecularScale (default 1). At 0 metalness is ignored too, as in Roblox
This is a stand-in, not Roblox: same maps, same metalness workflow, back faces left out, but its own light. The real comparison happens in the game.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); REPO = os.path.join(ROOT, '..')
import bpy
from mathutils import Vector
VIEWS = dict(wide=((0, -6.9, 1.72), (0, 0, 1.44), 27), body=((0, -5.6, 1.62), (0, 0, 1.17), 27), face=((-.25, -3.2, 1.75), (.0, -.35, 2.02), 17), bust=((-.35, -4.2, 1.7), (0, -.15, 1.68), 22), hand=((-1.25, -2.6, 1.35), (-.62, -.5, 1.05), 17), back=((.6, 5.6, 1.62), (0, 0, 1.17), 27), q34=((3.6, -4.3, 1.62), (-.1, 0, 1.17), 27))
FBX = dict(gs='green_stalker_v17_final/export/GreenStalkerV17.fbx', astra='experimental_02/handoff/ASTRA_R08_Roblox/ASTRA_R08.fbx'); MAPS = dict(gs='green_stalker_v17_final/textures', astra='experimental_02/handoff/ASTRA_R08_Roblox/textures')
NIGHT = dict(ambient=(.55, .72, 1.0), moon=(.62, .76, 1.0), sky=(.0024, .0040, .0115))


def material(o, folder, base, metal, spec):
    m = bpy.data.materials.new(o.name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .5 if spec else 0
    for q, inp in (('Color', 'Base Color'), ('Roughness', 'Roughness'), ('Metalness', 'Metallic'), ('Normal', None)):
        p = f'{folder}/{base}_{q}.png'
        if q != 'Color' and not os.path.exists(p): p = f'{REPO}/purple_monster_v5_r4/textures/{base}_{q}.png'
        if q == 'Metalness' and not metal: continue
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(p))
        if q != 'Color': t.image.colorspace_settings.name = 'Non-Color'
        if inp: nt.links.new(t.outputs['Color'], b.inputs[inp])
        else: n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs['Color'], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    if spec == 0 and metal:          # own colour alone: the metal share of the colour is reflection, so it is taken out
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.inputs['B'].default_value = (0, 0, 0, 1); c = b.inputs['Base Color'].links[0].from_socket; e = b.inputs['Metallic'].links[0].from_socket; nt.links.new(e, mul.inputs['Factor']); nt.links.new(c, next(i for i in mul.inputs if i.name == 'A' and i.type == 'RGBA')); next(i for i in mul.inputs if i.name == 'B' and i.type == 'RGBA').default_value = (0, 0, 0, 1); nt.links.new(next(z for z in mul.outputs if z.type == 'RGBA'), b.inputs['Base Color']); nt.links.remove(b.inputs['Metallic'].links[0]); b.inputs['Metallic'].default_value = 0
    out = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); g = nt.nodes.new('ShaderNodeNewGeometry'); mix = nt.nodes.new('ShaderNodeMixShader'); clear = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(g.outputs['Backfacing'], mix.inputs[0]); nt.links.new(b.outputs[0], mix.inputs[1]); nt.links.new(clear.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs['Surface']); o.data.materials.clear(); o.data.materials.append(m)


def plain(name, col, noise=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    if noise: t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = noise; t.inputs['Detail'].default_value = 8; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*[c * .35 for c in col], 1); r.color_ramp.elements[1].color = (*[c * 1.7 for c in col], 1); nt.links.new(t.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    return m


def show(a, curve='plain'):
    """linear picture -> screen. 'plain' only converts to sRGB. 'contrast' is a filmic curve that presses dark tones down, as a stress test for Roblox's default tone mapper, whose exact curve is not published."""
    if curve == 'contrast': a = np.clip(a * .8, 0, None); a = a * (2.51 * a + .03) / (a * (2.43 * a + .59) + .14)
    a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, None) ** (1 / 2.4) - .055)


def scene(actor, light, sky=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ob = lambda n, d: (lambda o: (sc.collection.objects.link(o), o)[1])(bpy.data.objects.new(n, d))
    if actor == 'card':
        bpy.ops.mesh.primitive_plane_add(size=1.2, location=(0, -.35, 1.55), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(plain('card', (.18,) * 3))
    else:
        kind = actor.split('-')[0]; bpy.ops.import_scene.fbx(filepath=os.path.abspath(f"{REPO}/{FBX.get(kind, 'purple_monster_v5_r4/export/PurpleMonsterV5_R4_Static.fbx')}"), use_custom_normals=True); obs = [o for o in bpy.data.objects if o.type == 'MESH']; bpy.context.view_layer.update(); z = [(o.matrix_world @ Vector(c)) for o in obs for c in o.bound_box]; hi = max(p.z for p in z); lo = min(p.z for p in z)
        for a in bpy.data.objects:
            if a.animation_data: a.animation_data_clear()
        e = ob('all', None)
        for o in list(bpy.data.objects):
            if o.parent is None and o is not e: o.parent = e
        k = .28 if hi - lo > 5 else 1; e.scale = (k,) * 3; e.location = (0, 0, -lo * k)
        for o in obs:
            base = o.data.materials[0].name.split('.')[0] if o.data.materials else o.name; folder = f'{REPO}/{MAPS[kind]}' if kind in MAPS else f'{REPO}/purple_monster_v5_r4/textures' if kind == 'r4' else f'{ROOT}/maps/{kind}'
            if os.path.exists(f'{folder}/{base}_Color.png'): material(o, folder, base, sky > 0, 0 if actor.endswith('nospec') else 1)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.data.materials.append(plain('ground', (.050, .062, .030), 9)); bark = plain('bark', (.060, .045, .032), 14); r = np.random.default_rng(5)
    for x, y, s in ((-2.6, 2.2, .20), (2.3, 1.6, .17), (-1.5, 4.8, .24), (1.2, 5.4, .22), (3.9, 4.2, .25), (-4.3, 4.4, .22), (.1, 8.2, .26), (-3.2, 8.4, .2), (2.8, 8.0, .2), (5.8, 7.0, .3), (-6.2, 7.6, .3)): bpy.ops.mesh.primitive_cylinder_add(radius=s, depth=14, location=(x, y, 6.9), rotation=(r.normal(0, .02), r.normal(0, .02), 0)); bpy.context.object.data.materials.append(bark)
    # ambient light reaches matt colour, the sky is seen only by reflections and by the camera
    w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w; nt = w.node_tree; lp = nt.nodes.new('ShaderNodeLightPath'); A, B = nt.nodes['Background'], nt.nodes.new('ShaderNodeBackground'); mix = nt.nodes.new('ShaderNodeMixShader'); A.inputs[0].default_value = (*NIGHT['ambient'], 1); A.inputs[1].default_value = AMB; B.inputs[0].default_value = (*NIGHT['sky'], 1); cam_or = nt.nodes.new('ShaderNodeMath'); cam_or.operation = 'MAXIMUM'; gl = nt.nodes.new('ShaderNodeMath'); gl.operation = 'MULTIPLY'; gl.inputs[1].default_value = sky; nt.links.new(lp.outputs['Is Glossy Ray'], gl.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], cam_or.inputs[0]); nt.links.new(gl.outputs[0], cam_or.inputs[1]); nt.links.new(cam_or.outputs[0], B.inputs[1]); nt.links.new(lp.outputs['Is Diffuse Ray'], mix.inputs[0]); nt.links.new(B.outputs[0], mix.inputs[1]); nt.links.new(A.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], nt.nodes['World Output'].inputs[0])
    L = bpy.data.lights.new('moon', 'SUN'); L.energy = MOON; L.color = NIGHT['moon']; L.angle = .02; ob('moon', L).rotation_euler = (math.radians(48), 0, math.radians(-40))
    return sc, ob


AMB, MOON, TORCH = .17, .73, 920.          # calibrated with ACTOR card
def main(actor, light, view, h, n, sky=1.0):
    sc, ob = scene(actor, light, sky); eye, at, fov = VIEWS[view]; eye, at = Vector(eye), Vector(at); c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); cam = ob('c', c); cam.location = eye; cam.rotation_euler = (eye - at).to_track_quat('Z', 'Y').to_euler(); sc.camera = cam
    if light != 'moon':
        q = bpy.data.lights.new('t', 'SPOT'); d = (at - eye).length; q.energy = TORCH * (d / 5.6) ** 2 * (.25 if light == 'dim' else 1); q.spot_size = math.radians(50); q.spot_blend = .8; q.shadow_soft_size = .03; q.color = (1, .95, .88); t = ob('t', q); side = (at - eye).cross(Vector((0, 0, 1))).normalized(); t.location = eye + side * .35 - Vector((0, 0, .3)); t.rotation_euler = (t.location - at).to_track_quat('Z', 'Y').to_euler()
    if view == 'wide': bpy.ops.mesh.primitive_plane_add(size=.34, location=(1.16, -.35, .42), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(plain('card', (.18,) * 3))          # the grey card stands beside the creature
    sc.render.engine = 'CYCLES'; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4)); sc.render.resolution_y = h; sc.render.resolution_x = round(h * (.86 if view in ('body', 'back', 'q34', 'wide') else 1)); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; out = os.path.join(ROOT, 'work', 'look'); os.makedirs(out, exist_ok=True); p = f'{out}/{actor}_{light}_{view}' + ('' if sky == 1 else f'_sky{sky:g}'); sc.render.filepath = os.path.abspath(p + '.exr'); bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(sc.render.filepath); a = np.zeros(4 * i.size[0] * i.size[1], np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4)[::-1, :, :3]; np.save(p + '.npy', a.astype(np.float16)); os.remove(sc.render.filepath)
    from PIL import Image
    Image.fromarray((show(a) * 255 + .5).astype(np.uint8)).save(p + '.png'); m = a[a.shape[0] // 2 - 4:a.shape[0] // 2 + 4, a.shape[1] // 2 - 4:a.shape[1] // 2 + 4].mean((0, 1)); print('LOOK', os.path.basename(p), 'middle, linear', m.round(4).tolist(), 'luminance', round(float(m @ [.2126, .7152, .0722]), 4))


if __name__ == '__main__': a = sys.argv; main(a[1], a[2], a[3], int(a[4]), int(a[5]), float(a[6]) if len(a) > 6 else 1.0)

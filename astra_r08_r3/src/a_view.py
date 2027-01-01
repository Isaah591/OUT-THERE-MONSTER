"""ASTRA R08, refinement: pictures of the original (game file or high-detail source) and of the refined model, always with the same cameras and lights.
    python a_view.py WHO LIGHT HEIGHT SAMPLES VIEW [VIEW ...]      -> work/view/WHO_LIGHT_VIEW.png
WHO    game (the exported Roblox file, as in the game) | high (its high-detail source) | path of a .blend
LIGHT  day (an even, bright studio light, only to judge the form) | night (torch, moon and ambient of ../purple_monster_v5_r4_colour/src/c_look.py, calibrated on a grey card)"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path.insert(0, f'{REPO}/purple_monster_v5_r4_colour/src'); sys.dont_write_bytecode = True
import c_look as L  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
# azimuth (0 = front, 90 = its left side, 180 = back), elevation, target, metres across the height of the picture, aspect
V = dict(front=(0, 2, (-.21, -.55, 1.44), 3.15, 1.0), q34=(32, 3, (-.09, -.5, 1.44), 3.15, 1.0), side=(90, 2, (0, -.62, 1.44), 3.15, 1.0), back=(180, 3, (-.21, -.3, 1.44), 3.15, 1.0), q34r=(-38, 3, (-.2, -.5, 1.44), 3.15, 1.0), sider=(-90, 2, (0, -.62, 1.44), 3.15, 1.0), back34=(148, 6, (-.1, -.3, 1.44), 3.15, 1.0),
    head=(27, 0, (.1, -1.2, 2.2), 1.45, 1.0), face=(0, 0, (.04, -1.3, 2.2), 1.35, .9), mouth=(20, -8, (.05, -1.35, 2.0), .9, 1.0), profile=(90, 0, (0, -1.2, 2.2), 1.45, 1.0), shoulderR=(-35, 14, (-.5, -.6, 2.05), 1.25, 1.0), shoulderL=(48, 10, (.5, -.6, 2.05), 1.25, 1.0), hips=(28, 2, (.05, -.1, 1.2), 1.2, 1.1), backtop=(168, 22, (0, -.4, 2.1), 1.5, 1.0), hand=(18, 6, (-1.03, -1.2, .45), 1.1, .9), handL=(40, 0, (.7, -.45, 1.15), 1.0, .9), feet=(24, 12, (.08, -.2, .25), 1.0, 1.5), arm=(-20, 5, (-.95, -.85, 1.2), 1.3, .8), flank=(100, 8, (.3, -.3, 1.8), 1.2, 1.0),
    legs=(32, 4, (.08, -.10, .70), 1.62, .84), legsF=(0, 3, (.10, -.10, .70), 1.62, .84), legsS=(90, 3, (.10, -.10, .70), 1.62, .84), legsB=(180, 4, (.10, -.10, .70), 1.62, .84), legsR=(-90, 3, (.10, -.10, .70), 1.62, .84), toes=(20, 24, (.10, -.32, .12), .95, 1.3),
    kneeL=(0, 3, (.33, .05, .95), .42, 1.0), ankle=(160, 8, (-.02, -.1, .30), .9, 1.3),
    ingame=(0, 0, (0, 0, 0), 0, .932))
# the camera of the picture taken in the game (70 degrees, close, looking down a little), fitted on the arm's rods and the toes
SHOT = dict(eye=(.927, -2.675, 2.195), yaw=-.71, pitch=-.27, fov=70)
GAME = f'{REPO}/experimental_02/export/ASTRA_R08.fbx'; TEX = f'{REPO}/experimental_02/textures'; HIGH = f'{REPO}/experimental_02/model/astra_r08_exp02_highdetail.blend'


def load(who):
    if who == 'game':
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=GAME, use_custom_normals=True); obs = [o for o in bpy.data.objects if o.type == 'MESH']
        for o in obs:
            b = o.data.materials[0].name.split('.')[0]
            if os.path.exists(f'{TEX}/{b}_Color.png'): L.material(o, TEX, b, True, 1)
        for a in bpy.data.objects:
            if a.animation_data: a.animation_data_clear()
        bpy.context.view_layer.update(); z = [(o.matrix_world @ Vector(c)).z for o in obs for c in o.bound_box]; k = .28 if max(z) - min(z) > 5 else 1; e = bpy.data.objects.new('all', None); bpy.context.scene.collection.objects.link(e)
        for o in list(bpy.data.objects):
            if o.parent is None and o is not e: o.parent = e
        e.scale = (k,) * 3
    else:
        bpy.ops.wm.open_mainfile(filepath=HIGH if who == 'high' else who)
        for o in list(bpy.data.objects):
            if o.type in ('CAMERA', 'LIGHT') and 'pupil' not in o.name or o.name.startswith(('Studio', 'Floor', 'Back')): bpy.data.objects.remove(o)
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and max(o.dimensions) > 12: bpy.data.objects.remove(o)
    return sc


def shoot(sc, light, view, h, n, out, thr=4):
    for o in list(bpy.data.objects):
        if o.name.startswith('set_'): bpy.data.objects.remove(o)
    ob = lambda name, d: (lambda o: (sc.collection.objects.link(o), o)[1])(bpy.data.objects.new('set_' + name, d)); az, el, at, size, asp = V[view]; a, e = math.radians(az), math.radians(el); day = light == 'day'; dist = 14 if day else 6.5; dr = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); at = Vector(at); eye = at + dr * dist; eye.z = max(eye.z, .08)
    if view == 'ingame': eye = Vector(SHOT['eye']); dr = -Vector((math.sin(SHOT['yaw']) * math.cos(SHOT['pitch']), math.cos(SHOT['yaw']) * math.cos(SHOT['pitch']), math.sin(SHOT['pitch']))); dist = 2.9; at = eye - dr * dist
    c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(SHOT['fov']) if view == 'ingame' else 2 * math.atan(size / 2 / dist); c.shift_x = .16 if view == 'ingame' else 0; c.clip_start = .01; cam = ob('cam', c); cam.location = eye; cam.rotation_euler = (eye - at).to_track_quat('Z', 'Y').to_euler(); sc.camera = cam; side = (at - eye).cross(Vector((0, 0, 1))).normalized(); up = Vector((0, 0, 1))
    me = bpy.data.meshes.new('g'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); g = ob('ground', me); me.materials.append(L.plain('ground', (.035, .036, .04) if day else (.050, .062, .030), 0 if day else 9))
    w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w; nt = w.node_tree; lp = nt.nodes.new('ShaderNodeLightPath'); A, K = nt.nodes['Background'], nt.nodes.new('ShaderNodeBackground'); m = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], m.inputs[0]); nt.links.new(A.outputs[0], m.inputs[1]); nt.links.new(K.outputs[0], m.inputs[2]); nt.links.new(m.outputs[0], nt.nodes['World Output'].inputs[0])
    def sun(name, d, en, col, ang): q = bpy.data.lights.new(name, 'SUN'); q.energy = en; q.color = col; q.angle = ang; ob(name, q).rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if day: A.inputs[0].default_value = (.9, .94, 1, 1); A.inputs[1].default_value = .55; K.inputs[0].default_value = (.022, .023, .026, 1); sun('key', dr * .6 + up * .8 - side * .8, 3.4, (1, .97, .93), .12); sun('fill', dr * .8 + up * .1 + side * .9, .9, (.85, .92, 1), .5); sun('rim', -dr * .7 + up * .7 + side * .7, 2.6, (.9, .95, 1), .15)
    else:
        A.inputs[0].default_value = (*L.NIGHT['ambient'], 1); A.inputs[1].default_value = L.AMB; K.inputs[0].default_value = (*L.NIGHT['sky'], 1); q = bpy.data.lights.new('moon', 'SUN'); q.energy = L.MOON; q.color = L.NIGHT['moon']; q.angle = .02; ob('moon', q).rotation_euler = (math.radians(48), 0, math.radians(-40)); q = bpy.data.lights.new('t', 'SPOT'); q.energy = L.TORCH * (dist / 5.6) ** 2; q.spot_size = math.radians(50); q.spot_blend = .8; q.shadow_soft_size = .03; q.color = (1, .95, .88); t = ob('torch', q); t.location = eye + side * .35 - up * .3; t.rotation_euler = (t.location - at).to_track_quat('Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.render.threads_mode = 'FIXED'; sc.render.threads = thr; sc.render.use_persistent_data = True; sc.render.resolution_y = h; sc.render.resolution_x = round(h * asp); sc.render.resolution_percentage = 100; sc.render.film_transparent = False; sc.view_layers[0].use_pass_combined = True; sc.use_nodes = False if hasattr(sc, 'use_nodes') else None
    s = sc.render.image_settings; s.file_format = 'OPEN_EXR'; s.color_depth = '16'; x = out + '.exr'; sc.render.filepath = x; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(x); p = np.zeros(4 * i.size[0] * i.size[1], np.float32); i.pixels.foreach_get(p); p = p.reshape(i.size[1], i.size[0], 4)[::-1, :, :3]; bpy.data.images.remove(i); os.remove(x); from PIL import Image; Image.fromarray((L.show(p) * 255 + .5).astype(np.uint8)).save(out + '.png'); print('VIEW', os.path.basename(out), flush=True)


if __name__ == '__main__':
    who, light, h, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); sc = load(who); d = ROOT + '/work/view'; os.makedirs(d, exist_ok=True); name = who if who in ('game', 'high') else os.environ.get('NAME', os.path.splitext(os.path.basename(who))[0])
    for v in sys.argv[5:]: shoot(sc, light, v, h, n, f'{d}/{name}_{light}_{v}', int(os.environ.get('THREADS', 4)))

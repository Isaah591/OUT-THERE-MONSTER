"""ASTRA R08, feral rework, sixth round: pictures of the monster in the game (game file or high-detail source) and of the refined model, always with the same cameras and lights.
    python g_view.py WHO LIGHT HEIGHT SAMPLES VIEW [VIEW ...]      -> work/view/WHO_LIGHT_VIEW.png
WHO    game (the exported Roblox file, as in the game) | high (its high-detail source) | path of a .blend
LIGHT  day (an even, bright studio light, only to judge the form) | night (torch, moon and ambient of ../purple_monster_v5_r4_colour/src/c_look.py, calibrated on a grey card)"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path.insert(0, f'{REPO}/purple_monster_v5_r4_colour/src'); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import c_look as L  # noqa: E402
import fitcam as FC  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
# azimuth (0 = front, 90 = its left side, 180 = back), elevation, target, metres across the height of the picture, aspect
V = dict(front=(0, 2, (-.25, -.55, 1.36), 3.5, 1.0), q34=(32, 3, (-.33, -.72, 1.42), 3.5, 1.0), side=(90, 2, (0, -.56, 1.44), 3.5, 1.0), back=(180, 3, (-.18, -.3, 1.41), 3.5, 1.0), q34r=(-38, 3, (-.2, -.6, 1.47), 3.25, 1.0), sider=(-90, 2, (0, -.72, 1.47), 3.25, 1.0), back34=(148, 6, (-.1, -.4, 1.47), 3.25, 1.0),
    head=(27, 0, (.02, -1.15, 2.28), 1.25, 1.0), face=(3, 0, (-.05, -1.2, 2.30), 1.10, .9), mouth=(20, -8, (-.02, -1.35, 2.2), .8, 1.0), profile=(90, 0, (0, -1.1, 2.3), 1.25, 1.0), headr=(-40, 2, (-.08, -1.15, 2.28), 1.25, 1.0), low=(12, -22, (-.10, -.75, 1.9), 2.1, 1.0), shoulderR=(-35, 14, (-.5, -.6, 2.05), 1.3, 1.0), shoulderL=(48, 10, (.5, -.6, 2.05), 1.3, 1.0), chest=(14, -12, (.0, -.6, 1.7), 1.1, 1.0), backtop=(168, 18, (0, -.3, 2.1), 1.6, 1.0), handR=(8, 8, (-1.05, -1.4, .40), 1.15, .9), handL=(30, 0, (.75, -.8, 1.3), 1.15, .8), feet=(24, 14, (.08, -.15, .25), 1.1, 1.5), arm=(-25, 5, (-.95, -.95, 1.3), 1.5, .8), flank=(100, 8, (.3, -.3, 1.8), 1.3, 1.0), legs=(32, 4, (.08, -.10, .75), 1.75, .9), legsB=(180, 4, (.10, -.05, .75), 1.75, .9), legsS=(90, 3, (.10, -.05, .75), 1.75, .9),
    neck34=(42, 4, (.04, -.98, 2.22), 1.55, 1.0), neckR=(-82, 2, (-.05, -.98, 2.24), 1.45, 1.0), neckL=(90, 2, (.05, -.98, 2.24), 1.45, 1.0), nape=(152, 26, (-.02, -.80, 2.35), 1.45, 1.0),
    stump=(34, -2, (.69, -1.00, 1.24), .78, 1.0), stumpF=(2, -2, (.67, -1.00, 1.26), .78, 1.0), stumpS=(92, -2, (.69, -.96, 1.26), .78, 1.0), stumpU=(20, -38, (.69, -1.02, 1.20), .70, 1.0), armL=(28, 4, (.58, -.80, 1.62), 1.40, .8), arms=(0, 2, (-.20, -.90, 1.20), 2.75, 1.0),
    eye=(22, -2, (.055, -1.42, 2.46), .36, 1.15), eyeS=(62, 4, (.07, -1.38, 2.46), .36, 1.15),
    jawS=(78, 0, (.0, -1.32, 2.22), .95, 1.15), jawQ=(32, -4, (.0, -1.32, 2.22), 1.0, 1.05), jawR=(-62, 0, (-.05, -1.30, 2.22), .98, 1.1), jawF=(6, -4, (-.02, -1.32, 2.22), 1.05, .95),
    gameR=('right',), gameL=('left',))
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
        e.scale = (k,) * 3; bpy.context.view_layer.update()
        if os.environ.get('HEAD', 'game') == 'game':                         # the head as it is in the game: smaller, closer to the chest
            for o in obs:
                if 'Head' in o.name or 'Eyes' in o.name:
                    M = np.array(o.matrix_world); n = len(o.data.vertices); v = np.empty(3 * n); o.data.vertices.foreach_get('co', v); [o.modifiers.remove(x) for x in list(o.modifiers)]; w = FC.head(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); o.parent = None; o.matrix_world = M.T * 0 + np.eye(4); o.data.vertices.foreach_set('co', w.ravel()); o.data.update()
        if os.environ.get('IRIS'):                                           # eyes as in the user's picture (flat red iris with a dark dot in a black socket) instead of the orange points in the file
            from r_look import mesh; z_ = np.load(REPO + '/astra_r08_feral_r2/work/eyes.npz'); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'MESH' and 'Eyes' in o.name]; c_ = np.where((z_['ang'] > 1)[:, None], (.0045, .0035, .0037), np.where((z_['ang'] < .18)[:, None], (.004, .002, .002), np.where((z_['ang'] < .36)[:, None], (.15, .008, .008), (.290, .015, .013)))).astype(np.float32); o = mesh('IrisAsInPicture', z_['V'], z_['Q'], c_); m = bpy.data.materials.new('iris'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .72; b.inputs['Specular IOR Level'].default_value = .04; a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'col'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color']); m.node_tree.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .22; o.data.materials.append(m)
    else:
        bpy.ops.wm.open_mainfile(filepath=HIGH if who == 'high' else who)
        for o in list(bpy.data.objects):
            if o.type in ('CAMERA', 'LIGHT') and 'pupil' not in o.name or o.name.startswith(('Studio', 'Floor', 'Back')): bpy.data.objects.remove(o)
    if os.environ.get('JAW') and 'AstraFeral_Rig' in bpy.data.objects: bpy.data.objects['AstraFeral_Rig'].pose.bones['Jaw'].rotation_euler.x = math.radians(float(os.environ['JAW']))          # degrees from the pose he is modelled in, + opens, - shuts
    if os.environ.get('NEAR'):                                                   # only what is near the head (quick pictures)
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and o.name.split('_')[-1] in ('Claws', 'Stump', 'Rods'): bpy.data.objects.remove(o)
    sc = bpy.context.scene; hv = os.environ.get('HEADV')                         # which of the heads in the file is worn
    for o in list(bpy.data.objects):
        if hv and o.type == 'MESH' and o.name.split('_')[-1] in 'ABCDE' and o.name.split('_')[-1] != hv: bpy.data.objects.remove(o)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and max(o.dimensions) > 12: bpy.data.objects.remove(o)
    return sc


def shoot(sc, light, view, h, n, out, thr=4):
    for o in list(bpy.data.objects):
        if o.name.startswith('set_'): bpy.data.objects.remove(o)
    ob = lambda name, d: (lambda o: (sc.collection.objects.link(o), o)[1])(bpy.data.objects.new('set_' + name, d)); game = len(V[view]) == 1; day = light == 'day'
    if game: e_, A_, box = FC.camera(V[view][0]); dist = 6.1; eye = Vector(e_); dr = -Vector(A_[2]); at = eye - dr * dist; asp = box[2] / box[3]
    else: az, el, at, size, asp = V[view]; a, e = math.radians(az), math.radians(el); dist = 14 if day else 6.5; dr = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); at = Vector(at); eye = at + dr * dist; eye.z = max(eye.z, .08)
    c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = 2 * math.atan(box[3] / 2 / FC.F) if game else 2 * math.atan(size / 2 / dist); c.clip_start = .01; cam = ob('cam', c); cam.location = eye; cam.rotation_euler = (eye - at).to_track_quat('Z', 'Y').to_euler()
    if game: m_ = np.eye(4); m_[:3, 0], m_[:3, 1], m_[:3, 2], m_[:3, 3] = A_[0], -A_[1], -A_[2], e_; cam.matrix_world = Matrix(m_); c.shift_x = (box[0] + box[2] / 2 - FC.W / 2) / box[3]; c.shift_y = -(box[1] + box[3] / 2 - FC.H / 2) / box[3]; at = Vector((-.1, -.6, 1.3))
    sc.camera = cam; side = (at - eye).cross(Vector((0, 0, 1))).normalized(); up = Vector((0, 0, 1))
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

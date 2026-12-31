"""Purple Monster V5, rigged: films of the clips, drawn from the rigged Blender file itself.    python m_film.py CLIP LIGHT VIEW [part/parts] -> model/work/film/<clip>_<light>_<view>/0000.png

clear  a strong, even light, far brighter than the game: only to judge the movement
torch  the calibrated night light of ../purple_monster_v5_r4_colour/src/c_look.py, nothing brightened. My own night scene, not Roblox
In Walk the floor passes under the creature at the walking speed, so a sliding foot would show.
"""
import math, os, sys
import numpy as np, scipy.spatial  # noqa
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import m_clips as C  # noqa: E402
import m_build as MB, k_mesh as M  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'purple_monster_v5_r4_colour', 'src'))
import c_look as L, k_shots as S  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
FILM = f'{MB.ROOT}/model/work/film'; VIEW = dict(front=(0, -1, .06), q34=(.62, -.78, .10), left=(1, -.05, .05), wide=(-.62, -.78, .10)); H, A = 560, .92; TILE = C.SPEED * C.SECONDS['Walk'] / 2
AIM = dict(Idle=((0, -.14, 1.17), 2.75), Walk=((0, -.16, 1.17), 2.85), Attack=((0, -.42, 1.22), 3.25), wide=((.06, -.56, 1.18), 3.65))


def floor(name, colour, line, rough):
    """plain ground with thin lines every half stride"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2; g = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeVectorMath'); mp.operation = 'SUBTRACT'; nt.links.new(g.outputs['Position'], mp.inputs[0]); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(mp.outputs[0], s.inputs[0]); t = []
    for ax in 'XY': q = nt.nodes.new('ShaderNodeMath'); q.operation = 'PINGPONG'; q.inputs[1].default_value = TILE / 2; nt.links.new(s.outputs[ax], q.inputs[0]); r = nt.nodes.new('ShaderNodeMath'); r.operation = 'LESS_THAN'; r.inputs[1].default_value = .009; nt.links.new(q.outputs[0], r.inputs[0]); t.append(r)
    o = nt.nodes.new('ShaderNodeMath'); o.operation = 'MAXIMUM'; nt.links.new(t[0].outputs[0], o.inputs[0]); nt.links.new(t[1].outputs[0], o.inputs[1]); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; nt.links.new(o.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*colour, 1); x.inputs[7].default_value = (*line, 1); nt.links.new(x.outputs[2], b.inputs['Base Color']); return m, mp


def main(clip, light, view, part=0, parts=1):
    bpy.ops.wm.open_mainfile(filepath=MB.OUT); sc = bpy.context.scene; ao = bpy.data.objects[M.NAME]; col = sc.collection; ao.hide_render = True; ob = lambda n, d: (lambda o: (col.objects.link(o), o)[1])(bpy.data.objects.new(n, d))
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    e = ob('metres', None); e.scale = (M.STUD,) * 3; ao.parent = e; ao.animation_data.action = bpy.data.actions[clip]; ao.animation_data.action_slot = bpy.data.actions[clip].slots[0]
    for m in {x for p in M.PARTS for x in bpy.data.objects[f'{M.NAME}_{p}'].data.materials}:
        nt = m.node_tree; o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL' and x.is_active_output); s = o.inputs['Surface'].links[0].from_socket
        if s.node.type != 'MIX_SHADER': g, mix, cl = (nt.nodes.new('ShaderNode' + t) for t in ('NewGeometry', 'MixShader', 'BsdfTransparent')); nt.links.new(g.outputs['Backfacing'], mix.inputs[0]); nt.links.new(s, mix.inputs[1]); nt.links.new(cl.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o.inputs['Surface'])
    clear = light == 'clear'; bpy.ops.mesh.primitive_plane_add(size=60); gr = bpy.context.object; mt, shift = floor('floor', (.011, .011, .013) if clear else (.050, .062, .030), (.045, .045, .052) if clear else (.034, .042, .021), .9); gr.data.materials.append(mt)
    w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w; nt = w.node_tree; lp = nt.nodes.new('ShaderNodeLightPath'); Am = nt.nodes['Background']; K = nt.nodes.new('ShaderNodeBackground'); mix = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); nt.links.new(Am.outputs[0], mix.inputs[1]); nt.links.new(K.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], nt.nodes['World Output'].inputs[0])
    at, s = AIM.get(view, AIM[clip]); eye, aim, fov = S.camera(VIEW[view], at, s, 22 if clear else 27); c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); cam = ob('c', c); sc.camera = cam; cam.location = eye; cam.rotation_euler = (eye - aim).to_track_quat('Z', 'Y').to_euler(); side = (aim - eye).cross(Vector((0, 0, 1))).normalized(); back = (eye - aim).normalized(); sun = ob('sun', bpy.data.lights.new('sun', 'SUN'))
    if clear:
        Am.inputs[0].default_value = (.92, .95, 1, 1); Am.inputs[1].default_value = 1.9; K.inputs[0].default_value = (.028, .028, .032, 1); sun.data.energy = 12; sun.data.color = (1, .97, .93); sun.data.angle = .15; sun.rotation_euler = (back * .75 + Vector((0, 0, .8)) - side * .75).to_track_quat('Z', 'Y').to_euler(); rim = ob('rim', bpy.data.lights.new('rim', 'SUN')); rim.data.energy = 7; rim.data.angle = .2; rim.rotation_euler = (-back * .6 + Vector((0, 0, .5)) + side * .8).to_track_quat('Z', 'Y').to_euler()
    else:
        Am.inputs[0].default_value = (*L.NIGHT['ambient'], 1); Am.inputs[1].default_value = L.AMB; K.inputs[0].default_value = (*L.NIGHT['sky'], 1); sun.data.energy = L.MOON; sun.data.color = L.NIGHT['moon']; sun.data.angle = .02; sun.rotation_euler = (math.radians(48), 0, math.radians(-40)); q = bpy.data.lights.new('t', 'SPOT'); t = ob('t', q); q.energy = L.TORCH * ((aim - eye).length / 5.6) ** 2; q.spot_size = math.radians(50); q.spot_blend = .8; q.shadow_soft_size = .03; q.color = (1, .95, .88); t.location = eye + side * .35 - Vector((0, 0, .3)); t.rotation_euler = (t.location - aim).to_track_quat('Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = True; sc.cycles.samples = 10 if clear else 16; sc.cycles.max_bounces = 1; sc.cycles.transparent_max_bounces = 8; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 1)); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.use_persistent_data = True; sc.cycles.seed = 3; sc.render.resolution_y = H; sc.render.resolution_x = round(H * A / 2) * 2; d = f'{FILM}/{clip}_{light}_{view}'; os.makedirs(d, exist_ok=True); from PIL import Image; n = round(C.SECONDS[clip] * C.FPS) + (0 if C.LOOP[clip] else 1)
    for f in list(range(0, n, 2 if clip == 'Idle' else 1))[part::parts]:
        if os.path.exists(f'{d}/{f:04d}.png'): continue
        sc.frame_set(f); shift.inputs[1].default_value = (0, C.SPEED * f / C.FPS if clip == 'Walk' else 0, 0); x = f'{d}/{f:04d}.exr'; sc.render.filepath = x; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(x); a = np.zeros(4 * i.size[0] * i.size[1], np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4)[::-1, :, :3]; bpy.data.images.remove(i); os.remove(x); Image.fromarray((L.show(a) * 255 + .5).astype(np.uint8)).save(f'{d}/{f:04d}.png'); print('FRAME', clip, light, view, f, flush=True)


if __name__ == '__main__': n = [int(x) for x in sys.argv[4].split('/')] if len(sys.argv) > 4 else (0, 1); main(*sys.argv[1:4], *n)

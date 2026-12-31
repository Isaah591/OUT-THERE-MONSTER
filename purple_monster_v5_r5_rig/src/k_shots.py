"""Purple Monster V5 R5, rig: pictures of the rigged model in its poses, drawn from the rigged Blender file itself.    python k_shots.py SHEET [part/parts] -> model/work/shots/*.png

clear  a strong, even light, far brighter than the game: only to judge how the skin bends
torch  the calibrated night light of ../purple_monster_v5_r4_colour/src/c_look.py, nothing brightened
Back faces are left out, as in Roblox, so an opening would show as a hole.
"""
import math, os, sys
import numpy as np, scipy.spatial  # noqa
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'purple_monster_v5_r4_colour', 'src'))
import k_mesh as M, k_pose as P, k_build as B  # noqa: E402
import c_look as C  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
OUT = f'{M.WORK}/shots'; F, Q, QR, L, RI, BK, QB, QBR = (0, -1, .06), (.62, -.78, .10), (-.62, -.78, .10), (1, -.05, .05), (-1, -.05, .05), (.1, 1, .1), (.6, .8, .12), (-.6, .8, .12); ALL = (0, -.12, 1.17)
# name: (pose, light, direction, aim, height of the picture in metres, height in pixels, width / height)
b = lambda ps, d, li='clear', at=ALL, s=2.75, h=620, a=.92: (ps, li, d, at, s, h, a); z = lambda ps, d, at, s=.95, h=430, a=1.0: (ps, 'clear', d, at, s, h, a)
SETS = dict(combined=[b(p, d, at=(0, -.16, 1.16), s=3.1) for p in ('Rest', 'LungeReach', 'CrouchMenace', 'StalkingStride') for d in (Q, QR if p != 'LungeReach' else L)], night=[b(p, d, 'torch', at=(0, -.16, 1.36), s=3.25) for p, d in (('Rest', F), ('LungeReach', QR), ('CrouchMenace', F), ('StalkingStride', Q), ('ArmsRaised', F))],
            trunk=[b(p, d, h=470, a=.9) for p, d in (('HeadTurnLeft', F), ('HeadTurnRight', F), ('HeadDown', L), ('HeadUp', L), ('HeadTilt', F), ('JawOpen', Q), ('WaistForward', L), ('WaistBack', L), ('WaistTurn', F), ('WaistLean', F))],
            arms=[b(s + p, d if s == 'Left' or d not in (L, Q) else (RI if d == L else QR), h=470, a=.9) for s in ('Left', 'Right') for p, d in (('ArmForward', L), ('ArmBack', L), ('ArmOut', F), ('ArmHigh', Q), ('ArmTwist', F), ('Elbow', L), ('ElbowStraight', L), ('WristIn', L), ('WristOut', L))], legs=[b(s + p, d if s == 'Left' or d not in (L, Q) else (RI if d == L else QR), h=470, a=.9) for s in ('Left', 'Right') for p, d in (('LegForward', L), ('LegBack', L), ('LegOut', F), ('Knee', L), ('AnkleDown', L), ('AnkleUp', L))],
            close=[z('Rest', F, (.03, -.35, 1.95), .62), z('JawOpen', F, (.03, -.35, 1.93), .62), z('JawOpen', Q, (.03, -.35, 1.93), .62), z('HeadTurnLeft', QR, (0, -.2, 2.05)), z('LeftArmOut', F, (.30, 0, 1.98)), z('LeftArmOut', BK, (.30, 0, 1.98)), z('RightArmForward', QR, (-.35, -.1, 1.95)), z('LeftElbow', L, (.5, -.3, 1.5)), z('RightElbow', RI, (-.6, -.2, 1.5)), z('LeftKnee', L, (.25, 0, .75)), z('RightKnee', RI, (-.3, 0, .75)), z('RightLegForward', QBR, (-.12, .05, 1.2)), z('ClawsOpen', F, (-.62, -.6, 1.02), .62), z('ClawsClosed', F, (-.62, -.6, 1.02), .62), z('ClawsOpen', F, (.56, -.6, .95), .62), z('ClawsClosed', F, (.56, -.6, .95), .62)],
            rig=[b('Rest', d, h=1000, a=.86) for d in (F, L, BK)])


def key(j): return f"{j[0]}_{j[1]}_" + '_'.join(f'{x:g}' for x in (*j[2], *j[3], j[4]))


def camera(d, at, s, fov=22): d = Vector(d).normalized(); return Vector(at) + d * (s / 2 / math.tan(math.radians(fov / 2))), Vector(at), fov


def main(name, part=0, parts=1):
    bpy.ops.wm.open_mainfile(filepath=B.OUT); sc = bpy.context.scene; ao = bpy.data.objects[M.NAME]; col = sc.collection; ao.hide_render = True
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    ob = lambda n, d: (lambda o: (col.objects.link(o), o)[1])(bpy.data.objects.new(n, d)); e = ob('metres', None); e.scale = (M.STUD,) * 3; ao.parent = e
    for m in {x for p in M.PARTS for x in bpy.data.objects[f'{M.NAME}_{p}'].data.materials}:
        nt = m.node_tree; o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL' and x.is_active_output); s = o.inputs['Surface'].links[0].from_socket
        if s.node.type == 'MIX_SHADER': continue
        g, mix, cl = (nt.nodes.new('ShaderNode' + t) for t in ('NewGeometry', 'MixShader', 'BsdfTransparent')); nt.links.new(g.outputs['Backfacing'], mix.inputs[0]); nt.links.new(s, mix.inputs[1]); nt.links.new(cl.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o.inputs['Surface'])
    bpy.ops.mesh.primitive_plane_add(size=60); gr = bpy.context.object; w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w; nt = w.node_tree; lp = nt.nodes.new('ShaderNodeLightPath'); A = nt.nodes['Background']; K = nt.nodes.new('ShaderNodeBackground'); mix = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); nt.links.new(A.outputs[0], mix.inputs[1]); nt.links.new(K.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], nt.nodes['World Output'].inputs[0])
    c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; cam = ob('c', c); sc.camera = cam; sun = ob('sun', bpy.data.lights.new('sun', 'SUN')); rim = ob('rim', bpy.data.lights.new('rim', 'SUN')); q = bpy.data.lights.new('t', 'SPOT'); t = ob('t', q); mats = dict(clear=C.plain('floor', (.011, .011, .013)), torch=C.plain('ground', (.050, .062, .030), 9)); gr.data.materials.append(mats['clear'])
    sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.cycles.transparent_max_bounces = 10; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 1)); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.film_transparent = False; sc.render.use_persistent_data = False; os.makedirs(OUT, exist_ok=True); from PIL import Image; PO = P.poses()
    for j in SETS[name][part::parts]:
        ps, li, d, at, s, h, a = j; f = f'{OUT}/{key(j)}'
        B.pose(ao, *PO[ps]); eye, aim, fov = camera(d, at, s, 27 if li == 'torch' else 22); c.angle = math.radians(fov); cam.location = eye; cam.rotation_euler = (eye - aim).to_track_quat('Z', 'Y').to_euler(); clear = li == 'clear'; gr.data.materials[0] = mats[li]; side = (aim - eye).cross(Vector((0, 0, 1))).normalized(); back = (eye - aim).normalized()
        if clear: A.inputs[0].default_value = (.92, .95, 1, 1); A.inputs[1].default_value = 1.9; K.inputs[0].default_value = (.028, .028, .032, 1); sun.data.energy = 12; sun.data.color = (1, .97, .93); sun.data.angle = .15; sun.rotation_euler = (back * .75 + Vector((0, 0, .8)) - side * .75).to_track_quat('Z', 'Y').to_euler(); rim.data.energy = 7; rim.data.angle = .2; rim.rotation_euler = (-back * .6 + Vector((0, 0, .5)) + side * .8).to_track_quat('Z', 'Y').to_euler(); q.energy = 0
        else: A.inputs[0].default_value = (*C.NIGHT['ambient'], 1); A.inputs[1].default_value = C.AMB; K.inputs[0].default_value = (*C.NIGHT['sky'], 1); sun.data.energy = C.MOON; sun.data.color = C.NIGHT['moon']; sun.data.angle = .02; sun.rotation_euler = (math.radians(48), 0, math.radians(-40)); rim.data.energy = 0; q.energy = C.TORCH * ((aim - eye).length / 5.6) ** 2; q.spot_size = math.radians(50); q.spot_blend = .8; q.shadow_soft_size = .03; q.color = (1, .95, .88); t.location = eye + side * .35 - Vector((0, 0, .3)); t.rotation_euler = (t.location - aim).to_track_quat('Z', 'Y').to_euler()
        sc.cycles.samples = 18 if clear else 40; sc.render.resolution_y = h; sc.render.resolution_x = round(h * a); sc.render.filepath = f + '.exr'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f + '.exr'); x = np.zeros(4 * i.size[0] * i.size[1], np.float32); i.pixels.foreach_get(x); x = x.reshape(i.size[1], i.size[0], 4)[::-1, :, :3]; bpy.data.images.remove(i); os.remove(f + '.exr'); Image.fromarray((C.show(x) * 255 + .5).astype(np.uint8)).save(f + '.png'); print('SHOT', os.path.basename(f), flush=True)


if __name__ == '__main__': n = [int(x) for x in sys.argv[2].split('/')] if len(sys.argv) > 2 else (0, 1); main(sys.argv[1], *n)

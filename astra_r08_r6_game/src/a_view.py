"""pictures of the finished Roblox file itself, read back from the FBX, with the cameras and lights of the approved round.
    python a_view.py WHO LIGHT HEIGHT SAMPLES VIEW [VIEW ...]      -> work/view/WHO_LIGHT_VIEW.png       WHO: game (the FBX) | sculpt (the approved Blender file) ; LIGHT: day | night ; JAW=degrees of opening for the game mesh (34 as modelled)"""
import math, os, sys
import numpy as np, scipy.spatial          # noqa
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
sys.path.insert(0, R6 + '/src'); import g_view as A, bpy          # noqa
GLOW = .22          # the eye's own light in the approved picture


def game(path=ROOT + '/export/AstraR08_R6_Static.fbx', tex=TEX):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path, use_custom_normals=True); obs = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in obs:
        p = o.name.split('_')[1].split('.')[0]; A.L.material(o, tex, f'{NAME}_{p}', True, 1)
        if p == 'Eyes': nt = o.data.materials[0].node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f'{tex}/{NAME}_Eyes_Emission.png')); t.image.colorspace_settings.name = 'Non-Color'; nt.links.new(b.inputs['Base Color'].links[0].from_socket, b.inputs['Emission Color']); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = GLOW; nt.links.new(t.outputs[0], m.inputs[0]); nt.links.new(m.outputs[0], b.inputs['Emission Strength'])
        M = np.array(o.matrix_world); n = len(o.data.vertices); v = np.empty(3 * n); o.data.vertices.foreach_get('co', v); v = (v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) * STUD; o.parent = None; o.matrix_world = np.eye(4); o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); o.data.update(); o['part'] = p
    return bpy.context.scene, {o['part']: o for o in obs}


def jaw(obs, angle):
    import a_jaw as J
    for p in ('Jaw', 'Muscles', 'Neck', 'Torso'):
        o = obs[p]; n = len(o.data.vertices); me = o.data
        if 'rest' not in o: v = np.empty(3 * n, np.float32); me.vertices.foreach_get('co', v); o['rest'] = 1; REST[p] = v.reshape(-1, 3).astype(float), J.weights(p, v.reshape(-1, 3).astype(float))
        v, w = REST[p]; me.vertices.foreach_set('co', J.turn(v, w, angle).astype(np.float32).ravel()); me.update()


REST = {}
if __name__ == '__main__':
    who, light, h, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(W + 'view', exist_ok=True)
    if who == 'sculpt': sc, obs = A.load(SC + 'astra_r08_feral_r6.blend'), None
    else: sc, obs = game()
    for a in [float(x) for x in os.environ.get('JAW', '').split()] or [None]:
        if a is not None and obs: jaw(obs, a)
        if a is not None and not obs: bpy.data.objects['AstraFeral_Rig'].pose.bones['Jaw'].rotation_euler.x = math.radians(a - 34); bpy.context.view_layer.update()
        for v in sys.argv[5:]: A.shoot(sc, light, v, h, n, f'{W}view/{who}_{light}_{v}' + ('' if a is None else f'_{a:g}'), int(os.environ.get('THREADS', 4)))

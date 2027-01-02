"""ASTRA R08, skeleton for the Roblox model of round 6: pictures of the rigged Blender file in its test poses, with the lights of the approved round.    python s_shots.py SET [part/parts] -> work/shots/*.png

day    the even, bright studio light of the earlier sheets, only to judge the form
night  torch, moon and ambient, calibrated, nothing brightened
Only the front of a surface is drawn, as in Roblox, so an opening would show as a hole."""
import os, sys
import numpy as np, scipy.spatial          # noqa
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_mesh as M, s_pose as P, s_build as B          # noqa
sys.path.insert(0, M.REPO + '/astra_r08_feral_r6/src'); import g_view as A, bpy          # noqa
OUT = M.WORK + '/shots'; GLOW = .22
# azimuth (0 front, 90 his left), elevation, aim, metres across the height, width / height
A.V.update(w34=(32, 3, (-.33, -.72, 1.34), 3.35, .95), w34r=(-38, 3, (-.25, -.65, 1.34), 3.35, .95), wl=(90, 2, (0, -.75, 1.34), 3.35, 1.0), wr=(-90, 2, (0, -.75, 1.34), 3.35, 1.0), wf=(0, 2, (-.25, -.55, 1.34), 3.35, .9), rf=(0, 2, (-.25, -.55, 1.36), 3.05, 1.0), rl=(90, 2, (0, -.56, 1.40), 3.05, 1.0), rb=(180, 3, (-.18, -.3, 1.40), 3.05, 1.0),
           ws34r=(-38, 3, (.02, -1.49, 1.34), 3.45, .95), hi34=(32, 3, (-.33, -.80, 1.74), 4.15, .95), hi34r=(-38, 3, (-.25, -.75, 1.55), 3.75, .95), wlh=(90, 2, (0, -.75, 1.60), 3.85, 1.0), hiF=(0, 2, (-.20, -.55, 1.98), 4.85, .9), wn34=(32, 3, (-.46, -.80, 1.34), 3.6, .95), wfS=(0, 2, (-.05, -.55, 1.26), 3.6, .9), wc34=(32, 3, (-.46, -.80, 1.34), 3.35, .95),
           tq=(24, 3, (.0, -.95, 1.95), 1.95, 1.0), ts=(90, 2, (0, -.85, 1.95), 1.95, 1.0), jq=(32, -4, (.0, -1.32, 2.22), 1.1, 1.0), js=(78, 0, (.0, -1.32, 2.22), 1.1, 1.0), jt=(50, -2, (.05, -1.25, 2.22), 1.25, 1.0),
           aR=(-62, 4, (-.85, -1.0, 1.35), 2.9, .9), aRw=(-62, 4, (-.80, -1.40, 1.45), 3.9, .9), aRo=(-8, 4, (-1.15, -1.0, 1.35), 3.8, .9), lSb=(90, 3, (.10, .15, .78), 2.5, .95), lSrb=(-90, 3, (.10, .15, .78), 2.5, .95), lFw=(20, 4, (.10, -.1, .78), 2.5, .95), aRf=(-8, 4, (-.75, -1.0, 1.30), 2.9, .9), aL=(75, 4, (.6, -.95, 1.75), 1.9, 1.0), aLf=(14, 2, (.55, -.9, 1.75), 1.9, 1.0), lS=(90, 3, (.10, -.15, .75), 1.9, .95), lSr=(-90, 3, (.10, -.15, .75), 1.9, .95), lF=(20, 4, (.10, -.1, .75), 1.9, .95), lB=(200, 4, (.10, -.05, .85), 1.9, .95),
           cShL=(140, 10, (.5, -.55, 1.95), 1.15, 1.0), cShR=(-130, 10, (-.5, -.55, 1.95), 1.15, 1.0), cElL=(80, 0, (.68, -.75, 1.65), 1.15, 1.0), cElR=(-70, 2, (-.95, -.9, 1.5), 1.15, 1.0), cHip=(-20, 2, (-.1, -.25, 1.25), 1.15, 1.0), cHipB=(170, 4, (.05, .1, 1.3), 1.15, 1.0), cKn=(80, 2, (.36, .05, .85), 1.0, 1.0), cKnR=(-80, 2, (-.24, -.3, .85), 1.0, 1.0), cNk=(-50, -6, (-.1, -.95, 2.05), 1.2, 1.0), cNp=(150, 24, (-.02, -.8, 2.35), 1.3, 1.0), cHand=(-20, 8, (-1.05, -1.42, .38), .95, 1.0))
Z = lambda p, v, li='day', h=620, jaw=None: (p, v, li, h, jaw)
SETS = dict(rig=[Z('Rest', v, h=1100) for v in ('rf', 'rl', 'rb')],
            whole=[Z('Rest', 'w34'), Z('Rest', 'w34r'), Z('StalkingStride', 'w34'), Z('StalkingStride', 'w34r'), Z('ClawStrike', 'w34'), Z('ClawStrike', 'ws34r'), Z('CrouchMenace', 'wc34'), Z('CrouchMenace', 'w34r'), Z('RearUp', 'hi34'), Z('RearUp', 'hiF')], night=[Z('Rest', 'wf', 'night', 760), Z('StalkingStride', 'w34', 'night', 760), Z('ClawStrike', 'wfS', 'night', 760), Z('CrouchMenace', 'wn34', 'night', 760), Z('RearUp', 'hiF', 'night', 760)],
            jaw=[Z(p, v, h=560, jaw=a) for p, v in (('Rest', 'js'), ('HeadTurnLeft', 'jt'), ('CrouchMenace', 'jq')) for a in (0, 17, 34, 43)], trunk=[Z(p, v, h=480) for p, v in (('HeadTurnLeft', 'tq'), ('HeadTurnRight', 'tq'), ('HeadTilt', 'tq'), ('HeadDown', 'ts'), ('HeadUp', 'ts'), ('WaistForward', 'wl'), ('WaistBack', 'wlh'), ('WaistTurn', 'wf'), ('WaistLean', 'wf'))],
            arms=[Z('Right' + p, v, h=480) for p, v in (('ArmForward', 'aRw'), ('ArmBack', 'aR'), ('ArmOut', 'aRo'), ('ArmHigh', 'aRw'), ('Elbow', 'aR'))] + [Z(p, v, h=480) for p, v in (('RightElbowStraight', 'aR'), ('RightShoulderUp', 'aRf'), ('WristIn', 'aR'), ('WristOut', 'aR'), ('RightArmTwist', 'aRf'))] + [Z('Left' + p, v, h=480) for p, v in (('ArmForward', 'aL'), ('ArmBack', 'aL'), ('ArmOut', 'aLf'), ('ArmHigh', 'aL'), ('Elbow', 'aL'))],
            legs=[Z(s + p, v if s == 'Left' or v[:2] != 'lS' else v.replace('lS', 'lSr'), h=480) for s in ('Right', 'Left') for p, v in (('LegForward', 'lS'), ('LegBack', 'lSb'), ('LegOut', 'lFw'), ('Knee', 'lS'), ('AnkleDown', 'lS'), ('ToesUp', 'lS'))],
            close=[Z(p, v, h=480) for p, v in (('LeftArmHigh', 'cShL'), ('RightArmHigh', 'cShR'), ('LeftElbow', 'cElL'), ('RightElbow', 'cElR'), ('RightLegForward', 'cHip'), ('LeftLegForward', 'cHipB'), ('LeftKnee', 'cKn'), ('RightKnee', 'cKnR'), ('HeadTurnLeft', 'cNk'), ('HeadUp', 'cNk'), ('HeadDown', 'cNp'), ('HeadTurnRight', 'cNp'), ('ClawsOpen', 'cHand'), ('Rest', 'cHand'), ('ClawsClosed', 'cHand'), ('WristIn', 'cHand'))])


FOLLOW = dict(jq='Jaw', js='Jaw', jt='Jaw', cShL='LeftUpperArm', cShR='RightUpperArm', cElL='LeftLowerArm', cElR='RightLowerArm', cHip='RightUpperLeg', cHipB='LeftUpperLeg', cKn='LeftLowerLeg', cKnR='RightLowerLeg', cNk='Head', cHand='RightHand')          # close views keep their joint in the middle


VIEW = dict(A.V)


def key(j): return f'{j[0]}_{j[1]}_{j[2]}' + ('' if j[4] is None else f'_{j[4]:g}')


def open_rig():
    bpy.ops.wm.open_mainfile(filepath=B.OUT); sc = bpy.context.scene; ao = bpy.data.objects[M.NAME]; tex = M.GAME + '/textures'
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    for p in M.PARTS:
        o = bpy.data.objects[f'{M.NAME}_{p}']; o.data.materials.clear(); A.L.material(o, tex, f'{M.NAME}_{p}', True, 1)
        if p == 'Eyes': nt = o.data.materials[0].node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{tex}/{M.NAME}_Eyes_Emission.png'); t.image.colorspace_settings.name = 'Non-Color'; nt.links.new(b.inputs['Base Color'].links[0].from_socket, b.inputs['Emission Color']); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = GLOW; nt.links.new(t.outputs[0], m.inputs[0]); nt.links.new(m.outputs[0], b.inputs['Emission Strength'])
    e = bpy.data.objects.new('metres', None); sc.collection.objects.link(e); e.scale = (M.STUD,) * 3; ao.parent = e; ao.hide_render = True; return sc, ao


def main(name, part=0, parts=1):
    sc, ao = open_rig(); os.makedirs(OUT, exist_ok=True); PO = P.poses()
    for j in SETS[name][part::parts]:
        p, v, li, h, a = j; ps, mv = PO[p]; ps = dict(ps)
        if a is not None: ps['Jaw'] = (a - 34, 0, 0)
        if v in FOLLOW: b = FOLLOW[v]; k = list(VIEW[v]); k[2] = tuple(np.array(k[2]) + P.frames(ps, mv)[b][:3, 3] - P.REST[b][:3, 3]); A.V[v] = tuple(k)
        B.pose(ao, ps, mv); A.shoot(sc, li, v, h, int(os.environ.get('SAMPLES', 20 if li == 'day' else 40)), f'{OUT}/{key(j)}', int(os.environ.get('THREADS', 1)))


if __name__ == '__main__': n = [int(x) for x in sys.argv[2].split('/')] if len(sys.argv) > 2 else (0, 1); main(sys.argv[1], *n)

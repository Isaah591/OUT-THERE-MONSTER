"""ASTRA R08, feral rework, fifth round: materials, and everything put into one Blender file.    python g_build.py NAMES      (heads to put in, e.g. A,B)      -> work/' + os.environ.get('BLEND', 'astra_r08_feral_r5') + '.blend"""
import os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = ROOT + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy  # noqa: E402
from r_look import mesh  # noqa: E402


class Net:
    """short hand for shader nodes: numbers, colours and sockets can be mixed freely"""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; s.obj = s.n('ShaderNodeTexCoord').outputs['Object']

    def n(s, k, **q): x = s.t.nodes.new(k); [setattr(x, a, v) for a, v in q.items()]; return x

    def put(s, v, i):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        else: i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v

    def op(s, o, a, b=0., c=0.): x = s.n('ShaderNodeMath', operation=o); [s.put(v, x.inputs[i]) for i, v in enumerate((a, b, c))]; return x.outputs[0]

    def add(s, *a): r = a[0]; [r := s.op('ADD', r, b) for b in a[1:]]; return r

    def mul(s, *a): r = a[0]; [r := s.op('MULTIPLY', r, b) for b in a[1:]]; return r

    def ramp(s, x, a, b, lo=0., hi=1., smooth=True):
        m = s.n('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'; [s.put(v, m.inputs[i]) for i, v in enumerate((x, a, b, lo, hi))]; return m.outputs[0]

    def mix(s, f, a, b, kind='MIX'): x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=kind); s.put(f, x.inputs[0]); s.put(a, x.inputs['A']); s.put(b, x.inputs['B']); return x.outputs['Result']

    def noise(s, f, d=4, r=.6, v=None, dist=0.): x = s.n('ShaderNodeTexNoise'); s.put(v or s.obj, x.inputs['Vector']); x.inputs['Scale'].default_value = f; x.inputs['Detail'].default_value = d; x.inputs['Roughness'].default_value = r; x.inputs['Distortion'].default_value = dist; return x.outputs['Fac']

    def cells(s, f, feature='F1', v=None): x = s.n('ShaderNodeTexVoronoi', feature=feature); s.put(v or s.obj, x.inputs['Vector']); x.inputs['Scale'].default_value = f; return x

    def scale(s, v, k): x = s.n('ShaderNodeVectorMath', operation='MULTIPLY'); s.put(v, x.inputs[0]); x.inputs[1].default_value = k; return x.outputs[0]

    def attr(s, n): a = s.n('ShaderNodeAttribute', attribute_name=n); x = s.n('ShaderNodeSeparateXYZ'); s.put(a.outputs['Vector'], x.inputs[0]); return a.outputs['Vector'], x.outputs[0], x.outputs[1], x.outputs[2], a.outputs['Fac']

    def sep(s, c): x = s.n('ShaderNodeSeparateColor'); s.put(c, x.inputs[0]); return x.outputs[0]

    def bump(s, h, d, k=1., nrm=None):
        x = s.n('ShaderNodeBump'); s.put(h, x.inputs['Height']); x.inputs['Distance'].default_value = d; s.put(k, x.inputs['Strength']); nrm and s.put(nrm, x.inputs['Normal']); return x.outputs[0]


SCALE, DARK, RUST, ORANGE, OCHRE = (.060, .046, .041), (.094, .040, .022), (.205, .071, .030), (.305, .106, .039), (.290, .145, .068)


def iron(s, M, ter, blood, cav, wide, rnd, k=1.):
    """rust in layers: black mill scale, dark old rust, fresh orange, ochre dust; flakes, pits and runs"""
    wv = s.n('ShaderNodeVectorMath', operation='ADD'); nn = s.n('ShaderNodeTexNoise'); s.put(s.obj, nn.inputs['Vector']); nn.inputs['Scale'].default_value = 22 * k; nn.inputs['Detail'].default_value = 3; s.put(s.scale(nn.outputs['Color'], (.030 / k,) * 3), wv.inputs[0]); s.put(s.obj, wv.inputs[1]); wv = wv.outputs[0]
    big, mid, fine = s.noise(4.2 * k, 7, .62, wv), s.noise(15 * k, 6, .66, wv), s.noise(95 * k, 5, .66); fl = s.cells(34 * k, 'F1', wv); fr = s.sep(fl.outputs['Color']); fe = s.cells(34 * k, 'DISTANCE_TO_EDGE', wv).outputs['Distance']; fl2 = s.cells(88 * k, 'F1', wv); f2 = s.sep(fl2.outputs['Color']); pit = s.cells(150 * k); pr = s.sep(pit.outputs['Color']); run_ = s.noise(1., 4, .6, s.scale(s.obj, (34 * k, 34 * k, 2.3)))
    old = s.ramp(s.add(big, s.mul(rnd, .30), -.075, s.mul(mid, .30), s.mul(ter, -.10), s.mul(cav, .05), s.mul(fine, .10)), .775, .880)                                       # where the black scale still holds (the dark patches he has in the game)
    c = s.mix(s.ramp(s.add(mid, s.mul(fr, .22), s.mul(M, .12)), .54, .84), RUST, ORANGE); c = s.mix(s.ramp(s.add(s.mul(ter, .55), s.mul(mid, .9), s.mul(f2, .16)), .92, .74), c, DARK); c = s.mix(s.mul(s.ramp(s.add(s.noise(27 * k, 6, .7), s.mul(f2, .14)), .66, .80), .34), c, OCHRE); c = s.mix(s.mul(old, .90), c, s.mix(s.ramp(s.add(fine, s.mul(f2, .3)), .55, .80), SCALE, (.085, .040, .026))); reg = s.noise(1.9 * k, 4, .55, None, .6); c = s.mix(1., c, s.mix(s.ramp(s.add(reg, s.mul(rnd, .10)), .42, .62), (.62, .60, .62), (1.38, 1.32, 1.26)), 'MULTIPLY'); flake = s.mul(s.ramp(s.add(fr, s.mul(M, .35)), .60, .66), s.op('SUBTRACT', 1., s.mul(old, .6)))
    c = s.mix(1., c, s.mix(fr, (.80, .78, .77), (1.18, 1.16, 1.14)), 'MULTIPLY'); c = s.mix(1., c, s.mix(s.op('FRACT', s.mul(rnd, 7.3)), (.74, .70, .68), (1.22, 1.20, 1.17)), 'MULTIPLY'); c = s.mix(s.mul(s.ramp(fe, .045, .0), s.ramp(mid, .54, .68, 0., .24)), c, (.022, .010, .007)); ph = s.mul(s.ramp(pit.outputs['Distance'], .36, .16), s.ramp(pr, .76, .82)); c = s.mix(s.mul(ph, .45), c, (.016, .008, .006)); c = s.mix(s.mul(s.ramp(run_, .54, .70), .55), c, (.040, .017, .010)); c = s.mix(s.ramp(cav, -.25, -.90, 0., .42), c, (.300, .088, .026)); c = s.mix(s.ramp(cav, .10, .9, 0., .80), c, (.018, .009, .007)); c = s.mix(s.ramp(wide, .2, 1., 0., .55), c, (.020, .010, .008)); bl = s.mul(s.ramp(s.add(blood, s.mul(mid, .5)), .55, .82), .90); c = s.mix(bl, c, (.040, .0035, .0028))
    h = s.add(s.mul(fr, .55), s.mul(flake, .9), s.mul(f2, .30), s.mul(fine, .9), s.mul(mid, 1.1), s.mul(ph, -.9), s.mul(s.ramp(fe, .05, .0), -.22)); ro = s.add(s.mul(old, -.22), .86, s.mul(fine, .10), s.mul(bl, -.42)); return c, h, ro, s.mul(old, s.op('SUBTRACT', 1., bl), .55)


def flesh(s, fib, cord, gum, cav, k=1.):
    """dead muscle: fibres, pale tendon, black clots, wet"""
    f1, f2 = s.noise(1., 4, .6, s.scale(fib, (150 * k, 150 * k, 30 * k))), s.noise(1., 3, .6, s.scale(fib, (420 * k, 420 * k, 60 * k))); mid = s.noise(13 * k, 5, .62); big = s.noise(5 * k, 3); c = s.mix(s.ramp(mid, .38, .66), (.045, .0035, .0045), (.190, .013, .010)); c = s.mix(s.mul(s.ramp(s.add(s.mul(cord, .55), s.mul(f1, .8)), .78, 1.02), .50), c, (.34, .135, .090)); c = s.mix(s.ramp(s.add(big, s.mul(cord, -.25)), .46, .62, 0., .78), c, (.016, .0032, .0045)); c = s.mix(s.ramp(s.noise(31 * k, 4, .7), .62, .74, 0., .6), c, (.30, .115, .020)); c = s.mix(s.ramp(cav, .05, .8, 0., .85), c, (.010, .0015, .002)); c = s.mix(1., c, s.mix(f2, (.62, .60, .60), (1.35, 1.3, 1.3)), 'MULTIPLY'); g = s.mix(s.ramp(s.noise(34 * k, 4), .40, .66), (.040, .0038, .0055), (.120, .011, .012)); c = s.mix(gum, c, g); return c, s.add(s.mul(f1, 1.5), s.mul(f2, .6), s.mul(mid, .6)), s.add(.36, s.mul(mid, .36))


def bones(s, cav, k=1.):
    a = s.noise(1., 5, .65, s.scale(s.obj, (60 * k, 60 * k, 16 * k))); b = s.noise(20 * k, 5, .66); c = s.mix(s.ramp(b, .36, .64), (.150, .082, .044), (.430, .315, .185)); c = s.mix(s.ramp(a, .50, .68, 0., .70), c, (.050, .025, .014)); c = s.mix(s.ramp(s.noise(9 * k, 4), .50, .66, 0., .75), c, (.150, .020, .012)); c = s.mix(s.ramp(cav, .05, .8, 0., .8), c, (.03, .012, .008)); return c, s.add(s.mul(a, 1.2), s.mul(b, .8)), s.add(.48, s.mul(b, .25))


def skull(s, cav, wide, gum):
    """the bare skull: old bone, stained by the rust that has run over it, duller and darker than the teeth so that the two never run together; almost black in the hollows"""
    a = s.noise(1., 5, .65, s.scale(s.obj, (150, 150, 40))); b = s.noise(26, 5, .64); big = s.noise(6.5, 5, .6); run = s.noise(1., 4, .6, s.scale(s.obj, (46, 46, 5))); c = s.mix(s.ramp(b, .34, .68), (.135, .082, .040), (.300, .208, .108)); c = s.mix(s.ramp(big, .44, .62, 0., .85), c, (.130, .050, .018)); c = s.mix(s.ramp(run, .49, .64, 0., .82), c, (.078, .027, .011)); c = s.mix(s.ramp(a, .52, .70, 0., .60), c, (.060, .036, .022)); c = s.mix(s.ramp(s.noise(9, 4), .53, .66, 0., .85), c, (.085, .009, .007)); cr = s.ramp(s.op('ABSOLUTE', s.op('SUBTRACT', s.noise(21, 4, .58, None, .9), .5)), .012, .002); c = s.mix(s.mul(cr, .9), c, (.022, .009, .006)); c = s.mix(s.ramp(wide, .0, .9, 0., .80), c, (.045, .014, .010)); c = s.mix(s.ramp(cav, .05, .8, 0., .9), c, (.018, .008, .006)); c = s.mix(s.ramp(cav, -.30, -.95, 0., .45), c, (.380, .285, .165)); return c, s.add(s.mul(a, 1.1), s.mul(b, .7), s.mul(cr, -1.3)), s.add(.55, s.mul(b, .2))


def dried(s, fib, cord, cav):
    """the torn tissue round the eye: dead and dried, leather and crust, hardly any red left, the colour of the rust and bone it has grown onto"""
    a = s.noise(1., 4, .6, s.scale(fib, (210, 210, 40))); b = s.noise(40, 5, .66); c = s.mix(s.ramp(b, .36, .66), (.030, .016, .011), (.118, .062, .034)); c = s.mix(s.ramp(s.add(s.mul(cord, .5), s.mul(a, .8)), .74, 1.0, 0., .55), c, (.230, .155, .088)); c = s.mix(s.ramp(s.noise(17, 4), .52, .68, 0., .75), c, (.060, .0085, .0065)); return s.mix(s.ramp(cav, .05, .8, 0., .9), c, (.006, .003, .0025))


def hide(name, k):
    s = Net(name); _, fl, bo, gum, _ = s.attr('mat'); _, M, ter, blood, _ = s.attr('a1'); _, cav, wide, rnd, _ = s.attr('a2'); fib, *_ = s.attr('fib'); cord = s.attr('cord')[4]; ci, hi, ri, me = iron(s, M, ter, blood, cav, wide, rnd, k); cf, hf, rf = flesh(s, fib, cord, gum, cav, k); cb, hb, rb = bones(s, cav, k); cb, hb, rb = skull(s, cav, wide, gum) if 'Head' in name else (cb, hb, rb); cb = s.mix(s.ramp(s.add(s.noise(38, 5, .65), s.mul(s.noise(150, 3), .3)), .60, .74, .0, .88), s.mix(1., cb, (1.05, .93, .74), 'MULTIPLY'), (.110, .012, .009)) if 'Stump' in name else cb; cf = s.mix(s.mul(s.attr('dry')[4], .96), cf, dried(s, fib, cord, cav)) if 'Head' in name else cf; rag = s.mul(s.op('SUBTRACT', s.noise(60 * k, 4), .5), .5); wf, wb = s.ramp(s.add(fl, rag), .42, .58), s.ramp(s.add(bo, rag), .42, .58); num = lambda a, b, f: s.add(s.mul(a, s.op('SUBTRACT', 1., f)), s.mul(b, f)); c = s.mix(wb, s.mix(wf, ci, cf), cb); h = num(num(hi, hf, wf), hb, wb); r = num(num(ri, rf, wf), rb, wb); c = s.mix(s.mul(s.attr('dark')[4], .95), c, (.004, .002, .002)); s.put(c, s.b.inputs['Base Color']); s.put(r, s.b.inputs['Roughness']); s.put(s.mul(me, s.op('SUBTRACT', 1., wf), s.op('SUBTRACT', 1., wb)), s.b.inputs['Metallic']); s.put(s.bump(h, .0042 / k, .85), s.b.inputs['Normal']); dry = s.op('SUBTRACT', 1., s.attr('dark')[4]); s.put(s.mul(wf, .08, dry), s.b.inputs['Coat Weight']); s.b.inputs['Coat Roughness'].default_value = .34; s.put(s.mul(.35, dry), s.b.inputs['Specular IOR Level']); return s.m


def tooth():
    """old ivory: brown and split at the root, cracks filled with dirt along the length, dried blood, the tips worn paler; every tooth its own tone"""
    s = Net('Teeth'); t, tone = s.attr('t')[4], s.attr('tone')[4]; lon = s.noise(1., 5, .6, s.scale(s.obj, (120, 120, 18))); b = s.noise(34, 5, .65); big = s.noise(11, 4, .6); c = s.mix(s.ramp(s.add(t, s.mul(b, .35)), .22, .80), (.175, .082, .022), (.52, .325, .095)); c = s.mix(s.ramp(tone, .45, -.1, 0., .72), c, (.090, .042, .018)); c = s.mix(s.ramp(tone, .75, 1.15, 0., .40), c, (.56, .44, .22)); c = s.mix(s.ramp(lon, .54, .72, 0., .50), c, (.075, .036, .014)); c = s.mix(s.ramp(s.add(t, s.mul(b, .34), s.mul(big, .25)), .66, .24, 0., .94), c, (.046, .013, .008)); c = s.mix(s.ramp(s.noise(22, 4), .57, .72, 0., .78), c, (.11, .012, .009)); cr = s.ramp(s.op('ABSOLUTE', s.op('SUBTRACT', s.noise(1., 4, .6, s.scale(s.obj, (52, 52, 7)), .5), .5)), .016, .003); cr = s.mul(cr, s.ramp(big, .42, .55)); c = s.mix(s.mul(cr, .66), c, (.030, .014, .008)); s.put(c, s.b.inputs['Base Color']); s.put(s.add(.38, s.mul(b, .28)), s.b.inputs['Roughness']); s.put(s.bump(s.add(s.mul(lon, 1.), s.mul(b, .5), s.mul(cr, -1.2)), .0024, .8), s.b.inputs['Normal']); s.b.inputs['Coat Weight'].default_value = .10; s.b.inputs['Coat Roughness'].default_value = .25; return s.m


def rodm():
    s = Net('Rods'); z = s.n('ShaderNodeValue'); z.outputs[0].default_value = .5; z = z.outputs[0]; t = s.attr('t')[4]; c, h, r, me = iron(s, .7, .3, s.ramp(t, .07, .0, 0., .9), 0., 0., .2, 1.6); s.put(c, s.b.inputs['Base Color']); s.put(r, s.b.inputs['Roughness']); s.put(me, s.b.inputs['Metallic']); s.put(s.bump(h, .0030, .9), s.b.inputs['Normal']); s.b.inputs['Specular IOR Level'].default_value = .35; return s.m


def straps():
    s = Net('Sinew'); a = s.noise(1., 4, .6, s.scale(s.obj, (160, 160, 60))); c = s.mix(s.ramp(a, .40, .64), (.085, .008, .008), (.36, .130, .095)); s.put(c, s.b.inputs['Base Color']); s.b.inputs['Roughness'].default_value = .32; s.b.inputs['Coat Weight'].default_value = .4; s.put(s.bump(a, .002, .6), s.b.inputs['Normal']); return s.m


def eye(kind='clouded'):
    """an eye that has gone bad in its socket.  clouded: no coloured disc; a milky film with a ragged black tear for a pupil, running out into brown, bloodshot white.  ember: black and wet all over, with one dull, glowing crack.  Only as much light of its own as he needs to be seen looking in the dark"""
    s = Net('Eyes_' + kind); v, ex, ey, _, _ = s.attr('pol'); ang = s.attr('ang')[4]; n1, n2, n3 = (s.op('SUBTRACT', s.noise(f, d, .62), .5) for f, d in ((70, 4), (150, 3), (28, 3))); sl = .42 if kind == 'clouded' else -.34; ca, sa = float(np.cos(sl)), float(np.sin(sl)); t = s.add(s.mul(ex, ca), s.mul(ey, sa), .02); w = s.add(s.mul(ex, -sa), s.mul(ey, ca), -.01); w = s.add(w, s.mul(n1, .10), s.mul(n3, .16)); long_ = .30 if kind == 'clouded' else .74; wide_ = .085 if kind == 'clouded' else .050
    e2 = lambda a, b, j: s.add(s.op('SQRT', s.add(s.op('POWER', s.op('ABSOLUTE', s.op('DIVIDE', w, a)), 2.), s.op('POWER', s.op('ABSOLUTE', s.op('DIVIDE', t, b)), 2.))), s.mul(n2, j)); pu = e2(wide_, long_, 1.1) if kind != 'clouded' else s.add(e2(.165, .215, 1.7), s.mul(n3, 1.5))
    web = s.ramp(s.op('ABSOLUTE', s.op('SUBTRACT', s.noise(44, 5, .62, None, 1.4), .5)), .045, .004); ball = s.mix(s.ramp(s.noise(34, 5, .65), .34, .68), (.120, .070, .036), (.048, .020, .014)); ball = s.mix(s.mul(web, .80), ball, (.075, .0050, .0045)); ball = s.mix(s.ramp(ang, .55, 1.05), ball, (.022, .0050, .0045))
    if kind == 'clouded': film = s.mix(s.ramp(s.noise(95, 5, .7), .36, .66), (.420, .355, .215), (.150, .105, .058)); q = s.add(e2(.52, .80, 1.3), s.mul(n3, 1.1)); c = s.mix(s.ramp(q, 1.45, .35), ball, film); c = s.mix(s.ramp(pu, 1.25, .75), c, (.0016, .0012, .0012)); em = s.mix(s.ramp(pu, .8, 1.3), (0., 0., 0.), s.mix(s.ramp(q, 1.30, .45), (0., 0., 0.), (.30, .215, .110))); st = .16
    else: ball = s.mix(.90, ball, (.0045, .0028, .0030)); g = s.ramp(pu, 1.15, .25); em = s.mix(g, (0., 0., 0.), s.mix(s.ramp(pu, .70, .1), (.110, .010, .004), (.42, .085, .018))); c = s.mix(g, ball, (.16, .024, .008)); st = .34
    s.put(c, s.b.inputs['Base Color']); s.put(em, s.b.inputs['Emission Color']); s.b.inputs['Emission Strength'].default_value = float(os.environ.get('EYE', st)); s.b.inputs['Roughness'].default_value = .30; s.b.inputs['Specular IOR Level'].default_value = .30; s.put(s.bump(s.add(n1, s.mul(n2, .5)), .0016, .6), s.b.inputs['Normal']); return s.m


PARTS = dict(skin_body=('Body', lambda: hide('Hide', 1.)), skin_stump=('Stump', lambda: hide('HideStump', 1.9)), rods=('Rods', rodm), sinew=('Sinews', straps), claws=('Claws', lambda: hide('HideClaws', 1.5)))
HEADS = dict(skin_head=('Head', lambda: hide('HideHead', 1.55)), teeth=('Teeth', tooth), eyes=('Eyes', lambda: None), hrods=('HeadRods', rodm))


def build(names):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
    L = [(f, n, mk()) for f, (n, mk) in PARTS.items()]; H = [(f, n, mk()) for f, (n, mk) in HEADS.items()]; L = [] if 'heads' in sys.argv else [('skin_arm', 'Arm', hide('Hide', 1.)), ('skin_stump', 'Stump', hide('HideStump', 1.9))] if 'arm' in sys.argv else L; L += [(f'{f}_{k}', f'{n}_{k}', m or eye(dict(B='ember').get(k, 'clouded'))) for k in names if k for f, n, m in H]
    for f, n, m in L:
        z = np.load(f'{W}{f}.npz'); o = mesh('AstraFeral_' + n, z['V'], z['Q']); me = o.data
        for k in z.files:
            if k in ('V', 'Q') or len(z[k]) != len(z['V']) or k == 'mat' and z[k].ndim == 1: continue
            v = z[k].astype(np.float32); a = me.attributes.new(k, 'FLOAT_VECTOR' if v.ndim == 2 else 'FLOAT', 'POINT'); a.data.foreach_set('vector' if v.ndim == 2 else 'value', v.ravel())
        me.materials.append(m)
    bpy.context.preferences.filepaths.save_version = 0; out = W + os.environ.get('BLEND', 'astra_r08_feral_r5') + '.blend'; os.path.exists(out) and os.remove(out); bpy.ops.wm.save_as_mainfile(filepath=out, compress=False); assert os.path.getmtime(out) >= t0, 'not saved'; print('built', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'faces', round(time.time() - t0, 1))


if __name__ == '__main__': build(sys.argv[1].split(','))

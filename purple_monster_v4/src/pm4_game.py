"""Purple Monster V4, step 3: the files to use.

    python pm4_game.py hd        -> model/purple_monster_v4_highdetail.blend (the sculpt with colours, material and joint markers)
    python pm4_game.py mesh      -> model/work/game_mesh.blend
    python pm4_game.py uv PART   -> model/work/uv_PART.npz (texture layout, pm4_uv)
    python pm4_game.py bake PART -> textures/PurpleMonsterV4_PART_{Color,Normal,Roughness}.png
    python pm4_game.py build     -> model/purple_monster_v4_game.blend, export/PurpleMonsterV4.fbx

The game model is the sculpt reduced and cut into six MeshParts that share their border vertices, with the sculpt's colour and relief
baked into 1024 px maps. Studs (1 stud = 0.28 m), under 20,000 triangles per MeshPart, one material and one UV set each, facing -Y in
Blender. No skeleton yet: this is the unrigged model, cut where a rig needs it (neck, shoulders, hips).
"""
import json, math, os, sys, time
import numpy as np, scipy.spatial  # noqa
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pm4_shape as S
import pm4_view as V

ROOT = os.path.join(HERE, '..')
WORK = os.path.join(ROOT, 'model', 'work'); TEX = os.path.join(ROOT, 'textures')
SCULPT = os.path.join(WORK, 'skin.npz')
STUD, RES = .28, 1024
PARTS = ['Head', 'Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg']; NP = len(PARTS)
BUDGET = dict(Head=19600, Torso=19400, LeftArm=18500, RightArm=18500, LeftLeg=18500, RightLeg=18500)
PRE = 340000; HD_TRIS = 1_700_000


def nearest_bone(P):
    """name of the bone each point belongs to (distance measured in limb thicknesses)"""
    size = dict(trunk=.24, head=.17, upperarm=.11, forearm=.10, hand=.08, thigh=.14, shin=.10, foot=.10); best = np.full(len(P), 9.); out = np.zeros(len(P), int); names = []
    for i, (k, q) in enumerate(S.bones().items()):
        names.append(k)
        for a, b in zip(q[:-1], q[1:]):
            ab = b - a; w = P - a; t = np.clip(w @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(w - t[:, None] * ab, axis=1) / size[k.split('_')[0]]; m = d < best; best[m] = d[m]; out[m] = i
    return np.array([n.split('_')[0] for n in names])[out]


def headless():
    """the body without its head: what stands well clear of it below the skull is jaw"""
    global _B
    if _B is None: keep, S.head = S.head, lambda c: None; _B = S.body(); S.head = keep
    return _B


_B = None


def part_of(P):
    """MeshPart index of points; the borders are clean planes across the joints, so that both sides bend alike"""
    x, y, z = P.T; ax = np.abs(x); out = np.ones(len(P), int); k = nearest_bone(P); q = S.HL(P)
    head = ((P - (0, -.040, 2.010)) @ (0, -.62, .78) > 0) & (ax < .285) & (q[:, 2] > -.10); near = np.flatnonzero((q[:, 1] < .060) & (q[:, 2] > -.50) & (q[:, 2] <= -.02) & (ax < .275)); jaw = np.zeros(len(P), bool); jaw[near] = headless().at(P[near].astype(np.float32)) > .026; out[head | jaw] = 0
    arm = (np.c_[ax, y, z] - (np.array(S.J['shoulder']) + (-.075, 0, .02))) @ (.86, 0, -.51) > 0
    arm = np.where(z < 1.70, np.isin(k, ['upperarm', 'forearm', 'hand']), arm) & (z > .40) & (z < 2.2) & (out == 1); out[arm] = np.where(x > 0, 2, 3)[arm]
    leg = ((np.c_[ax, y, z] - (np.array(S.J['hip']) + (-.02, 0, -.035))) @ (.42, 0, -.907) > 0) & (z < 1.36) & (out == 1); out[leg] = np.where(x > 0, 4, 5)[leg]
    return out


def tris(me):
    me.calc_loop_triangles()
    f = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f)
    v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v)
    return v.reshape(-1, 3).astype(float), f.reshape(-1, 3)


def largest(v, f):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), directed=False)
    cnt = np.bincount(lab); keep = lab == cnt.argmax(); new = np.cumsum(keep) - 1
    f = new[f[keep[f[:, 0]]]]
    return v[keep], f, int((cnt > 3).sum()), float(keep.mean())


def activate(ob):
    for o in bpy.data.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob


def modifier(ob, kind, **kw):
    m = ob.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(m, k, v)
    activate(ob); bpy.ops.object.modifier_apply(modifier=m.name)


def clean_labels(f, lab):
    """even borders: a triangle follows its neighbours, and islands of one part inside another join their surroundings"""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); t = np.tile(np.arange(len(f)), 3)
    o = np.lexsort((e[:, 1], e[:, 0])); e, t = e[o], t[o]
    same = (e[1:] == e[:-1]).all(1); pr = np.c_[t[:-1][same], t[1:][same]]
    for _ in range(12):
        votes = np.zeros((len(f), NP)); np.add.at(votes, (pr[:, 0], lab[pr[:, 1]]), 1); np.add.at(votes, (pr[:, 1], lab[pr[:, 0]]), 1)
        best = votes.argmax(1); ch = (votes.max(1) >= 2) & (best != lab); lab = np.where(ch, best, lab)
        if not ch.any(): break
    for _ in range(4):
        s = pr[lab[pr[:, 0]] == lab[pr[:, 1]]]
        _, cc = connected_components(coo_matrix((np.ones(len(s)), (s[:, 0], s[:, 1])), (len(f), len(f))), directed=False)
        size = np.bincount(cc); first = np.unique(cc, return_index=True)[1]; cl = lab[first]
        main = np.zeros(len(size), bool)
        for p in range(NP): main[np.where(cl == p, size, 0).argmax()] = True
        b = pr[lab[pr[:, 0]] != lab[pr[:, 1]]]
        votes = np.zeros((len(size), NP)); np.add.at(votes, (cc[b[:, 0]], lab[b[:, 1]]), 1); np.add.at(votes, (cc[b[:, 1]], lab[b[:, 0]]), 1)
        new = np.where(main | (votes.sum(1) == 0), cl, votes.argmax(1))
        if (new == cl).all(): break
        lab = new[cc]
    return lab


def hd():
    d = np.load(SCULPT); V.scene(); ob = V.mesh_from(d['v'], d['f'], 'PurpleMonsterV4_HD')
    modifier(ob, 'DECIMATE', decimate_type='COLLAPSE', ratio=HD_TRIS / len(d['f']), use_collapse_triangulate=True)      # GitHub's file limit; colours come from the full sculpt
    w, f = tris(ob.data); i = scipy.spatial.cKDTree(d['v']).query(w, workers=4)[1]; V.hide(ob, *[d[k][i] for k in ('c', 'r', 'micro', 'eye')], 'BYTE_COLOR')
    g = bpy.data.collections.new('Joints (guide for the rig)'); bpy.context.scene.collection.children.link(g)
    for k, p in S.J.items():
        for s, suf in ((1, '_L'), (-1, '_R')) if p[0] else ((1, ''),):
            e = bpy.data.objects.new('joint_' + k + suf, None); e.empty_display_size = .05; e.location = (p[0] * s, p[1], p[2]); g.objects.link(e)
    V.world((.006, .006, .007)); V.studio('q34'); V.camera('q34', 1400); bpy.ops.outliner.orphans_purge(do_recursive=True)
    p = os.path.abspath(os.path.join(ROOT, 'model', 'purple_monster_v4_highdetail.blend')); bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
    if os.path.exists(p + '1'): os.remove(p + '1')
    print('saved', round(os.path.getsize(p) / 1e6, 1), 'MB,', len(f), 'triangles')


def mesh():
    t0 = time.time()
    d = np.load(SCULPT); v, f = d['v'], d['f']; V.scene()
    # first the whole at once, then every part to its own budget with the vertices of its borders held in place
    ob = V.mesh_from(v, f, 'low'); modifier(ob, 'DECIMATE', decimate_type='COLLAPSE', ratio=PRE / len(f), use_collapse_triangulate=True)
    v, f = tris(ob.data); bpy.data.objects.remove(ob)
    lab = clean_labels(f, part_of(v[f].mean(1)))
    print(f'reduced to {len(f)}:', dict(zip(PARTS, np.bincount(lab, minlength=NP))), f'{time.time() - t0:.0f} s', flush=True)
    own = np.zeros((len(v), NP), bool)
    for p in range(NP): own[f[lab == p].ravel(), p] = True
    border = own.sum(1) > 1; held = {tuple(x) for x in v[border].astype(np.float32)}
    VS, FS, LS, n = [], [], [], 0
    for p, name in enumerate(PARTS):
        fp = f[lab == p]; use = np.unique(fp); new = np.full(len(v), -1); new[use] = np.arange(len(use))
        ob = V.mesh_from(v[use], new[fp], 'low'); g = ob.vertex_groups.new(name='free')
        g.add([int(i) for i in np.flatnonzero(~border[use])], 1.0, 'REPLACE')
        if len(fp) > BUDGET[name]:
            modifier(ob, 'DECIMATE', decimate_type='COLLAPSE', ratio=BUDGET[name] / len(fp), vertex_group='free', vertex_group_factor=1000.0,
                     use_collapse_triangulate=True)
        a, t = tris(ob.data); bpy.data.objects.remove(ob)
        kept = sum(tuple(x) in held for x in a.astype(np.float32)); print(f'  {name}: {len(fp)} -> {len(t)} triangles, border vertices {kept} of {int(border[use].sum())}', flush=True)
        VS.append(a); FS.append(t + n); LS.append(np.full(len(t), p)); n += len(a)
    v = np.concatenate(VS); f = np.concatenate(FS); lab = np.concatenate(LS)
    _, i, inv = np.unique(v.astype(np.float32), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v = v[i]; f = inv[f]
    if (np.bincount(lab) >= 20000).any(): raise SystemExit('a part is over 20,000 triangles')
    print(f'joined: {len(v)} vertices, {len(f)} triangles', flush=True)
    whole = V.mesh_from(v, f, 'whole'); me = whole.data
    vn = np.zeros(len(v) * 3, np.float32); me.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3)
    for p, name in enumerate(PARTS):
        fp = f[lab == p]; use = np.unique(fp); new = np.full(len(v), -1); new[use] = np.arange(len(use))
        o = V.mesh_from(v[use], new[fp], f'PurpleMonsterV4_{name}')
        o.data.normals_split_custom_set_from_vertices([tuple(map(float, x)) for x in vn[use]])   # no seam in the shading
        o.data.uv_layers.new(name='UVMap')
    bpy.data.objects.remove(whole); bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend')), compress=True)


def uv(name):
    import pm4_uv
    t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend')))
    o = bpy.data.objects[f'PurpleMonsterV4_{name}']; rep = pm4_uv.layout(o)
    u = np.zeros(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u)
    np.savez(os.path.join(WORK, f'uv_{name}.npz'), uv=u, report=json.dumps(rep)); print(name, rep, f'{time.time() - t0:.0f} s', flush=True)


def load_uv(name):
    d = np.load(os.path.join(WORK, f'uv_{name}.npz')); o = bpy.data.objects[f'PurpleMonsterV4_{name}']
    o.data.uv_layers[0].data.foreach_set('uv', d['uv']); o.data.update(); return json.loads(str(d['report']))


def bake(name):
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend')))
    load_uv(name)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False
    low = bpy.data.objects[f'PurpleMonsterV4_{name}']
    for o in list(bpy.data.objects):
        if o is not low: bpy.data.objects.remove(o)
    d = np.load(SCULPT)
    lv = np.zeros(len(low.data.vertices) * 3, np.float32); low.data.vertices.foreach_get('co', lv); lv = lv.reshape(-1, 3)
    lo, hi = lv.min(0) - .04, lv.max(0) + .04
    m = ((d['v'] > lo) & (d['v'] < hi)).all(1); f = d['f']; f = f[m[f].all(1)]
    new = np.cumsum(m) - 1
    hd = V.mesh_from(d['v'][m], new[f], 'hd')
    V.hide(hd, d['c'][m], d['r'][m], d['micro'][m], d['eye'][m])
    im = {}
    lm = bpy.data.materials.new('bake'); lm.use_nodes = True; low.data.materials.clear(); low.data.materials.append(lm)
    for k in ('Color', 'Normal', 'Roughness'):
        sc.cycles.samples = 3 if k != 'Roughness' else 1
        g = bpy.data.images.new(k, RES * 2, RES * 2, float_buffer=True, is_data=(k != 'Color'))
        n = lm.node_tree.nodes.new('ShaderNodeTexImage'); n.image = g; lm.node_tree.nodes.active = n
        for o in bpy.data.objects: o.select_set(False)
        hd.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
        kw = dict(use_selected_to_active=True, cage_extrusion=.006, max_ray_distance=.020, margin=0, use_clear=True)
        if k == 'Color': bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, **kw)
        elif k == 'Normal': bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', **kw)
        else: bpy.ops.object.bake(type='ROUGHNESS', **kw)
        a = np.zeros(4 * (RES * 2) ** 2, np.float32); g.pixels.foreach_get(a); im[k] = a.reshape(RES * 2, RES * 2, 4)[::-1]
    from PIL import Image
    # texels that lie wholly inside a chart and whose ray met the sculpt; everything else is filled from the nearest of them
    from PIL import ImageDraw
    N4 = RES * 4; u = np.zeros(len(low.data.loops) * 2, np.float32); low.data.uv_layers[0].data.foreach_get('uv', u)
    g = Image.new('1', (N4, N4)); dr = ImageDraw.Draw(g); u = u.reshape(-1, 3, 2) * N4; u[..., 1] = N4 - u[..., 1]
    for t in u: dr.polygon([(float(a) - .5, float(b) - .5) for a, b in t], fill=1)
    ok = np.asarray(g).reshape(RES * 2, 2, RES * 2, 2).all((1, 3))
    miss = ok & (im['Color'][..., :3].sum(-1) <= 0); ok &= ~miss
    print(f'  {name}: {miss.sum() / max(1, ok.sum()):.3%} of the rays missed the sculpt')
    print(f'  {name}: {ok.mean():.0%} of the map used, {time.time() - t0:.0f} s', flush=True)
    ij = distance_transform_edt(~ok, return_distances=False, return_indices=True)
    os.makedirs(TEX, exist_ok=True)
    for k, a in im.items():
        a = a[..., :3][ij[0], ij[1]]
        a = a.reshape(RES, 2, RES, 2, 3).mean((1, 3))
        if k == 'Color':
            a = np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, None) ** (1 / 2.4) - .055)
        if k == 'Normal':
            q = a * 2 - 1; q /= np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9; a = q / 2 + .5
        u8 = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
        (Image.fromarray(u8[..., 0], 'L') if k == 'Roughness' else Image.fromarray(u8, 'RGB')).save(
            os.path.join(TEX, f'PurpleMonsterV4_{name}_{k}.png'), optimize=True)


def build():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend')))
    sc = bpy.context.scene; sc.unit_settings.system = 'NONE'
    rep = {}; obs = []
    for name in PARTS:
        o = bpy.data.objects[f'PurpleMonsterV4_{name}']; obs.append(o)
        lay = load_uv(name); me = o.data
        vn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', vn)
        co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); me.vertices.foreach_set('co', co / STUD)
        me.normals_split_custom_set([tuple(map(float, x)) for x in vn.reshape(-1, 3)]); me.update()
        m = bpy.data.materials.new(f'PurpleMonsterV4_{name}'); m.use_nodes = True
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 0
        b.inputs['Specular IOR Level'].default_value = .40
        for i, (k, inp) in enumerate((('Color', 'Base Color'), ('Roughness', 'Roughness'), ('Normal', None))):
            t = nt.nodes.new('ShaderNodeTexImage'); t.location = (-700, 300 - 300 * i)
            t.image = bpy.data.images.load(os.path.abspath(os.path.join(TEX, f'PurpleMonsterV4_{name}_{k}.png')))
            if k != 'Color': t.image.colorspace_settings.name = 'Non-Color'
            if inp: nt.links.new(t.outputs['Color'], b.inputs[inp])
            else:
                nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-350, -300)
                nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
        me.materials.clear(); me.materials.append(m)
        rep[name] = dict(vertices=len(me.vertices), triangles=len(me.polygons), uv_sets=len(me.uv_layers), **lay)
    game = os.path.abspath(os.path.join(ROOT, 'model', 'purple_monster_v4_game.blend'))
    bpy.ops.wm.save_as_mainfile(filepath=game, compress=True)
    for im in bpy.data.images: im.filepath = bpy.path.relpath(bpy.path.abspath(im.filepath))
    bpy.ops.wm.save_as_mainfile(filepath=game, compress=True)
    if os.path.exists(game + '1'): os.remove(game + '1')
    os.makedirs(os.path.join(ROOT, 'export'), exist_ok=True)
    for o in bpy.data.objects: o.select_set(o in obs)
    bpy.context.view_layer.objects.active = obs[0]
    fbx = os.path.abspath(os.path.join(ROOT, 'export', 'PurpleMonsterV4.fbx'))
    bpy.ops.export_scene.fbx(filepath=fbx, check_existing=False, use_selection=True, object_types={'MESH'}, global_scale=1.0,
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_space_transform=True,
                             bake_space_transform=False, use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=True,
                             use_triangles=True, use_custom_props=False, axis_forward='Z', axis_up='Y', bake_anim=False,
                             path_mode='COPY', embed_textures=True, colors_type='NONE')
    json.dump(dict(parts=rep, triangles=sum(r['triangles'] for r in rep.values()), fbx_bytes=os.path.getsize(fbx)),
              open(os.path.join(ROOT, 'analysis', 'game_mesh.json'), 'w'), indent=1)
    print(json.dumps(rep), os.path.getsize(fbx))


if __name__ == '__main__':
    {'hd': hd, 'mesh': mesh, 'uv': lambda: uv(sys.argv[2]), 'bake': lambda: bake(sys.argv[2]), 'build': build}[sys.argv[1]]()

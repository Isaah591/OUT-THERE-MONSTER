"""Purple Monster V5 R4: the game model, made from the chosen sculpt (r4_join.py) and nothing else.

    python r4_game.py mesh        -> model/work/game_mesh.blend     reduced, cut into seven MeshParts
    python r4_game.py caps        -> model/work/caps.npz            hidden skins that close every part where it was cut (r4_caps.py)
    python r4_game.py uv PART     -> model/work/uv_PART.npz         texture layout
    python r4_game.py bake PART   -> textures/PurpleMonsterV5_PART_{Color,Normal,Roughness,Metalness}.png (2048 px masters in textures/source)
    python r4_game.py build       -> model/purple_monster_v5_r4_game.blend (studs)
    python r4_game.py hd          -> model/purple_monster_v5_r4_highdetail.blend (the sculpt itself, metres)

The sculpt is simplified, never remodelled. Neighbouring MeshParts share the points of their border, with the same normal, so that no seam shows and none can open when a skeleton bends them.
Units and limits are those of ASTRA R08 and Green Stalker V17: 1 stud = 0.28 m, under 20,000 triangles per MeshPart, one 1024 px map set and one material each. In Blender the creature faces -Y with Z up.
"""
import json, os, sys, time
import numpy as np, scipy.spatial  # noqa  (scipy before bpy)
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import bpy
import r4_shape as S
from r4_shape import PARTS, NP, NAME, STUD, WORK, TEX, MASTER, ROOT
import pm5_view as V
RES = 1024; PRE, BODY = 900000, 230000; AO_MIX, AO_FAR = .15, .10          # share and reach of the baked occlusion: as Green Stalker V17
TEETH = dict(Head=3000, Jaw=2700); BUDGET = dict(Head=16300, Jaw=6800, Torso=18300, LeftArm=17500, RightArm=17500, LeftLeg=16800, RightLeg=16800)


def tris(me):
    me.calc_loop_triangles(); f = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float), f.reshape(-1, 3)


def modifier(ob, kind, **kw):
    m = ob.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(m, k, v)
    for o in bpy.data.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=m.name)


def clean_labels(f, lab):
    """even borders: a triangle follows its neighbours, and islands of one part inside another join their surroundings"""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); t = np.tile(np.arange(len(f)), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, t = e[o], t[o]; same = (e[1:] == e[:-1]).all(1); pr = np.c_[t[:-1][same], t[1:][same]]
    for _ in range(14):
        votes = np.zeros((len(f), NP)); np.add.at(votes, (pr[:, 0], lab[pr[:, 1]]), 1); np.add.at(votes, (pr[:, 1], lab[pr[:, 0]]), 1); best = votes.argmax(1); ch = (votes.max(1) >= 2) & (best != lab); lab = np.where(ch, best, lab)
        if not ch.any(): break
    for _ in range(4):
        s = pr[lab[pr[:, 0]] == lab[pr[:, 1]]]; _, cc = connected_components(coo_matrix((np.ones(len(s)), (s[:, 0], s[:, 1])), (len(f), len(f))), directed=False); size = np.bincount(cc); cl = lab[np.unique(cc, return_index=True)[1]]; main = np.zeros(len(size), bool)
        for p in range(NP): main[np.where(cl == p, size, 0).argmax()] = True
        b = pr[lab[pr[:, 0]] != lab[pr[:, 1]]]; votes = np.zeros((len(size), NP)); np.add.at(votes, (cc[b[:, 0]], lab[b[:, 1]]), 1); np.add.at(votes, (cc[b[:, 1]], lab[b[:, 0]]), 1); new = np.where(main | (votes.sum(1) == 0), cl, votes.argmax(1))
        if (new == cl).all(): break
        lab = new[cc]
    return lab


def untie(v, f, lab):
    """tidy cuts. A cut may not touch itself: where it does (one point with four border edges), the triangles round that point all go to the part that holds most of their area. And no patch of one part may lie as an island inside another: it joins the part around it"""
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); t = np.tile(np.arange(len(f)), 3); k = np.sort(e, 1); o = np.lexsort((k[:, 1], k[:, 0])); k, t = k[o], t[o]; same = (k[1:] == k[:-1]).all(1); ed, a, b = k[:-1][same], t[:-1][same], t[1:][same]; area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); lab = lab.copy(); joined = 0
    for turn in range(40):
        cut = lab[a] != lab[b]; tied = set()
        for p in range(NP): m = cut & ((lab[a] == p) | (lab[b] == p)); tied |= set(np.flatnonzero(np.bincount(ed[m].ravel(), minlength=len(v)) > 2).tolist())
        for i in sorted(tied): k = np.flatnonzero((f == i).any(1)); lab[k] = np.bincount(lab[k], weights=area[k], minlength=NP).argmax()
        cut = lab[a] != lab[b]; cc = connected_components(coo_matrix((np.ones((~cut).sum()), (a[~cut], b[~cut])), (len(f), len(f))), directed=False)[1]; size = np.bincount(cc, weights=area); of = lab[np.unique(cc, return_index=True)[1]]; main = {int(np.where(of == p, size, 0).argmax()) for p in range(NP)}; lone = [c for c in np.unique(np.r_[cc[a[cut]], cc[b[cut]]]) if c not in main]; joined += len(lone)
        for c in lone: near = np.r_[lab[b[cut & (cc[a] == c)]], lab[a[cut & (cc[b] == c)]]]; lab[cc == c] = np.bincount(near, minlength=NP).argmax()
        if not tied and not lone: print(f'  cuts tidy after {turn} turns, {joined} islands joined to the part around them', flush=True); return lab
    raise SystemExit('a cut still touches itself')


def mesh():
    t0 = time.time(); d = S.sculpt(); v, f = d['v'], d['f']; pl = S.labels(v); V.scene()
    # the whole evenly, then the body alone (the head keeps its finer surface), then every part to its own budget with the points of its borders held in place
    even = os.path.join(WORK, 'even.npz')          # the first step is the slow one and always the same: kept
    if not os.path.exists(even): ob = V.mesh_from(v, f, 'low'); modifier(ob, 'DECIMATE', decimate_type='COLLAPSE', ratio=PRE / len(f), use_collapse_triangulate=True); w, f = tris(ob.data); np.savez(even, v=w, f=f, content=S.CONTENT); bpy.data.objects.remove(ob)
    q = np.load(even); assert str(q['content']) == S.CONTENT; w, f = q['v'], q['f']; ob = V.mesh_from(w, f, 'low'); tree = scipy.spatial.cKDTree(v); near = pl[tree.query(w, workers=4)[1]]; k = near != 0
    print(f'  evenly to {len(f)}, {time.time() - t0:.0f} s', flush=True); keep = (~k)[f].any(1).sum(); g = ob.vertex_groups.new(name='free'); g.add(np.flatnonzero(k).tolist(), 1.0, 'REPLACE'); modifier(ob, 'DECIMATE', decimate_type='COLLAPSE', ratio=(BODY + keep) / len(f), vertex_group='free', vertex_group_factor=1000.0, use_collapse_triangulate=True); w, f = tris(ob.data); bpy.data.objects.remove(ob)
    c = w[f].mean(1); lab = pl[tree.query(c, workers=4)[1]]; lab[(lab == 0) & S.jaw(c)] = 1; lab = clean_labels(f, lab); lab = untie(w, f, lab); lab, teeth, fang = S.whole_teeth(w, f, lab); v = w; print(f'{len(teeth)} teeth, each whole in one part:', *teeth, sep='\n    ')
    print(f'reduced to {len(f)}:', dict(zip(PARTS, np.bincount(lab, minlength=NP).tolist())), f'{time.time() - t0:.0f} s', flush=True)
    own = np.zeros((len(v), NP), bool)
    for p in range(NP): own[f[lab == p].ravel(), p] = True
    border = own.sum(1) > 1; held = {tuple(x) for x in v[border].astype(np.float32)}; VS, FS, LS, n = [], [], [], 0
    for p, name in enumerate(PARTS):
        for what, sel, goal in (('hide', (lab == p) & ~fang, BUDGET[name]), ('teeth', (lab == p) & fang, TEETH.get(name, 0))):          # the teeth have a share of their own, so that the creases of the hide take nothing away from them
            if not goal: continue
            fp = f[sel]; use = np.unique(fp); new = np.full(len(v), -1); new[use] = np.arange(len(use)); ob = V.mesh_from(v[use], new[fp], 'low'); g = ob.vertex_groups.new(name='free'); g.add([int(i) for i in np.flatnonzero(~border[use])], 1.0, 'REPLACE')
            modifier(ob, 'DECIMATE', decimate_type='COLLAPSE', ratio=goal / len(fp), vertex_group='free', vertex_group_factor=1000.0, use_collapse_triangulate=True)
            a, t = tris(ob.data); bpy.data.objects.remove(ob); kept = sum(tuple(x) in held for x in a.astype(np.float32)); print(f'  {name}, {what}: {len(fp)} -> {len(t)} triangles, border points kept {kept} of {int(border[use].sum())}', flush=True); VS.append(a); FS.append(t + n); LS.append(np.full(len(t), p)); n += len(a)
    v = np.concatenate(VS); f = np.concatenate(FS); lab = np.concatenate(LS); _, i, inv = np.unique(v.astype(np.float32), axis=0, return_index=True, return_inverse=True); v = v[i]; f = inv.ravel()[f]
    if (np.bincount(lab) >= 20000).any(): raise SystemExit('a part is over 20,000 triangles')
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); cnt = np.unique(e, axis=0, return_counts=True)[1]; print(f'joined: {len(v)} points, {len(f)} triangles; edges not shared by exactly two triangles: {(cnt != 2).sum()}; {time.time() - t0:.0f} s', flush=True)
    whole = V.mesh_from(v, f, 'whole'); vn = np.zeros(len(v) * 3, np.float32); whole.data.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3)
    for p, name in enumerate(PARTS):
        fp = f[lab == p]; use = np.unique(fp); new = np.full(len(v), -1); new[use] = np.arange(len(use)); o = V.mesh_from(v[use], new[fp], f'{NAME}_{name}'); o.data.normals_split_custom_set_from_vertices([tuple(map(float, x)) for x in vn[use]]); o.data.uv_layers.new(name='UVMap')
    bpy.data.objects.remove(whole); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend')), compress=True)


def points(o):
    v = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); f = np.zeros(len(o.data.polygons) * 3, np.int32); o.data.polygons.foreach_get('vertices', f); return v.reshape(-1, 3), f.reshape(-1, 3)


def caps(names=PARTS, to='caps'):
    """close every part inside the body (needs no texture: the caps are never seen)"""
    import r4_caps
    t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend'))); Q = {n: points(bpy.data.objects[f'{NAME}_{n}']) for n in PARTS}; W = np.concatenate([Q[n][0] for n in PARTS]); at = np.cumsum([0] + [len(Q[n][0]) for n in PARTS]); G = np.concatenate([Q[n][1] + a for n, a in zip(PARTS, at)]); w, inv = np.unique(W, axis=0, return_inverse=True); G = inv.ravel()[G]
    d = S.sculpt(); body = (scipy.spatial.cKDTree(d['v']), d['v'], d['n']); out = {}; rep = {}
    for name in names:
        v, f = Q[name]; v = v.astype(float); B = r4_caps.Body(w.astype(float), G); best = None; room = 19990 - len(f)
        for strict in (1, 4, 15):          # three ways across; what still sticks out is repaired bit by bit; the one that shows least is taken
            c0, inf = r4_caps.caps(v, f, body, strict); x, c = r4_caps.polish(v, f, c0, np.zeros((0, 3)), B, room); h = r4_caps.outside(w.astype(float), G, np.concatenate([v, x])[c])[2]; cost = sum(q * (1 + 1000 * e) for e, q in h if e > 5e-5)
            if best is None or cost < best[0]: _, _, show, where = r4_caps.bury(np.concatenate([v, x]), c, B, 0, 0); best = cost, (x, c, show, where); info, before = inf, len(c0)
        x, c, show, where = best[1]; vx = np.concatenate([v, x]).astype(float); n = len(f) + len(c); share, far, hits = r4_caps.outside(w.astype(float), G, vx[c]); mm2 = 1e6 * sum(a for e, a in hits if e > .0002); print(f'  {name}: {before} -> {len(c)} cap triangles; more than 0.2 mm outside: {mm2:.1f} mm2', flush=True); out[name] = c; out[name + '_points'] = x.astype(np.float32); near = scipy.spatial.cKDTree(v[f].mean(1)).query(where)[1]; out[name + '_skin'] = np.where(show > 2e-5, near, -1); print('   ', int((show > 5e-5).sum()), 'triangles still show,', int((out[name + '_skin'] >= 0).sum()), 'of them get the colour of the skin beside them', flush=True); rep[name] = dict(border_points=[i[0] for i in info], cap_triangles=len(c), outside_share=round(float(share), 5), outside_mm=round(far * 1000, 2), outside_area_mm2=round(mm2, 1))
        print(f'  {name}: {len(info)} borders {sorted((i[0] for i in info), reverse=True)[:6]}, {len(c)} cap triangles, together {n}; clean {all(i[1] for i in info)}; cap area outside the body {share:.2%}, at most {far * 1000:.1f} mm; {time.time() - t0:.0f} s', flush=True)
        if n >= 20000: raise SystemExit('a part is over 20,000 triangles')
    np.savez(os.path.join(WORK, to + '.npz'), **out); json.dump(rep, open(os.path.join(WORK, to + '.json'), 'w'))


def join_caps():
    """caps made part by part (caps PART) put together"""
    np.savez(os.path.join(WORK, 'caps.npz'), **{k: q for n in PARTS for k, q in np.load(os.path.join(WORK, f'caps_{n}.npz')).items()}); json.dump({k: q for n in PARTS for k, q in json.load(open(os.path.join(WORK, f'caps_{n}.json'))).items()}, open(os.path.join(WORK, 'caps.json'), 'w'))


def uv(name):
    import r4_uv
    t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend'))); o = bpy.data.objects[f'{NAME}_{name}']; rep = r4_uv.layout(o); u = np.zeros(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u)
    np.savez(os.path.join(WORK, f'uv_{name}.npz'), uv=u, report=json.dumps(rep)); print(name, rep, f'{time.time() - t0:.0f} s', flush=True)


def load_uv(name):
    d = np.load(os.path.join(WORK, f'uv_{name}.npz')); o = bpy.data.objects[f'{NAME}_{name}']; o.data.uv_layers[0].data.foreach_set('uv', d['uv']); o.data.update(); return json.loads(str(d['report']))


def translate(a, r, micro):
    """The approved hide has a very faint highlight (.05 + .20 * micro of Blender's scale, .08 at normal incidence). Roblox has no map for that: every non-metal reflects .04, which on a hide this dark
    is more light than its own colour gives, and turns it grey. Metalness m leaves .04 * (1 - m) of it plus m times the colour, and (1 - m) of the diffuse colour; so the colour map is made 1 / (1 - m) brighter,
    and m is chosen per texel so that the highlight comes out as close as it can to the approved one. a: linear colour. What is left over goes into a rougher map, which spreads the highlight."""
    want = .08 * (.05 + .20 * micro); best = np.full(r.shape, 1e9, np.float32); m = np.zeros(r.shape, np.float32)
    for q in np.arange(0, .851, .025): e = ((.04 * (1 - q) + a * q / (1 - q) - want[..., None]) ** 2).sum(-1); k = e < best; best[k] = e[k]; m[k] = q
    got = .04 * (1 - m) + a.mean(-1) * m / (1 - m); return np.clip(a / (1 - m)[..., None], 0, 1), np.clip(r * np.clip(got / want, 1, None) ** .25, 0, .98), m


def bake(name):
    from PIL import Image, ImageDraw
    t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend'))); load_uv(name); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4)); low = bpy.data.objects[f'{NAME}_{name}']
    for o in list(bpy.data.objects):
        if o is not low: bpy.data.objects.remove(o)
    d = S.sculpt(); lv = np.zeros(len(low.data.vertices) * 3, np.float32); low.data.vertices.foreach_get('co', lv); lv = lv.reshape(-1, 3); lo, hi = lv.min(0) - .13, lv.max(0) + .13; m = ((d['v'] > lo) & (d['v'] < hi)).all(1); f = d['f']; f = f[m[f].all(1)]; new = np.cumsum(m) - 1
    # teeth and flesh are baked apart, each from its own surface of the sculpt: otherwise the gum beside a tooth would catch the tooth's colour and the other way round
    fang = (d['zone'][m] == 4)[new[f]].all(1); HD = {}
    for what, sel in (('flesh', ~fang), ('teeth', fang)):
        if not sel.any(): continue
        q = new[f][sel]; use = np.unique(q); at = np.zeros(m.sum(), int); at[use] = np.arange(len(use)); g = np.flatnonzero(m)[use]; HD[what] = o = V.mesh_from(d['v'][g], at[q], 'hd_' + what); V.hide(o, d['c'][g], d['r'][g], d['micro'][g], d['eye'][g])
    u = np.zeros(len(low.data.loops) * 2, np.float32); low.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 3, 2) * RES * 2; u[..., 1] = RES * 2 - u[..., 1]; g = Image.new('1', (RES * 2, RES * 2)); dr = ImageDraw.Draw(g); lf = np.zeros(len(low.data.polygons) * 3, np.int32); low.data.polygons.foreach_get('vertices', lf); own = S.teeth_of(lf.reshape(-1, 3))
    for t in u[own]: dr.polygon([(float(x) - .5, float(y) - .5) for x, y in t], fill=1, outline=1)
    tooth_texel = np.asarray(g)
    if not own.any(): HD.pop('teeth', None)
    w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = AO_FAR
    im = {}; N2 = RES * 2; lm = bpy.data.materials.new('bake'); lm.use_nodes = True; low.data.materials.clear(); low.data.materials.append(lm)
    for k, samples, size in (('Color', 2, N2), ('Normal', 2, N2), ('Data', 1, N2), ('AO', 32, RES)):        # Data: roughness and grain; the occlusion is soft: the map's own size will do, and it needs no hide material
        if k == 'AO':
            for hd in HD.values(): hd.data.materials.clear(); hd.data.materials.append(bpy.data.materials.new('plain'))
        if k == 'Data':
            for hd in HD.values():
                q = bpy.data.materials.new('data'); q.use_nodes = True; nt = q.node_tree; em, co, mi, vc = (nt.nodes.new('ShaderNode' + z) for z in ('Emission', 'CombineXYZ', 'Attribute', 'VertexColor')); mi.attribute_name = 'Micro'; vc.layer_name = hd.data.color_attributes[0].name; nt.links.new(vc.outputs['Alpha'], co.inputs[0]); nt.links.new(mi.outputs['Fac'], co.inputs[1]); nt.links.new(co.outputs[0], em.inputs['Color'])
                nt.links.new(em.outputs[0], next(z for z in nt.nodes if z.type == 'OUTPUT_MATERIAL').inputs['Surface']); hd.data.materials.clear(); hd.data.materials.append(q)
        sc.cycles.samples = samples; g = bpy.data.images.new(k, size, size, float_buffer=True, is_data=(k != 'Color')); n = lm.node_tree.nodes.new('ShaderNodeTexImage'); n.image = g; lm.node_tree.nodes.active = n; got = {}
        for what, hd in HD.items():
            for o in bpy.data.objects: o.select_set(False)
            hd.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low; low.hide_render = False; kw = dict(use_selected_to_active=True, cage_extrusion=.006, max_ray_distance=.020, margin=0, use_clear=True)
            if k == 'Color': bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, **kw)
            elif k == 'Normal': bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', **kw)
            else: bpy.ops.object.bake(type=dict(Data='EMIT').get(k, k), **kw)
            a = np.zeros(4 * size ** 2, np.float32); g.pixels.foreach_get(a); got[what] = a.reshape(size, size, 4)[::-1, :, :3].repeat(N2 // size, 0).repeat(N2 // size, 1); print(f'  {name} {k} {what} {time.time() - t0:.0f} s', flush=True)
        im[k] = np.where(tooth_texel[..., None], got['teeth'], got['flesh']) if 'teeth' in got else got['flesh']
    # texels wholly inside a chart whose ray met the sculpt count; every other one is filled from the nearest of them
    N4 = RES * 4; u = np.zeros(len(low.data.loops) * 2, np.float32); low.data.uv_layers[0].data.foreach_get('uv', u); g = Image.new('1', (N4, N4)); dr = ImageDraw.Draw(g); u = u.reshape(-1, 3, 2) * N4; u[..., 1] = N4 - u[..., 1]
    for t in u: dr.polygon([(float(a) - .5, float(b) - .5) for a, b in t], fill=1)
    ok = np.asarray(g).reshape(N2, 2, N2, 2).all((1, 3)); miss = ok & (im['Color'].sum(-1) <= 0); part = miss.sum() / max(1, ok.sum()); ok &= ~miss; ij = distance_transform_edt(~ok, return_distances=False, return_indices=True); os.makedirs(MASTER, exist_ok=True); im['Color'] = im['Color'] * (1 - AO_MIX + AO_MIX * im.pop('AO')[..., :1]); q = im.pop('Data'); im['Color'], r, m = translate(im['Color'], q[..., 0], np.clip(q[..., 1], 0, 1)); im['Roughness'], im['Metalness'] = r[..., None].repeat(3, 2), m[..., None].repeat(3, 2)
    def save(a, k, path):
        if k == 'Color': a = np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, None) ** (1 / 2.4) - .055)
        if k == 'Normal': q = a * 2 - 1; q /= np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9; a = q / 2 + .5
        b = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); (Image.fromarray(b[..., 0], 'L') if k in ('Roughness', 'Metalness') else Image.fromarray(b, 'RGB')).save(path, optimize=True)
    for k, a in im.items(): a = a[ij[0], ij[1]]; save(a, k, f'{MASTER}/{NAME}_{name}_{k}_2048.png'); save(a.reshape(RES, 2, RES, 2, 3).mean((1, 3)), k, f'{TEX}/{NAME}_{name}_{k}.png')
    json.dump(dict(rays_missed=float(part), map_used=float(ok.mean())), open(f'{WORK}/bake_{name}.json', 'w')); print(f'{name}: {part:.3%} of the rays missed the sculpt, {ok.mean():.0%} of the map used, {time.time() - t0:.0f} s', flush=True)


def corner(o):
    """the largest empty square of a texture layout (its corner and side in texels of the 1024 px map): the caps' colour goes there"""
    from PIL import Image, ImageDraw
    u = np.zeros(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 3, 2) * RES; u[..., 1] = RES - u[..., 1]; g = Image.new('1', (RES, RES)); dr = ImageDraw.Draw(g)
    for t in u: dr.polygon([tuple(map(float, p)) for p in t], fill=1, outline=1)
    used = np.pad(np.asarray(g), 1, constant_values=True); d = distance_transform_edt(~used)[1:-1, 1:-1]; y, x = np.unravel_index(d.argmax(), d.shape); s = int(d.max() / 2 ** .5) - 2; return int(x) - s, int(y) - s, 2 * s + 1


def close(o, c, k, x, skin):
    """add the cap triangles c and their own points x to the MeshPart: flat shading, texture coordinates inside the square k; the slivers that show (skin >= 0) take theirs from that triangle of the hide"""
    me = o.data; v, f = points(o); v = np.concatenate([v, x]); n, m = len(f), len(c); vn = np.zeros(n * 9, np.float32); me.corner_normals.foreach_get('vector', vn); uv = np.zeros(n * 6, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); t = v[c]; N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20
    x, y, s = k; q = np.array([(x + 2.5, y + 2.5), (x + s - 2.5, y + 2.5), (x + 2.5, y + s - 2.5)]) / RES; q[:, 1] = 1 - q[:, 1]; q = q[[0, 2, 1]]
    q = np.tile(q.ravel(), (m, 1)); z = uv.reshape(-1, 3, 2)[np.clip(skin, 0, None)]; mid = z.mean(1, keepdims=True); q[skin >= 0] = (mid + .3 * (z - mid)).reshape(-1, 6)[skin >= 0]
    new = V.mesh_from(v, np.concatenate([f, c]), 'closed').data; new.uv_layers.new(name='UVMap'); new.uv_layers[0].data.foreach_set('uv', np.concatenate([uv, q.ravel()]).astype(np.float32)); new.normals_split_custom_set([tuple(map(float, z)) for z in np.concatenate([vn.reshape(-1, 3), np.repeat(N, 3, 0)])]); new.update()
    bpy.data.objects.remove(bpy.data.objects['closed']); o.data = new; bpy.data.meshes.remove(me); new.name = o.name


def build():
    from PIL import Image
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(WORK, 'game_mesh.blend'))); bpy.context.scene.unit_settings.system = 'NONE'; rep = {}; cap = np.load(os.path.join(WORK, 'caps.npz')); said = json.load(open(os.path.join(WORK, 'caps.json')))
    for name in PARTS:
        o = bpy.data.objects[f'{NAME}_{name}']; lay = load_uv(name); x, y, s = k = corner(o)
        for q, col in (('Color', (30, 13, 24)), ('Normal', (128, 128, 255)), ('Roughness', 245), ('Metalness', 180)): p = f'{TEX}/{NAME}_{name}_{q}.png'; im = Image.open(p); im.load(); im.paste(col, (x, y, x + s, y + s)); im.save(p, optimize=True)
        close(o, cap[name], k, cap[name + '_points'], cap[name + '_skin']); me = o.data; vn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', vn); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); me.vertices.foreach_set('co', co / STUD); me.normals_split_custom_set([tuple(map(float, z)) for z in vn.reshape(-1, 3)]); me.update()
        m = bpy.data.materials.new(f'{NAME}_{name}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .5
        for i, (q, inp) in enumerate((('Color', 'Base Color'), ('Roughness', 'Roughness'), ('Metalness', 'Metallic'), ('Normal', None))):
            t = nt.nodes.new('ShaderNodeTexImage'); t.location = (-700, 400 - 300 * i); t.image = bpy.data.images.load(os.path.abspath(f'{TEX}/{NAME}_{name}_{q}.png'))
            if q != 'Color': t.image.colorspace_settings.name = 'Non-Color'
            if inp: nt.links.new(t.outputs['Color'], b.inputs[inp])
            else: nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-350, -500); nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
        me.materials.clear(); me.materials.append(m); rep[name] = dict(vertices=len(me.vertices), triangles=len(me.polygons), uv_sets=len(me.uv_layers), **lay, **json.load(open(f'{WORK}/bake_{name}.json')), cap_square_px=s, **said[name])
    game = os.path.abspath(os.path.join(ROOT, 'model', 'purple_monster_v5_r4_game.blend')); bpy.ops.outliner.orphans_purge(do_recursive=True)
    for name in PARTS: bpy.data.objects[f'{NAME}_{name}'].data.name = f'{NAME}_{name}'
    bpy.ops.wm.save_as_mainfile(filepath=game, compress=True)
    for im in bpy.data.images: im.filepath = bpy.path.relpath(bpy.path.abspath(im.filepath))
    bpy.ops.wm.save_as_mainfile(filepath=game, compress=True); os.path.exists(game + '1') and os.remove(game + '1'); json.dump(dict(parts=rep, triangles=sum(r['triangles'] for r in rep.values())), open(os.path.join(ROOT, 'analysis', 'game_mesh.json'), 'w'), indent=1)
    for n, r in rep.items(): print(n, {q: r[q] for q in ('vertices', 'triangles', 'uv_area_used', 'rays_missed', 'cap_square_px')})


def hd():
    d = S.sculpt(); V.scene(); ob = V.mesh_from(d['v'], d['f'], NAME + '_HighDetail'); V.hide(ob, d['c'], d['r'], d['micro'], d['eye'], 'BYTE_COLOR'); V.world((.006, .006, .007)); V.studio('q34'); V.camera('q34', 1400); p = os.path.abspath(os.path.join(ROOT, 'model', 'purple_monster_v5_r4_highdetail.blend')); bpy.ops.wm.save_as_mainfile(filepath=p, compress=True); os.path.exists(p + '1') and os.remove(p + '1'); print('saved', round(os.path.getsize(p) / 1e6, 1), 'MB,', len(d['f']), 'triangles')


if __name__ == '__main__': {'mesh': mesh, 'caps': lambda: caps(sys.argv[2:], 'caps_' + sys.argv[2]) if len(sys.argv) > 2 else caps(), 'join_caps': join_caps, 'uv': lambda: uv(sys.argv[2]), 'bake': lambda: bake(sys.argv[2]), 'build': build, 'hd': hd}[sys.argv[1]]()

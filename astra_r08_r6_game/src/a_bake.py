"""ASTRA R08, Roblox model from the approved sixth round: step 5, the sculpt's own materials baked into textures.

    python a_bake.py PART [PART ...]      -> textures/AstraR08_PART_{Color,Normal,Roughness,Metalness}.png, the Eyes also _Emission (2048 px masters in textures/source)

Every kind of surface (skin, teeth, claws, rods, straps, the raw stump, the eye) is baked from its own surface in the sculpt, so that a gum never catches the colour of the tooth beside it.
MIX, REACH: how strongly and how far round the sculpt's own small shadows go into the colour: the game mesh is closed over cracks that are open in the sculpt, so their darkness has to come from here.
METAL: share of the sculpt's metalness that is kept.  Roblox shows metal by what it mirrors, which at night is nothing: the lesson of the Purple Monster's colour tests."""
import json, os, sys, time
import numpy as np, scipy.spatial          # noqa
from scipy.ndimage import distance_transform_edt, uniform_filter
import bpy
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
from a_mesh import obj, KIND          # noqa
sys.path.insert(0, R6 + '/src'); import g_build as B          # noqa
MIX, REACH, METAL = float(os.environ.get('MIX', .55)), .045, .35; OUT = os.environ.get('OUT', TEX)
SRC = {('Head', 0): ['skin_head_U'], ('Jaw', 0): ['skin_head_L'], ('Muscles', 0): ['skin_head_S'], 1: ['teeth_C'], 3: ['claws'], 4: ['sinew'], 5: ['skin_stump'], 6: ['eyes_C']}
RAY = {'skin_body': (.010, .250), 'skin_stump': (.004, .016), 'skin_head_U': (.004, .014), 'skin_head_L': (.004, .014), 'skin_head_S': (.004, .014), 'teeth_C': (.003, .010), 'claws': (.004, .014), 'rods': (.005, .016), 'hrods_C': (.005, .016), 'sinew': (.004, .012), 'eyes_C': (.003, .010)}
MAKE = {'skin_body': B.PARTS['skin_body'][1], 'skin_stump': B.PARTS['skin_stump'][1], 'rods': B.rodm, 'hrods_C': B.rodm, 'sinew': B.straps, 'claws': B.PARTS['claws'][1], 'skin_head': B.HEADS['skin_head_U'][1], 'teeth_C': B.tooth, 'eyes_C': B.eye}
_m = {}


def steady(q):
    """relief directions that lean away from the surface come from the hollow inside of a tear, seen from behind: turned round, and kept at least 17 degrees above the surface"""
    q = q / (np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9); q = np.where(q[..., 2:] < 0, -q, q); q[..., 2] = np.maximum(q[..., 2], .3); return q / np.linalg.norm(q, axis=-1, keepdims=True)


def calm(n, rough, dark=None):
    """relief finer than a texel cannot be drawn, only sparkle: on wet flesh it turned into pale grain.  Where the directions within five texels disagree, they are evened out and the surface is made as much duller as the lost relief would have made it (Toksvig's rule).  dark: small shadows; what lies deep in a crack that the game mesh closes does not glint either"""
    m = np.stack([uniform_filter(n[..., i], 5, mode='nearest') for i in range(3)], -1); L = np.linalg.norm(m, axis=-1, keepdims=True); spread = np.clip((1 - L) / np.maximum(L, .2), 0, 1); k = np.clip(spread / .12, 0, 1); out = n * (1 - k) + m / (L + 1e-9) * k; out /= np.linalg.norm(out, axis=-1, keepdims=True) + 1e-9; a = np.sqrt(np.clip(rough, .05, 1) ** 4 + np.minimum(1.6 * spread, .6)); r = np.sqrt(np.minimum(a, 1))
    if dark is not None: r = np.maximum(r, .9 - .75 * np.clip(dark / .55, 0, 1))
    return out, np.clip(r, .36, 1)


def vertex_normals(z):
    """smooth normals; where the body was cut, both sides of the cut get the same one.  Every tooth, claw and rod is a surface of its own"""
    out = {}; V, F, at = [], [], [0]
    for p in PARTS: V.append(z[p + '_v']); F.append(z[p + '_f'] + at[-1]); at.append(at[-1] + len(V[-1]))
    V, F = np.concatenate(V), np.concatenate(F); j = np.unique(V.astype(np.float32), axis=0, return_inverse=True)[1].ravel(); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); u = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-20); N = np.zeros((j.max() + 1, 3))
    for i in range(3): a, b = V[F[:, (i + 1) % 3]] - V[F[:, i]], V[F[:, (i + 2) % 3]] - V[F[:, i]]; w = np.arccos(np.clip((a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-20), -1, 1)); np.add.at(N, j[F[:, i]], u * w[:, None])
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20; return {p: N[j[a:b]] for p, a, b in zip(PARTS, at[:-1], at[1:])}


def high(f, lo, hi):
    """the sculpt's surface within a box, with everything its material reads"""
    z = np.load(SC + f + '.npz'); z = {a: z[a] for a in z.files}; z['rest'] = z['V']
    if f == 'skin_body': n = np.load(SC + 'neck.npz'); z['V'] = z['V'].copy(); z['V'][n['i']] = n['V']
    V, Q = z['V'].astype(float), z['Q']; c = V.mean(0)
    if (np.cross(V[Q[:, 0]] - c, V[Q[:, 1]] - c) * (V[Q[:, 2]] - c)).sum() < 0: z['Q'] = Q[:, ::-1]          # some of the sculpt's surfaces face inwards
    k = ((z['V'] > lo) & (z['V'] < hi)).all(1); Q = z['Q'][k[z['Q']].all(1)]
    if not len(Q): return None
    u, j = np.unique(Q, return_inverse=True); nv = len(z['V']); o = B.mesh('hd_' + f, z['V'][u], j.reshape(-1, 4).astype(np.int32))
    for a_, v in z.items():
        if a_ in ('V', 'Q') or len(v) != nv or a_ == 'mat' and v.ndim == 1: continue
        v = v[u].astype(np.float32); o.data.attributes.new(a_, 'FLOAT_VECTOR' if v.ndim == 2 else 'FLOAT', 'POINT').data.foreach_set('vector' if v.ndim == 2 else 'value', v.ravel())
    key = 'skin_head' if f.startswith('skin_head') else f
    if key not in _m: _m[key] = MAKE[key]()
    o.data.materials.append(_m[key]); return o


def channel(m, what):
    """the material shows one of its own inputs as light"""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); e = nt.nodes.get('show') or nt.nodes.new('ShaderNodeEmission'); e.name = 'show'
    for l in list(e.inputs['Color'].links): nt.links.remove(l)
    if what == 'whole': nt.links.new(b.outputs[0], out.inputs['Surface']); return
    def wire(src, dst):
        if src.links: nt.links.new(src.links[0].from_socket, dst)
        else: v = src.default_value; dst.default_value = tuple(v) if hasattr(v, '__len__') and hasattr(dst.default_value, '__len__') else v
    if what == 'Data': c = nt.nodes.get('pair') or nt.nodes.new('ShaderNodeCombineXYZ'); c.name = 'pair'; wire(b.inputs['Roughness'], c.inputs[0]); wire(b.inputs['Metallic'], c.inputs[1]); nt.links.new(c.outputs[0], e.inputs['Color'])
    else: wire(b.inputs[dict(Color='Base Color', Glow='Emission Color')[what]], e.inputs['Color'])
    nt.links.new(e.outputs[0], out.inputs['Surface'])


def bake(p):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4)); z = np.load(W + 'parts_jaw.npz'); uv = np.load(f'{W}uv_{p}.npz')['uv']; v, f, kind = z[p + '_v'], z[p + '_f'], z[p + '_kind']; vn = vertex_normals(z)[p]; w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = REACH
    img = bpy.data.materials.new('bake'); img.use_nodes = True; node = img.node_tree.nodes.new('ShaderNodeTexImage'); img.node_tree.nodes.active = node; low = {}
    for k in np.unique(kind):
        s = kind == k; u, j = np.unique(f[s], return_inverse=True); o = low[k] = obj(v[u], j.reshape(-1, 3), f'low_{k}'); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[s].astype(np.float32).ravel()); o.data.normals_split_custom_set_from_vertices([tuple(map(float, q)) for q in vn[u]]); o.data.materials.append(img)
    names = {k: SRC.get((p, k)) or SRC.get(k) or (['hrods_C'] if p == 'Head' else ['rods']) if k != 0 or p in ('Head', 'Jaw', 'Muscles') else ['skin_body'] for k in low}; lo, hi = v.min(0) - .07, v.max(0) + .07; HD = {n: high(n, lo, hi) for q in names.values() for n in q}
    size = RES * (1 if p == 'Eyes' else 2); im = {}; lit = 24
    for what in ('Color', 'Data', 'Normal') + (('Glow',) if p == 'Eyes' else ()) + ('AO',):
        for m in _m.values(): channel(m, what if what in ('Color', 'Data', 'Glow') else 'whole')
        n = size // 2 if what == 'AO' else size; g = bpy.data.images.new(what, n, n, float_buffer=True, is_data=what != 'Color'); node.image = g; sc.cycles.samples = lit if what == 'AO' else 1
        if what == 'AO':          # shadows need no material, and are ten times quicker without
            for h in HD.values(): h.data.materials.clear(); h.data.materials.append(bpy.data.materials.new('plain'))
        for k, o in low.items():
            for x in bpy.data.objects: x.select_set(False)
            hd = HD[names[k][0]]; hd.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; e, far = RAY[names[k][0]]; kw = dict(use_selected_to_active=True, cage_extrusion=e, max_ray_distance=far, margin=0, use_clear=False)
            for q in low.values(): q.hide_render = q is not o
            if what == 'Normal': bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', **kw)
            else: bpy.ops.object.bake(type='AO' if what == 'AO' else 'EMIT', **kw)
        a = np.zeros(4 * n * n, np.float32); g.pixels.foreach_get(a); im[what] = a.reshape(n, n, 4)[::-1, :, :3].repeat(size // n, 0).repeat(size // n, 1); print(f'  {p} {what} {time.time() - t0:.0f} s', flush=True)
    # texels wholly inside a chart whose ray met the sculpt count; every other one is filled from the nearest of them
    N2 = size * 2; q = uv * N2; q = np.stack([q[..., 0], N2 - q[..., 1]], -1); g = Image.new('1', (N2, N2)); dr = ImageDraw.Draw(g)
    for t in q: dr.polygon([(float(a) - .5, float(b) - .5) for a, b in t], fill=1)
    ok = np.asarray(g).reshape(size, 2, size, 2).all((1, 3)); miss = ok & (im['Data'].sum(-1) <= 0); part = float(miss.sum() / max(1, ok.sum())); ok &= ~miss; ij = distance_transform_edt(~ok, return_distances=False, return_indices=True)
    if 'Glow' in im: im['Emission'] = np.clip(im.pop('Glow').max(-1, keepdims=True) / np.maximum(im['Color'].max(-1, keepdims=True), 1e-4), 0, 1)          # Roblox multiplies the glow by the colour map: the mask only says where
    dark = im.pop('AO')[..., :1]; im['Color'] = im['Color'] * (1 - MIX + MIX * dark); d = im.pop('Data'); im['Normal'], im['Roughness'] = (lambda q: (q[0] / 2 + .5, q[1]))(calm(steady(im['Normal'][ij[0], ij[1]] * 2 - 1), d[ij[0], ij[1]][..., :1], dark[ij[0], ij[1]])) if p != 'Eyes' else (im['Normal'], np.clip(d[..., :1], .05, 1)); im['Metalness'] = np.clip(d[..., 1:2], 0, 1) * METAL; os.makedirs(OUT, exist_ok=True); os.makedirs(OUT + '/source', exist_ok=True)
    def save(a, k, path):
        if k in ('Color',): a = np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, None) ** (1 / 2.4) - .055)
        if k == 'Normal': q = a * 2 - 1; a = steady(q) / 2 + .5
        b = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); (Image.fromarray(b[..., 0], 'L') if b.shape[-1] == 1 else Image.fromarray(b, 'RGB')).save(path, optimize=True)
    for k, a in im.items():
        a = a[ij[0], ij[1]]; a = a[..., :1] if k in ('Roughness', 'Metalness', 'Emission') else a; save(a, k, f'{OUT}/source/{NAME}_{p}_{k}_{size}.png'); s = size // (RES if p != 'Eyes' else 512); save(a.reshape(size // s, s, size // s, s, a.shape[-1]).mean((1, 3)), k, f'{OUT}/{NAME}_{p}_{k}.png')
    json.dump(dict(rays_missed=part, map_used=float(ok.mean())), open(f'{W}bake_{p}.json', 'w')); print(f'{p}: {part:.2%} of the rays missed the sculpt, {ok.mean():.0%} of the map used, {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    for p in sys.argv[1:]: bake(p)

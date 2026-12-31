"""Purple Monster V5 R4, colour tests: the hide's own colours at full precision, baked from the approved sculpt onto the unchanged R4 mesh.

    python c_bake.py PART      -> work/own_PART.npz      own colour (linear, with R4's 15 % soft occlusion), roughness, grain, and which texels are teeth, eye sockets and mouth

The same rays, cage and texture layout as r4_game.py bake. At the end the values are put through R4's own conversion and compared with R4's maps, which proves that both start from the same colours.
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); R4 = os.path.join(HERE, '..', '..', 'purple_monster_v5_r4'); sys.path.insert(0, os.path.join(R4, 'src')); WORK = os.path.join(HERE, '..', 'work')
import numpy as np, scipy.ndimage as nd
import r4_game as G, r4_shape as S
import bpy
from PIL import Image, ImageDraw


def main(name):
    t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(S.WORK, 'game_mesh.blend'))); G.load_uv(name); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 1)); low = bpy.data.objects[f'{S.NAME}_{name}']
    for o in list(bpy.data.objects):
        if o is not low: bpy.data.objects.remove(o)
    d = S.sculpt(); lv = np.zeros(len(low.data.vertices) * 3, np.float32); low.data.vertices.foreach_get('co', lv); lv = lv.reshape(-1, 3); lo, hi = lv.min(0) - .13, lv.max(0) + .13; m = ((d['v'] > lo) & (d['v'] < hi)).all(1); f = d['f']; f = f[m[f].all(1)]; new = np.cumsum(m) - 1; fang = (d['zone'][m] == 4)[new[f]].all(1); HD = {}

    def emit(o, key):
        q = bpy.data.materials.new(key); q.use_nodes = True; nt = q.node_tree; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = key; e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(a.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], next(z for z in nt.nodes if z.type == 'OUTPUT_MATERIAL').inputs['Surface']); o.data.materials.clear(); o.data.materials.append(q)
    for what, sel in (('flesh', ~fang), ('teeth', fang)):
        if not sel.any(): continue
        q = new[f][sel]; use = np.unique(q); at = np.zeros(m.sum(), int); at[use] = np.arange(len(use)); g = np.flatnonzero(m)[use]; HD[what] = o = G.V.mesh_from(d['v'][g], at[q], 'hd_' + what); z = d['zone'][g]
        for key, val in (('Own', d['c'][g][:, :3]), ('Rest', np.stack([d['r'][g], d['micro'][g], np.zeros(len(g))], 1)), ('Where', np.stack([z == 1, z == 2, z == 3], 1))): o.data.attributes.new(key, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[val, np.ones(len(g))].astype(np.float32).ravel())
    N = G.RES * 2; u = np.zeros(len(low.data.loops) * 2, np.float32); low.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 3, 2); u[..., 1] = 1 - u[..., 1]; lf = np.zeros(len(low.data.polygons) * 3, np.int32); low.data.polygons.foreach_get('vertices', lf); own = S.teeth_of(lf.reshape(-1, 3)); g = Image.new('1', (N, N)); dr = ImageDraw.Draw(g)
    for t in u[own] * N: dr.polygon([(float(x) - .5, float(y) - .5) for x, y in t], fill=1, outline=1)
    tooth = np.asarray(g)
    if not own.any(): HD.pop('teeth', None)
    w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = G.AO_FAR; lm = bpy.data.materials.new('bake'); lm.use_nodes = True; low.data.materials.clear(); low.data.materials.append(lm); im = {}
    for k, samples, size in (('Own', 2, N), ('Rest', 1, N), ('Where', 1, N), ('AO', 32, G.RES)):
        sc.cycles.samples = samples; g = bpy.data.images.new(k, size, size, float_buffer=True, is_data=True); n = lm.node_tree.nodes.new('ShaderNodeTexImage'); n.image = g; lm.node_tree.nodes.active = n; got = {}
        for what, hd in HD.items():
            if k == 'AO': hd.data.materials.clear(); hd.data.materials.append(bpy.data.materials.new('plain'))
            else: emit(hd, k)
            for o in bpy.data.objects: o.select_set(False)
            hd.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low; bpy.ops.object.bake(type='AO' if k == 'AO' else 'EMIT', use_selected_to_active=True, cage_extrusion=.006, max_ray_distance=.020, margin=0, use_clear=True)
            a = np.zeros(4 * size ** 2, np.float32); g.pixels.foreach_get(a); got[what] = a.reshape(size, size, 4)[::-1, :, :3].repeat(N // size, 0).repeat(N // size, 1)
        im[k] = np.where(tooth[..., None], got['teeth'], got['flesh']) if 'teeth' in got else got['flesh']; print(f'  {name} {k} {time.time() - t0:.0f} s', flush=True)
    N4 = N * 2; g = Image.new('1', (N4, N4)); dr = ImageDraw.Draw(g)
    for t in u * N4: dr.polygon([(float(a) - .5, float(b) - .5) for a, b in t], fill=1)
    ok = np.asarray(g).reshape(N, 2, N, 2).all((1, 3)) & (im['Own'].sum(-1) > 0); ij = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); own = im['Own'] * (1 - G.AO_MIX + G.AO_MIX * im['AO'][..., :1]); r, micro = im['Rest'][..., 0], im['Rest'][..., 1]
    fill = lambda a: a[ij[0], ij[1]]; os.makedirs(WORK, exist_ok=True); np.savez(f'{WORK}/own_{name}.npz', own=fill(own).astype(np.float16), rough=fill(r).astype(np.float16), micro=fill(micro).astype(np.float16), where=(fill(im['Where']) * 255 + .5).astype(np.uint8), tooth=fill(tooth), inside=ok)
    c, r2, met = G.translate(own.astype(np.float32), r, np.clip(micro, 0, None)); half = lambda a: a.reshape(G.RES, 2, G.RES, 2, -1).mean((1, 3)); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055); q = np.asarray(Image.open(f'{S.ROOT}/textures/{S.NAME}_{name}_Color.png')).astype(float); mine = half(fill(c)) * 255; inside = half(ok[..., None])[..., 0] == 1; e = np.abs(mine - q)[inside]; em = np.abs(half(fill(met[..., None]))[..., 0] * 255 - np.asarray(Image.open(f'{S.ROOT}/textures/{S.NAME}_{name}_Metalness.png')))[inside]
    print(f'{name}: against the colour map of R4: mean {e.mean():.2f}, 99 % within {np.percentile(e, 99):.1f} of 255; metalness mean {em.mean():.2f}; {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__': main(sys.argv[1])

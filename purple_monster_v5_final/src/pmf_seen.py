"""Purple Monster V5 final: can any of the hidden closing surfaces be seen?

    python pmf_seen.py mark      looks at the game model from 60 directions; every piece of a closing surface that is seen gets the colour of the hide beside it (work/caps.npz; then run pmf_game.py build again)
    python pmf_seen.py           counts from 40 other directions what is still seen in the dark colour     -> analysis/caps_seen.json
Every triangle is painted with its own number, so nothing is guessed."""
import json, math, os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
from mathutils import Vector
import pmf_shape as S
W, H = 900, 1100
if __name__ == '__main__':
    mark = sys.argv[1:] == ['mark']; bpy.ops.wm.open_mainfile(filepath=os.path.join(S.ROOT, 'model', 'purple_monster_v5_final_game.blend')); sc = bpy.context.scene; cap = dict(np.load(os.path.join(S.WORK, 'caps.npz'))); own = []; V, F, at = [], [], 0
    m = bpy.data.materials.new('number'); m.use_nodes = True; t = m.node_tree; e = t.nodes.new('ShaderNodeEmission'); a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Number'; t.links.new(a.outputs['Color'], e.inputs[0]); t.links.new(e.outputs[0], next(z for z in t.nodes if z.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    for p in S.PARTS:
        me = bpy.data.objects[f'{S.NAME}_{p}'].data; n = len(me.polygons); s = cap[p + '_skin']; i = np.arange(at, at + n) + 1; at += n; own += [(p, k, k >= n - len(s) and (s[k - n + len(s)] < 0) + 1) for k in range(n)]; me.materials.clear(); me.materials.append(m)
        c = np.stack([i & 255, i >> 8 & 255, i >> 16, i * 0 + 255], 1).astype(np.float32) / 255; me.attributes.new('Number', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', c.repeat(3, 0).ravel()); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); f = np.zeros(n * 3, np.int32); me.polygons.foreach_get('vertices', f); F.append(f.reshape(-1, 3) + sum(map(len, V))); V.append(co.reshape(-1, 3))
    V, F = np.concatenate(V).astype(float), np.concatenate(F); kind = np.array([0] + [int(o[2]) for o in own]); w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); sc.world = w; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.filter_width = .01; sc.view_settings.view_transform = 'Raw'; sc.render.dither_intensity = 0; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 0
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; f = os.path.join(S.WORK, 'seen.png'); R = {}; hit = {}; o = 0 if mark else 17
    look = [('body', (0, 0, 4.3), 9.6, z + o, e) for z in range(0, 360, 36 if mark else 60) for e in ((-20, 10, 45) if mark else (0, 28))] + [('head', (0, -1.6, 6.9), 3.6, z + o, e) for z in range(0, 360, 45) for e in ((-25, 20) if mark else (-8, 40))] + [('hips', (0, 0, 4.0), 3.6, z + o, e) for z in range(0, 360, 51 if mark else 90) for e in ((-35, 5) if mark else (-20, 20, 50))]
    for what, c, size, az, el in look:
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cd.ortho_scale = size; cam.location = Vector(c) + d * 30; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; x = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(x); bpy.data.images.remove(im)
        x = (x.reshape(H, W, 4) * 255 + .5).astype(int); n = x[..., 0] + (x[..., 1] << 8) + (x[..., 2] << 16); assert n.max() <= at; k = kind[n]; mm2 = (size / H * S.STUD * 1000) ** 2; R[f'{what} {az} {el}'] = dict(dark_mm2=round(float((k == 2).sum() * mm2), 1), skin_coloured_mm2=round(float((k == 1).sum() * mm2), 1), creature_mm2=round(float((n > 0).sum() * mm2)))
        q = cam.rotation_euler.to_quaternion(); ex, ey = np.array(q @ Vector((1, 0, 0))), np.array(q @ Vector((0, 1, 0))); r, s = np.nonzero(k == 2)
        for y, z in zip(r, s): hit.setdefault(int(n[y, z]) - 1, []).append((np.array(cam.location) + ex * ((z + .5) / W - .5) * size * W / H + ey * ((y + .5) / H - .5) * size, -np.array(d)))
    print('SEEN', 'dark pieces seen:', len(hit), 'largest share in one view:', f"{max(q['dark_mm2'] / q['creature_mm2'] for q in R.values()):.4%}", 'largest area:', max(q['dark_mm2'] for q in R.values()), 'mm2')
    if mark:
        first = {}; [first.setdefault(p, i) for i, (p, k, _) in enumerate(own)]
        for i, rays in hit.items():
            p, k, _ = own[i]; s = cap[p + '_skin']; n = sum(o[0] == p for o in own[first[p]:first[p] + 20000]) - len(s); t = V[F[i]]; N = np.cross(t[1] - t[0], t[2] - t[0]); P = np.mean([a + d * (((t[0] - a) @ N) / (d @ N)) if abs(d @ N) > 1e-9 else t.mean(0) for a, d in rays], 0); P = np.clip(P, t.min(0), t.max(0)); s[k - n] = np.linalg.norm(V[F[first[p]:first[p] + n]].mean(1) - P, axis=1).argmin()
        np.savez(os.path.join(S.WORK, 'caps.npz'), **cap)
    else: json.dump(R, open(os.path.join(S.ROOT, 'analysis', 'caps_seen.json'), 'w'), indent=1)

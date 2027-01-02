"""ASTRA R08, Roblox model from the approved sixth round: step 6, mesh + caps + textures put together.

    python a_build.py      -> model/astra_r08_r6_game.blend (studs, every part one mesh, one material, one set of maps), analysis/game_mesh.json"""
import json, os, sys
import numpy as np, scipy.spatial          # noqa
import bpy
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
from a_mesh import obj          # noqa
from a_bake import vertex_normals          # noqa
CAP = dict(Color=(26, 13, 11), Normal=(128, 128, 255), Roughness=235, Metalness=0)          # the caps are never seen: dark dried flesh


def corner(uv):
    """largest empty square of a texture layout (corner and side in texels): the caps' colour goes there"""
    u = uv * RES; u = np.stack([u[..., 0], RES - u[..., 1]], -1); g = Image.new('1', (RES, RES)); dr = ImageDraw.Draw(g)
    for t in u: dr.polygon([tuple(map(float, p)) for p in t], fill=1, outline=1)
    d = distance_transform_edt(~np.pad(np.asarray(g), 1, constant_values=True))[1:-1, 1:-1]; y, x = np.unravel_index(d.argmax(), d.shape); s = int(d.max() / 2 ** .5) - 2; return int(x) - s, int(y) - s, 2 * s + 1


def part(z, VN, p):
    """points, triangles, texture coordinates and corner normals of one finished MeshPart (metres)"""
    v, f, n = z[p + '_v'], z[p + '_f'], VN[p]; u = np.load(f'{W}uv_{p}.npz')['uv']; cn = n[f]; rep = json.loads(str(np.load(f'{W}uv_{p}.npz')['report'])); q = f'{W}cap_{p}.npz'; side = 0
    if p in PARTS[4:]:
        c = np.load(q); x, y, side = corner(u); k = np.array([(x + 2.5, y + 2.5), (x + 2.5, y + side - 2.5), (x + side - 2.5, y + 2.5)]) / RES; k[:, 1] = 1 - k[:, 1]; cu = np.tile(k, (len(c['t']), 1, 1)); m = c['skin'] >= 0; w = u[np.clip(c['skin'], 0, None)]; mid = w.mean(1, keepdims=True); cu[m] = (mid + .3 * (w - mid))[m]; base = len(v); t = np.where(c['t'] >= base, c['t'], c['t']); v = np.concatenate([v, c['x']]); N = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20; f = np.concatenate([f, t]); u = np.concatenate([u, cu]); cn = np.concatenate([cn, np.repeat(N[:, None], 3, 1)]); rep.update(cap=json.loads(str(c['report'])), cap_square=(x, y, side))
    return v, f, u, cn, rep


def material(p, folder=TEX):
    m = bpy.data.materials.new(f'{NAME}_{p}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .5
    for i, (q, inp) in enumerate((('Color', 'Base Color'), ('Roughness', 'Roughness'), ('Metalness', 'Metallic'), ('Normal', None))):
        t = nt.nodes.new('ShaderNodeTexImage'); t.location = (-700, 400 - 300 * i); t.image = bpy.data.images.load(os.path.abspath(f'{folder}/{NAME}_{p}_{q}.png'))
        if q != 'Color': t.image.colorspace_settings.name = 'Non-Color'
        if inp: nt.links.new(t.outputs['Color'], b.inputs[inp])
        else: nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-350, -500); nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    return m


def build(out=ROOT + '/model/astra_r08_r6_game.blend', only=PARTS):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.system = 'NONE'; z = np.load(W + 'parts_jaw.npz'); VN = vertex_normals(z); rep = {}
    for p in only:
        v, f, u, cn, r = part(z, VN, p); assert len(f) < 20000, p
        if 'cap_square' in r:
            x, y, s = r['cap_square']
            for q, col in CAP.items(): path = f'{TEX}/{NAME}_{p}_{q}.png'; im = Image.open(path); im.load(); im.paste(col, (x, y, x + s, y + s)); im.save(path, optimize=True)
        o = obj(v / STUD, f, f'{NAME}_{p}'); me = o.data; me.uv_layers.new(name='UVMap').data.foreach_set('uv', u.astype(np.float32).ravel()); me.normals_split_custom_set([tuple(map(float, q)) for q in cn.reshape(-1, 3)]); me.update(); me.materials.append(material(p)); e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); cnt = np.unique(e, axis=0, return_counts=True)[1]; kind = z[p + '_kind']
        rep[p] = dict(vertices=len(v), triangles=len(f), edges_not_shared_by_two=int((cnt != 2).sum()), surfaces={k: int((kind == i).sum()) for i, k in enumerate(('skin', 'teeth', 'rods', 'claws', 'straps', 'stump', 'eye')) if (kind == i).any()}, size_studs=np.ptp(v / STUD, axis=0).round(3).tolist(), **r, **(json.load(open(f'{W}bake_{p}.json')) if os.path.exists(f'{W}bake_{p}.json') else {})); print(p, {k: rep[p].get(k) for k in ('vertices', 'triangles', 'edges_not_shared_by_two', 'rays_missed')}, flush=True)
    os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True)
    for im in bpy.data.images: im.filepath = bpy.path.relpath(bpy.path.abspath(im.filepath))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True); allv = np.concatenate([z[p + '_v'] for p in PARTS]) / STUD; os.makedirs(ROOT + '/analysis', exist_ok=True); json.dump(dict(parts=rep, triangles=sum(r['triangles'] for r in rep.values()), size_studs=np.ptp(allv, axis=0).round(3).tolist(), lowest_point_studs=round(float(allv[:, 2].min()), 4)), open(ROOT + '/analysis/game_mesh.json', 'w'), indent=1); print('together', sum(r['triangles'] for r in rep.values()), 'triangles, size', np.ptp(allv, axis=0).round(2))


if __name__ == '__main__': build()

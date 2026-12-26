"""Purple Monster V5 final: pictures of the game model and of the approved sculpt with the cameras and light of the approval pictures.

    python pmf_view.py sculpt|game VIEW,VIEW HEIGHT SAMPLES      -> model/work/renders/KIND_VIEW.png
VIEW: front q34 side back (as in purple_monster_v5/renders/arms_1_*), face face34 faceside (close), torch (forest at night), q34l; with `clay_` in front: plain light material
The game model is drawn with nothing but its own baked maps and the highlight strength Roblox uses for every non-metal.
"""
import os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
import pmf_shape as S
import pm5_view as V
import pm5_mass_view as M
if __name__ == '__main__':
    kind, views, h, n = sys.argv[1], sorted(sys.argv[2].split(','), key=lambda v: (v in M.NIGHT, v[:4] == 'clay')), int(sys.argv[3]), int(sys.argv[4]); out = os.path.join(S.WORK, 'renders'); os.makedirs(out, exist_ok=True); q = M.NEAR['dread']
    V.VIEWS.update(face=(0, 0, q['head'], .80, .90), face34=(36, 4, q['head'], .80, .96), faceside=(90, 0, (0, q['head'][1] + .08, q['head'][2]), .86, 1.0), under=(24, -34, (0, -.25, 1.75), 1.3, 1.0), armpit=(8, -12, (-.36, -.05, 1.62), .85, 1.0), hipf=(10, -6, (-.02, 0, 1.12), .85, 1.0))
    if kind == 'game':
        bpy.ops.wm.open_mainfile(filepath=os.path.join(S.ROOT, 'model', 'purple_monster_v5_final_game.blend')); V.setup(n); obs = [o for o in bpy.data.objects if o.type == 'MESH']
        for o in obs: o.scale = (S.STUD,) * 3
    else: d = S.sculpt(); V.scene(n); o = V.mesh_from(d['v'], d['f'], 'sculpt'); V.hide(o, d['c'], d['r'], d['micro'], d['eye']); obs = [o]
    V.world((.006, .006, .007)); wood = None; bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = int(os.environ.get('THREADS', 4))
    for v in views:
        p = f'{out}/{kind}_{v}.png'
        if v[:4] == 'clay':
            m = bpy.data.materials.get('clay')
            if not m:
                m = bpy.data.materials.new('clay'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.20, .17, .26, 1); b.inputs['Roughness'].default_value = .8; V.world((.02, .02, .024))
                for o in obs: o.data.materials.clear(); o.data.materials.append(m)
            V.shoot(v[5:], p, h)
        elif v in M.NIGHT:
            c, t, hh, a, w = M.NIGHT[v]
            if wood is None: was = set(bpy.data.objects); V.forest(); wood = [o for o in set(bpy.data.objects) - was if o.type == 'MESH' and o.name[:6] != 'ground']
            for o in wood:                                         # no trunk between camera and creature
                b = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', b); b = b.reshape(-1, 3); b = b[b[:, 2] < 3, :2]; e, z = np.array(c[:2]), np.array(t[:2]); k = np.clip((b - e) @ (z - e) / ((z - e) @ (z - e)), -.2, 1); o.hide_render = bool(np.linalg.norm(b - e - k[:, None] * (z - e), axis=1).min() < .55)
            V.night(c, t, hh, a, p, h, w, .45, .007)
        else: V.shoot(v, p, h)
        print(v, flush=True)

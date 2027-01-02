"""ASTRA R08, skeleton for the Roblox model of round 6: a copy of the game model with the skeleton and the weights.    python s_build.py -> model/astra_r08_r6_rig.blend

Nothing of the game model is changed: points, faces, normals, UV maps and materials are the ones in its file (checked at the end, bit for bit), the textures are read from the game model's own folder (../astra_r08_r6_game). studs, as the game model
"""
import hashlib, os, sys; sys.dont_write_bytecode = True
import numpy as np, scipy.spatial  # noqa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_mesh as M, s_pose as P, s_bones as R  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
SRC = M.SRC; OUT = f'{M.ROOT}/model/astra_r08_r6_rig.blend'


def stamp():
    """a fingerprint of every MeshPart: points, corners, UV, corner normals, material"""
    o = {}
    for p in M.PARTS:
        me = bpy.data.objects[f'{M.NAME}_{p}'].data; h = hashlib.sha256()
        for c, a, k, t in ((me.vertices, 'co', 3, np.float32), (me.loops, 'vertex_index', 1, np.int32), (me.polygons, 'loop_start', 1, np.int32), (me.uv_layers[0].data, 'uv', 2, np.float32), (me.corner_normals, 'vector', 3, np.float32)): x = np.zeros(len(c) * k, t); c.foreach_get(a, x); h.update(x.tobytes())
        h.update(','.join(m.name for m in me.materials).encode()); o[p] = h.hexdigest()
    return o


def armature():
    arm = bpy.data.armatures.new(M.NAME + '_Skeleton'); ao = bpy.data.objects.new(M.NAME, arm); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.update(); [o.select_set(False) for o in bpy.context.view_layer.objects]; ao.select_set(True); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in R.BONES:
        e = arm.edit_bones.new(n); e.head, e.tail = Vector(h / M.STUD), Vector(t / M.STUD); e.align_roll(Vector(P.REST[n][:3, 2]))
        if p: e.parent = arm.edit_bones[p]; e.use_connect = False
        e.use_deform = n != 'Root'
    bpy.ops.object.mode_set(mode='OBJECT'); ao.show_in_front = True; ao['stud_m'] = M.STUD; return ao


def pose(ao, ps, mv=None):
    for b in ao.pose.bones:
        b.rotation_mode = 'QUATERNION'; r = ps.get(b.name); q = np.eye(3) if r is None else (r if np.ndim(r) == 2 else P.euler(*r)); b.rotation_quaternion = Matrix(q.tolist()).to_quaternion(); b.location = Vector(P.REST[b.name][:3, :3].T @ np.asarray(mv[b.name], float) / M.STUD) if mv and b.name in mv else (0, 0, 0)
    bpy.context.view_layer.update()


def posed(p):
    d = bpy.context.evaluated_depsgraph_get(); o = bpy.data.objects[f'{M.NAME}_{p}'].evaluated_get(d); me = o.to_mesh(); v = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get('co', v); m = np.array(o.matrix_world); o.to_mesh_clear(); return (v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]) * M.STUD


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=SRC); bpy.context.preferences.filepaths.save_version = 0; before = stamp(); m = M.load(); r = np.load(f'{M.WORK}/rig.npz'); w, names = r['w'].astype(np.float64), [str(x) for x in r['names']]; ao = armature()
    for i, p in enumerate(M.PARTS):
        o = bpy.data.objects[f'{M.NAME}_{p}']; ww = w[m['part'] == i]; o.vertex_groups.clear()
        for j, n in enumerate(names):
            k = np.flatnonzero(ww[:, j] > 0)
            if len(k): g = o.vertex_groups.new(name=n); [g.add([int(a)], float(ww[a, j]), 'REPLACE') for a in k]
        x = o.modifiers.new('Skeleton', 'ARMATURE'); x.object = ao; x.use_vertex_groups = True; x.use_deform_preserve_volume = False; wm = o.matrix_world.copy(); o.parent = ao; o.matrix_world = wm
    for im in bpy.data.images:
        if im.filepath: im.filepath = f'{M.GAME}/textures/' + os.path.basename(im.filepath.replace('\\', '/'))
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    bpy.ops.wm.open_mainfile(filepath=OUT); ao = bpy.data.objects[M.NAME]; after = stamp(); ok = before == after; print('model bit for bit as in the game model (points, faces, UV, normals, materials):', ok); w0 = max(np.abs(np.array(ao.data.bones[n].matrix_local)[:3, :3] - P.REST[n][:3, :3]).max() for n in names); print('bone axes against the plan, largest difference', round(float(w0), 7))
    bad = [im.name for im in bpy.data.images if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath))]; print('textures', len([i for i in bpy.data.images if i.filepath]), 'missing', bad, next(im.filepath for im in bpy.data.images if im.filepath))
    worst = 0
    for n in ('Rest', 'JawShut', 'JawWide', 'ClawsClosed', 'ClawStrike', 'CrouchMenace', 'RearUp', 'StalkingStride'):
        ps, mv = P.poses()[n]; pose(ao, ps, mv); q = P.skin(m['v'], w, P.frames(ps, mv)); d = max(np.abs(posed(p) - q[m['part'] == i]).max() for i, p in enumerate(M.PARTS)); worst = max(worst, d); print(f'{n:15s} Blender against the calculation: {d * 1000:.4f} mm')
    assert ok and not bad and worst < 1e-4

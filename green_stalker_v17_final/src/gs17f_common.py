"""Green Stalker V17 final - shared paths and mesh helpers for the game-model scripts.

The mesh clean-up and UV helpers are V3's (green_stalker_v3/src/gs3_game.py, which is not changed), copied
here so that V3's module and its paths stay untouched.
"""
import os, sys, json, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                                   # green_stalker_v17_final/
REPO = os.path.dirname(ROOT)
HD = os.path.join(ROOT, "model", "green_stalker_v17_final_highdetail.blend")   # V17 C, byte for byte
HD_MD5 = "ed27a05f677a4573a0862bf9a189d575"
HD_RIG = "GreenStalkerV17L4L1_HeadRig"
V3_GAME = os.path.join(REPO, "green_stalker_v3", "model", "green_stalker_v3_game.blend")       # read only
WORK = os.path.join(ROOT, "model", "work")
MESHES_BLEND = os.path.join(WORK, "gs17f_meshes.blend")
GAME = os.path.join(ROOT, "model", "green_stalker_v17_final_game.blend")
TEX = os.path.join(ROOT, "textures")
SRC_TEX = os.path.join(TEX, "source")
ANALYSIS = os.path.join(ROOT, "analysis")
RENDERS = os.path.join(ROOT, "renders")
EXPORT = os.path.join(ROOT, "export")
sys.path.insert(0, HERE)


def log(tag, *a):
    print(f"[{tag}]", *a, flush=True)


def md5(path):
    import hashlib
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def save_json(name, data):
    os.makedirs(ANALYSIS, exist_ok=True)
    with open(os.path.join(ANALYSIS, name), "w") as f:
        json.dump(data, f, indent=1)


def mesh_arrays(me):
    """(V, T) of a triangulated mesh."""
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    lt = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lt)
    return V.reshape(-1, 3), lt.reshape(-1, 3)


def activate(ob):
    import bpy
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def decimate_to(ob, target):
    """Quadric (collapse) decimation to about `target` triangles."""
    import bpy
    n = len(ob.data.polygons)
    if n <= target:
        return
    m = ob.modifiers.new("dec", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = target / n
    m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def triangulate(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def clean_degenerate(ob):
    """Dissolve zero-area triangles left by decimation, and zero-volume flaps (V3's clean-up)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n0 = len(bm.faces)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    seen = {}
    for f in bm.faces:
        seen.setdefault(tuple(sorted(v.index for v in f.verts)), []).append(f)
    flaps = [f for fs in seen.values() if len(fs) > 1 for f in fs]
    if flaps:
        bmesh.ops.delete(bm, geom=flaps, context="FACES_ONLY")
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return n0 - len(ob.data.polygons)


def fill_holes(ob):
    """Close open boundaries with planar fills, wound like their neighbours (V3's)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n0 = len(bm.faces)
    res = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    new = [f for f in res["faces"] if f.is_valid]
    for f in new:
        same = opp = 0
        for lp in f.loops:
            for l in lp.edge.link_loops:
                if l.face is not f:
                    same += l.vert is lp.vert
                    opp += l.vert is not lp.vert
        if same > opp:
            f.normal_flip()
    bmesh.ops.triangulate(bm, faces=new, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return len(ob.data.polygons) - n0


def open_edges(me):
    """(directed edges without a reverse twin = holes, directed edges used twice = bad winding)."""
    _, T = mesh_arrays(me)
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    key = E[:, 0].astype(np.int64) * (len(me.vertices) + 1) + E[:, 1]
    rkey = E[:, 1].astype(np.int64) * (len(me.vertices) + 1) + E[:, 0]
    u, c = np.unique(key, return_counts=True)
    return int((~np.isin(rkey, key)).sum()), int((c > 1).sum())


def uv_stats(me):
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2)
    a = 0.5 * np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
    flat = uv.reshape(-1, 2)
    return dict(coverage=round(float(a.sum()), 3), outside_0_1=int(((flat < 0) | (flat > 1)).any(1).sum()))

"""Green Stalker - the high-detail model.

    bvenv/bin/python green_stalker/src/gs_highdetail.py

Builds every piece of the creature (gs_parts.py) and weathers it in the geometry:
  - edges bevelled, then the piece re-meshed into an even, dense surface (2.5 - 4.5 mm);
  - corroded plates dented and pitted, their edges chipped (deeper near the corners);
  - the head's 24 staves each sit a few millimetres in or out, with a seam between each pair;
  - the torso's plates are divided by seams with rivets along them; rivets on the shoulder caps,
    limbs, feet and round the top and bottom of the drum;
  - the planks have grain and splintered ends; the teeth are chipped and cracked; the gums lumpy.
Rust, grime and wear are procedural materials (gs_materials.py).

Writes model/green_stalker_highdetail.blend: collection GreenStalker_HighDetail (the model) and the
hidden collection GreenStalker_Base (the low-poly pieces it was made from, which gs_game.py turns
into the game model), and analysis/highdetail_stats.json.
"""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
import gs_scene as SC
import gs_materials as GM
import gs_parts as GP
import gs_noise as N

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "model", "green_stalker_highdetail.blend")


def log(*a):
    print("[gs_highdetail]", *a, flush=True)


# ------------------------------------------------------------------------------- per-piece settings

def settings(name):
    """(bevel width, bevel segments, voxel size) for a piece."""
    if name.startswith(("Tooth",)):
        return 0.0035, 2, 0.0022
    if name.startswith("Rib"):
        return 0.004, 2, 0.0030
    if any(k in name for k in ("Index", "Middle", "Ring", "Thumb")):
        return 0.004, 2, 0.0026
    if name.startswith("Gum"):
        return 0.003, 2, 0.0030
    if name.endswith(("Hand", "Toes")) or name == "Neck":
        return 0.006, 2, 0.0035
    return 0.010, 3, 0.0045


def evaluate(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    old = ob.data
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


def arrays(me):
    n = len(me.vertices)
    V = np.zeros(n * 3)
    me.vertices.foreach_get("co", V)
    return V.reshape(-1, 3)


def vnormals(me):
    n = len(me.vertices)
    Nn = np.zeros(n * 3)
    me.vertex_normals.foreach_get("vector", Nn)
    return Nn.reshape(-1, 3)


def sharp_edge_points(me, angle=35.0, step=0.003):
    """Points sampled along the base piece's sharp edges (for chipping)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    pts = []
    lim = math.radians(angle)
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        if e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) < lim:
            continue
        a, b = np.array(e.verts[0].co), np.array(e.verts[1].co)
        k = max(int(np.linalg.norm(b - a) / step), 1)
        for t in np.linspace(0, 1, k + 1):
            pts.append(a + (b - a) * t)
    bm.free()
    return np.array(pts) if pts else np.zeros((1, 3)) + 1e3


# ------------------------------------------------------------------------------- weathering

def head_frame(V):
    cy = GP.HEAD["cy"]
    th = np.degrees(np.arctan2(V[:, 0], -(V[:, 1] - cy)))
    r = np.hypot(V[:, 0], V[:, 1] - cy)
    return th, r


def displace(name, V, Nrm, mat, edge_d, rng):
    """Offsets along the normal for every vertex of one piece."""
    d = np.zeros(len(V))
    is_metal = np.isin(mat, ("metal", "groove"))
    big = N.fbm(V, 5.0, 4, seed=1)
    med = N.fbm(V, 24.0, 3, seed=2)
    hi = N.vnoise(V * 95.0, seed=3)
    # corroded plates: dents, bumps, pits, chipped edges
    m = is_metal
    d[m] += 0.0024 * big[m] + 0.0009 * med[m]
    d[m] -= 0.0013 * N.sstep(0.45, 0.80, hi[m])
    near = np.clip(1 - edge_d / 0.024, 0, 1) ** 1.5
    chip = N.sstep(-0.05, 0.45, N.fbm(V, 16.0, 3, seed=4))
    d[m] -= 0.0075 * chip[m] * near[m]
    # the knuckles: oily, smoother metal
    j = mat == "joint"
    d[j] += 0.0010 * big[j] + 0.0004 * med[j]
    # head staves: each sits in or out a little, a seam between each pair
    if name in ("Skull", "Jaw"):
        th, r = head_frame(V)
        outer = (r > GP.HEAD["R"] - 0.016) & (np.abs(Nrm[:, 2]) < 0.5) & m
        k = np.floor((th + 7.5) / 15.0).astype(int) % 24
        off = np.random.default_rng(11).uniform(-0.0030, 0.0042, 24)
        off[0] = 0.0
        d[outer] += off[k[outer]]
        phi = np.mod(th + 7.5, 15.0)
        arc = np.minimum(phi, 15.0 - phi) * math.pi / 180 * GP.HEAD["R"]
        d[outer] -= 0.0017 * np.clip(1 - arc[outer] / 0.0030, 0, 1)
    # torso plates: seams
    if name == "Chest":
        side = (np.abs(Nrm[:, 0]) > 0.6) | (Nrm[:, 1] > 0.6)
        seam = side & (np.abs(V[:, 2] - 1.36) < 0.003)
        back = (Nrm[:, 1] > 0.6) & (np.abs(np.abs(V[:, 0]) - 0.185) < 0.003)
        d[(seam | back) & m] -= 0.0018
    # planks: grain along the plank, splintered ends
    if name.startswith("Rib"):
        w = mat == "wood"
        if w.any():
            c = V[w].mean(0)
            U, S, Vt = np.linalg.svd(V[w] - c, full_matrices=False)
            ax, b1, b2 = Vt[0], Vt[1], Vt[2]
            loc = np.column_stack([(V - c) @ ax, (V - c) @ b1, (V - c) @ b2])
            grain = np.abs(N.vnoise(loc * np.array([3.0, 140.0, 140.0]), seed=5))
            d[w] -= 0.0011 * N.sstep(0.0, 0.18, 0.18 - grain[w])
            a = loc[:, 0]
            end = np.maximum(a - (a[w].max() - 0.03), (a[w].min() + 0.03) - a)
            rag = N.sstep(0.0, 0.03, end) * (0.5 + 0.5 * N.vnoise(V * 120.0, seed=6))
            d[w] -= 0.007 * rag[w]
            d[w] -= 0.003 * chip[w] * near[w]
    # teeth: chipped corners, cracks
    t = mat == "tooth"
    if t.any():
        d[t] -= 0.0032 * chip[t] * np.clip(1 - edge_d[t] / 0.012, 0, 1)
        crack = np.abs(N.vnoise(V * 55.0, seed=8))
        d[t] -= 0.0005 * N.sstep(0.035, 0.0, crack[t])
        d[t] += 0.0004 * med[t]
    g = mat == "gum"
    d[g] += 0.0012 * N.fbm(V[g], 45.0, 2, seed=9)
    k = mat == "dark"
    d[k] += 0.0008 * med[k]
    return d


# ------------------------------------------------------------------------------- rivets

def rivet_points(name):
    """Where rivets go on a piece: [(point, approximate normal)]."""
    P = []
    if name == "Chest":
        y = -GP.CHEST["hy"]
        for x in np.arange(-0.33, 0.331, 0.066):
            P.append(((x, y, 1.675), (0, -1, 0)))
            if abs(x) > 0.20:
                P.append(((x, y, 1.03), (0, -1, 0)))
        for z in np.arange(1.07, 1.64, 0.065):
            for s in (-1, 1):
                P.append(((s * 0.345, y, z), (0, -1, 0)))
        for s in (-1, 1):
            for yy in np.arange(-0.16, 0.161, 0.064):
                P.append(((s * GP.CHEST["hx"], yy, 1.385), (s, 0, 0)))
        for x in np.arange(-0.33, 0.331, 0.066):
            P.append(((x, GP.CHEST["hy"], 1.385), (0, 1, 0)))
        for s in (-1, 1):
            for z in np.arange(1.07, 1.66, 0.066):
                P.append(((s * 0.215, GP.CHEST["hy"], z), (0, 1, 0)))
        # round the cavity
        hw, za, zb, ch = 0.1925 + 0.028, 1.06 - 0.028, 1.60 + 0.028, 0.07
        oc = [(-hw + ch, za), (hw - ch, za), (hw, za + ch), (hw, zb - ch), (hw - ch, zb), (-hw + ch, zb), (-hw, zb - ch), (-hw, za + ch)]
        for i in range(8):
            a, b = np.array(oc[i]), np.array(oc[(i + 1) % 8])
            k = max(int(np.linalg.norm(b - a) / 0.06), 1)
            for tt in np.arange(k) / k:
                p = a + (b - a) * tt
                P.append(((p[0], y, p[1]), (0, -1, 0)))
    elif name == "Pelvis":
        for x in np.arange(-0.31, 0.311, 0.078):
            P.append(((x, -GP.PELVIS["hy"], 0.875), (0, -1, 0)))
            P.append(((x, GP.PELVIS["hy"], 0.875), (0, 1, 0)))
    elif name.endswith("Shoulder"):
        s = 1 if name.startswith("Left") else -1
        x = s * GP.ARM_X
        for yy in np.arange(-0.14, 0.141, 0.07):
            P.append(((x + s * GP.PAULDRON["hx"], yy, 1.585), (s, 0, 0)))
        for xx in np.arange(-0.11, 0.111, 0.055):
            P.append(((x + xx, -GP.PAULDRON["hy"], 1.585), (0, -1, 0)))
            P.append(((x + xx, GP.PAULDRON["hy"], 1.585), (0, 1, 0)))
    elif name in ("Skull", "Jaw"):
        R = GP.HEAD["R"]
        for k in range(24):
            th = 15.0 * k
            th = th - 360 if th > 180 else th
            if name == "Skull":
                P.append((tuple(GP.head_point(th, R + (0.012 if k == 0 else 0.0), GP.HEAD["z1"] - 0.035)), tuple(GP.theta_dir(th))))
            else:
                P.append((tuple(GP.head_point(th, R, GP.HEAD["z0"] + 0.030)), tuple(GP.theta_dir(th))))
    elif name.endswith(("UpperArm", "LowerArm")):
        s = 1 if name.startswith("Left") else -1
        x = s * (GP.ARM_X + (GP.UPPER_ARM["hx"] if "Upper" in name else GP.FOREARM["hx"]))
        zs = (1.50, 1.44) if "Upper" in name else (1.00, 0.96)
        for z in zs:
            for yy in (-0.08, 0.08):
                P.append(((x, yy, z), (s, 0, 0)))
    elif name.endswith(("UpperLeg", "LowerLeg")):
        s = 1 if name.startswith("Left") else -1
        y = -(GP.THIGH["hy"] if "Upper" in name else GP.SHIN["hy"])
        zs = (0.78, 0.74) if "Upper" in name else (0.44, 0.40)
        for z in zs:
            for xx in (-0.08, 0.08):
                P.append(((s * GP.LEG_X + xx, y, z), (0, -1, 0)))
    elif name.endswith("Foot"):
        s = 1 if name.startswith("Left") else -1
        for yy in (-0.24, -0.16):
            for xx in (-0.10, 0.10):
                P.append(((s * GP.LEG_X + xx, yy, GP.FOOT["z1"]), (0, 0, 1)))
    return P


def rivets(name, bev_me, r=0.0072, h=0.0042):
    """Domed rivet heads, seated on the bevelled piece's surface."""
    pts = rivet_points(name)
    if not pts:
        return None
    tree = BVHTree.FromPolygons([tuple(v.co) for v in bev_me.vertices], [tuple(p.vertices) for p in bev_me.polygons])
    V, F = [], []
    for (p, n0) in pts:
        loc, nrm, idx, dist = tree.find_nearest(Vector(p))
        if loc is None or dist > 0.03:
            continue
        nrm = Vector(nrm).normalized()
        if nrm.dot(Vector(n0)) < 0.5:
            nrm = Vector(n0).normalized()
        a = nrm.orthogonal().normalized()
        b = nrm.cross(a)
        o = len(V)
        segs, rings = 10, 4
        base = Vector(loc) - nrm * 0.0015
        for ri in range(rings + 1):
            ph = (math.pi / 2) * ri / rings
            for si in range(segs):
                t = 2 * math.pi * si / segs
                q = base + (a * math.cos(t) + b * math.sin(t)) * (r * math.cos(ph)) + nrm * (h * math.sin(ph) + 0.0015)
                V.append(tuple(q))
        top = len(V)
        V.append(tuple(base + nrm * (h + 0.0015)))
        bot = len(V)
        V.append(tuple(base - nrm * 0.002))
        for ri in range(rings):
            for si in range(segs):
                i0 = o + ri * segs + si
                i1 = o + ri * segs + (si + 1) % segs
                F.append((i0, i1, i1 + segs, i0 + segs))
        for si in range(segs):
            F.append((o + rings * segs + si, o + rings * segs + (si + 1) % segs, top))
            F.append((o + (si + 1) % segs, o + si, bot))
    me = bpy.data.meshes.new(name + "_rivets")
    me.from_pydata(V, [], F)
    me.update(calc_edges=True)
    return me


# ------------------------------------------------------------------------------- one piece

def detail(base, coll, rng):
    name = base.name
    bw, seg, vox = settings(name)
    ob = GP.copy_object(base, name + "_HD", coll)
    for k in ("bone", "group", "centre"):
        if k in base:
            ob[k] = base[k]
    keys = [m.name.replace("GS_", "") for m in ob.data.materials]
    edges = sharp_edge_points(base.data)
    if name.endswith("Pupil"):
        mod = ob.modifiers.new("sub", "SUBSURF")
        mod.levels = mod.render_levels = 2
        evaluate(ob)
        for p in ob.data.polygons:
            p.use_smooth = True
        return ob
    mod = ob.modifiers.new("bev", "BEVEL")
    mod.width = bw
    mod.segments = seg
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(35)
    mod.miter_outer = "MITER_ARC"
    evaluate(ob)
    bev = ob.data.copy()
    mod = ob.modifiers.new("rm", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = vox
    mod.adaptivity = 0.0
    mod.use_smooth_shade = True
    evaluate(ob)
    me = ob.data
    # materials: each new face takes the material of the nearest bevelled face
    tree = BVHTree.FromPolygons([tuple(v.co) for v in bev.vertices], [tuple(p.vertices) for p in bev.polygons])
    bmat = np.zeros(len(bev.polygons), np.int32)
    bev.polygons.foreach_get("material_index", bmat)
    nf = len(me.polygons)
    cen = np.zeros(nf * 3)
    me.polygons.foreach_get("center", cen)
    cen = cen.reshape(-1, 3)
    fm = np.array([bmat[tree.find_nearest(Vector(c))[2] or 0] for c in cen], np.int32)
    me.materials.clear()
    for k in keys:
        me.materials.append(bpy.data.materials["GS_" + k])
    me.polygons.foreach_set("material_index", fm)
    # per-vertex material key (from any face using the vertex)
    lt = np.zeros(nf, np.int32)
    me.polygons.foreach_get("loop_total", lt)
    lv = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    vm = np.zeros(len(me.vertices), np.int32)
    vm[lv] = np.repeat(fm, lt)
    mat = np.array(keys)[vm]
    V = arrays(me)
    Nn = vnormals(me)
    ed, _ = cKDTree(edges).query(V)
    d = displace(name, V, Nn, mat, ed, rng)
    me.vertices.foreach_set("co", (V + Nn * d[:, None]).reshape(-1))
    me.update()
    rv = rivets(name, bev, r=0.0072 if name in ("Chest", "Pelvis", "Skull", "Jaw") or name.endswith("Shoulder") else 0.0060)
    bpy.data.meshes.remove(bev)
    if rv is not None:
        rob = bpy.data.objects.new(name + "_rivets", rv)
        coll.objects.link(rob)
        rv.materials.append(bpy.data.materials["GS_metal"])
        join(ob, [rob])
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def join(target, others):
    """Join meshes into target (without operators)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(target.data)
    mats = list(target.data.materials)
    for o in others:
        me = o.data
        off = len(mats)
        idx_map = []
        for m in me.materials:
            if m in mats:
                idx_map.append(mats.index(m))
            else:
                mats.append(m)
                idx_map.append(len(mats) - 1)
        tmp = me.copy()
        for p in tmp.polygons:
            p.material_index = idx_map[p.material_index] if idx_map else 0
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        bpy.data.objects.remove(o)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    bm.to_mesh(target.data)
    bm.free()
    target.data.materials.clear()
    for m in mats:
        target.data.materials.append(m)


# ------------------------------------------------------------------------------- main

def main(out=OUT):
    t0 = time.time()
    sc = SC.new_scene()
    mats = GM.procedural()
    base_coll = SC.collection("GreenStalker_Base")
    P = GP.build(mats, base_coll)
    log(f"{len(P)} pieces built ({time.time() - t0:.1f} s)")
    hd = SC.collection("GreenStalker_HighDetail")
    rng = np.random.default_rng(3)
    stats = {}
    for name, base in P.items():
        ob = detail(base, hd, rng)
        tri = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        stats[name] = dict(bone=base["bone"], group=base["group"], triangles=tri, vertices=len(ob.data.vertices))
    base_coll.hide_render = True
    bpy.context.view_layer.layer_collection.children["GreenStalker_Base"].exclude = False
    for o in base_coll.objects:
        o.hide_render = True
        o.hide_set(True)
    total = sum(s["triangles"] for s in stats.values())
    log(f"high detail: {total:,} triangles in {len(stats)} pieces ({time.time() - t0:.1f} s)")
    json.dump(dict(total_triangles=total, pieces=stats), open(os.path.join(ROOT, "analysis", "highdetail_stats.json"), "w"), indent=1)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    log(f"saved {out} ({time.time() - t0:.1f} s)")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0] if args else OUT)

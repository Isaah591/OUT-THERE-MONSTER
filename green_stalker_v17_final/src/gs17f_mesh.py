"""Green Stalker V17 final - stage 1: the game meshes for Roblox (geometry, rigid limb segments, UV maps).

    bvenv/bin/python green_stalker_v17_final/src/gs17f_mesh.py

Nothing here changes a high-detail model: V17 C's pieces are read from the final high-detail model
(model/green_stalker_v17_final_highdetail.blend, a byte-for-byte copy of V17 C, opened read only) and V3's
game body from green_stalker_v3/model/green_stalker_v3_game.blend (read only).

Eight MeshParts, each under Roblox's 20,000-triangle limit:
  GreenStalkerV17_Head   V17 C's skull (with both eyes' openings, plates and sockets), the upper gum and teeth,
                         and the two eyeballs - each V17 C's own high-detail piece, simplified, not remodelled.
                         The crusted pieces (skull, gums, lower jaw, cheek walls) are first voxel-remeshed at
                         2-3 mm, which keeps every form a few millimetres across or larger (the eye openings,
                         the plates, the pits) and drops only the fine crust, then decimated (quadric collapse);
                         decimating the crust directly folds it into shards and closes the eye openings.  The
                         fine crust comes back in the baked normal map.  The smooth pieces (teeth, tongue,
                         eyeballs, pupils) are decimated directly;
  GreenStalkerV17_Jaw    V17 C's lower jaw, lower gum and teeth, tongue and cheek walls, the same way (the cheek
                         walls keep V17 C's head-to-jaw weights, carried to the game mesh from the nearest
                         high-detail vertex);
  GreenStalkerV17_Eyes   the two red pupils (V17 C's, decimated);
  GreenStalkerV17_Torso  the torso with the neck: V3's game torso (V17 C's body is V3's byte for byte, and V3's
                         game body was built from it), in metres;
  GreenStalkerV17_LeftArm / _RightArm / _LeftLeg / _RightLeg   V3's game limbs, each cut into rigid segments:
                         upper arm, forearm, hand (the stump); thigh, shin, foot (the plinth).  The cuts are
                         exact (bmesh bisect), so at rest the segments meet edge to edge on the same surface;
                         each segment is closed with a rounded knuckle on BOTH sides of every cut, each reaching
                         into the neighbour (a flat cap would show as a cut face in a bend; a rounded end reads
                         as the joint itself, like a bony elbow or kneecap).  Every knuckle - its vertices and
                         its triangles, tested at seven points each - lies inside the uncut limb at rest (at
                         least KNUCKLE_MARGIN inside, except next to the cut), so none of it shows through the
                         crust's crevices; in a bend the two knuckles fill the outside of the joint.  The outer faces keep
                         the uncut limb's vertex normals (custom normals), so the shading runs across each cut
                         at rest as if it were not there.

Writes model/work/gs17f_meshes.blend (the MeshParts, unrigged and untextured, each with a 'piece' vertex
attribute and its piece list), analysis/game_mesh.json and analysis/hd_rig.json (V17 C's head rig: the
bones kept and the eyes' centres).
"""
import os, sys, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scipy.spatial import cKDTree            # (before bpy)
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import gs17f_common as CM
import gs17f_rig as RIG

TAG = "gs17f_mesh"
# (high-detail object, game piece, MeshPart, bone, triangle budget, voxel remesh size in m or None)
HEAD_PIECES = [
    ("Skull_HD", "Skull", "Head", "Head", 15000, 0.003),
    ("GumUpper_HD", "GumUpper", "Head", "Head", 1400, 0.0025),
    ("TeethUpper_HD", "TeethUpper", "Head", "Head", 2400, None),
    ("Eyeballs_HD", "Eyeball", "Head", "Eye", 440, None),
    ("Mandible_HD", "Mandible", "Jaw", "Jaw", 6500, 0.002),
    ("GumLower_HD", "GumLower", "Jaw", "Jaw", 1100, 0.0025),
    ("TeethLower_HD", "TeethLower", "Jaw", "Jaw", 1900, None),
    ("Tongue_HD", "Tongue", "Jaw", "Jaw", 700, None),
    ("CheekWalls_HD", "CheekWalls", "Jaw", "Cheek", 6000, 0.002),
    ("Pupils_HD", "Pupil", "Eyes", "Eye", 192, None),
]
BODY_V3 = {"Torso": "GreenStalkerV3_Torso", "LeftArm": "GreenStalkerV3_LeftArm", "RightArm": "GreenStalkerV3_RightArm",
           "LeftLeg": "GreenStalkerV3_LeftLeg", "RightLeg": "GreenStalkerV3_RightLeg"}
KNUCKLE_PHI = (18.0, 36.0, 54.0, 70.0, 80.0, 87.0)     # ring angles of the rounded end (as ASTRA R08 v2)
KNUCKLE_DEPTH = 1.00                                  # the knuckle's reach, as a share of the section's mean radius
KNUCKLE_LATERAL = 0.94
KNUCKLE_MARGIN = 0.006                                # m: every knuckle point at least this far inside at rest
KNUCKLE_SHRINK = (0.88, 0.93)                         # per pass, for a triangle found outside: radial, axial factor
KNUCKLE_FLOOR = (0.25, 0.35)                          # never pulled in further than this (radial, axial): no spikes
KNUCKLE_PASSES = 40
CUT_REACH = 0.42                                      # m round each joint where the limb is cut
HIDDEN_UV_SCALE = 0.5                                 # the caps' and knuckles' share of texture space (linear)
UV_MARGIN = 0.003                                     # gap between UV islands, as a fraction of the map (3 px at 1024)


def log(*a):
    CM.log(TAG, *a)


# ----------------------------------------------------------------------------- loading (read only)

def load_objects(path, names):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        missing = [n for n in names if n not in src.objects]
        assert not missing, (path, missing)
        dst.objects = list(names)
    return {o.name: o for o in dst.objects}


def world_arrays(ob, scale=1.0):
    me = ob.data
    me.calc_loop_triangles()
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    mw = np.array(ob.matrix_world)
    assert np.allclose(mw, np.eye(4), atol=1e-6), (ob.name, mw)
    T = np.zeros(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", T)
    return V * scale, T.reshape(-1, 3)


def new_object(name, V, T, coll):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in V], [], [tuple(int(i) for i in t) for t in T])
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def hd_rig_facts(rig, hd):
    """V17 C's head rig: Neck, Head, Jaw (head, tail), the eyes (eyeball centre, pupil centre), and the jaw
    actions measured as angles about the Jaw bone's local X."""
    facts = {}
    for b in ("Neck", "Head", "Jaw"):
        bb = rig.data.bones[b]
        facts[b] = ([float(v) for v in bb.head_local], [float(v) for v in bb.tail_local])
    E, _ = world_arrays(hd["Eyeballs_HD"])
    P, _ = world_arrays(hd["Pupils_HD"])
    for nm, pos in (("LeftEye", True), ("RightEye", False)):
        e = E[(E[:, 0] > 0) == pos]
        p = P[(P[:, 0] > 0) == pos]
        c = (e.max(0) + e.min(0)) / 2
        pc = (p.max(0) + p.min(0)) / 2
        facts[nm] = ([float(v) for v in c], [float(v) for v in pc])
        facts[nm + "_radius"] = float(np.linalg.norm(e - c, axis=1).mean())
        facts[nm + "_old_bone_head"] = [float(v) for v in rig.data.bones[nm].head_local]
    # the jaw positions (Jaw_Positions: frames 1, 30, 60 = neutral, partly open, fully open), posed through the
    # rig: the Jaw bone's rotation from rest, as an angle about its local X
    sc = bpy.context.scene
    sc.collection.objects.link(rig)
    acts = {}
    act = rig.animation_data.action if rig.animation_data else None
    for fr, nm in ((1, "Neutral"), (30, "PartlyOpen"), (60, "FullyOpen")):
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        q = rig.pose.bones["Jaw"].matrix_basis.to_quaternion()
        ax, ang = q.to_axis_angle()
        acts[nm] = dict(frame=fr, degrees=round(math.degrees(ang) * (1 if ax.x >= 0 else -1), 4), axis=[round(v, 4) for v in ax])
    sc.frame_set(1)
    sc.collection.objects.unlink(rig)
    facts["jaw_action"] = act.name if act else None
    facts["jaw_actions_about_local_x"] = acts
    return facts


# ----------------------------------------------------------------------------- the limbs' rigid segments

def _loops(F):
    """Boundary loops of a triangle list (directed edges without a reverse twin), as vertex lists in the
    order of the boundary edges (a -> b as the existing faces have it)."""
    E = {}
    S = set()
    for t in F:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            S.add((a, b))
    nxt = {}
    for (a, b) in S:
        if (b, a) not in S:
            assert a not in nxt, f"pinched boundary at vertex {a}"
            nxt[a] = b
    loops, seen = [], set()
    for a in list(nxt):
        if a in seen:
            continue
        L = [a]
        seen.add(a)
        b = nxt[a]
        while b != a:
            L.append(b)
            seen.add(b)
            b = nxt[b]
        loops.append(L)
    return loops


def winding(Vm, Tm, P, chunk=32):
    """Generalised winding number of the closed triangle mesh (Vm, Tm) at the points P: 1 inside, 0 outside
    (the solid angle each triangle subtends, summed).  Unlike the sign of the nearest face's normal it cannot
    be fooled when the nearest surface point is an edge or a corner."""
    A0, B0, C0 = Vm[Tm[:, 0]], Vm[Tm[:, 1]], Vm[Tm[:, 2]]
    out = np.zeros(len(P))
    for s in range(0, len(P), chunk):
        p = np.asarray(P[s:s + chunk])[:, None, :]
        A, B, C = A0[None] - p, B0[None] - p, C0[None] - p
        a, b, c = np.linalg.norm(A, axis=2), np.linalg.norm(B, axis=2), np.linalg.norm(C, axis=2)
        num = np.einsum('kij,kij->ki', A, np.cross(B, C))
        den = a * b * c + np.einsum('kij,kij->ki', A, B) * c + np.einsum('kij,kij->ki', B, C) * a + np.einsum('kij,kij->ki', C, A) * b
        out[s:s + chunk] = 2 * np.arctan2(num, den).sum(1) / (4 * np.pi)
    return out


def inside_by(bvh, Vm, Tm, P, margin):
    """True where P lies inside the closed mesh at least `margin` from its surface."""
    P = np.atleast_2d(P)
    dist = np.array([bvh.find_nearest(Vector(p))[3] for p in P])
    return (winding(Vm, Tm, P) > 0.5) & (dist >= margin)


def _area_centroid(P, n):
    """Centroid of the planar polygon P (k x 3) lying square to n."""
    u = np.cross(n, [1.0, 0, 0] if abs(n[0]) < 0.9 else [0, 1.0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    o = P.mean(0)
    x, y = (P - o) @ u, (P - o) @ v
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    A = cr.sum() / 2
    if abs(A) < 1e-9:
        return o, 0.0
    cx = ((x + x1) * cr).sum() / (6 * A)
    cy = ((y + y1) * cr).sum() / (6 * A)
    return o + cx * u + cy * v, abs(A)


def knuckle(Pbase, c0, d, bvh, Vm, Tm):
    """Rings of a rounded end on the base loop Pbase (centre c0, reaching along d), every vertex kept at
    least KNUCKLE_MARGIN inside the uncut limb (bvh, Vm, Tm).  A vertex that would come closer is pulled
    in toward the knuckle's axis (bisection on its radial factor).  Returns (rings [k x m x 3], tip, the
    smallest radial factor used, how many vertices were pulled in)."""
    rho = Pbase - c0
    rbar = float(np.linalg.norm(rho, axis=1).mean())
    depth = KNUCKLE_DEPTH * rbar
    rings, fmin, pulled = [], 1.0, 0
    for phi in KNUCKLE_PHI:
        a = math.radians(phi)
        base = c0 + d * depth * math.sin(a)
        s = math.cos(a) ** 0.75 * KNUCKLE_LATERAL
        R = base + rho * s
        good = inside_by(bvh, Vm, Tm, R, KNUCKLE_MARGIN)
        if not good.all():
            idx = np.where(~good)[0]
            lo, hi = np.zeros(len(idx)), np.ones(len(idx))
            for _ in range(14):
                m = 0.5 * (lo + hi)
                g = inside_by(bvh, Vm, Tm, base + rho[idx] * (s * m)[:, None], KNUCKLE_MARGIN)
                lo, hi = np.where(g, m, lo), np.where(g, hi, m)
            R[idx] = base + rho[idx] * (s * lo)[:, None]
            fmin = min(fmin, float(lo.min()))
            pulled += len(idx)
        rings.append(R)
    tip = c0 + d * depth
    if not inside_by(bvh, Vm, Tm, tip, KNUCKLE_MARGIN)[0]:
        lo, hi = 0.0, 1.0
        for _ in range(14):
            m = 0.5 * (lo + hi)
            if inside_by(bvh, Vm, Tm, c0 + d * depth * m, KNUCKLE_MARGIN)[0]:
                lo = m
            else:
                hi = m
        tip = c0 + d * depth * lo
        pulled += 1
    rings, tip, dense = _settle(Pbase, c0, d, rings, tip, bvh, Vm, Tm)
    return rings, tip, fmin, pulled, dense


# seven test points on every knuckle triangle (barycentric): the centre, three toward the corners, the edge midpoints
_BARY = np.array([(1 / 3, 1 / 3, 1 / 3), (2 / 3, 1 / 6, 1 / 6), (1 / 6, 2 / 3, 1 / 6), (1 / 6, 1 / 6, 2 / 3),
                  (0.5, 0.5, 0.0), (0.0, 0.5, 0.5), (0.5, 0.0, 0.5)])


def knuckle_faces(m, nr):
    """Triangles of a knuckle over a base loop of m vertices with nr rings and a tip, in the stacked vertex order
    [base (m), ring 0 (m), ..., ring nr-1 (m), tip]; and each triangle's band (0 = touching the base loop)."""
    F, band = [], []
    for r in range(nr):
        prev, ids = r * m, (r + 1) * m
        for i in range(m):
            j = (i + 1) % m
            F += [(prev + j, prev + i, ids + i), (prev + j, ids + i, ids + j)]
            band += [r, r]
    last, ti = nr * m, (nr + 1) * m
    for i in range(m):
        F.append((last + (i + 1) % m, last + i, ti))
        band.append(nr)
    return np.array(F, np.int64), np.array(band)


def _settle(Pbase, c0, d, rings, tip, bvh, Vm, Tm):
    """Shrink the knuckle until every triangle lies inside the uncut limb: seven points on each triangle must be
    inside it (and at least KNUCKLE_MARGIN from its surface, except on the band that starts at the cut, which
    meets the surface there).  A triangle with a point outside pulls its ring vertices in toward the knuckle's
    centre line and toward the cut (KNUCKLE_SHRINK) - testing only the vertices lets a triangle span a crevice
    of the crust and show through it.  Returns (rings, tip, report)."""
    m, nr = len(Pbase), len(rings)
    F, band = knuckle_faces(m, nr)

    def smooth_ring(f):
        # a dent spreads to its neighbours round the ring (never pushing anything out), so it stays rounded
        g = f.copy()
        for r in range(nr):
            a = g[(r + 1) * m:(r + 2) * m]
            for _ in range(2):
                a = np.minimum(a, 0.5 * a + 0.25 * (np.roll(a, 1) + np.roll(a, -1)))
            g[(r + 1) * m:(r + 2) * m] = a
        return g
    P = np.vstack([Pbase] + list(rings) + [tip[None]])
    rho = P - c0
    ax = rho @ d                                     # height along the knuckle's reach
    radial = rho - ax[:, None] * d[None]
    fr = np.ones(len(P))
    fa = np.ones(len(P))
    movable = np.arange(len(P)) >= m                 # the base loop stays on the cut
    dirty = np.ones(len(F), bool)
    failed_total, passes = 0, 0
    bad = np.zeros(len(F), bool)
    for passes in range(1, KNUCKLE_PASSES + 1):
        Q = c0 + radial * fr[:, None] + (ax * fa)[:, None] * d[None]
        idx = np.nonzero(dirty)[0]
        S = np.einsum('sk,tkd->tsd', _BARY, Q[F[idx]])            # (triangles, 7, 3)
        # the midpoint of a base-loop edge lies on the limb's surface by construction (only the first triangle of
        # each pair on band 0 has one: (base j, base i, ring i))
        on_base_edge = ((band[idx] == 0) & (idx % 2 == 0))[:, None] & (np.arange(7) == 4)[None, :]
        flat = S.reshape(-1, 3)
        w = winding(Vm, Tm, flat).reshape(len(idx), 7)
        ok = w > 0.5
        far = band[idx] > 0
        if far.any():
            dist = np.array([bvh.find_nearest(Vector(p))[3] for p in S[far].reshape(-1, 3)]).reshape(-1, 7)
            ok[far] &= dist >= KNUCKLE_MARGIN
        ok |= on_base_edge
        bad = np.zeros(len(F), bool)
        bad[idx] = ~ok.all(1)
        if not bad.any():
            break
        failed_total += int(bad.sum())
        vs = np.unique(F[bad])
        vs = vs[movable[vs]]
        vs = vs[(fr[vs] > KNUCKLE_FLOOR[0] + 1e-9) | (fa[vs] > KNUCKLE_FLOOR[1] + 1e-9)]
        if not len(vs):
            break                                    # what is left cannot be fixed by pulling in (see the report)
        before = np.stack([fr, fa])
        fr[vs] = np.maximum(fr[vs] * KNUCKLE_SHRINK[0], KNUCKLE_FLOOR[0])
        fa[vs] = np.maximum(fa[vs] * KNUCKLE_SHRINK[1], KNUCKLE_FLOOR[1])
        fr[:-1] = np.maximum(smooth_ring(np.append(fr[:-1], 1.0))[:-1], np.minimum(fr[:-1], KNUCKLE_FLOOR[0]))
        fa[:-1] = np.maximum(smooth_ring(np.append(fa[:-1], 1.0))[:-1], np.minimum(fa[:-1], KNUCKLE_FLOOR[1]))
        changed = np.nonzero(np.any(np.stack([fr, fa]) != before, axis=0))[0]
        dirty = np.isin(F, changed).any(1)
    Q = c0 + radial * fr[:, None] + (ax * fa)[:, None] * d[None]
    rings = [Q[(r + 1) * m:(r + 2) * m] for r in range(nr)]
    tip = Q[-1]
    left = np.nonzero(bad)[0]
    rep = dict(passes=passes, triangles_moved=failed_total, left_outside=int(len(left)),
               left_outside_bands=sorted(int(b) for b in set(band[left].tolist())),
               smallest_radial=round(float(fr[m:].min()), 3), smallest_axial=round(float(fa[m:].min()), 3))
    return rings, tip, rep


def segment_limb(key, V, T, side, kind):
    """Cut a closed limb mesh (metres) into its rigid segments.  Returns (V, faces, loop normals,
    vertex piece index, face joint kind (0 outer, 1 cap, 2 knuckle), pieces, report)."""
    cl = RIG.cuts(side)[kind]
    chain = RIG.chains(side)[kind]
    bvh = BVHTree.FromPolygons([Vector(p) for p in V], [tuple(int(i) for i in t) for t in T])
    bm = bmesh.new()
    for p in V:
        bm.verts.new(p)
    bm.verts.ensure_lookup_table()
    for t in T:
        bm.faces.new([bm.verts[int(i)] for i in t])
    rep = dict(cuts=[])
    for c in cl:
        p, n = c["point"], c["normal"]
        faces = [f for f in bm.faces if np.linalg.norm(np.array(f.calc_center_median()) - p) < CUT_REACH]
        geom = set(faces)
        for f in faces:
            geom.update(f.edges)
            geom.update(f.verts)
        res = bmesh.ops.bisect_plane(bm, geom=list(geom), dist=1e-5, plane_co=Vector(p), plane_no=Vector(n))
        ncut = sum(isinstance(g, bmesh.types.BMEdge) for g in res["geom_cut"])
        rep["cuts"].append(dict(name=c["name"], point=[round(float(v), 4) for v in p], normal=[round(float(v), 4) for v in n],
                                edges_on_cut=ncut))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.normal_update()
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    V0 = np.array([v.co[:] for v in bm.verts])
    N0 = np.array([v.normal[:] for v in bm.verts])
    F0 = np.array([[v.index for v in f.verts] for f in bm.faces], np.int64)
    bm.free()
    # each face to its segment: how many cut planes it lies beyond
    C = V0[F0].mean(1)
    D = np.stack([(C - c["point"]) @ c["normal"] for c in cl], 1)
    seg = (D > 0).sum(1)
    bad = ~np.all(np.diff((D > 0).astype(int), axis=1) <= 0, axis=1)
    assert not bad.any(), f"{key}: {bad.sum()} faces beyond a later cut but not an earlier one"
    outV, outF, outN, outP, outJ = [], [], [], [], []
    pieces = []
    for k, bone in enumerate(chain):
        Fk = F0[seg == k]
        used = np.unique(Fk)
        remap = -np.ones(len(V0), np.int64)
        remap[used] = np.arange(len(used))
        Vk = V0[used].copy()
        Nk = N0[used].copy()
        Fl = [list(f) for f in remap[Fk]]
        J = [0] * len(Fl)
        loops = _loops(Fl)
        info = []
        for L in loops:
            P = Vk[L]
            which = None
            for ci, c in enumerate(cl):
                if np.abs((P - c["point"]) @ c["normal"]).max() < 2e-4:
                    which = ci
            assert which is not None, f"{key} {bone}: an open loop off every cut ({len(L)} vertices)"
            c = cl[which]
            c0, area = _area_centroid(P, c["normal"])
            big = max(_area_centroid(Vk[M], c["normal"])[1] for M in loops
                      if np.abs((Vk[M] - c["point"]) @ c["normal"]).max() < 2e-4)
            if area >= big - 1e-12:
                # a knuckle on both sides of the cut, each reaching into the neighbour: toward the body from the
                # lower segment, away from it from the upper
                d = -c["normal"] if c["lower"] == bone else c["normal"]
                rings, tip, fmin, pulled, dense = knuckle(P, c0, d, bvh, V, T)
                base = list(L)
                prev = base
                for R in rings:
                    ids = list(range(len(Vk), len(Vk) + len(R)))
                    Vk = np.vstack([Vk, R])
                    Nk = np.vstack([Nk, np.zeros_like(R)])
                    m = len(prev)
                    for i in range(m):
                        j = (i + 1) % m
                        Fl.append([prev[j], prev[i], ids[i]])
                        Fl.append([prev[j], ids[i], ids[j]])
                        J += [2, 2]
                    prev = ids
                ti = len(Vk)
                Vk = np.vstack([Vk, tip[None]])
                Nk = np.vstack([Nk, np.zeros((1, 3))])
                m = len(prev)
                for i in range(m):
                    Fl.append([prev[(i + 1) % m], prev[i], ti])
                    J.append(2)
                info.append(dict(cut=c["name"], kind="knuckle", base_vertices=len(L), area_cm2=round(area * 1e4, 1),
                                 reach_cm=round(float(np.linalg.norm(tip - c0)) * 100, 1), smallest_radial_factor=round(fmin, 3),
                                 vertices_pulled_in=pulled, triangle_check=dense,
                                 joint_offset_from_centre_cm=round(float(np.linalg.norm(np.asarray(c["point"]) - c0)) * 100, 1)))
            else:
                # a small extra loop on the cut (a crust flake cut through): a flat cap, triangulated below
                Fl.append(list(reversed(L)))
                J.append(1)
                info.append(dict(cut=c["name"], kind="cap", base_vertices=len(L), area_cm2=round(area * 1e4, 1)))
        # triangulate the caps (concave polygons) and make the winding consistent and outward
        bmk = bmesh.new()
        for p in Vk:
            bmk.verts.new(p)
        bmk.verts.ensure_lookup_table()
        jl = bmk.faces.layers.int.new("joint")
        for f, j in zip(Fl, J):
            ff = bmk.faces.new([bmk.verts[i] for i in f])
            ff[jl] = j
        res = bmesh.ops.triangulate(bmk, faces=[f for f in bmk.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
        bmesh.ops.recalc_face_normals(bmk, faces=bmk.faces[:])
        bmk.normal_update()
        bmk.verts.index_update()
        bmk.faces.index_update()
        # loop normals: outer faces keep the uncut limb's vertex normals; caps flat; knuckles smooth on their own
        kn_n = np.zeros((len(Vk), 3))
        for f in bmk.faces:
            if f[jl] == 2:
                for v in f.verts:
                    kn_n[v.index] += np.array(f.normal) * f.calc_area()
        kn_n /= np.maximum(np.linalg.norm(kn_n, axis=1, keepdims=True), 1e-12)
        base_off = sum(len(v) for v in outV)
        for f in bmk.faces:
            outF.append([v.index + base_off for v in f.verts])
            outJ.append(int(f[jl]))
            for v in f.verts:
                if f[jl] == 0:
                    outN.append(Nk[v.index] / max(np.linalg.norm(Nk[v.index]), 1e-12))
                elif f[jl] == 1:
                    outN.append(np.array(f.normal))
                else:
                    outN.append(kn_n[v.index])
        outV.append(np.array([v.co[:] for v in bmk.verts]))
        outP.append(np.full(len(bmk.verts), k, np.int32))
        tri = len(bmk.faces)
        oe = sum(1 for e in bmk.edges if not e.is_manifold)
        bmk.free()
        pieces.append(dict(name=bone, bone=bone, hd=key))
        rep[bone] = dict(triangles=tri, non_manifold_edges=oe, closures=info)
    return (np.vstack(outV), outF, np.array(outN), np.concatenate(outP), np.array(outJ, np.int32), pieces, rep)


# ----------------------------------------------------------------------------- MeshParts

def make_meshpart(name, V, F, piece, pieces, coll, joint=None, loop_normals=None, extra=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in V], [], [tuple(int(i) for i in f) for f in F])
    me.update()
    a = me.attributes.new("piece", "INT", "POINT")
    a.data.foreach_set("value", np.asarray(piece, np.int32))
    j = me.attributes.new("joint", "INT", "FACE")
    j.data.foreach_set("value", np.zeros(len(F), np.int32) if joint is None else np.asarray(joint, np.int32))
    for k, (dom, vals) in (extra or {}).items():
        at = me.attributes.new(k, "FLOAT", dom)
        at.data.foreach_set("value", np.asarray(vals, np.float32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if loop_normals is not None:
        me.normals_split_custom_set([tuple(n) for n in loop_normals])
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob["pieces"] = json.dumps(pieces)
    return ob


def unwrap(ob, margin=UV_MARGIN):
    """Smart UV project, outer faces and hidden faces (caps, knuckles) unwrapped apart, every island at the
    same texel density except the hidden ones (HIDDEN_UV_SCALE), packed into 0-1."""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    jv = np.zeros(len(me.polygons), np.int32)
    me.attributes["joint"].data.foreach_get("value", jv)
    CM.activate(ob)
    groups = [jv == 0] + ([jv > 0] if (jv > 0).any() else [])
    for sel in groups:
        me.polygons.foreach_set("select", sel)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type="FACE")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                                 scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    me.polygons.foreach_set("select", np.ones(len(me.polygons), bool))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    if (jv > 0).any():
        uv = np.zeros(len(me.loops) * 2)
        me.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        lp = np.zeros(len(me.loops), np.int32)
        for p in me.polygons:
            lp[p.loop_start:p.loop_start + p.loop_total] = p.index
        hid = jv[lp] > 0
        uv[hid] *= HIDDEN_UV_SCALE
        me.uv_layers[0].data.foreach_set("uv", uv.reshape(-1))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin=margin, margin_method="FRACTION", rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")


def main():
    t0 = time.time()
    assert CM.md5(CM.HD) == CM.HD_MD5, "the final high-detail model is not V17 C's file"
    os.makedirs(CM.WORK, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    coll = bpy.data.collections.new("GreenStalkerV17_Game")
    sc.collection.children.link(coll)
    work = bpy.data.collections.new("work")
    sc.collection.children.link(work)
    hd = load_objects(CM.HD, [p[0] for p in HEAD_PIECES] + [CM.HD_RIG])
    rig = hd[CM.HD_RIG]
    facts = hd_rig_facts(rig, hd)
    CM.save_json("hd_rig.json", facts)
    log("V17 C head rig:", {k: v for k, v in facts.items() if k in ("Neck", "Head", "Jaw")}, facts["jaw_actions_about_local_x"])
    report = dict(meshparts={}, pieces={})
    parts = {g: [] for g in RIG.GROUPS}          # MeshPart -> [(V, T, piece dict, extra per-vertex dict)]
    # ---- head, jaw, eyes: V17 C's own pieces, decimated
    cheek_src = hd["CheekWalls_HD"]
    for hdname, piece, group, bone, budget, voxel in HEAD_PIECES:
        V, T = world_arrays(hd[hdname])
        sides = [("", V, T, bone)]
        if bone == "Eye":
            sides = []
            for side, nm in ((True, "Left"), (False, "Right")):
                keep = (V[T].mean(1)[:, 0] > 0) == side
                sides.append((nm, V, T[keep], nm + "Eye"))
        for nm, Vs, Ts, b in sides:
            used = np.unique(Ts)
            remap = -np.ones(len(Vs), np.int64)
            remap[used] = np.arange(len(used))
            ob = new_object(f"{nm}{piece}_dec", Vs[used], remap[Ts], work)
            n0 = len(Ts)
            if voxel:
                md = ob.modifiers.new("remesh", 'REMESH')
                md.mode, md.voxel_size, md.adaptivity = 'VOXEL', voxel, 0.0
                CM.activate(ob)
                bpy.ops.object.modifier_apply(modifier="remesh")
                CM.triangulate(ob)
            CM.decimate_to(ob, budget // len(sides))
            nd = CM.clean_degenerate(ob)
            oe, de = CM.open_edges(ob.data)
            if oe:
                CM.fill_holes(ob)
                CM.clean_degenerate(ob)
                oe2, de = CM.open_edges(ob.data)
            else:
                oe2 = 0
            Vd, Td = CM.mesh_arrays(ob.data)
            extra = {}
            if b == "Cheek":
                # V17 C's head-to-jaw weights, from the nearest high-detail vertex
                me = cheek_src.data
                gj = cheek_src.vertex_groups["Jaw"].index
                wj = np.zeros(len(me.vertices))
                for v in me.vertices:
                    for g in v.groups:
                        if g.group == gj:
                            wj[v.index] = g.weight
                Vh, _ = world_arrays(cheek_src)
                dist, idx = cKDTree(Vh).query(Vd)
                extra["jaww"] = wj[idx]
                report["pieces"][nm + piece] = dict(cheek_weight_transfer_max_distance_mm=round(float(dist.max()) * 1000, 2))
            parts[group].append((Vd, Td, dict(name=nm + piece, bone=b, hd=hdname[:-3]), extra))
            report["pieces"].setdefault(nm + piece, {}).update(dict(hd_triangles=int(n0), voxel_remesh_mm=voxel and voxel * 1000,
                                                                    triangles=len(Td), open_edges_before=oe,
                                                                    open_edges=oe2, degenerate_removed=nd, bone=b))
            log(f"  {nm}{piece}: {n0:,} -> {len(Td):,} triangles (open edges {oe} -> {oe2})")
            bpy.data.objects.remove(ob)
    # ---- the body: V3's game meshes (studs -> metres)
    v3 = load_objects(CM.V3_GAME, list(BODY_V3.values()))
    limbs = {}
    for key, v3name in BODY_V3.items():
        V, T = world_arrays(v3[v3name], RIG.STUD)
        oe, de = CM.open_edges(bpy.data.objects[v3name].data)
        report["pieces"][key + "_v3"] = dict(triangles=len(T), open_edges=oe, doubled_edges=de)
        if key == "Torso":
            parts["Torso"].append((V, T, dict(name="Torso", bone="Torso", hd="Torso"), {}))
        else:
            side = 1 if key.startswith("Left") else -1
            kind = "Arm" if key.endswith("Arm") else "Leg"
            limbs[key] = segment_limb(key, V, T, side, kind)
            log(f"  {key}: cut into {[p['name'] for p in limbs[key][5]]}: "
                + "; ".join(f"{b} {r['triangles']} tris {r['closures']}" for b, r in limbs[key][6].items() if b != "cuts"))
    for o in list(bpy.data.objects):
        if o.name not in (c.name for c in coll.objects):
            bpy.data.objects.remove(o)
    for blk in (bpy.data.actions, bpy.data.armatures, bpy.data.materials):
        for d in list(blk):
            blk.remove(d)
    # ---- the MeshParts
    obs = {}
    for g in RIG.GROUPS:
        if g in limbs:
            V, F, N, P, Jf, pieces, rep = limbs[g]
            ob = make_meshpart(RIG.MESHES[g], V, F, P, pieces, coll, joint=Jf, loop_normals=N)
            report["pieces"][g] = rep
        else:
            Vs, Fs, Ps, pieces, ex = [], [], [], [], {}
            n = 0
            for i, (V, T, pc, extra) in enumerate(parts[g]):
                Vs.append(V)
                Fs.append(T + n)
                Ps.append(np.full(len(V), i, np.int32))
                pieces.append(pc)
                for k, vals in extra.items():
                    ex.setdefault(k, []).append((n, vals))
                n += len(V)
            V = np.vstack(Vs)
            extra = {}
            for k, lst in ex.items():
                arr = np.zeros(len(V))
                for off, vals in lst:
                    arr[off:off + len(vals)] = vals
                extra[k] = ("POINT", arr)
            ob = make_meshpart(RIG.MESHES[g], V, np.vstack(Fs), np.concatenate(Ps), pieces, coll, extra=extra)
        unwrap(ob, margin=UV_MARGIN if g != "Eyes" else 0.02)
        oe, de = CM.open_edges(ob.data)
        me = ob.data
        report["meshparts"][ob.name] = dict(triangles=len(me.polygons), vertices=len(me.vertices), open_edges=oe, doubled_edges=de,
                                            pieces=[p["name"] for p in json.loads(ob["pieces"])], uv=CM.uv_stats(me))
        obs[g] = ob
        log(f"  {ob.name}: {len(me.polygons):,} triangles, open edges {oe}, doubled {de}, uv {CM.uv_stats(me)}")
    bpy.data.collections.remove(work)
    report["triangles_total"] = int(sum(v["triangles"] for v in report["meshparts"].values()))
    report["largest_meshpart"] = max(v["triangles"] for v in report["meshparts"].values())
    report["knuckle"] = dict(phi=KNUCKLE_PHI, depth=KNUCKLE_DEPTH, lateral=KNUCKLE_LATERAL, margin_m=KNUCKLE_MARGIN)
    CM.save_json("game_mesh.json", report)
    bpy.ops.wm.save_as_mainfile(filepath=CM.MESHES_BLEND, compress=True)
    assert CM.md5(CM.HD) == CM.HD_MD5
    log(f"saved {CM.MESHES_BLEND}: {report['triangles_total']:,} triangles, largest MeshPart {report['largest_meshpart']:,} "
        f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()

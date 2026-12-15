"""Green Stalker V12 - the jaw's clearances, checked on the saved model in each jaw position (V9's to V11's
check, on V12's file: V12 changes only the eyeballs and the pupils; the skull the teeth are checked
against is V10's, carried over unchanged).

    bvenv/bin/python green_stalker_v12/src/gs12_checks.py

For each position (posed through the rig's actions Jaw_Neutral, Jaw_PartlyOpen, Jaw_FullyOpen): does
any tooth pass into another tooth, a gum, the tongue, the mandible, the skull or (new in V8) the cheek
walls, and does the lower jaw (mandible, lower teeth, lower gum) pass into the body - the neck and
chest - as it swings open?  Each tooth is one closed piece of TeethUpper_HD / TeethLower_HD (split by
connectivity) and a vertex inside a tooth's convex hull counts as a collision; for the body, a vertex
more than 3 mm inside its (closed) surface.  Also: the smallest gap between the upper and the lower
teeth, and the height between the front upper teeth's tips and the front lower teeth's tips
(negative: the rows overlap, the teeth interlocked - the closed mouth).
Writes analysis/jaw_clearance.json.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs12_head as H                                 # (puts V3's src on the path)
import numpy as np
import bpy
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay, cKDTree

ROOT = os.path.dirname(HERE)
FILE = os.environ.get("GS12_OUT", os.path.join(ROOT, "model", "green_stalker_v12_highdetail.blend"))
OUT = os.environ.get("GS12_CHECKS", os.path.join(ROOT, "analysis", "jaw_clearance.json"))
RIG = os.environ.get("GS12_RIG", "GreenStalkerV12_HeadRig")


def posed(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = ob.evaluated_get(dg)
    me = oe.to_mesh()
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    oe.to_mesh_clear()
    return co.reshape(-1, 3)


def pieces(ob):
    """Vertex index arrays of the object's connected pieces (one per tooth)."""
    me = ob.data
    lv = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lv)
    tri = lv.reshape(-1, 3)
    n = len(me.vertices)
    E = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    nc, lab = connected_components(sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)), directed=False)
    return [np.nonzero(lab == c)[0] for c in range(nc)]


def inside(tooth_pts, P):
    lo, hi = tooth_pts.min(0) - 1e-4, tooth_pts.max(0) + 1e-4
    m = np.all((P > lo) & (P < hi), 1)
    if not m.any():
        return 0
    return int((Delaunay(tooth_pts).find_simplex(P[m]) >= 0).sum())


def _crossings(tree, p, d):
    from mathutils import Vector
    o, n = Vector(p), 0
    while n < 400:
        loc, nrm, idx, dist = tree.ray_cast(o, d)
        if loc is None:
            break
        n += 1
        o = loc + d * 1e-5
    return n


def inside_body(body, P, tol=0.003):
    """How many of the points lie more than `tol` inside the body's (closed) surface, and the deepest
    (m).  Inside = an odd number of surface crossings along at least two of three rays (parity; the
    sign of the nearest face's normal is not reliable away from the surface)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(body, dg)
    lo, hi = np.array(body.bound_box).min(0) - 0.01, np.array(body.bound_box).max(0) + 0.01
    dirs = (Vector((0.0, 0.0, 1.0)), Vector((0.0, -1.0, 0.0)), Vector((0.577, 0.577, -0.577)))
    n, deepest = 0, 0.0
    for p in P[np.all((P > lo) & (P < hi), 1)]:
        loc, nrm, _, dist = tree.find_nearest(Vector(p))
        if loc is None or dist < tol:
            continue
        if sum(_crossings(tree, p, d) % 2 for d in dirs) >= 2:
            n += 1
            deepest = max(deepest, dist)
    return n, deepest


def main():
    bpy.ops.wm.open_mainfile(filepath=FILE)
    ao = bpy.data.objects[RIG]
    obs = {k: bpy.data.objects[k + "_HD"] for k in ("TeethUpper", "TeethLower", "GumUpper", "GumLower", "Tongue", "Mandible", "Skull", "CheekWalls")}
    up_pieces, lo_pieces = pieces(obs["TeethUpper"]), pieces(obs["TeethLower"])
    doc = __doc__.strip().split("\n\n")
    report = dict(command=doc[1].strip(), method=" ".join(doc[2].split()), upper_teeth=len(up_pieces), lower_teeth=len(lo_pieces), positions={})
    for pos, deg in H.JAW_POSES.items():
        ao.animation_data.action = bpy.data.actions["Jaw_" + pos]
        bpy.context.scene.frame_set(1)
        X = {k: posed(o) for k, o in obs.items()}
        up = [X["TeethUpper"][i] for i in up_pieces]
        lo = [X["TeethLower"][i] for i in lo_pieces]
        hits = {}
        for name, teeth, others in (("upper teeth vs lower teeth", up, X["TeethLower"]),
                                    ("upper teeth vs lower gum", up, X["GumLower"]),
                                    ("upper teeth vs tongue", up, X["Tongue"]),
                                    ("upper teeth vs mandible", up, X["Mandible"]),
                                    ("lower teeth vs upper teeth", lo, X["TeethUpper"]),
                                    ("lower teeth vs upper gum", lo, X["GumUpper"]),
                                    ("lower teeth vs skull", lo, X["Skull"]),
                                    ("upper teeth vs cheek walls", up, X["CheekWalls"]),
                                    ("lower teeth vs cheek walls", lo, X["CheekWalls"])):
            hits[name] = sum(inside(t, others) for t in teeth)
        body = bpy.data.objects["Torso_HD"]
        into_body = {}
        for k in ("Mandible", "TeethLower", "GumLower"):
            n, deep = inside_body(body, X[k])
            into_body[k] = dict(vertices=n, deepest_mm=round(deep * 1000, 1))
        gap = float(cKDTree(X["TeethUpper"]).query(X["TeethLower"])[0].min())
        tips_up = np.array([t[np.argmin(t[:, 2])] for t in up])
        tips_lo = np.array([t[np.argmax(t[:, 2])] for t in lo])
        front_up = tips_up[np.argsort(tips_up[:, 1])[:4]]
        front_lo = tips_lo[np.argsort(tips_lo[:, 1])[:4]]
        report["positions"][pos] = dict(degrees=deg, degrees_from_closed=deg + H.REST_OPEN, vertices_inside_another_piece=hits,
                                        collisions=int(sum(hits.values())),
                                        lower_jaw_into_body_more_than_3mm=into_body,
                                        smallest_gap_upper_lower_teeth_mm=round(gap * 1000, 1),
                                        front_tips_vertical_gap_mm=round(float(front_up[:, 2].mean() - front_lo[:, 2].mean()) * 1000, 1))
        print(f"[gs12_checks] {pos}: {int(sum(hits.values()))} collisions, smallest tooth gap {gap * 1000:.1f} mm, "
              f"into the body: {into_body}", flush=True)
    json.dump(report, open(OUT, "w"), indent=1)
    print("[gs12_checks] wrote", OUT, flush=True)


if __name__ == "__main__":
    main()

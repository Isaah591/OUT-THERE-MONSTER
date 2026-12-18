"""Green Stalker V15 - checks on one exploration's head, measured from gs15_head (no Blender).

    GS15_EXPLORATION=<V10|A|B|C|D> bvenv/bin/python green_stalker_v15/src/gs15_check.py
        -> green_stalker_v15/analysis/check_<X>.json

What it measures:
* The teeth at the jaw's rest (the rig's Jaw_Neutral; the jaw actions only open it further):
  - every upper tooth against every lower one: whether any vertex of one lies inside the other
    (convex hull, both ways), and how close the two rows come;
  - the outer half of each tooth against the other jaw: how far into the lower jaw's bone, its plating
    and its gum any upper tooth reaches, and how far into the skull, its plating and the upper gum any
    lower tooth reaches (field values at the teeth's vertices; negative = inside, mm);
  - each tooth, from a fifth of the way down, against its own jaw (its deepest point inside the jaw's bone
    or plating); and, more than 6 mm past the gum line, whether any of it comes through the plating
    brought down over the teeth (B, C, D): the vertices inside it.
* The eyes:
  - the eyeballs clear of the skull's bone (the skull's field over each sphere: its least value);
  - each pupil seen from the front inside its opening's outline (open_polar: rho < 1).
* The rig's three jaw positions turn the lower jaw's pieces as gs15_build checks; this script does not
  repeat that.
* The head's triangle counts per piece, from the build report (analysis/build_<X>.json).
"""
import os, sys, json, time
import numpy as np
from scipy.spatial import Delaunay, cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
EXPL = os.environ.get("GS15_EXPLORATION", "V10")
import gs15_head as H                       # noqa: E402  (reads GS15_EXPLORATION)
import gs15_explorations as X               # noqa: E402

V15 = os.path.dirname(HERE)
NAME = "V10check" if EXPL == "V10" else EXPL


def tooth_meshes(which):
    spec, sg = (H.UPPER, -1.0) if which == "upper" else (H.LOWER, 1.0)
    out = []
    for sp in spec:
        V, F, a = H.tooth_mesh(sp, np.array([0.0, 0.0, sg]))
        if which == "lower":
            V = H.to_open(V, H.REST_OPEN)
        out.append((V, a["tt"]))
    return out


def teeth_cross(up, lo):
    """Pairs (upper i, lower j) whose meshes overlap (a vertex of one inside the other's hull), and the
    rows' least distance apart (vertex to vertex)."""
    hulls_u = [Delaunay(V) for V, _ in up]
    hulls_l = [Delaunay(V) for V, _ in lo]
    pairs = []
    for i, (Vu, _) in enumerate(up):
        bu = Vu.min(0), Vu.max(0)
        for j, (Vl, _) in enumerate(lo):
            bl = Vl.min(0), Vl.max(0)
            if np.any(bu[1] < bl[0]) or np.any(bl[1] < bu[0]):
                continue
            if (hulls_u[i].find_simplex(Vl) >= 0).any() or (hulls_l[j].find_simplex(Vu) >= 0).any():
                pairs.append((i, j))
    Pu = np.vstack([V for V, _ in up])
    Pl = np.vstack([V for V, _ in lo])
    gap = float(cKDTree(Pu).query(Pl)[0].min())
    return pairs, gap


def into_other_jaw(up, lo):
    """How far (m, most negative field) the outer half of the teeth reach into the other jaw's pieces."""
    tips_u = np.vstack([V[tt > 0.5] for V, tt in up])
    tips_l = np.vstack([V[tt > 0.5] for V, tt in lo])
    # the lower jaw's pieces are modelled closed: take the upper teeth into that frame
    q = H.to_closed(tips_u, H.REST_OPEN)
    # ... and each row's teeth below their gum (a fifth of the way down and on) against their own jaw's
    # plating and bone: where the plating hangs over the teeth (B, C, D) a tooth must not come through it
    mid_u = np.vstack([V[tt > 0.2] for V, tt in up])
    mid_l = H.to_closed(np.vstack([V[tt > 0.2] for V, tt in lo]), H.REST_OPEN)
    res = dict(upper_into_mandible=float(H.mandible_field(q).min()),
               upper_into_lower_gum=float(H.gum_lower_field(q).min()),
               lower_into_skull=float(H.skull_field(tips_l).min()),
               lower_into_upper_gum=float(H.gum_upper_field(tips_l).min()),
               upper_into_own_plating=float(H.skull_field(mid_u).min()),
               lower_into_own_plating=float(H.mandible_field(mid_l).min()))
    out = {k: round(v * 1000.0, 1) for k, v in res.items()}       # mm
    # ... split: where the teeth's tops run up into bone at the gum (hidden), and where a tooth would come
    # through the plating hanging over it - more than 6 mm past its gum line (vertices inside, and the deepest)
    zg_u = H.UPA.zat(np.minimum(mid_u[:, 1], 0.0), mid_u[:, 0])
    zg_l = H.LOA.zat(np.minimum(mid_l[:, 1], 0.0), mid_l[:, 0])
    hang_u = mid_u[mid_u[:, 2] < zg_u - 0.006]
    hang_l = mid_l[mid_l[:, 2] > zg_l + 0.006]
    fu, fl = H.skull_field(hang_u), H.mandible_field(hang_l)
    out["upper_through_hanging_plate"] = dict(vertices_inside=int((fu < 0).sum()), of=len(fu), deepest_mm=round(float(min(fu.min(), 0.0)) * 1000.0, 1))
    out["lower_through_rising_plate"] = dict(vertices_inside=int((fl < 0).sum()), of=len(fl), deepest_mm=round(float(min(fl.min(), 0.0)) * 1000.0, 1))
    return out


def eyes():
    out = {}
    for c, sx in zip(H.eye_centres(), (1, -1)):
        r = H._ps(H.EYE["r"], sx)
        V, _ = H.H3.sphere_mesh(c, r, 24, 16)
        f = H.skull_field(V)
        out["left" if sx > 0 else "right"] = dict(centre=[round(float(v), 4) for v in c], radius=r,
                                                  depth_behind_face=H._ps(H.EYE["depth"], sx),
                                                  least_clearance_mm=round(float(f.min()) * 1000.0, 1))
    for p, sx in zip(H.pupil_centres(), (1, -1)):
        rho, vn, th = H.open_polar(p[None, :], sx)
        side = "left" if sx > 0 else "right"
        out[side]["pupil"] = [round(float(v), 4) for v in p]
        out[side]["pupil_in_opening_rho"] = round(float(rho[0]), 3)
        out[side]["pupil_height_in_opening"] = round(float(vn[0]), 3)    # share of the outline's radius above its centre
    return out


def main():
    t0 = time.time()
    up, lo = tooth_meshes("upper"), tooth_meshes("lower")
    pairs, gap = teeth_cross(up, lo)
    res = dict(exploration=EXPL, name=X.NAMES[EXPL], changes=X.changed(EXPL) if EXPL != "V10" else [],
               rest_open_degrees=H.REST_OPEN,
               teeth=dict(upper=len(up), lower=len(lo),
                          upper_lengths_cm=sorted(round(t["L"] * 100.0, 1) for t in H.UPPER),
                          lower_lengths_cm=sorted(round(t["L"] * 100.0, 1) for t in H.LOWER),
                          crossing_pairs_at_rest=len(pairs), rows_least_gap_mm=round(gap * 1000.0, 1),
                          tips_into_other_jaw_mm=into_other_jaw(up, lo)),
               eyes=eyes())
    rep = os.path.join(V15, "analysis", f"build_{NAME}.json")
    if os.path.exists(rep):
        b = json.load(open(rep))
        res["head_triangles_per_piece"] = b.get("head_triangles_per_piece")
        res["head_triangles"] = b.get("head_triangles")
        res["new_materials"] = b.get("new_materials")
        res["eye_bones_moved"] = b.get("eye_bones_moved")
    res["seconds"] = round(time.time() - t0)
    out = os.path.join(V15, "analysis", f"check_{NAME}.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("teeth", "eyes")}, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()

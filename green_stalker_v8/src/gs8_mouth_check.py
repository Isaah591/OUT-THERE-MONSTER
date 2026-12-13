"""Green Stalker V8 - the mouth measured: its dark from the front against the concept's, the teeth's
irregularity against V7's, and the skull outside the mouth against V7's.

    bvenv/bin/python green_stalker_v8/src/gs8_mouth_check.py       (after gs8_render.py closeups)

1. The mouth's dark, from the front - the close-up front renders in each jaw position
   (renders/closeups/V8_<position>_front.png, and V7's own, green_stalker_v7/renders/closeups) and the
   concept-front, whose mouth is open - on gs8_concept's frame (one head width, from the middle across
   and from the top of the crown down): the dark under the eyes (luminance under gs8_concept.THR, as the
   eye openings are traced), split from the teeth and the bone round it by eroding 2 px and growing
   back; its largest piece between the eyes and the chin.  Its width and height in head widths and in
   centimetres (one head width = gs8_concept.HW_M), its height over its width, its area, where it is
   widest (down from its top, as a share of its height), and the share of its outline - its convex
   hull - that is dark (the rest is the teeth and bone in it: how much the dark dominates the mouth).
2. The teeth (gs8_head's specs, V7's for comparison): how many on each side of each jaw; lengths and
   thicknesses (range, median, coefficient of variation); the gaps between neighbours along the arch
   (spread); how far the two sides differ (count, mean length); snapped, worn and long ones.
3. The skull outside the mouth: how far each vertex of V8's Skull_HD lies from V7's surface (rest
   pose), by region - the eyes and the forehead (above the openings' lower edges), the crown, the back,
   the temples' rear - and the upper jaw, which V8 rebuilds.  The decimation alone moves vertices up to
   about a millimetre (V7's README).
Writes analysis/mouth_check.json.
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import gs8_head as H                                 # (puts V3's src on the path)
import gs8_concept as K
from PIL import Image

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V7SRC = os.path.join(REPO, "green_stalker_v7", "src")
CLOSE = os.path.join(ROOT, "renders", "closeups")
V7_CLOSE = os.path.join(REPO, "green_stalker_v7", "renders", "closeups")
V7_HD = os.path.join(REPO, "green_stalker_v7", "model", "green_stalker_v7_highdetail.blend")
V8_HD = os.environ.get("GS8_OUT", os.path.join(ROOT, "model", "green_stalker_v8_highdetail.blend"))
OUT = os.path.join(ROOT, "analysis", "mouth_check.json")
WINDOW = dict(across=(-0.30, 0.30), down=(0.62, 1.45))      # where the mouth's dark is looked for (head widths)


# ----------------------------------------------------------------------------- 1. the mouth's dark

def mouth_dark(im, frame, thr):
    """The mouth's dark region (bool, px) in an image on `frame` (gs8_concept.FRAMES)."""
    m = K.lum(im) < thr
    er = ~K._shift_or(~m, K.CUT)
    w, cx, top = frame
    H_, W_ = m.shape
    ys, xs = np.mgrid[0:H_, 0:W_]
    a, d = (xs + 0.5 - cx) / w, (ys + 0.5 - top) / w
    win = (a > WINDOW["across"][0]) & (a < WINDOW["across"][1]) & (d > WINDOW["down"][0]) & (d < WINDOW["down"][1])
    er &= win
    best, seen = None, np.zeros_like(er)
    for y, x in zip(*np.nonzero(er)):
        if seen[y, x]:
            continue
        reg = K.flood(er, (x, y))
        seen |= reg
        if best is None or reg.sum() > best.sum():
            best = reg
    if best is None:
        return np.zeros_like(m)
    return K._shift_or(best, K.CUT) & m & win


def describe_mouth(reg, frame):
    if not reg.any():
        return None
    w = frame[0]
    u = K.to_units(reg, frame)
    ys, xs = np.nonzero(reg)
    rows = np.unique(ys)
    widths = np.array([xs[ys == y].max() - xs[ys == y].min() + 1 for y in rows])
    wide_at = float((rows[np.argmax(widths)] - rows.min()) / max(rows.max() - rows.min(), 1))
    width, height = float(u[:, 0].max() - u[:, 0].min()), float(u[:, 1].max() - u[:, 1].min())
    return dict(across=[round(float(u[:, 0].min()), 3), round(float(u[:, 0].max()), 3)],
                down=[round(float(u[:, 1].min()), 3), round(float(u[:, 1].max()), 3)],
                width_hw=round(width, 3), height_hw=round(height, 3),
                width_cm=round(width * K.HW_M * 100, 1), height_cm=round(height * K.HW_M * 100, 1),
                height_over_width=round(height / width, 2), area_hw2=round(float(reg.sum()) / w ** 2, 4),
                widest_at=round(wide_at, 2), dark_share_of_outline=round(K.solidity(reg), 3))


def dark_section():
    out = {}
    con = K.concept_front()
    reg = mouth_dark(con, K.FRAMES["concept"], K.THR["concept"])
    out["concept (mouth open)"] = describe_mouth(reg, K.FRAMES["concept"])
    regs = {"concept": reg}
    for tag, d in (("V8", CLOSE), ("V7", V7_CLOSE)):
        for pos in H.JAW_POSES:
            p = os.path.join(d, f"{tag}_{pos}_front.png")
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            r = mouth_dark(im, K.FRAMES["front"], K.THR["render"])
            out[f"{tag} {pos}"] = describe_mouth(r, K.FRAMES["front"])
            regs[f"{tag} {pos}"] = r
    return out, regs


# ----------------------------------------------------------------------------- 2. the teeth

def _cv(a):
    a = np.asarray(a, float)
    return round(float(a.std() / a.mean()), 3)


def teeth_stats(specs, arch):
    """Statistics of one jaw's teeth (gs8_head / gs7_head spec dicts)."""
    L = np.array([t["L"] * (t["broken"] or t.get("wear", 0.0) or 1.0) for t in specs])     # as they stand
    r = np.array([t["r0"] for t in specs])
    s = np.array([H.arch_s(arch, np.array([t["p"][0]]), np.array([t["p"][1]]))[0] for t in specs])
    order = np.argsort(s)
    gaps = np.diff(s[order])
    side = np.sign([t["p"][0] for t in specs])
    out = dict(count=int(len(specs)), right=int((side < 0).sum()), left=int((side > 0).sum()),
               length_mm=dict(min=round(L.min() * 1000, 1), median=round(float(np.median(L)) * 1000, 1), max=round(L.max() * 1000, 1), cv=_cv(L)),
               base_radius_mm=dict(min=round(r.min() * 1000, 2), max=round(r.max() * 1000, 2), cv=_cv(r)),
               gap_mm=dict(min=round(gaps.min() * 1000, 1), median=round(float(np.median(gaps)) * 1000, 1), max=round(gaps.max() * 1000, 1), cv=_cv(gaps)),
               snapped=int(sum(1 for t in specs if t["broken"])), worn=int(sum(1 for t in specs if t.get("wear", 0.0))),
               long_fangs=int(sum(1 for t in specs if t.get("fang", False))),
               mean_length_right_vs_left_mm=[round(float(L[side < 0].mean()) * 1000, 1), round(float(L[side > 0].mean()) * 1000, 1)])
    return out


def teeth_section():
    sys.path.insert(0, V7SRC)
    import gs7_head as H7
    return {"V8": dict(upper=teeth_stats(H.UPPER, H.UPA), lower=teeth_stats(H.LOWER, H.LOA)),
            "V7": dict(upper=teeth_stats(H7.UPPER, H7.UPA), lower=teeth_stats(H7.LOWER, H7.LOA))}


# ----------------------------------------------------------------------------- 3. the skull outside the mouth

REGIONS = {   # head frame: x across, y back, z up; w = depth behind the face's front
    "eyes and forehead (above the openings' lower edges)": lambda x, y, z, w: (z > -0.055) & (w < 0.25),
    "crown": lambda x, y, z, w: z > 0.17,
    "back": lambda x, y, z, w: w > 0.25,
    "temples' rear": lambda x, y, z, w: (np.abs(x) > 0.15) & (w > 0.12),
    "upper jaw and muzzle (rebuilt)": lambda x, y, z, w: (z < -0.055) & (w < 0.25),
}


def skull_section():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import gs3_body as B
    import gs3_sdf as S

    def rest(path, name="Skull_HD"):
        bpy.ops.wm.open_mainfile(filepath=path)
        me = bpy.data.objects[name].data
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        lv = np.zeros(len(me.loops), np.int64)
        me.loops.foreach_get("vertex_index", lv)
        return co.reshape(-1, 3), lv.reshape(-1, 3)

    V7, F7 = rest(V7_HD)
    V8, _ = rest(V8_HD)
    tree = BVHTree.FromPolygons([tuple(v) for v in V7], F7.tolist())
    dist = np.array([tree.find_nearest(Vector(tuple(p)))[3] for p in V8])
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    Q = ((V8 - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    w = y - H.face_y(z, x)
    out = {}
    for name, f in REGIONS.items():
        m = f(x, y, z, w)
        d = dist[m]
        out[name] = dict(vertices=int(m.sum()), moved_over_1mm=round(float((d > 0.001).mean()), 4),
                         moved_over_3mm=round(float((d > 0.003).mean()), 4), max_mm=round(float(d.max()) * 1000, 2))
        print(f"[gs8_mouth_check] {name}: {m.sum()} vertices, over 1 mm {out[name]['moved_over_1mm']:.2%}, "
              f"over 3 mm {out[name]['moved_over_3mm']:.2%}, max {out[name]['max_mm']} mm", flush=True)
    return out


def main(parts=("dark", "teeth", "skull")):
    res = dict(about=__doc__.strip().split("\n\n", 1)[1])
    if os.path.exists(OUT):
        old = json.load(open(OUT))
        res.update({k: v for k, v in old.items() if k != "about"})
    if "dark" in parts:
        res["mouth_dark_from_the_front"], _ = dark_section()
        for k, v in res["mouth_dark_from_the_front"].items():
            print(f"[gs8_mouth_check] {k}: {v}", flush=True)
    if "teeth" in parts:
        res["teeth"] = teeth_section()
        print(json.dumps(res["teeth"], indent=1), flush=True)
    if "skull" in parts:
        res["skull_V8_vs_V7_by_region"] = skull_section()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    print("[gs8_mouth_check] wrote", OUT, flush=True)


if __name__ == "__main__":
    main(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("dark", "teeth", "skull"))

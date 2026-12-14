"""Green Stalker V9 - the mouth measured: its dark from the front against the concept's (V7's, V8's and
V9's), the teeth against V7's and V8's, and the skull outside the mouth and the eyes against V7's.

    bvenv/bin/python green_stalker_v9/src/gs9_mouth_check.py       (after gs9_render.py closeups and eyes)

1. The mouth's dark, from the front - the close-up front renders in each jaw position
   (renders/closeups/V9_<position>_front.png, V8's and V7's own, green_stalker_v8/renders/closeups and
   green_stalker_v7/renders/closeups) and the concept-front, whose mouth is open - on gs9_concept's
   frame (one head width, from the middle across and from the top of the crown down): the dark under
   the eyes (luminance under gs9_concept.THR, as the eye openings are traced), split from the teeth and
   the bone round it by eroding 2 px and growing back; its largest piece between the eyes and the
   chin, and (V9) between the mouth's outermost upper teeth (across_for: on the models projected
   through the front close-up camera, on the concept read off the picture), so the dark beside the
   mouth - V9's cheek walls are black at the front - is not counted as the mouth's.  Its width and
   height in head widths and in centimetres (one head width = gs9_concept.HW_M),
   its height over its width, its area, where it is widest (down from its top, as a share of its
   height), and the share of its outline - its convex hull - that is dark (the rest is the teeth and
   bone in it: how much the dark dominates the mouth).  Long teeth crossing a render's mouth split its
   dark into pieces, and the largest is measured; so also, for each render, the share of the concept's
   mouth dark - laid on the render at the same head width - that is dark on it
   (dark_over_concepts_mouth).
2. The teeth (gs9_head's specs; V7's and V8's for comparison): how many on each side of each jaw;
   lengths and thicknesses (range, median, coefficient of variation); the gaps between neighbours along
   the arch (spread); how far the two sides differ (count, mean length); snapped, worn and long ones;
   how far they lean out of the jaw and splay along it (degrees: range and spread).
3. The skull outside the mouth: how far each vertex of V9's Skull_HD lies from V7's surface (rest
   pose), by region (REGIONS; heights from the eye line, depths behind the face's front): from 3 cm
   under the eye line up - the face in the head's front 13 cm (the eye openings, the bone round them,
   the bridge, the forehead), inside the head 13-25 cm back, the back of the skull, the crown, the
   temples' rear - the sockets' walls (within 4 mm of the sockets' own surface, gs9_head.sockets), and
   below that, the upper jaw, the mouth's roof and the bone under the openings, which V8 and V9
   rebuild.  The decimation alone moves vertices up to about a millimetre (V7's README).  Also
   analysis/skull_change_map.png: V9's skull from the front and the side, each point coloured by its
   distance to V7's skull.
4. The eyes, as rendered: the eye openings traced in the front close-ups of each jaw position as V7's
   were (gs9_concept.measure: the dark round each pupil), V9's against V7's (overlap, middles apart,
   area ratio) and each against the concept-front's; and in the eye views (renders/eyes, V7's from
   green_stalker_v7/renders/eyes) the share of pixels inside V7's openings that differ from V7's by
   more than 8/255.
Writes analysis/mouth_check.json.
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import gs9_head as H                                 # (puts V3's src on the path)
import gs9_concept as K
from PIL import Image

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V7SRC = os.path.join(REPO, "green_stalker_v7", "src")
CLOSE = os.path.join(ROOT, "renders", "closeups")
V7_CLOSE = os.path.join(REPO, "green_stalker_v7", "renders", "closeups")
V8_CLOSE = os.path.join(REPO, "green_stalker_v8", "renders", "closeups")
V8SRC = os.path.join(REPO, "green_stalker_v8", "src")
V7_HD = os.path.join(REPO, "green_stalker_v7", "model", "green_stalker_v7_highdetail.blend")
V9_HD = os.environ.get("GS9_OUT", os.path.join(ROOT, "model", "green_stalker_v9_highdetail.blend"))
OUT = os.path.join(ROOT, "analysis", "mouth_check.json")
WINDOW = dict(across=(-0.30, 0.30), down=(0.62, 1.45))      # where the mouth's dark is looked for (head widths)
# V9: and only between the mouth's outermost upper teeth (across_for).  V9's cheek walls are black at
# the front, so the dark beside its mouth ran on into its mouth's dark up the creature's left side,
# to the window's edge; V8's did so too, fully open.  On the concept-front its outermost upper teeth
# are at -0.23 and +0.24 head widths (read off the picture); on the models, they are projected through
# the front close-up camera (gs9_render.CLOSE["front"], here CLOSE_FRONT)
CONCEPT_ROW = (-0.23, 0.24)
CLOSE_FRONT = (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72)


def row_across(Hm, frame=None):
    """Across (head widths, front close-up frame) of a head model's outermost upper teeth, their
    outer faces at the gum."""
    import gs3_body as B
    w, cx, top = frame or K.FRAMES["front"]
    P = np.array([t["p"] for t in Hm.UPPER])
    r = np.array([t["r0"] for t in Hm.UPPER])
    P = P + np.outer(np.sign(P[:, 0]) * r, [1.0, 0.0, 0.0])
    a = (K.project(B.head_to_world(P), CLOSE_FRONT, 1000)[:, 0] - cx) / w
    return (float(a.min()), float(a.max()))


def across_for(tag):
    """The mouth's sides for 'concept', 'V7', 'V8' or 'V9' (head widths)."""
    if tag == "concept":
        return CONCEPT_ROW
    if tag == "V9":
        return row_across(H)
    sys.path.insert(0, V7SRC if tag == "V7" else V8SRC)
    return row_across(__import__("gs7_head" if tag == "V7" else "gs8_head"))


# ----------------------------------------------------------------------------- 1. the mouth's dark

def mouth_dark(im, frame, thr, across=None):
    """The mouth's dark region (bool, px) in an image on `frame` (gs9_concept.FRAMES), looked for in
    WINDOW and (V9) between `across` (the mouth's outermost upper teeth, across_for)."""
    m = K.lum(im) < thr
    er = ~K._shift_or(~m, K.CUT)
    w, cx, top = frame
    H_, W_ = m.shape
    ys, xs = np.mgrid[0:H_, 0:W_]
    a, d = (xs + 0.5 - cx) / w, (ys + 0.5 - top) / w
    lo, hi = WINDOW["across"]
    if across is not None:
        lo, hi = max(lo, across[0]), min(hi, across[1])
    win = (a > lo) & (a < hi) & (d > WINDOW["down"][0]) & (d < WINDOW["down"][1])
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


def on_frame(reg, frame, shape, ref_frame):
    """A region traced on ref_frame, laid on a picture of `shape` on `frame` (through head widths)."""
    w, cx, top = frame
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]
    a, d = (xs + 0.5 - cx) / w, (ys + 0.5 - top) / w
    rw, rcx, rtop = ref_frame
    px = np.clip((a * rw + rcx).astype(int), 0, reg.shape[1] - 1)
    py = np.clip((d * rw + rtop).astype(int), 0, reg.shape[0] - 1)
    return reg[py, px]


def dark_section():
    """Each front's mouth dark (its largest piece: the teeth crossing the mouth split it), and how much
    of the concept's mouth - its dark, laid on the render at the same head width - is dark on the
    render (dark_over_concepts_mouth: teeth, bone or lit tissue there make up the rest)."""
    out = {}
    con = K.concept_front()
    reg = mouth_dark(con, K.FRAMES["concept"], K.THR["concept"], across_for("concept"))
    out["concept (mouth open)"] = describe_mouth(reg, K.FRAMES["concept"])
    out["concept (mouth open)"]["between_its_outermost_upper_teeth"] = list(CONCEPT_ROW)
    regs = {"concept": reg}
    for tag, d in (("V9", CLOSE), ("V8", V8_CLOSE), ("V7", V7_CLOSE)):
        across = across_for(tag)
        for pos in H.JAW_POSES:
            p = os.path.join(d, f"{tag}_{pos}_front.png")
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            r = mouth_dark(im, K.FRAMES["front"], K.THR["render"], across)
            out[f"{tag} {pos}"] = describe_mouth(r, K.FRAMES["front"])
            if out[f"{tag} {pos}"] is not None:
                out[f"{tag} {pos}"]["between_its_outermost_upper_teeth"] = [round(across[0], 3), round(across[1], 3)]
            if out[f"{tag} {pos}"] is not None:
                cm = on_frame(reg, K.FRAMES["front"], r.shape, K.FRAMES["concept"])
                out[f"{tag} {pos}"]["dark_over_concepts_mouth"] = round(float((K.lum(im) < K.THR["render"])[cm].mean()), 3)
            regs[f"{tag} {pos}"] = r
    return out, regs


# ----------------------------------------------------------------------------- 2. the teeth

def _cv(a):
    a = np.asarray(a, float)
    return round(float(a.std() / a.mean()), 3)


def teeth_stats(specs, arch):
    """Statistics of one jaw's teeth (gs9_head / gs7_head spec dicts)."""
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
               lean_out_deg=dict(min=round(math.degrees(math.atan(min(t["lean"] for t in specs))), 1),
                                 max=round(math.degrees(math.atan(max(t["lean"] for t in specs))), 1),
                                 sd=round(float(np.degrees(np.arctan(np.std([t["lean"] for t in specs])))), 1)),
               splay_deg_sd=round(float(np.degrees(np.arctan(np.std([t["tilt"] for t in specs])))), 1),
               mean_length_right_vs_left_mm=[round(float(L[side < 0].mean()) * 1000, 1), round(float(L[side > 0].mean()) * 1000, 1)])
    return out


def teeth_section():
    sys.path.insert(0, V7SRC)
    import gs7_head as H7
    sys.path.insert(0, V8SRC)
    import gs8_head as H8
    return {"V9": dict(upper=teeth_stats(H.UPPER, H.UPA), lower=teeth_stats(H.LOWER, H.LOA)),
            "V8": dict(upper=teeth_stats(H8.UPPER, H8.UPA), lower=teeth_stats(H8.LOWER, H8.LOA)),
            "V7": dict(upper=teeth_stats(H7.UPPER, H7.UPA), lower=teeth_stats(H7.LOWER, H7.LOA))}


# ----------------------------------------------------------------------------- 3. the skull outside the mouth

UNDER = -0.03      # m: the lower regions start 3 cm under the eye line (the creature's right opening reaches 6 cm under it)
REGIONS = {   # head frame: x across, y back, z up; w = depth behind the face's front; sock: on the sockets' walls
    "the face from 3 cm under the eye line up, in the head's front 13 cm (the eye openings, the bone round them, the bridge, the forehead)":
        lambda x, y, z, w, sock: (z > UNDER) & (w < 0.13),
    "the sockets' walls (within 4 mm of the sockets' surface)": lambda x, y, z, w, sock: sock,
    "the crown": lambda x, y, z, w, sock: z > 0.17,
    "the temples' rear": lambda x, y, z, w, sock: (np.abs(x) > 0.15) & (w > 0.12),
    "the back of the skull (over 25 cm behind the face; from 3 cm under the eye line up)": lambda x, y, z, w, sock: (z > UNDER) & (w > 0.25),
    "inside the head, 13-25 cm behind the face (from 3 cm under the eye line up)":
        lambda x, y, z, w, sock: (z > UNDER) & (w >= 0.13) & (w <= 0.25),
    "the upper jaw, the mouth's roof and the bone under the openings (more than 3 cm under the eye line; rebuilt)":
        lambda x, y, z, w, sock: z <= UNDER,
}


def change_map(V, d, path):
    """V9's skull seen from the front and from its left side, each vertex coloured by d (its distance
    to V7's skull): grey under 0.5 mm, orange to 3 mm, red beyond (as V7's eyes check drew V7's against
    V6's)."""
    from PIL import ImageDraw, ImageFont
    size, pad, lab = 560, 16, 30
    lo, hi = V.min(0), V.max(0)
    span = float(max(hi - lo)) * 1.04
    col = np.where(d[:, None] < 0.0005, np.array([150, 150, 142]), np.where(d[:, None] < 0.003, np.array([235, 150, 40]), np.array([220, 40, 30])))
    img = Image.new("RGB", (2 * size + 3 * pad, size + lab + 2 * pad + 22), (14, 14, 16))
    dr = ImageDraw.Draw(img)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    # (title, across - to the picture's right, nearness - drawn last): the front from in front (the
    # creature's left on the right), the side from the creature's left as in the close-ups (face left)
    views = (("front", V[:, 0], -V[:, 1]), ("side (from the creature's left)", V[:, 1], V[:, 0]))
    zc = (lo[2] + hi[2]) / 2
    for k, (title, a, near) in enumerate(views):
        x0 = pad + k * (size + pad)
        dr.text((x0, pad), title, fill=(220, 220, 210), font=f)
        u = ((a - (a.min() + a.max()) / 2) / span + 0.5) * size
        v = (0.5 - (V[:, 2] - zc) / span) * size
        order = np.argsort(near)                                          # far first, near last
        px = np.zeros((size, size, 3), np.uint8)
        px[:] = (14, 14, 16)
        ui, vi = np.clip(u.astype(int), 0, size - 1), np.clip(v.astype(int), 0, size - 1)
        px[vi[order], ui[order]] = col[order]
        img.paste(Image.fromarray(px), (x0, pad + lab))
    dr.text((pad, size + lab + pad + 4), "V9's skull, each point coloured by its distance to V7's skull:  grey < 0.5 mm (unchanged),  orange 0.5-3 mm,  red > 3 mm",
            fill=(170, 170, 160), font=f)
    img.save(path)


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
    V8, _ = rest(V9_HD)
    tree = BVHTree.FromPolygons([tuple(v) for v in V7], F7.tolist())
    dist = np.array([tree.find_nearest(Vector(tuple(p)))[3] for p in V8])
    change_map(V8, dist, os.path.join(os.path.dirname(OUT), "skull_change_map.png"))
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    Q = ((V8 - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    w = y - H.face_y(z, x)
    sock = np.zeros(len(Q), bool)                       # on the sockets' walls: the sockets' own field, cut
    near = np.nonzero(w < 0.30)[0]                      # into the worn surface as gs9_head cuts them
    for i in range(0, len(near), 20000):
        j = near[i:i + 20000]
        wl = np.clip(-H.skull_field(Q[j], parts=True)["F"], 0, None)
        sock[j] = np.abs(H.sockets(Q[j], wl=wl)[0]) < 0.004
    out = {}
    for name, f in REGIONS.items():
        m = f(x, y, z, w, sock)
        d = dist[m]
        out[name] = dict(vertices=int(m.sum()), moved_over_1mm=round(float((d > 0.001).mean()), 4),
                         moved_over_3mm=round(float((d > 0.003).mean()), 4), max_mm=round(float(d.max()) * 1000, 2))
        print(f"[gs9_mouth_check] {name}: {m.sum()} vertices, over 1 mm {out[name]['moved_over_1mm']:.2%}, "
              f"over 3 mm {out[name]['moved_over_3mm']:.2%}, max {out[name]['max_mm']} mm", flush=True)
    return out


# ----------------------------------------------------------------------------- 4. the eyes, as rendered

V7_EYES = os.path.join(REPO, "green_stalker_v7", "renders", "eyes")
EYES = os.path.join(ROOT, "renders", "eyes")


def eyes_section():
    import gs3_body as B
    import gs9_render as RN
    out = {}
    for pos in H.JAW_POSES:
        p8, p7 = os.path.join(CLOSE, f"V9_{pos}_front.png"), os.path.join(V7_CLOSE, f"V7_{pos}_front.png")
        if not (os.path.exists(p8) and os.path.exists(p7)):
            continue
        im8, im7 = Image.open(p8).convert("RGB"), Image.open(p7).convert("RGB")
        px = K.project(B.head_to_world(np.array(H.pupil_centres())), RN.CLOSE["front"], im8.width).tolist()
        m8, r8, _, fr = K.measure(im8, px)               # the pupils are V7's objects: the same in both
        m7, r7, _, _ = K.measure(im7, px)
        out[f"front close-up, {pos}"] = {side: dict(V9_against_V7=K.against(a, fr, b, fr),
                                                    V9_against_concept=m8[side]["against_concept"],
                                                    V7_against_concept=m7[side]["against_concept"])
                                         for side, a, b in zip(("right", "left"), r8, r7)}
    for view in RN.EYES:
        p8, p7 = os.path.join(EYES, f"V9_{view}.png"), os.path.join(V7_EYES, f"V7_{view}.png")
        if not (os.path.exists(p8) and os.path.exists(p7)):
            continue
        a8 = np.asarray(Image.open(p8).convert("RGB"), float)
        a7 = np.asarray(Image.open(p7).convert("RGB"), float)
        px = K.project(B.head_to_world(np.array(H.pupil_centres())), RN.EYES[view], a7.shape[1]).tolist()
        regs = K.openings(Image.open(p7).convert("RGB"), [p for p in px if 0 <= p[0] < a7.shape[1] and 0 <= p[1] < a7.shape[0]], K.THR["render"])
        diff = np.abs(a8 - a7).max(axis=2)
        row = {}
        for side, r in zip(("right", "left") if len(regs) == 2 else ("near",), regs):
            if r.any():
                row[side] = dict(pixels=int(r.sum()), differing_over_8=round(float((diff[r] > 8).mean()), 4),
                                 mean_difference=round(float(diff[r].mean()), 2))
        out[f"eye view, {view}"] = row
    return out


def main(parts=("dark", "teeth", "skull", "eyes")):
    res = dict(about=__doc__.strip().split("\n\n", 1)[1])
    if os.path.exists(OUT):
        old = json.load(open(OUT))
        res.update({k: v for k, v in old.items() if k != "about"})
    if "dark" in parts:
        res["mouth_dark_from_the_front"], _ = dark_section()
        for k, v in res["mouth_dark_from_the_front"].items():
            print(f"[gs9_mouth_check] {k}: {v}", flush=True)
    if "teeth" in parts:
        res["teeth"] = teeth_section()
        print(json.dumps(res["teeth"], indent=1), flush=True)
    if "skull" in parts:
        res["skull_V9_vs_V7_by_region"] = skull_section()
    if "eyes" in parts:
        res["eyes_V9_vs_V7_as_rendered"] = eyes_section()
        print(json.dumps(res["eyes_V9_vs_V7_as_rendered"], indent=1), flush=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    print("[gs9_mouth_check] wrote", OUT, flush=True)


if __name__ == "__main__":
    main(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("dark", "teeth", "skull", "eyes"))

"""Green Stalker V11 - the gaze measured: V10's and V11's visible eye openings (how wide and how tall,
their area, how much dark is over each pupil, how the top edge falls toward the nose), the openings'
other edges and the cavities behind them (left as V10's), and the skull against V10's.

    bvenv/bin/python green_stalker_v11/src/gs11_eye_check.py [openings,skull,cavity]
        (after gs11_build.py, and gs11_render.py face, eyes and player for the first)

1. The visible openings in V10's renders (green_stalker_v10/renders/<group>/V10_<view>.png) and V11's
   (renders/<group>/V11_<view>.png) - the same cameras, lighting and settings, the jaw at rest - from
   the front close-up (CLOSE['front']), the eyes' front camera (EYES['front']) and the player's place
   (PLAYER['player']: 3.2 m in front of the head, 8 degrees under its eyes).  Each opening is the dark
   round its pupil (gs11_concept.openings: luminance under 0.025, flooded out from the pupil), measured
   in centimetres at the face (each camera's width over its pixels):
   - its width and height (its extent) and their ratio (aspect: wide over tall - higher is narrower);
   - its area;
   - at the pupil's column, the dark above the pupil and below it;
   - its top edge: a straight line fitted to the dark's top edge across the middle 80 % of its width -
     its slope in degrees, + = falling toward the nose (its inner end lower than its outer end) - and
     the edge's height over the pupil a quarter of the width in from the inner end and from the outer;
   - its edges' places against V10's (outer, inner, top and bottom, cm; + = moved toward the face's
     middle - in, or for the top and bottom, down) - the extremes;
   - row by row from the pupil's height down to its bottom, how far its inner and outer edges are from
     V10's (the largest, and the share of rows within 2 mm).
   And the face's profile from the side (CLOSE['side']): row by row from the crown to the upper jaw, how
   far V11's front stands forward of V10's or back from it.
2. The skull against V10's: how far each vertex of V11's Skull_HD lies from V10's surface (rest pose), by
   region (REGIONS; heights from the eye line, z = 0 in gs11_head's frame; depths behind the face's
   front): the face round the eyes in the head's front 7.5 cm (where V11 works: the plates over the
   openings' tops, the openings' edges and the bone round them - the plates reach about 6.5 cm back), the
   sockets' far ends and the bone round them behind that, the forehead and the crown, the upper jaw and
   the mouth's roof, inside the head, the back of the skull and the temples' rear.  The decimation alone
   moves a vertex up to about a millimetre (V7's README).  Also
   analysis/skull_change_map.png: V11's skull from the front and the side, each point coloured by its
   distance to V10's.
3. The cavities: V10's and V11's, from the two head models' own fields (cavity_section) - by depth, how
   much of V10's open cavity is bone in V11 (the plates fill the front of each cavity's top, by design)
   and how much of V11's is bone in V10.
Writes analysis/eye_check.json.
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import gs11_head as H                                 # (puts V3's src on the path)
import gs11_concept as K
import gs3_body as B
from PIL import Image

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
V11_HD = os.environ.get("GS11_OUT", os.path.join(ROOT, "model", "green_stalker_v11_highdetail.blend"))
RENDERS = {"V10": os.path.join(REPO, "green_stalker_v10", "renders"), "V11": os.path.join(ROOT, "renders")}
VIEWS = {   # name: (render group, view, camera (as gs11_render's: azimuth, elevation, target, distance, width))
    "front close-up": ("face", "front", (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72)),
    "eyes from the front": ("eyes", "front", (0, 2, (0.0, -0.46, 2.11), 6.0, 0.34)),
    "the player's view": ("player", "player", (0, -8, (0.0, -0.45, 2.02), 3.2, 0.80)),
}
OUT = os.path.join(ROOT, "analysis", "eye_check.json")
EYE_Z = (-0.075, 0.085)                                 # the face round the eyes, from the eye line (m)
FRONT_W = 0.075                                         # V11's work: the head's front 7.5 cm round the eyes (the plates reach 6.5 cm)
REGIONS = {   # head frame: x across, y back, z up; w = depth behind the face's front
    "the face round the eyes, from 7.5 cm under the eye line to 8.5 cm over it, in the head's front 7.5 cm (V11's: the plates over the openings' tops, the openings' edges and the bone round them)":
        lambda x, y, z, w: (z > EYE_Z[0]) & (z <= EYE_Z[1]) & (w < FRONT_W),
    "the sockets' far ends and the bone round them, 7.5-13 cm behind the face's front":
        lambda x, y, z, w: (z > EYE_Z[0]) & (z <= EYE_Z[1]) & (w >= FRONT_W) & (w < 0.13),
    "the forehead and the crown over that, in the head's front 13 cm":
        lambda x, y, z, w: (z > EYE_Z[1]) & (w < 0.13),
    "the upper jaw, the mouth's roof and the bone over the teeth (more than 7.5 cm under the eye line)":
        lambda x, y, z, w: z <= EYE_Z[0],
    "inside the head, 13-25 cm behind the face (over 7.5 cm under the eye line)":
        lambda x, y, z, w: (z > EYE_Z[0]) & (w >= 0.13) & (w <= 0.25),
    "the back of the skull (over 25 cm behind the face)": lambda x, y, z, w: (z > EYE_Z[0]) & (w > 0.25),
    "the temples' rear": lambda x, y, z, w: (np.abs(x) > 0.15) & (w > 0.12),
}


def log(*a):
    print("[gs11_eye_check]", *a, flush=True)


def pupils(view, res):
    """The pupils' centres (px at res, the picture's left first) - V10's and V11's are the same (V11 carries
    V10's eyes over)."""
    return sorted(tuple(float(c) for c in p) for p in K.project(B.head_to_world(np.array(H.pupil_centres())), view, res))


# ----------------------------------------------------------------------------- 1. the openings

def top_edge(reg):
    """The dark's top edge: (columns, the top row in each) across the middle 80 % of its width."""
    cols = np.nonzero(reg.any(0))[0]
    c0, c1 = cols.min(), cols.max() + 1
    m = int(round(0.1 * (c1 - c0)))
    cs = np.arange(c0 + m, c1 - m)
    cs = cs[reg[:, cs].any(0)]
    return cs, np.array([np.nonzero(reg[:, c])[0].min() for c in cs], float)


def opening(reg, pupil, cm_px, side):
    """One opening's numbers (cm): side 'right' (the creature's right: the picture's left, its nose to the
    picture's right) or 'left'."""
    ys, xs = np.nonzero(reg)
    px, py = pupil
    inward = 1.0 if side == "right" else -1.0               # the picture's x toward the nose
    w = (xs.max() + 1 - xs.min()) * cm_px
    h = (ys.max() + 1 - ys.min()) * cm_px
    c = int(round(px))
    col = np.nonzero(reg[:, max(c - 1, 0):c + 2].any(1))[0]
    cs, top = top_edge(reg)
    b, a = np.polyfit(cs, top, 1)                           # top row = a + b * column
    slope = math.degrees(math.atan(b * inward))             # + : lower (a larger row) toward the nose
    inner_x = xs.max() + 1 if side == "right" else xs.min()
    outer_x = xs.min() if side == "right" else xs.max() + 1
    q = lambda x0, x1: x0 + 0.25 * (x1 - x0)

    def over_pupil(x):
        k = int(np.argmin(np.abs(cs - x)))
        return round(float((py - top[k]) * cm_px), 2)

    return dict(width_cm=round(float(w), 2), height_cm=round(float(h), 2), aspect=round(float(w / h), 2),
                area_cm2=round(float(reg.sum()) * cm_px ** 2, 2),
                dark_over_pupil_cm=round(float((py - col.min()) * cm_px), 2),
                dark_under_pupil_cm=round(float((col.max() + 1 - py) * cm_px), 2),
                top_edge_slope_deg=round(slope, 1),
                top_over_pupil_inner_quarter_cm=over_pupil(q(inner_x, outer_x)),
                top_over_pupil_outer_quarter_cm=over_pupil(q(outer_x, inner_x)),
                edges_px=dict(outer=float(outer_x), inner=float(inner_x), top=float(ys.min()), bottom=float(ys.max() + 1)))


def sides_below(a, b, py, side, cm_px):
    """V11: row by row from the pupil's height down to the opening's bottom, how far V11's inner and outer
    edges are from V10's (a, b: V10's and V11's dark; cm): the largest, and the share of rows within 2 mm."""
    di, do = [], []
    for y in range(int(math.ceil(py)), a.shape[0]):
        xa, xb = np.nonzero(a[y])[0], np.nonzero(b[y])[0]
        if not len(xa) or not len(xb):
            continue
        ina, inb = (xa.max(), xb.max()) if side == "right" else (xa.min(), xb.min())
        oua, oub = (xa.min(), xb.min()) if side == "right" else (xa.max(), xb.max())
        di.append(abs(float(ina - inb)) * cm_px)
        do.append(abs(float(oua - oub)) * cm_px)
    di, do = np.array(di), np.array(do)
    return dict(rows=len(di), inner_max_cm=round(float(di.max()), 2), outer_max_cm=round(float(do.max()), 2),
                inner_rows_within_2mm_pct=round(float(np.mean(di <= 0.2) * 100), 1),
                outer_rows_within_2mm_pct=round(float(np.mean(do <= 0.2) * 100), 1))


def openings_section():
    out = {}
    for name, (group, view, cam) in VIEWS.items():
        row, dark = {}, {}
        for v in ("V10", "V11"):
            im = Image.open(os.path.join(RENDERS[v], group, f"{v}_{view}.png")).convert("RGB")
            pp = pupils(cam, im.width)
            cm_px = cam[4] / im.width * 100.0
            regs = K.openings(im, pp, K.THR["render"])
            dark[v] = dict(zip(("right", "left"), zip(regs, pp)))
            row[v] = {side: opening(r, p, cm_px, side) for side, r, p in zip(("right", "left"), regs, pp)}
            row[v]["cm_per_px"] = round(cm_px, 4)
        for side in ("right", "left"):                       # the edges' moves, V10 -> V11
            e10, e11 = row["V10"][side]["edges_px"], row["V11"][side]["edges_px"]
            inward = 1.0 if side == "right" else -1.0
            k = row["V11"]["cm_per_px"]
            row["V11"][side]["edges_moved_from_V10_cm"] = dict(
                outer_in=round((e11["outer"] - e10["outer"]) * inward * k, 2),
                inner_out=round((e10["inner"] - e11["inner"]) * inward * k, 2),
                top_down=round((e11["top"] - e10["top"]) * k, 2), bottom_up=round((e10["bottom"] - e11["bottom"]) * k, 2))
            row["V11"][side]["sides_below_pupil_vs_V10"] = sides_below(dark["V10"][side][0], dark["V11"][side][0],
                                                                       dark["V11"][side][1][1], side, k)
        for v in ("V10", "V11"):
            for side in ("right", "left"):
                row[v][side].pop("edges_px")
        out[name] = row
        for side in ("right", "left"):
            a, b = row["V10"][side], row["V11"][side]
            log(f"{name}, {side}: width {a['width_cm']} -> {b['width_cm']} cm, height {a['height_cm']} -> {b['height_cm']} cm, "
                f"aspect {a['aspect']} -> {b['aspect']}, dark over the pupil {a['dark_over_pupil_cm']} -> {b['dark_over_pupil_cm']} cm, "
                f"top's slope {a['top_edge_slope_deg']} -> {b['top_edge_slope_deg']} deg; edges moved {b['edges_moved_from_V10_cm']}; "
                f"sides below the pupil {b['sides_below_pupil_vs_V10']}")
    out["note"] = ("right = the creature's right (the picture's left).  aspect: width over height.  top_edge_slope_deg: + = the top "
                   "edge falls toward the nose.  edges_moved_from_V10_cm: + = moved in toward the opening's middle (the top down, the "
                   "bottom up, the outer edge in, the inner edge out) - the extremes, so the inner one moves where the top's inner corner "
                   "was the opening's innermost point.  sides_below_pupil_vs_V10: row by row from the pupil's height down, how far "
                   "V11's inner and outer edges are from V10's.")
    out["side_profile"] = profile()
    return out


SIDE = (90, 2, (0.0, -0.32, 2.04), 6.0, 0.82)          # gs11_render.CLOSE['side']


def profile(thr=20):                                    # (the renders' background is 14-16 in luminance: over it)
    """The face's profile from the side (CLOSE['side'], the face to the picture's left): at each height from
    the crown to under the eyes, how far V11's front stands from V10's (+ = forward), mm at the face."""
    out = {}
    L = {v: np.asarray(Image.open(os.path.join(RENDERS[v], "face", f"{v}_side.png")).convert("L"), float) for v in ("V10", "V11")}
    mm_px = SIDE[4] / L["V10"].shape[1] * 1000.0
    rows = []
    for y in range(int(0.12 * L["V10"].shape[0]), int(0.52 * L["V10"].shape[0])):
        xa = np.nonzero(L["V10"][y, : L["V10"].shape[1] * 3 // 5] > thr)[0]
        xb = np.nonzero(L["V11"][y, : L["V11"].shape[1] * 3 // 5] > thr)[0]
        if len(xa) and len(xb):
            rows.append((y, (xa.min() - xb.min()) * mm_px))
    r = np.array(rows)
    z = lambda y: SIDE[2][2] + (L["V10"].shape[0] / 2 - y) * mm_px / 1000.0        # (world height, m: the camera level, 2 deg)
    fw, bk = r[r[:, 1] > mm_px], r[r[:, 1] < -mm_px]
    out["rows"] = len(r)
    out["heights_measured_m"] = [round(z(r[:, 0].min()), 3), round(z(r[:, 0].max()), 3)]
    out["V11_forward_mm"] = dict(max=round(float(r[:, 1].max()), 1), rows=len(fw),
                                 heights_m=[round(z(fw[:, 0].max()), 3), round(z(fw[:, 0].min()), 3)] if len(fw) else None)
    out["V11_back_mm"] = dict(max=round(float(-r[:, 1].min()), 1), rows=len(bk),
                              heights_m=[round(z(bk[:, 0].max()), 3), round(z(bk[:, 0].min()), 3)] if len(bk) else None)
    out["note"] = "rows: picture rows from the crown to the upper jaw; heights in world metres (the pupils are at 2.14 m, the right, and 2.16 m, the left)"
    log(f"side profile: V11 forward of V10 by up to {out['V11_forward_mm']['max']} mm ({len(fw)} rows), back by up to {out['V11_back_mm']['max']} mm ({len(bk)} rows)")
    return out


# ----------------------------------------------------------------------------- 2. the skull against V10's

def change_map(V, d, path):
    """V11's skull seen from the front and from its left side, each vertex coloured by d (its distance to
    V10's skull): grey under 0.5 mm, orange to 3 mm, red beyond (as V7's, V9's and V10's checks drew theirs)."""
    from PIL import ImageDraw, ImageFont
    size, pad, lab = 560, 16, 30
    lo, hi = V.min(0), V.max(0)
    span = float(max(hi - lo)) * 1.04
    col = np.where(d[:, None] < 0.0005, np.array([150, 150, 142]), np.where(d[:, None] < 0.003, np.array([235, 150, 40]), np.array([220, 40, 30])))
    img = Image.new("RGB", (2 * size + 3 * pad, size + lab + 2 * pad + 22), (14, 14, 16))
    dr = ImageDraw.Draw(img)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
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
    dr.text((pad, size + lab + pad + 4), "V11's skull, each point coloured by its distance to V10's skull:  grey < 0.5 mm (unchanged),  orange 0.5-3 mm,  red > 3 mm",
            fill=(170, 170, 160), font=f)
    img.save(path)
    log("wrote", os.path.relpath(path, ROOT))


def skull_section():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import gs3_sdf as S

    def rest(path, name="Skull_HD"):
        bpy.ops.wm.open_mainfile(filepath=path)
        me = bpy.data.objects[name].data
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        lv = np.zeros(len(me.loops), np.int64)
        me.loops.foreach_get("vertex_index", lv)
        return co.reshape(-1, 3), lv.reshape(-1, 3)

    V10, F10 = rest(V10_HD)
    V11, _ = rest(V11_HD)
    tree = BVHTree.FromPolygons([tuple(v) for v in V10], F10.tolist())
    dist = np.array([tree.find_nearest(Vector(tuple(p)))[3] for p in V11])
    change_map(V11, dist, os.path.join(os.path.dirname(OUT), "skull_change_map.png"))
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    Q = ((V11 - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    w = y - H.face_y(z, x)
    out = {}
    for name, f in REGIONS.items():
        m = f(x, y, z, w)
        d = dist[m]
        out[name] = dict(vertices=int(m.sum()), moved_over_1mm=round(float((d > 0.001).mean()), 4),
                         moved_over_3mm=round(float((d > 0.003).mean()), 4), max_mm=round(float(d.max()) * 1000, 2))
        log(f"{name}: {m.sum()} vertices, over 1 mm {out[name]['moved_over_1mm']:.2%}, "
            f"over 3 mm {out[name]['moved_over_3mm']:.2%}, max {out[name]['max_mm']} mm")
    moved = dist > 0.003
    out["where the skull moved over 3 mm (head frame, m)"] = dict(
        z=[round(float(z[moved].min()), 3), round(float(z[moved].max()), 3)],
        x=[round(float(x[moved].min()), 3), round(float(x[moved].max()), 3)],
        depth_behind_the_face=[round(float(w[moved].min()), 3), round(float(w[moved].max()), 3)]) if moved.any() else None
    return out


# ----------------------------------------------------------------------------- 3. the cavities

CAVITY_BANDS = (0.0, 0.02, 0.04, 0.065, 0.095, 0.14)   # depths behind the face's front (m)


def cavity_section(step=0.003):
    """V10's cavities against V11's, from the two head models' own fields (gs10_head, read only, and
    gs11_head): points on a grid (step m) through each socket - across its cavity's outline at the face
    (OPEN_POLY 'cav', 5 mm wider), from the face's front back 14 cm - and, by depth, the share of V10's
    open cavity that is bone in V11 (the plates, by design, near the face), and of V11's that is bone in V10."""
    sys.path.insert(0, os.path.join(REPO, "green_stalker_v10", "src"))
    import gs10_head as H10
    out = {}
    for sx, side in ((-1, "right"), (1, "left")):
        cx, cz = H.OPEN_C[sx]
        u, v = np.meshgrid(np.arange(-0.060, 0.060, step), np.arange(-0.050, 0.065, step))
        u, v = u.ravel(), v.ravel()
        th = np.arctan2(v, u)
        keep = np.hypot(u, v) < H.cavity_r(sx, th) + 0.005
        x, z = cx + sx * u[keep], cz + v[keep]
        rows = {}
        for a, b in zip(CAVITY_BANDS[:-1], CAVITY_BANDS[1:]):
            n10 = n11 = lost = gained = 0
            for w in np.arange(a + step / 2, b, step):
                P = np.stack([x, H.face_y(z, x) + w, z], 1)
                o10 = np.asarray(H10.skull_field(P, parts=True)["D"]) > 0.0
                o11 = np.asarray(H.skull_field(P, parts=True)["D"]) > 0.0
                n10, n11 = n10 + int(o10.sum()), n11 + int(o11.sum())
                lost, gained = lost + int((o10 & ~o11).sum()), gained + int((o11 & ~o10).sum())
            rows[f"{a * 100:.1f}-{b * 100:.1f} cm behind the face's front"] = dict(
                open_V10_cm3=round(n10 * step ** 3 * 1e6, 1), open_V11_cm3=round(n11 * step ** 3 * 1e6, 1),
                share_of_V10s_cavity_bone_in_V11=round(lost / max(n10, 1), 4), share_of_V11s_cavity_bone_in_V10=round(gained / max(n11, 1), 4))
            log(f"cavity, {side}, {a * 100:.1f}-{b * 100:.1f} cm: open V10 {rows[list(rows)[-1]]['open_V10_cm3']} cm3, V11 "
                f"{rows[list(rows)[-1]]['open_V11_cm3']} cm3; of V10's, bone in V11 {lost / max(n10, 1):.2%}; of V11's, bone in V10 {gained / max(n11, 1):.2%}")
        out[side] = rows
    out["note"] = ("open: no bone (the head model's field positive) - the cavity, and in front of the face the air; the grid "
                   f"{step * 1000:.0f} mm.  The plates over the openings' tops fill the front of each cavity's top by design")
    # the eyeballs clear of the bone: points on spheres round each eye's centre, at the eyeball's radius and beyond
    rng = np.random.default_rng(1)
    d = rng.normal(size=(4000, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    clear = {}
    for side, c in zip(("left", "right"), H.eye_centres()):              # (the left first)
        for r in (0.0142, 0.016, 0.018):                                  # (the eyeball as meshed: 14.2 mm)
            P = np.asarray(c) + r * d
            b10 = float(np.mean(np.asarray(H10.skull_field(P, parts=True)["D"]) < 0.0))
            b11 = float(np.mean(np.asarray(H.skull_field(P, parts=True)["D"]) < 0.0))
            clear[f"{side} eye, {r * 1000:.1f} mm from its centre"] = dict(share_in_bone_V10=round(b10, 4), share_in_bone_V11=round(b11, 4))
            log(f"{side} eye, {r * 1000:.1f} mm from its centre: in bone V10 {b10:.2%}, V11 {b11:.2%}")
    out["eyeballs_clear_of_the_bone"] = clear
    return out


SECTIONS = {"openings": "visible_openings_V10_vs_V11", "skull": "skull_V11_vs_V10_by_region", "cavity": "cavities_V10_vs_V11"}


def main(parts=("openings", "skull", "cavity")):
    res = dict(about=__doc__.strip().split("\n\n", 1)[1])
    if os.path.exists(OUT):
        old = json.load(open(OUT))
        res.update({k: v for k, v in old.items() if k in SECTIONS.values()})
    if "openings" in parts:
        res[SECTIONS["openings"]] = openings_section()
    if "skull" in parts:
        res[SECTIONS["skull"]] = skull_section()
    if "cavity" in parts:
        res[SECTIONS["cavity"]] = cavity_section()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    log("wrote", OUT)


if __name__ == "__main__":
    main(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("openings", "skull", "cavity"))

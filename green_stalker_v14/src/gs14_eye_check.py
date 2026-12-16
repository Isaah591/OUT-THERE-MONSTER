"""Green Stalker V14 - the explorations measured against V10: the eye openings as seen (their shape, how much
dark is over each pupil, how the top edge runs), how far the plating stands out in profile, how big each eye's
dark is at a player's distance, and where the skull differs from V10's.

    bvenv/bin/python green_stalker_v14/src/gs14_eye_check.py [openings,profile,game,skull]
        (after gs14_build.py for each exploration and gs14_render.py render; env GS14_MEASURE=preview measures
        gs14_render's 500 px previews instead, for the iterations, and prints only)

1. openings: V10's renders and each exploration's - the same cameras, lighting and settings, the jaw at rest
   - from the eyes' front camera, 14 degrees round, from a player's eye height (8 degrees under the eyes)
   and the head's front close-up.  Each opening is the dark round its pupil (luminance under 0.025, flooded
   out from the pupil: gs12_concept.openings, as V11's to V13's checks), measured in centimetres at the face
   (each camera's width over its pixels), V11's measures:
   - its width and height (its extent), their ratio (aspect: wide over tall) and its area;
   - at the pupil's column, the dark over the pupil and under it;
   - its top edge: a straight line fitted to the dark's top edge across the middle 80 % of its width - its
     slope in degrees, + = falling toward the nose - and the edge's height over the pupil a quarter of the
     width in from the inner end and from the outer.
2. profile: the head from the side (V4's side camera): at each height from the crown to under the eyes, how
   far the exploration's front stands forward of V10's - the plating over the eyes, in silhouette.
3. game: at 3 m and 4 m (and 3 m, 14 degrees round), as a 1080p screen shows the head: each eye's dark (the
   same threshold) joined to its pupil within 6 cm of it, in screen pixels, and in the pupil's column how many
   rows of dark there are over the pupil and under it.  At these sizes the openings' check (dark eroded by 2 px
   before it is flooded, to keep it from leaking through cracks) cuts a band of dark 5 px tall off from its
   pupil, so the dark is taken as it is here, the pupil's own few pixels counted in with it.
4. skull: how far each vertex of the exploration's skull lies from V10's surface, by region (heights from the
   eye line, z = 0 in gs14_head's frame; depths behind the face's front) - the decimation alone moves a
   vertex up to about a millimetre; analysis/skull_change_<X>.png: the skull from the front and the side,
   each point coloured by that distance; and how near the skull comes to each eyeball (V13's check), V10's
   and each exploration's.
Writes analysis/eye_check.json (and lines for the sheets).
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(REPO, "green_stalker_v12", "src"))      # V12's frames and dark-finding (read only)
import numpy as np
from PIL import Image
import gs14_head as H                                 # (V10's head unless GS14_EXPLORATION is set: only face_y and the frame are used)
import gs14_explorations as X
import gs12_concept as K
import gs3_body as B

V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
MODELS = os.path.join(ROOT, "model", "explorations")
OUT = os.path.join(ROOT, "analysis", "eye_check.json")
PREVIEW = os.environ.get("GS14_PREVIEW", "/tmp/claude-0/s/221040251144/scratchpad/v14/preview")
MEASURE = os.environ.get("GS14_MEASURE", "renders")
XS = ("V10",) + X.ORDER
EYES = {"front": (0, 2, (0.0, -0.46, 2.11), 6.0, 0.34), "off_front": (14, 2, (0.0, -0.46, 2.11), 6.0, 0.34),
        "from_below": (0, -8, (0.0, -0.46, 2.11), 6.0, 0.34)}            # gs12_render.EYES
VIEWS = {   # name: (render group, view, camera)
    "the eyes from the front": ("eyes", "front", EYES["front"]),
    "the eyes 14 deg round": ("eyes", "off_front", EYES["off_front"]),
    "the eyes from a player's eye height (8 deg under them)": ("eyes", "from_below", EYES["from_below"]),
    "the head from the front": ("face", "front", (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72)),
}
GAME = {"game_3m": (0, -8, (0.0, -0.45, 2.02), 3.0, 0.8), "game_4m": (0, -6, (0.0, -0.45, 2.02), 4.0, 0.8),
        "game_3m_14": (14, -8, (0.0, -0.45, 2.02), 3.0, 0.8)}             # gs14_render.GAME
SIDE = (90, 2, (0.0, -0.32, 2.04), 6.0, 0.82)                            # gs12_render.CLOSE['side']
EYE_Z = (-0.075, 0.085)                                 # the face round the eyes, from the eye line (m)
FRONT_W = 0.075                                         # the head's front 7.5 cm round the eyes
REGIONS = {   # head frame: x across, y back, z up; w = depth behind the face's front (V11's)
    "the face round the eyes, in the head's front 7.5 cm (the openings' tops, the plates over them, the bone round them)":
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
}


def log(*a):
    print("[gs14_eye_check]", *a, flush=True)


def render_path(x, group, view):
    if MEASURE == "preview":
        return os.path.join(PREVIEW, x, f"{group}_{view}.png")
    if x == "V10":
        base = os.path.join(REPO, "green_stalker_v13" if group == "game" else "green_stalker_v10", "renders", group)
        return os.path.join(base, f"V10_{view}.png")
    return os.path.join(ROOT, "renders", x, group, f"{x}_{view}.png")


def pupils(view, res):
    """The pupils' centres (px at res, the picture's left first) - V10's, carried over into every exploration."""
    pp = K.project(B.head_to_world(np.array(H.pupil_centres())), view, res)
    return sorted(tuple(float(c) for c in p) for p in pp)


# ----------------------------------------------------------------------------- 1. the openings (V11's measures)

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
                top_over_pupil_outer_quarter_cm=over_pupil(q(outer_x, inner_x)))


def openings_section(xs=XS):
    out = {}
    for name, (group, view, cam) in VIEWS.items():
        row = {}
        for x in xs:
            p = render_path(x, group, view)
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            pp = pupils(cam, im.width)
            cm_px = cam[4] / im.width * 100.0
            regs = K.openings(im, pp, K.THR["render"])
            row[x] = {side: opening(r, q, cm_px, side) for side, r, q in zip(("right", "left"), regs, pp)}
            if x != "V10" and "V10" in row:
                for side in ("right", "left"):
                    a, b = row["V10"][side], row[x][side]
                    b["area_share_of_V10"] = round(b["area_cm2"] / a["area_cm2"], 2)
                    b["dark_over_pupil_vs_V10_cm"] = round(b["dark_over_pupil_cm"] - a["dark_over_pupil_cm"], 2)
        out[name] = row
        for x, r in row.items():
            log(f"{name}, {x}: " + "; ".join(
                f"{s} over the pupil {r[s]['dark_over_pupil_cm']} cm (under {r[s]['dark_under_pupil_cm']}), top's slope {r[s]['top_edge_slope_deg']} deg, "
                f"inner/outer quarter {r[s]['top_over_pupil_inner_quarter_cm']}/{r[s]['top_over_pupil_outer_quarter_cm']} cm, "
                f"aspect {r[s]['aspect']}, area {r[s]['area_cm2']} cm2" for s in ("right", "left")))
    out["note"] = ("right = the creature's right (the picture's left).  aspect: width over height.  top_edge_slope_deg: + = the top edge "
                   "falls toward the nose (its inner end lower).  dark_over_pupil_cm: at the pupil's column, from the pupil up to the top of "
                   "the dark.  top_over_pupil_*_quarter_cm: the top edge's height over the pupil a quarter of the opening's width in from its "
                   "inner end (toward the nose) and from its outer end.")
    return out


# ----------------------------------------------------------------------------- 2. the profile

def profile_section(xs=X.ORDER, thr=20):              # (the renders' background is 14-16 in luminance: over it)
    """The face's profile from the side (the face to the picture's left): at each height from the crown to under
    the eyes, how far the exploration's front stands from V10's (+ = forward), mm at the face."""
    out = {}
    L10 = np.asarray(Image.open(render_path("V10", "face", "side")).convert("L"), float)
    mm_px = SIDE[4] / L10.shape[1] * 1000.0
    z = lambda y: SIDE[2][2] + (L10.shape[0] / 2 - y) * mm_px / 1000.0        # (world height, m)
    for x in xs:
        p = render_path(x, "face", "side")
        if not os.path.exists(p):
            continue
        Lx = np.asarray(Image.open(p).convert("L"), float)
        rows = []
        for y in range(int(0.12 * L10.shape[0]), int(0.52 * L10.shape[0])):
            xa = np.nonzero(L10[y, : L10.shape[1] * 3 // 5] > thr)[0]
            xb = np.nonzero(Lx[y, : Lx.shape[1] * 3 // 5] > thr)[0]
            if len(xa) and len(xb):
                rows.append((y, (xa.min() - xb.min()) * mm_px))
        r = np.array(rows)
        fw, bk = r[r[:, 1] > mm_px], r[r[:, 1] < -mm_px]
        out[x] = dict(forward_mm=dict(max=round(float(r[:, 1].max()), 1), rows=len(fw),
                                      heights_m=[round(z(fw[:, 0].max()), 3), round(z(fw[:, 0].min()), 3)] if len(fw) else None),
                      back_mm=dict(max=round(float(-r[:, 1].min()), 1), rows=len(bk),
                                   heights_m=[round(z(bk[:, 0].max()), 3), round(z(bk[:, 0].min()), 3)] if len(bk) else None))
        log(f"side profile {x}: forward of V10 by up to {out[x]['forward_mm']['max']} mm ({len(fw)} rows), back by up to {out[x]['back_mm']['max']} mm")
    out["note"] = ("rows of V4's side close-up (1000 px, 0.82 mm a pixel) from the crown to the upper jaw; heights in world metres "
                   "(the pupils are at 2.14 m, the right, and 2.16 m, the left)")
    return out


# ----------------------------------------------------------------------------- 3. at a player's distance

def game_section(xs=XS, thr=None, reach_cm=6.0):
    out = {}
    thr = thr or K.THR["render"]
    for nm, cam in GAME.items():
        row = {}
        for x in xs:
            p = render_path(x, "game", nm)
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            n = im.width
            dark = K.lum(im) < thr
            yy, xx = np.mgrid[0:n, 0:n]
            cm_px = cam[4] / n * 100.0
            row[x] = {}
            for side, q in zip(("right", "left"), pupils(cam, n)):
                d2 = (xx + 0.5 - q[0]) ** 2 + (yy + 0.5 - q[1]) ** 2
                m = (dark | (d2 <= 1.5 ** 2)) & (d2 <= (reach_cm / cm_px) ** 2)      # the pupil's own pixels in with its dark
                reg = K.flood(m, q)
                c, r = int(q[0]), int(q[1])                                       # the pupil's pixel
                up = 0                                                            # rows to the first lit one over it
                while r - 1 - up >= 0 and m[r - 1 - up, c]:
                    up += 1
                down = 0
                while r + 1 + down < n and m[r + 1 + down, c]:
                    down += 1
                row[x][side] = dict(dark_px=int(reg.sum()), rows_over_pupil=int(up), rows_under_pupil=int(down))
        out[nm] = row
        log(f"{nm}: " + "; ".join(f"{x} {r['right']['dark_px']}/{r['left']['dark_px']} px, over the pupil "
                                  f"{r['right']['rows_over_pupil']}/{r['left']['rows_over_pupil']} rows, under it "
                                  f"{r['right']['rows_under_pupil']}/{r['left']['rows_under_pupil']}" for x, r in row.items()))
    out["note"] = ("per eye (the creature's right / left): its dark (luminance under %.3f) joined to the pupil within %.0f cm of it, in "
                   "screen pixels; and in the pupil's column, the rows of dark over the pupil and under it" % (thr, reach_cm))
    return out


# ----------------------------------------------------------------------------- 4. the skull against V10's

def change_map(V, d, path, title):
    """The skull from the front and from its left side, each vertex coloured by d (its distance to V10's
    skull): grey under 0.5 mm, orange to 3 mm, red beyond (as V7's to V11's checks drew theirs)."""
    from PIL import ImageDraw, ImageFont
    size, pad, lab = 560, 16, 30
    lo, hi = V.min(0), V.max(0)
    span = float(max(hi - lo)) * 1.04
    col = np.where(d[:, None] < 0.0005, np.array([150, 150, 142]), np.where(d[:, None] < 0.003, np.array([235, 150, 40]), np.array([220, 40, 30])))
    img = Image.new("RGB", (2 * size + 3 * pad, size + lab + 2 * pad + 44), (14, 14, 16))
    dr = ImageDraw.Draw(img)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    views = (("front", V[:, 0], -V[:, 1]), ("side (from the creature's left)", V[:, 1], V[:, 0]))
    zc = (lo[2] + hi[2]) / 2
    for k, (t, a, near) in enumerate(views):
        x0 = pad + k * (size + pad)
        dr.text((x0, pad), t, fill=(220, 220, 210), font=f)
        u = ((a - (a.min() + a.max()) / 2) / span + 0.5) * size
        v = (0.5 - (V[:, 2] - zc) / span) * size
        order = np.argsort(near)                                          # far first, near last
        px = np.zeros((size, size, 3), np.uint8)
        px[:] = (14, 14, 16)
        ui, vi = np.clip(u.astype(int), 0, size - 1), np.clip(v.astype(int), 0, size - 1)
        px[vi[order], ui[order]] = col[order]
        img.paste(Image.fromarray(px), (x0, pad + lab))
    dr.text((pad, size + lab + pad + 4), title + ", each point coloured by its distance to V10's skull:", fill=(170, 170, 160), font=f)
    dr.text((pad, size + lab + pad + 26), "grey < 0.5 mm (unchanged),  orange 0.5-3 mm,  red > 3 mm", fill=(170, 170, 160), font=f)
    img.save(path)
    log("wrote", os.path.relpath(path, REPO))


def skull_section(xs=X.ORDER):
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

    def world(ob):
        me = ob.data
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        M = np.asarray(ob.matrix_world)
        return co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]

    def clearance():
        """How close the skull's vertices come to each eyeball's surface (mm; V13's check), in the file open."""
        co, eco = world(bpy.data.objects["Skull_HD"]), world(bpy.data.objects["Eyeballs_HD"])
        res = {}
        for side, m in (("right", eco[:, 0] <= 0.0), ("left", eco[:, 0] > 0.0)):
            c = eco[m].mean(0)
            r = float(np.linalg.norm(eco[m] - c, axis=1).mean())
            near = co[np.linalg.norm(co - c, axis=1) < r + 0.05]
            res[side] = round(float((np.linalg.norm(near - c, axis=1) - r).min()) * 1000, 2)
        return res

    V10, F10 = rest(V10_HD)
    clear = {"V10": clearance()}
    tree = BVHTree.FromPolygons([tuple(v) for v in V10], F10.tolist())
    out = {}
    for x in xs:
        p = os.path.join(MODELS, f"green_stalker_v14_{x}.blend")
        if not os.path.exists(p):
            continue
        Vx, _ = rest(p)
        clear[x] = clearance()
        dist = np.array([tree.find_nearest(Vector(tuple(q)))[3] for q in Vx])
        change_map(Vx, dist, os.path.join(ROOT, "analysis", f"skull_change_{x}.png"), f"Exploration {X.TITLE[x]}: its skull")
        R = S.rot_x(math.radians(B.HEAD_PITCH))
        Q = ((Vx - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])
        hx, hy, hz = Q[:, 0], Q[:, 1], Q[:, 2]
        w = hy - H.face_y(hz, hx)
        res = {}
        for name, f in REGIONS.items():
            m = f(hx, hy, hz, w)
            d = dist[m]
            res[name] = dict(vertices=int(m.sum()), moved_over_1mm=round(float((d > 0.001).mean()), 4),
                             moved_over_3mm=round(float((d > 0.003).mean()), 4), max_mm=round(float(d.max()) * 1000, 2))
        moved = dist > 0.003
        res["where the skull moved over 3 mm (head frame, m)"] = dict(
            z=[round(float(hz[moved].min()), 3), round(float(hz[moved].max()), 3)],
            x=[round(float(hx[moved].min()), 3), round(float(hx[moved].max()), 3)],
            depth_behind_the_face=[round(float(w[moved].min()), 3), round(float(w[moved].max()), 3)]) if moved.any() else None
        out[x] = res
        log(f"skull {x}: " + "; ".join(f"{k[:40]}...: over 3 mm {v['moved_over_3mm']:.2%}, max {v['max_mm']} mm"
                                        for k, v in res.items() if isinstance(v, dict) and "max_mm" in v))
    out["eyeball_clearance_mm"] = clear
    out["eyeball_clearance_note"] = ("the skull's vertices nearest each eyeball's surface (mm), the creature's right and left eye: "
                                     "the new plating and the trimmed pocket must come no nearer the eyes than V10's bone")
    log("the bone's clearance from the eyeballs (mm, right / left): " + "; ".join(f"{k} {v['right']} / {v['left']}" for k, v in clear.items()))
    return out


# ----------------------------------------------------------------------------- the sheets' lines

def lines(res):
    out = {}
    op = res.get("openings", {}).get("the eyes from the front", {})
    if "V10" in op:
        def one(x):
            r, l = op[x]["right"], op[x]["left"]
            deg = lambda v: f"{round(v):+d}" if round(v) else "0"
            return (f"{x}: dark over the pupils {r['dark_over_pupil_cm']} / {l['dark_over_pupil_cm']} cm, top edge "
                    f"{deg(r['top_edge_slope_deg'])} / {deg(l['top_edge_slope_deg'])} deg")
        out["eyes"] = ["Measured from the front (the creature's right eye / left eye; slope + = the top edge falls toward the nose): "
                       + ";  ".join(one(x) for x in XS if x in op) + "."]
        for x in X.ORDER:
            if x in op:
                out[x] = ["Measured from the front (the creature's right eye / left eye): " + one("V10") + ";  " + one(x) + "."]
    g = res.get("game", {}).get("game_3m", {})
    if "V10" in g:
        out["game"] = ["Each eye's dark at 3 m, straight on (screen pixels, the creature's right / left eye; rows over the pupil): "
                       + ";  ".join(f"{x} {g[x]['right']['dark_px']} / {g[x]['left']['dark_px']} px ({g[x]['right']['rows_over_pupil']} / "
                                    f"{g[x]['left']['rows_over_pupil']} rows)" for x in XS if x in g) + "."]
    return out


SECTIONS = ("openings", "profile", "game", "skull")


def main(parts=SECTIONS):
    res = dict(about=__doc__.strip().split("\n\n", 1)[1])
    if MEASURE == "preview":
        openings_section()
        return
    if os.path.exists(OUT):
        old = json.load(open(OUT))
        res.update({k: v for k, v in old.items() if k in SECTIONS})
    for k, fn in (("openings", openings_section), ("profile", profile_section), ("game", game_section), ("skull", skull_section)):
        if k in parts:
            res[k] = fn()
    res["lines"] = lines(res)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    log("wrote", os.path.relpath(OUT, REPO))


if __name__ == "__main__":
    main(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else SECTIONS)

"""Green Stalker V17 - the left eye's variations measured against V16 R4 (the starting point): the two eyes as seen
(where each sits and how its dark lies round its pupil), at a player's distance, and where each variation's skull
differs from V16 R4's.

    bvenv/bin/python green_stalker_v17/src/gs17_check.py [outline,openings,game,skull,expression,hood]
        (after gs17_build.py for each variation and gs17_render.py render; GS17_MEASURE=preview measures
        gs17_render's 500 px previews instead, for the iterations, and prints only)

"The left eye" is the eye on the left as one looks at the creature: its own right (sx = -1), the one varied.  "The
right eye" (on the right as one looks at it: the creature's own left) is V16 R4's in every variation.

1. outline: each left opening as drawn (gs17_head's outline, seen from the front): its centre of area, its top and
   bottom over and under its eye, its highest and lowest points, its size - each against the right eye's.
2. openings: from the renders (V16 R4's and each variation's: the same cameras, the jaw at rest) - straight on (the
   eyes close and the face), 14 degrees round (the left eye nearer) and from a player's eye height.  Each opening is
   the dark round its pupil (luminance under 0.025, flooded out from the pupil: gs12_concept.openings, as V11's to
   V16's checks): its width, height and area (cm at the face); at the pupil's column, the dark over the pupil and
   under it; its top edge's slope (a line fitted across the middle 80 % of its width; + = falling toward the nose);
   its centre of area against its pupil; and between the two eyes: how far the right pupil, the right dark's centre
   and its top (at each pupil's column) stand over the left eye's.
3. game: at 3 m straight on and 14 degrees round, and at 6 m, as a 1080p screen shows the head (V13's scale): each
   eye's dark joined to its pupil (pixels), the rows of dark over and under the pupil, the right pupil's height over
   the left one's in screen rows, and how many of the screen's pixels differ from V16 R4's picture (luminance by more
   than 0.04) - on the picture's left half (the left eye's side) and its right half (the right eye's, which should
   not change).
4. skull: how far each vertex of the variation's skull lies from V16 R4's surface, by region - round the left eye,
   round the right eye, the mouth and the bone over the teeth, and the rest of the head (the clean-up decimation
   alone moves a vertex up to about a millimetre, anywhere); analysis/skull_change_<X>.png: the skull from the front
   and from the side, each point coloured by that distance; and how near the skull comes to each eyeball.  For a
   combination (gs17_variants.PARTS: round 2's L1 + L3), where its skull differs from each part's - it should differ
   from each only where the other part changes the bone.
5. expression (round 2): straight on and from a player's eye height, what makes a pair of eyes read as angry (both
   tops falling toward the nose, a V), as squinting (the lower edges rising toward the outer corners, the openings
   closing there) or as too alike (the right opening mirrored onto the left one, matched at the pupils or the centres);
   analysis/eyes_<X>_eyes_front.npz (V16 R4, L4, L1 + L3 and round 3's L4 + L1: both openings and their fitted
   edges, for the overlays).
Round 3 (A: L1 + L3, B: L4, C: L4 + L1, beside V16 R4) adds C (L4L1) to every section; A and B are measured from
the same renders and models as in round 2.
6. hood (round 3): how far the dark reaches over and under each pupil, not only in the pupil's own column (section 2's
   dark_over_pupil, which runs up any crack that rises straight over the pupil, as C's and L4's do) but as the median
   over the columns within 1 cm either side of it, so that a thin crack over the pupil does not count; and how far
   the crack reaches over that.
Writes analysis/eye_check.json (and lines for the sheets), analysis/outline_V16_R4_<view>.npy (V16 R4's left
opening in each close view, for the sheets' outline).
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(REPO, "green_stalker_v12", "src"))      # V12's dark-finding (read only)
sys.path.insert(0, os.path.join(REPO, "green_stalker_v3", "src"))
import numpy as np
from PIL import Image
import importlib
import gs17_variants as X
import gs12_concept as K
import gs3_body as B

R4_HD = os.path.join(REPO, "green_stalker_v16", "model", "variants", "green_stalker_v16_R4.blend")     # V16 R4 (read only)
MODELS = os.path.join(ROOT, "model", "variants")
OUT = os.path.join(ROOT, "analysis", "eye_check.json")
PREVIEW = os.environ.get("GS17_PREVIEW", os.path.join(ROOT, "model", "work", "preview"))
MEASURE = os.environ.get("GS17_MEASURE", "renders")
BASE = X.START
XS = (BASE,) + X.ORDER + tuple(dict.fromkeys(x for x in X.PAIR + X.TRIO if x not in X.ORDER))   # (L1L3, then L4L1, last)
ROUND1 = (BASE,) + X.ORDER
PAIR_XS = (BASE,) + X.PAIR
TRIO_XS = (BASE,) + X.TRIO                 # round 3: V16 R4, A (L1L3), B (L4), C (L4L1)
EYE_VIEWS = {   # name: (view, camera) - gs17_render's
    "both eyes close, straight on": ("eyes_front", (0, 2, (0.0, -0.46, 2.12), 6.0, 0.32)),
    "the face, straight on": ("face_front", (0, 2, (0.0, -0.48, 2.07), 6.0, 0.46)),
    "the face, 14 deg round (the left eye nearer)": ("face_off_left", (-14, 2, (0.0, -0.48, 2.07), 6.0, 0.46)),
    "the face from a player's eye height (8 deg below)": ("face_below", (0, -8, (0.0, -0.48, 2.07), 6.0, 0.48)),
}
GAME = {"game_3m": (0, -8, (0.0, -0.45, 2.02), 3.0, 0.8), "game_3m_left": (-14, -8, (0.0, -0.45, 2.02), 3.0, 0.8),
        "game_6m": (0, -4, (0.0, -0.45, 2.02), 6.0, 0.8)}          # gs17_render.GAME
SIDES = ("left", "right")         # the picture's left (the creature's right: the left eye), the picture's right


def log(*a):
    print("[gs17_check]", *a, flush=True)


def head_of(x):
    """gs17_head as variation x has it (module reloaded with GS17_VARIANT set)."""
    os.environ["GS17_VARIANT"] = x
    import gs17_head
    return importlib.reload(gs17_head)


def render_path(x, view):
    if MEASURE == "preview":
        return os.path.join(PREVIEW, f"{x}_{view}.png")
    return os.path.join(ROOT, "renders", x, f"{x}_{view}.png")


_PUP = {}


def pupils(x, cam, res):
    """The pupils' centres (px at res): the picture's left one (the left eye) first."""
    if x not in _PUP:
        H = head_of(x)
        _PUP[x] = np.array(H.pupil_centres())
    pp = K.project(B.head_to_world(_PUP[x]), cam, res)
    return sorted((tuple(float(c) for c in p) for p in pp), key=lambda p: p[0])


# ----------------------------------------------------------------------------- 1. the outline as drawn

def outline_section():
    th = np.linspace(-math.pi, math.pi, 2881)
    out = {}
    for x in XS:
        H = head_of(x)
        r = {}
        for sx, nm in ((1, "right"), (-1, "left")):
            cx, cz = H.OPEN_C[sx]
            R = H.outline_r(sx, th)
            px, pz = cx + sx * R * np.cos(th), cz + R * np.sin(th)
            a = px * np.roll(pz, -1) - np.roll(px, -1) * pz
            A = a.sum() / 2.0
            ccx = ((px + np.roll(px, -1)) * a).sum() / (6.0 * A)
            ccz = ((pz + np.roll(pz, -1)) * a).sum() / (6.0 * A)
            ex, ez = H.EYE["at"][sx]
            near = np.abs(px - ex) < 0.0008
            r[nm] = dict(eye_m=[ex, ez], centre_of_area_m=[round(float(ccx), 4), round(float(ccz), 4)], area_cm2=round(abs(float(A)) * 1e4, 1),
                         top_over_eye_cm=round(float(pz[near & (pz > ez)].min() - ez) * 100, 2),
                         bottom_under_eye_cm=round(float(ez - pz[near & (pz < ez)].max()) * 100, 2),
                         highest_m=round(float(pz.max()), 4), lowest_m=round(float(pz.min()), 4),
                         width_cm=round(float(px.max() - px.min()) * 100, 2), height_cm=round(float(pz.max() - pz.min()) * 100, 2))
        o, g = r["left"], r["right"]
        r["right_over_left_cm"] = dict(eye=round((g["eye_m"][1] - o["eye_m"][1]) * 100, 2),
                                        centre_of_area=round((g["centre_of_area_m"][1] - o["centre_of_area_m"][1]) * 100, 2),
                                        highest_point=round((g["highest_m"] - o["highest_m"]) * 100, 2),
                                        lowest_point=round((g["lowest_m"] - o["lowest_m"]) * 100, 2))
        out[x] = r
        log(f"outline {x}: left eye: top {o['top_over_eye_cm']} over its eye / bottom {o['bottom_under_eye_cm']} under, "
            f"{o['width_cm']} x {o['height_cm']} cm, area {o['area_cm2']} cm2 (right {g['top_over_eye_cm']} / {g['bottom_under_eye_cm']}, "
            f"{g['area_cm2']} cm2); the right eye {r['right_over_left_cm']['eye']:+.2f} cm over the left one, its opening's centre "
            f"{r['right_over_left_cm']['centre_of_area']:+.2f}, highest point {r['right_over_left_cm']['highest_point']:+.2f}")
    out["note"] = ("the openings as drawn (gs17_head.outline_r round OPEN_C), seen from the front, head frame (m); top_over_eye / "
                   "bottom_under_eye: at the eye's own column, from its centre; right_over_left_cm: + = the right eye's higher")
    return out


# ----------------------------------------------------------------------------- 2. the openings as rendered

def top_edge(reg):
    cols = np.nonzero(reg.any(0))[0]
    c0, c1 = cols.min(), cols.max() + 1
    m = int(round(0.1 * (c1 - c0)))
    cs = np.arange(c0 + m, c1 - m)
    cs = cs[reg[:, cs].any(0)]
    return cs, np.array([np.nonzero(reg[:, c])[0].min() for c in cs], float)


def opening(reg, pupil, cm_px, side):
    """One opening's numbers (cm); side 'left' (the picture's left: its nose to the picture's right) or 'right'."""
    ys, xs = np.nonzero(reg)
    px, py = pupil
    inward = 1.0 if side == "left" else -1.0               # the picture's x toward the nose
    c = int(round(px))
    col = np.nonzero(reg[:, max(c - 1, 0):c + 2].any(1))[0]
    cs, top = top_edge(reg)
    b, a = np.polyfit(cs, top, 1)
    slope = math.degrees(math.atan(b * inward))             # + : lower (a larger row) toward the nose
    k = int(np.argmin(np.abs(cs - px)))
    return dict(width_cm=round(float(xs.max() + 1 - xs.min()) * cm_px, 2), height_cm=round(float(ys.max() + 1 - ys.min()) * cm_px, 2),
                area_cm2=round(float(reg.sum()) * cm_px ** 2, 2),
                dark_over_pupil_cm=round(float(py - col.min()) * cm_px, 2), dark_under_pupil_cm=round(float(col.max() + 1 - py) * cm_px, 2),
                top_edge_slope_deg=round(slope, 1),
                centre_over_pupil_cm=round(float(py - (ys.mean() + 0.5)) * cm_px, 2),
                centre_outward_of_pupil_cm=round(float((xs.mean() + 0.5 - px) * -inward) * cm_px, 2),
                _top_row=float(top[k]), _centre_row=float(ys.mean() + 0.5), _pupil_row=float(py))


def openings_section(xs=XS, save_outline=True):
    out = {}
    for name, (view, cam) in EYE_VIEWS.items():
        row = {}
        for x in xs:
            p = render_path(x, view)
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            pp = pupils(x, cam, im.width)
            cm_px = cam[4] / im.width * 100.0
            regs = K.openings(im, pp, K.THR["render"])
            if x == BASE and save_outline and MEASURE != "preview":
                np.save(os.path.join(ROOT, "analysis", f"outline_{BASE}_{view}.npy"), regs[0])      # the left opening
            r = {side: opening(reg, q, cm_px, side) for side, reg, q in zip(SIDES, regs, pp)}
            o, g = r["left"], r["right"]
            # how far the right eye stands over the left one (cm at the face; rows grow downward)
            r["right_over_left_cm"] = dict(pupil=round((o["_pupil_row"] - g["_pupil_row"]) * cm_px, 2),
                                            dark_centre=round((o["_centre_row"] - g["_centre_row"]) * cm_px, 2),
                                            top_at_pupil=round((o["_top_row"] - g["_top_row"]) * cm_px, 2))
            for s in SIDES:
                for k in [k for k in r[s] if k.startswith("_")]:
                    del r[s][k]
            row[x] = r
            log(f"{view} {x}: left eye: dark over its pupil {o['dark_over_pupil_cm']} / under {o['dark_under_pupil_cm']}, top's slope "
                f"{o['top_edge_slope_deg']} deg, {o['width_cm']} x {o['height_cm']} cm, {o['area_cm2']} cm2, its centre "
                f"{o['centre_outward_of_pupil_cm']:+.2f} out of / {o['centre_over_pupil_cm']:+.2f} over its pupil (right eye: "
                f"{g['dark_over_pupil_cm']} / {g['dark_under_pupil_cm']}, slope {g['top_edge_slope_deg']}, {g['area_cm2']} cm2); the right pupil "
                f"{r['right_over_left_cm']['pupil']:+.2f} cm over the left one, its dark's centre {r['right_over_left_cm']['dark_centre']:+.2f}, "
                f"its top {r['right_over_left_cm']['top_at_pupil']:+.2f}")
        out[name] = row
    out["note"] = ("right = the eye on the right as one looks at the creature (its own left), left = the eye on the left (its own right).  "
                   "dark_over_pupil_cm / dark_under_pupil_cm: at the pupil's column, from the pupil to the top / bottom of the dark.  "
                   "top_edge_slope_deg: + = the top edge falls toward the nose.  right_over_left_cm: how far the right pupil, the "
                   "right dark's centre of area and its top (at its pupil's column) stand over the left eye's (cm at the face).")
    return out


# ----------------------------------------------------------------------------- 3. at a player's distance

def game_section(xs=XS, reach_cm=6.0):
    out = {}
    thr = K.THR["render"]
    for nm, cam in GAME.items():
        row = {}
        L10 = None
        for x in xs:
            p = render_path(x, nm)
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            n = im.width
            L = K.lum(im)
            if x == BASE:
                L10 = L
            dark = L < thr
            yy, xx = np.mgrid[0:n, 0:n]
            cm_px = cam[4] / n * 100.0
            row[x] = {}
            pp = pupils(x, cam, n)
            for side, q in zip(SIDES, pp):
                d2 = (xx + 0.5 - q[0]) ** 2 + (yy + 0.5 - q[1]) ** 2
                m = (dark | (d2 <= 1.5 ** 2)) & (d2 <= (reach_cm / cm_px) ** 2)
                reg = K.flood(m, q)
                c, r = int(q[0]), int(q[1])
                up = 0
                while r - 1 - up >= 0 and m[r - 1 - up, c]:
                    up += 1
                down = 0
                while r + 1 + down < n and m[r + 1 + down, c]:
                    down += 1
                row[x][side] = dict(dark_px=int(reg.sum()), rows_over_pupil=int(up), rows_under_pupil=int(down))
            row[x]["right_pupil_over_left_rows"] = round(pp[0][1] - pp[1][1], 1)
            if L10 is not None and x != BASE:
                dif = np.abs(L - L10) > 0.04
                nose = int(round((pp[0][0] + pp[1][0]) / 2.0))           # between the pupils
                row[x]["pixels_differing_from_V16_R4"] = dict(left_half=int(dif[:, :nose].sum()), right_half=int(dif[:, nose:].sum()))
        out[nm] = row
        log(f"{nm}: " + "; ".join(f"{x} left {r['left']['dark_px']} px ({r['left']['rows_over_pupil']} over / {r['left']['rows_under_pupil']} under the pupil), "
                                  f"right {r['right']['dark_px']} px ({r['right']['rows_over_pupil']} / {r['right']['rows_under_pupil']}), right pupil "
                                  f"{r['right_pupil_over_left_rows']} rows higher"
                                  + (f", px differing from V16 R4 {r['pixels_differing_from_V16_R4']}" if "pixels_differing_from_V16_R4" in r else "")
                                  for x, r in row.items()))
    out["note"] = ("per eye (right = the eye on the right as one looks at the creature; left = the eye on the left): its dark "
                   "(luminance under %.3f) joined to the pupil within %.0f cm of it, in screen pixels; in the pupil's column, the rows of "
                   "dark over and under it; right_pupil_over_left_rows: screen rows; pixels_differing_from_V16_R4: screen pixels whose "
                   "luminance differs from V16 R4's picture by more than 0.04, on the picture's left half (the left eye's side, up to "
                   "the point between the pupils) and its right half" % (thr, reach_cm))
    return out


# ----------------------------------------------------------------------------- 4. the skull against V16 R4's

def change_map(V, d, path, title):
    """The skull from the front and from its right side, each vertex coloured by d (its distance to V16 R4's
    skull): grey under 0.5 mm, orange to 3 mm, red beyond (as V7's to V16's checks drew theirs)."""
    from PIL import ImageDraw, ImageFont
    size, pad, lab = 560, 16, 30
    lo, hi = V.min(0), V.max(0)
    span = float(max(hi - lo)) * 1.04
    col = np.where(d[:, None] < 0.0005, np.array([150, 150, 142]), np.where(d[:, None] < 0.003, np.array([235, 150, 40]), np.array([220, 40, 30])))
    img = Image.new("RGB", (2 * size + 3 * pad, size + lab + 2 * pad + 44), (14, 14, 16))
    dr = ImageDraw.Draw(img)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    views = (("front (the left eye is on the left)", V[:, 0], -V[:, 1]), ("side (from the creature's right, the left eye's side)", -V[:, 1], -V[:, 0]))
    zc = (lo[2] + hi[2]) / 2
    for k, (t, a, near) in enumerate(views):
        x0 = pad + k * (size + pad)
        dr.text((x0, pad), t, fill=(220, 220, 210), font=f)
        u = ((a - (a.min() + a.max()) / 2) / span + 0.5) * size
        v = (0.5 - (V[:, 2] - zc) / span) * size
        order = np.argsort(near)
        px = np.zeros((size, size, 3), np.uint8)
        px[:] = (14, 14, 16)
        ui, vi = np.clip(u.astype(int), 0, size - 1), np.clip(v.astype(int), 0, size - 1)
        px[vi[order], ui[order]] = col[order]
        img.paste(Image.fromarray(px), (x0, pad + lab))
    dr.text((pad, size + lab + pad + 4), title + ", each point coloured by its distance to V16 R4's skull:", fill=(170, 170, 160), font=f)
    dr.text((pad, size + lab + pad + 26), "grey < 0.5 mm (unchanged),  orange 0.5-3 mm,  red > 3 mm", fill=(170, 170, 160), font=f)
    img.save(path)
    log("wrote", os.path.relpath(path, REPO))


def skull_section(xs=XS[1:]):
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
        for side, m in (("right", eco[:, 0] > 0.0), ("left", eco[:, 0] <= 0.0)):
            c = eco[m].mean(0)
            r = float(np.linalg.norm(eco[m] - c, axis=1).mean())
            near = co[np.linalg.norm(co - c, axis=1) < r + 0.05]
            res[side] = round(float((np.linalg.norm(near - c, axis=1) - r).min()) * 1000, 2)
        return res

    def to_head(Vw):
        R = S.rot_x(math.radians(B.HEAD_PITCH))
        return ((Vw - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])

    V10v, F10 = rest(R4_HD)                          # (V16 R4's skull, the starting point)
    clear = {BASE: clearance()}
    tree = BVHTree.FromPolygons([tuple(v) for v in V10v], F10.tolist())
    H10 = head_of(BASE)
    # (V16 R4's opening centres, kept: head_of reloads the one module in place, so H10 becomes each variation's)
    C10 = {sx: tuple(float(v) for v in H10.OPEN_C[sx]) for sx in (-1, 1)}
    out = {}
    for x in xs:
        p = os.path.join(MODELS, f"green_stalker_v17_{x}.blend")
        if not os.path.exists(p):
            continue
        Vx, Fx = rest(p)
        clear[x] = clearance()
        dist = np.array([tree.find_nearest(Vector(tuple(q)))[3] for q in Vx])
        change_map(Vx, dist, os.path.join(ROOT, "analysis", f"skull_change_{x}.png"), f"Variation {X.NAMES[x]}: its skull")
        Q = to_head(Vx)
        hx, hy, hz = Q[:, 0], Q[:, 1], Q[:, 2]
        w = hy - H10.face_y(hz, hx)
        Hx = head_of(x)
        near_left = np.zeros(len(Q), bool)
        for c in (C10[-1], Hx.OPEN_C[-1]):                   # round the left opening, V16 R4's or the variation's
            near_left |= (np.hypot(hx - c[0], hz - c[1]) < 0.090) & (w < 0.14)   # (9 cm: L3's bar reaches 8 cm out)
        c = C10[1]
        near_right = (np.hypot(hx - c[0], hz - c[1]) < 0.075) & (w < 0.14) & ~near_left
        mouth = (hz <= -0.075) & ~near_right & ~near_left
        regions = {"round the left eye (within 9 cm of its opening's centre, V16 R4's or the variation's, in the head's front 14 cm)": near_left,
                   "round the right eye (within 7.5 cm of its opening's centre, in the head's front 14 cm)": near_right,
                   "the mouth, the upper jaw and the bone over the teeth (over 7.5 cm under the eye line)": mouth,
                   "the rest of the head": ~near_right & ~near_left & ~mouth}
        res = {}
        for name, m in regions.items():
            d = dist[m]
            res[name] = dict(vertices=int(m.sum()), moved_over_half_mm=round(float((d > 0.0005).mean()), 4),
                             moved_over_1mm=round(float((d > 0.001).mean()), 4), moved_over_3mm=round(float((d > 0.003).mean()), 4),
                             max_mm=round(float(d.max()) * 1000, 2) if len(d) else 0.0)
        moved = dist > 0.001
        res["where the skull moved over 1 mm (head frame, m)"] = dict(
            x=[round(float(hx[moved].min()), 3), round(float(hx[moved].max()), 3)],
            z=[round(float(hz[moved].min()), 3), round(float(hz[moved].max()), 3)],
            depth_behind_the_face=[round(float(w[moved].min()), 3), round(float(w[moved].max()), 3)]) if moved.any() else None
        mr = moved & ~near_right & ~near_left & ~mouth           # anything over 1 mm in "the rest of the head": where
        cl = Hx.OPEN_C[-1]
        res["where the rest of the head moved over 1 mm (head frame, m)"] = dict(
            vertices=int(mr.sum()), x=[round(float(hx[mr].min()), 3), round(float(hx[mr].max()), 3)],
            z=[round(float(hz[mr].min()), 3), round(float(hz[mr].max()), 3)],
            depth_behind_the_face=[round(float(w[mr].min()), 3), round(float(w[mr].max()), 3)],
            across_from_the_left_opening_centre=[round(float(np.hypot(hx[mr] - cl[0], hz[mr] - cl[1]).min()), 3),
                                                 round(float(np.hypot(hx[mr] - cl[0], hz[mr] - cl[1]).max()), 3)]) if mr.any() else None
        res["triangles"] = dict(v16_r4=int(len(F10)), variation=int(len(Fx)))
        out[x] = res
        log(f"skull {x}: " + "; ".join(f"{k.split(' (')[0]}: over 1 mm {v['moved_over_1mm']:.2%}, max {v['max_mm']} mm"
                                        for k, v in res.items() if isinstance(v, dict) and "max_mm" in v))
    # a combination (X.PARTS: L1 + L3): where its skull differs from each part's.  It should differ from each one only
    # where the other part changes the bone - from L1 round L3's bar, from L3 over the eye, where L1 changes it.
    combos = {}
    for x, parts in X.PARTS.items():
        px_ = os.path.join(MODELS, f"green_stalker_v17_{x}.blend")
        pq = {q: os.path.join(MODELS, f"green_stalker_v17_{q}.blend") for q in parts}
        if x not in xs or not os.path.exists(px_) or not all(os.path.exists(v) for v in pq.values()):
            continue
        Vx, _ = rest(px_)
        Q = to_head(Vx)
        hx, hy, hz = Q[:, 0], Q[:, 1], Q[:, 2]
        w = hy - H10.face_y(hz, hx)                      # (face_y is the same in every variation)
        P = X.params(x)
        A = np.array(P["l_bar"]["pts"], float)
        d_bar = np.full(len(Q), np.inf)
        for a0, a1 in zip(A[:-1], A[1:]):                 # from the bar's axis, as seen from the front
            e = a1 - a0
            t = np.clip(((hx - a0[0]) * e[0] + (hz - a0[1]) * e[1]) / float(e @ e), 0.0, 1.0)
            d_bar = np.minimum(d_bar, np.hypot(hx - (a0[0] + t * e[0]), hz - (a0[1] + t * e[1])))
        ez = P["l_eye"][1]
        cl = tuple(float(v) for v in head_of(x).OPEN_C[-1])
        zones = {"round the bar (within 3.5 cm of its axis, seen from the front, in the head's front 14 cm)": (d_bar < 0.035) & (w < 0.14),
                 "over the eye (over 0.5 cm above its centre, within 9 cm of the opening's centre, in the head's front 14 cm)":
                     (hz > ez + 0.005) & (np.hypot(hx - cl[0], hz - cl[1]) < 0.090) & (w < 0.14)}
        res = {}
        for q, pth in pq.items():
            Vq, Fq = rest(pth)
            tq = BVHTree.FromPolygons([tuple(v) for v in Vq], Fq.tolist())
            dq = np.array([tq.find_nearest(Vector(tuple(v)))[3] for v in Vx])
            zn = list(zones)[0] if X.params(q)["l_bar"] is None else list(zones)[1]
            z, moved = zones[zn], dq > 0.001
            res[f"against {q}"] = dict(expected_where=zn, vertices=int(len(Vx)), moved_over_1mm=int(moved.sum()), max_mm=round(float(dq.max()) * 1000, 2),
                                       moved_there=int((moved & z).sum()), moved_elsewhere=int((moved & ~z).sum()),
                                       max_elsewhere_mm=round(float(dq[~z].max()) * 1000, 2))
            log(f"combination {x} against {q}: {int(moved.sum())} vertices over 1 mm (max {dq.max() * 1000:.1f} mm), {int((moved & z).sum())} "
                f"of them {zn.split(' (')[0]}, {int((moved & ~z).sum())} elsewhere (the largest elsewhere {dq[~z].max() * 1000:.2f} mm)")
        combos[x] = res
    out["combinations"] = combos
    out["combinations_note"] = ("a combination's skull against each of its parts' (each vertex's distance to that part's skull): it "
                                "should differ from each only where the other part changes the bone")
    out["eyeball_clearance_mm"] = clear
    out["eyeball_clearance_note"] = ("the skull's vertices nearest each eyeball's surface (mm): right = the eye on the right as one looks "
                                     "at the creature, left = the eye on the left (the creature's own right)")
    log("the bone's clearance from the eyeballs (mm, right / left): " + "; ".join(f"{k} {v['right']} / {v['left']}" for k, v in clear.items()))
    return out


# ----------------------------------------------------------------------------- 5. the expression (round 2)

EXPR_VIEWS = ("both eyes close, straight on", "the face from a player's eye height (8 deg below)")


def edge_line(reg, which):
    """A line fitted to an opening's top ('top') or lower ('bottom') edge across the middle 80 % of its width:
    (b, a, first column, last column), row = a + b * column (rows grow downward)."""
    cols = np.nonzero(reg.any(0))[0]
    c0, c1 = cols.min(), cols.max() + 1
    m = int(round(0.1 * (c1 - c0)))
    cs = np.arange(c0 + m, c1 - m)
    cs = cs[reg[:, cs].any(0)]
    rows = np.array([(np.nonzero(reg[:, c])[0].min() if which == "top" else np.nonzero(reg[:, c])[0].max() + 1) for c in cs], float)
    b, a = np.polyfit(cs, rows, 1)
    return float(b), float(a), int(cs.min()), int(cs.max())


def attitude(reg, side):
    """An opening's attitude - each slant in degrees, + = its outer end higher (its inner end, toward the nose, lower) -
    and how open it is."""
    inward = 1.0 if side == "left" else -1.0               # the picture's x toward the nose
    out_up = lambda b: round(math.degrees(math.atan(b * inward)), 1)
    top, bot = edge_line(reg, "top"), edge_line(reg, "bottom")
    ys, xs = np.nonzero(reg)
    lam, vec = np.linalg.eigh(np.cov(np.vstack([xs, ys]).astype(float)))
    ax = vec[:, 1]                                          # the long axis
    cols = np.nonzero(reg.any(0))[0]
    c0, c1 = int(cols.min()), int(cols.max()) + 1
    h = np.array([reg[:, c].sum() for c in range(c0, c1)], float)          # the dark's height in each column
    u = (np.arange(c0, c1) - c0 + 0.5) / (c1 - c0)
    o = 1.0 - u if side == "left" else u                   # 0 at the inner end, 1 at the outer end
    return dict(top_outer_end_up_deg=out_up(top[0]), lower_edge_outer_end_up_deg=out_up(bot[0]),
                long_axis_outer_end_up_deg=out_up(ax[1] / ax[0]) if abs(ax[0]) > 1e-9 else 90.0,
                long_over_short_axis=round(float(math.sqrt(lam[1] / max(lam[0], 1e-9))), 2),
                height_over_width=round(float((ys.max() + 1 - ys.min()) / (xs.max() + 1 - xs.min())), 2),
                outer_third_height_share=round(float(h[o > 2.0 / 3.0].mean() / h[(o >= 1.0 / 3.0) & (o <= 2.0 / 3.0)].mean()), 2),
                _top=top, _bottom=bot)


def mirrored_overlap(regL, regR, at_l, at_r):
    """The right opening mirrored (left for right) and moved so that its point at_r lies on the left one's at_l: the
    share of the two that coincide (intersection over union)."""
    ys, xs = np.nonzero(regR)
    col = np.floor(at_r[0] + at_l[0] - (xs + 0.5)).astype(int)
    row = np.floor(ys + 0.5 + at_l[1] - at_r[1]).astype(int)
    ok = (col >= 0) & (col < regL.shape[1]) & (row >= 0) & (row < regL.shape[0])
    M = np.zeros_like(regL, bool)
    M[row[ok], col[ok]] = True
    return round(float((M & regL).sum() / (M | regL).sum()), 3)


def expression_section(xs=XS):
    """Round 2: what makes a pair of eyes read as angry (both tops falling toward the nose - a V), as squinting (the
    openings closing, the lower edges rising toward the outer corners) or as too alike (the right opening, mirrored,
    matching the left one) - from the renders straight on and from a player's eye height."""
    out = {}
    for name in EXPR_VIEWS:
        view, cam = EYE_VIEWS[name]
        row = {}
        for x in xs:
            p = render_path(x, view)
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            pp = pupils(x, cam, im.width)
            regs = K.openings(im, pp, K.THR["render"])
            r = {side: attitude(reg, side) for side, reg in zip(SIDES, regs)}
            cen = [((np.nonzero(g)[1].mean() + 0.5), (np.nonzero(g)[0].mean() + 0.5)) for g in regs]
            tl, tr = r["left"]["top_outer_end_up_deg"], r["right"]["top_outer_end_up_deg"]
            tops = ("a V - both inner ends lower" if tl > 3 and tr > 3 else "half a V - one inner end lower" if max(tl, tr) > 3
                    else "no V - neither inner end lower")
            r["both"] = dict(tops=tops, overlap_mirrored_at_pupils=mirrored_overlap(regs[0], regs[1], pp[0], pp[1]),
                             overlap_mirrored_at_centres=mirrored_overlap(regs[0], regs[1], cen[0], cen[1]),
                             long_axes_differ_deg=round(abs(r["left"]["long_axis_outer_end_up_deg"] - r["right"]["long_axis_outer_end_up_deg"]), 1),
                             area_left_over_right=round(float(regs[0].sum() / regs[1].sum()), 2))
            if view == "eyes_front" and (x in PAIR_XS or x in TRIO_XS) and MEASURE != "preview":      # for the sheets' overlays
                np.savez_compressed(os.path.join(ROOT, "analysis", f"eyes_{x}_{view}.npz"), left=regs[0], right=regs[1], pupils=np.array(pp),
                                    lines=np.array([r[s][k] for s in SIDES for k in ("_top", "_bottom")], float))
            for s in SIDES:
                for k in [k for k in r[s] if k.startswith("_")]:
                    del r[s][k]
            row[x] = r
            L, R, b = r["left"], r["right"], r["both"]
            log(f"{view} {x}: tops (+ = inner end lower) {L['top_outer_end_up_deg']} / {R['top_outer_end_up_deg']} ({b['tops']}); lower edges "
                f"rising outward {L['lower_edge_outer_end_up_deg']} / {R['lower_edge_outer_end_up_deg']}; long axes {L['long_axis_outer_end_up_deg']} / "
                f"{R['long_axis_outer_end_up_deg']} (long/short {L['long_over_short_axis']} / {R['long_over_short_axis']}); height/width "
                f"{L['height_over_width']} / {R['height_over_width']}; outer third's height {L['outer_third_height_share']} / {R['outer_third_height_share']} "
                f"of the middle's; mirrored overlap at the pupils {b['overlap_mirrored_at_pupils']}, at the centres {b['overlap_mirrored_at_centres']}")
        out[name] = row
    out["note"] = ("left = the eye on the left as one looks at the creature (its own right), right = the eye on the right.  Every slant in "
                   "degrees, + = the outer end higher, the inner end (toward the nose) lower: top_outer_end_up_deg (a line fitted to the "
                   "top edge across the middle 80 % of the opening's width; both + = a V, the angry direction; both - = the inner ends "
                   "raised, the questioning direction), lower_edge_outer_end_up_deg (the same for the lower edge; + = rising toward the "
                   "outer corner, as a squint's lower lid does), long_axis_outer_end_up_deg (the dark's principal axis; it means little "
                   "where long_over_short_axis is near 1).  height_over_width: the dark's bounding box.  outer_third_height_share: the "
                   "dark's mean height across the outer third of its width over its mean height across the middle third (small = closing "
                   "toward the outer corner).  overlap_mirrored_*: the right opening mirrored and laid on the left one, matched at the "
                   "pupils or at the centres of area - the share of the two that coincide (1 = the same shape).")
    return out


# ----------------------------------------------------------------------------- 6. the hood over the pupil (round 3)

def hood_section(xs=XS, reach_cm=1.0):
    """Round 3: the dark over and under each pupil - in the pupil's own column (as section 2) and as the median over
    the columns within reach_cm either side of it, so that a thin crack rising straight over the pupil does not count."""
    out = {}
    for name, (view, cam) in EYE_VIEWS.items():
        row = {}
        for x in xs:
            p = render_path(x, view)
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            pp = pupils(x, cam, im.width)
            cm_px = cam[4] / im.width * 100.0
            regs = K.openings(im, pp, K.THR["render"])
            r = {}
            for side, reg, (px, py) in zip(SIDES, regs, pp):
                c = int(round(px))
                col = np.nonzero(reg[:, max(c - 1, 0):c + 2].any(1))[0]
                k = int(round(reach_cm / cm_px))
                cs = [cc for cc in range(c - k, c + k + 1) if 0 <= cc < reg.shape[1] and reg[:, cc].any()]
                over = np.array([py - np.nonzero(reg[:, cc])[0].min() for cc in cs]) * cm_px
                under = np.array([np.nonzero(reg[:, cc])[0].max() + 1 - py for cc in cs]) * cm_px
                r[side] = dict(dark_over_pupil_at_its_column_cm=round(float(py - col.min()) * cm_px, 2),
                               dark_over_pupil_median_cm=round(float(np.median(over)), 2),
                               dark_over_pupil_lowest_cm=round(float(over.min()), 2),
                               dark_under_pupil_median_cm=round(float(np.median(under)), 2),
                               pupil_from_top_share=round(float(np.median(over) / (np.median(over) + np.median(under))), 2))
                r[side]["crack_over_the_top_cm"] = round(r[side]["dark_over_pupil_at_its_column_cm"] - r[side]["dark_over_pupil_median_cm"], 2)
            row[x] = r
            L = r["left"]
            log(f"hood {view} {x}: left eye: dark over its pupil {L['dark_over_pupil_at_its_column_cm']} at its column, {L['dark_over_pupil_median_cm']} "
                f"beside it (median within {reach_cm:.0f} cm; lowest {L['dark_over_pupil_lowest_cm']}), under {L['dark_under_pupil_median_cm']}; the pupil "
                f"{L['pupil_from_top_share']:.0%} of the way down; right eye {r['right']['dark_over_pupil_median_cm']} / {r['right']['dark_under_pupil_median_cm']}")
        out[name] = row
    out["note"] = ("left = the eye on the left as one looks at the creature, right = the eye on the right.  dark_over_pupil_at_its_column_cm: as "
                   "section 2 (openings) measures it, in the pupil's own column - it runs up any crack rising over the pupil; "
                   "dark_over_pupil_median_cm / dark_under_pupil_median_cm: the median over the columns within %.0f cm either side of the pupil "
                   "(a thin crack does not count); dark_over_pupil_lowest_cm: the lowest top there; pupil_from_top_share: how far down the dark "
                   "the pupil sits (median over / (over + under)); crack_over_the_top_cm: how far the dark in the pupil's column reaches over "
                   "the median top (a crack straight over the pupil)" % reach_cm)
    return out


# ----------------------------------------------------------------------------- the sheets' lines

def lines(res):
    """Lines for the sheets: 'sheets' (round 1's models), 'per' (one line per model, for the R4-beside-X sheets),
    'pair' (round 2: V16 R4, L4 and L1 + L3) and 'trio' (round 3: V16 R4, A, B and C)."""
    out = {}
    op = res.get("openings", {}).get("both eyes close, straight on", {})
    g = res.get("game", {}).get("game_3m", {})
    sheet, per = [], {}

    def one(x):
        r = op[x]
        o = r["left"]
        return (f"{X.NAMES[x].split(' - ')[0].replace(' (start)', '')}: the left eye's dark {o['width_cm']:.1f} x {o['height_cm']:.1f} cm, "
                f"{o['area_cm2']:.0f} cm2, over / under its pupil {o['dark_over_pupil_cm']:.1f} / {o['dark_under_pupil_cm']:.1f} cm, its top "
                f"climbing {-o['top_edge_slope_deg']:.0f} deg toward the nose; the right pupil {r['right_over_left_cm']['pupil']:+.1f} cm over the left one")

    def game(x):
        return (f"{X.NAMES[x].split(' - ')[0].replace(' (start)', '')} left eye's dark {g[x]['left']['dark_px']} px "
                f"({g[x]['left']['rows_over_pupil']} rows over its pupil, {g[x]['left']['rows_under_pupil']} under)"
                + (f", {g[x]['pixels_differing_from_V16_R4']['left_half']} px differ from V16 R4 on the left eye's side and "
                   f"{g[x]['pixels_differing_from_V16_R4']['right_half']} on the right eye's" if "pixels_differing_from_V16_R4" in g[x] else ""))
    if BASE in op:
        head = ("Measured straight on (the right eye, V16 R4's in all: dark over / under its pupil %.1f / %.1f cm, its top climbing %.0f deg toward "
                "the nose; a minus sign means it falls toward the nose): " % (op[BASE]["right"]["dark_over_pupil_cm"], op[BASE]["right"]["dark_under_pupil_cm"],
                                                                 -op[BASE]["right"]["top_edge_slope_deg"]))
        sheet.append(head + ";  ".join(one(x) for x in ROUND1 if x in op) + ".")
        for x in XS:
            if x in op:
                per[x] = ["Measured straight on: " + one(x) + "."]
    if BASE in g:
        sheet.append("At 3 m on a 1080p screen: " + ";  ".join(game(x) for x in ROUND1 if x in g) + ".")
        for x in XS:
            if x in g:
                per.setdefault(x, []).append("At 3 m (1080p): " + game(x) + ".")
    out["sheets"] = sheet
    out["per"] = per
    ex = res.get("expression", {}).get("both eyes close, straight on", {})

    def expr(x):
        L, R, b = ex[x]["left"], ex[x]["right"], ex[x]["both"]
        return (f"{X.NAMES[x].split(' - ')[0].replace(' (start)', '')}: tops {L['top_outer_end_up_deg']:+.0f} / {R['top_outer_end_up_deg']:+.0f} deg "
                f"({b['tops']}), lower edges {L['lower_edge_outer_end_up_deg']:+.0f} / {R['lower_edge_outer_end_up_deg']:+.0f} deg, height / width "
                f"{L['height_over_width']:.2f} / {R['height_over_width']:.2f}; the right eye mirrored onto the left: {b['overlap_mirrored_at_pupils']:.0%} "
                f"in common matched at the pupils, {b['overlap_mirrored_at_centres']:.0%} at the centres")
    pair = []
    if BASE in op:
        pair.append(head + ";  ".join(one(x) for x in PAIR_XS if x in op) + ".")
    if BASE in ex:
        pair.append("The pair straight on, left eye / right eye (slants: + = the outer end higher, the inner end lower; a V of both tops "
                    "is the angry direction, a lower edge rising outward a squint's): " + ";  ".join(expr(x) for x in PAIR_XS if x in ex) + ".")
    if BASE in g:
        pair.append("At 3 m on a 1080p screen: " + ";  ".join(game(x) for x in PAIR_XS if x in g) + ".")
    out["pair"] = pair
    # round 3: the same lines, each model under its letter (A = L1 + L3, B = L4, C = L4 + L1), the dark over the
    # pupil as the hood measures it (beside any crack over the pupil)
    tag = lambda x: X.TRIO_NAMES.get(x, X.NAMES[x].split(' - ')[0].replace(' (start)', ''))
    lab = lambda s, x: tag(x) + s[len(X.NAMES[x].split(' - ')[0].replace(' (start)', '')):]
    hd = res.get("hood", {}).get("both eyes close, straight on", {})

    def one3(x):
        r, h = op[x], hd[x]["left"]
        o = r["left"]
        return (f"{tag(x)}: the left eye's dark {o['width_cm']:.1f} x {o['height_cm']:.1f} cm, {o['area_cm2']:.0f} cm2; over its pupil "
                f"{h['dark_over_pupil_median_cm']:.1f} cm beside it (the median within 1 cm either side; {h['dark_over_pupil_at_its_column_cm']:.1f} "
                f"in its own column{', up the crack' if h['crack_over_the_top_cm'] >= 0.5 else ''}), under it {h['dark_under_pupil_median_cm']:.1f} cm; "
                f"its top climbing {-o['top_edge_slope_deg']:.0f} deg toward the nose")
    trio = []
    if BASE in op and BASE in hd:
        h = hd[BASE]["right"]
        trio.append("Measured straight on (the right eye, V16 R4's in all: dark over / under its pupil %.1f / %.1f cm beside it, its top climbing "
                    "%.0f deg toward the nose): " % (h["dark_over_pupil_median_cm"], h["dark_under_pupil_median_cm"], -op[BASE]["right"]["top_edge_slope_deg"])
                    + ";  ".join(one3(x) for x in TRIO_XS if x in op and x in hd) + ".")
    if BASE in ex:
        trio.append("The pair straight on, left eye / right eye (slants: + = the outer end higher, the inner end lower; a V of both tops "
                    "is the angry direction, a lower edge rising outward a squint's): " + ";  ".join(lab(expr(x), x) for x in TRIO_XS if x in ex) + ".")
    if BASE in g:
        trio.append("At 3 m on a 1080p screen: " + ";  ".join(lab(game(x), x) for x in TRIO_XS if x in g) + ".")
    out["trio"] = trio
    return out


SECTIONS = ("outline", "openings", "game", "skull", "expression", "hood")


def main(parts=SECTIONS):
    res = dict(about=__doc__.strip().split("\n\n", 1)[1])
    if MEASURE == "preview":
        if "outline" in parts:
            outline_section()
        openings_section(save_outline=False)
        if "game" in parts:
            game_section()
        return
    if os.path.exists(OUT):
        old = json.load(open(OUT))
        res.update({k: v for k, v in old.items() if k in SECTIONS})
    for k, fn in (("outline", outline_section), ("openings", openings_section), ("game", game_section), ("skull", skull_section),
                  ("expression", expression_section), ("hood", hood_section)):
        if k in parts:
            res[k] = fn()
    res["lines"] = lines(res)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    log("wrote", os.path.relpath(OUT, REPO))


if __name__ == "__main__":
    main(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else SECTIONS)

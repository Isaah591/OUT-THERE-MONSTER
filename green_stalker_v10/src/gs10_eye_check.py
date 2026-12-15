"""Green Stalker V10 - the eyes measured: the openings and the pupils against the concept's (its front,
head-on, and its head detail, drawn about 14 degrees round) and V9's, the light round the openings, and
the skull against V9's.

    bvenv/bin/python green_stalker_v10/src/gs10_eye_check.py [openings,light,skull]
        (after gs10_build.py, and gs10_render.py face and v9 for the first two)

1. The openings and the pupils, in the close-ups at rest - V10's (renders/face/V10_*.png) and V9's
   (green_stalker_v9/renders/closeups/V9_Neutral_front.png and renders/v9/V9_face_off_front.png: the
   same cameras, lighting and settings) - on gs10_concept's frame (one head width; from the middle
   across, from the top of the crown down):
   - from the front (CLOSE['front']), against the concept-front;
   - from 14 degrees round (CLOSE['off_front']), against the concept's head detail, which shows the head
     about that far round (gs10_head.TURN), each laid on the other by the pupils (gs10_concept.pupil_frame).
   Each opening is the dark round its pupil (gs10_concept.measure): its extent, area and solidity (its area
   over its convex hull's: 1 for a convex, rounded outline, lower the more broken and angular), and
   against the concept's: their overlap (intersection over union), how far apart their middles are and
   the ratio of their areas.  And where each pupil sits in its dark (gs10_concept.pupil_place): at its
   column, the share of the dark above it (0: at the top edge, 1: at the bottom); at its row, the share
   of the dark between the outer edge and it (1: at the edge toward the bridge); how much dark is round it.
   From the front, also the bone between the openings (its middle across, from the face's centre line,
   and its width) and how far apart in height the pupils are.
2. The light round the openings, from 14 degrees round against the head detail (the concept-front is too
   soft for it): the median luminance in bands out from each opening's dark (BANDS: 0-2, 2-4, 4-7, 7-10
   and 10-15 % of a head width out), above its middle and below it, within 16 % of a head width either
   side of it, each divided by the band over the opening 2-4 % out (the lit bone just above it) - how
   dark the bone round the opening is beside the bone over it.  The renders are blurred first to the head
   detail's sharpness (a Gaussian of BLUR_HW head widths), so their crisp edges are not counted as lighter
   than the picture's soft ones.
3. The skull against V9's: how far each vertex of V10's Skull_HD lies from V9's surface (rest pose), by
   region (REGIONS; heights from the eye line, z = 0 in gs10_head's frame; depths behind the face's
   front): the face round the eyes, where V10 works (from 7.5 cm under the eye line to 8.5 cm over it, in
   the head's front 13 cm), the forehead and the crown over it, the upper jaw and the mouth's roof under
   it, inside the head, the back of the skull and the temples' rear.  The decimation alone moves a
   vertex up to about a millimetre (V7's README).  Also analysis/skull_change_map.png: V10's skull from
   the front and the side, each point coloured by its distance to V9's.
Writes analysis/eye_check.json.
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import gs10_head as H                                 # (puts V3's src on the path)
import gs10_concept as K
import gs3_body as B
from PIL import Image, ImageFilter

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V9_HD = os.path.join(REPO, "green_stalker_v9", "model", "green_stalker_v9_highdetail.blend")
V10_HD = os.environ.get("GS10_OUT", os.path.join(ROOT, "model", "green_stalker_v10_highdetail.blend"))
FRONT = {"V10": os.path.join(ROOT, "renders", "face", "V10_front.png"),
         "V9": os.path.join(REPO, "green_stalker_v9", "renders", "closeups", "V9_Neutral_front.png")}
TURNED = {"V10": os.path.join(ROOT, "renders", "face", "V10_off_front.png"),
          "V9": os.path.join(ROOT, "renders", "v9", "V9_face_off_front.png")}
CLOSE_FRONT = (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72)    # gs10_render.CLOSE['front'] (V4's)
CLOSE_TURNED = (14, 3, (0.0, -0.40, 2.05), 6.0, 0.70)  # gs10_render.CLOSE['off_front']: the head detail's view (K.HD_TURN)
OUT = os.path.join(ROOT, "analysis", "eye_check.json")
BANDS = (0.0, 0.02, 0.04, 0.07, 0.10, 0.15)             # head widths out from an opening's dark
BLUR_HW = 0.0057                                        # head widths: the renders blurred to the head detail's sharpness
EYE_Z = (-0.075, 0.085)                                 # the face round the eyes, from the eye line (m)
REGIONS = {   # head frame: x across, y back, z up; w = depth behind the face's front
    "the face round the eyes, from 7.5 cm under the eye line to 8.5 cm over it, in the head's front 13 cm (V10's)":
        lambda x, y, z, w: (z > EYE_Z[0]) & (z <= EYE_Z[1]) & (w < 0.13),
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
    print("[gs10_eye_check]", *a, flush=True)


def pupils(version, res, view=CLOSE_FRONT):
    """The pupils' centres (px at res, the picture's left first) in a close-up of V10 or V9."""
    at = None if version == "V10" else H.EYE_V9_AT
    return sorted(tuple(float(c) for c in p) for p in K.project(B.head_to_world(np.array(H.pupil_centres(at))), view, res))


# ----------------------------------------------------------------------------- 1. the openings

def measured():
    """V9's and V10's close-ups measured: from the front (on the front close-up's frame) and from 14 degrees
    round (laid on the concept by the pupils) - {view: {version: gs10_concept.measure's numbers}}."""
    out = {"front": {}, "14_degrees_round": {}}
    for v in ("V9", "V10"):
        im = Image.open(FRONT[v]).convert("RGB")
        out["front"][v] = K.measure(im, pupils(v, im.width))[0]
        im = Image.open(TURNED[v]).convert("RGB")
        pp = pupils(v, im.width, CLOSE_TURNED)
        out["14_degrees_round"][v] = K.measure(im, pp, res_frame=K.pupil_frame(pp))[0]
    return out


def _pupil(p):
    return {k: p[k] for k in ("down", "toward_bridge", "dark_above", "dark_below")}


def _bridge(r, l):
    """The bone between the openings (their extents, head widths): its middle across and width, cm."""
    a, b = r["across"][1], l["across"][0]
    return dict(middle_cm=round((a + b) / 2 * K.HW_M * 100, 2), width_cm=round((b - a) * K.HW_M * 100, 2))


def openings_section():
    m = measured()
    F, T = m["front"], m["14_degrees_round"]
    summary = {}
    for side in ("right", "left"):
        f9, f10, t9, t10 = F["V9"][side], F["V10"][side], T["V9"][side], T["V10"][side]
        summary[side] = dict(
            from_the_front_against_the_concept_front=dict(V9=f9["against_concept_front"], V10=f10["against_concept_front"]),
            from_14_degrees_round_against_the_head_detail=dict(V9=t9["against_concept_head_detail"],
                                                               V10=t10["against_concept_head_detail"]),
            solidity=dict(V9=f9["render"]["solidity"], V10=f10["render"]["solidity"],
                          concept_front=f10["concept_front"]["solidity"],
                          V9_14_degrees_round=t9["render"]["solidity"], V10_14_degrees_round=t10["render"]["solidity"],
                          concept_head_detail=t10["concept_head_detail"]["solidity"]),
            pupil_from_the_front=dict(V9=_pupil(f9["pupil"]), V10=_pupil(f10["pupil"]),
                                      concept_front=_pupil(f10["concept_front_pupil"])),
            pupil_from_14_degrees_round=dict(V9=_pupil(t9["pupil"]), V10=_pupil(t10["pupil"]),
                                             concept_head_detail=_pupil(t10["concept_head_detail_pupil"])))
    summary["bone_between_the_openings_from_the_front"] = dict(
        V9=_bridge(F["V9"]["right"]["render"], F["V9"]["left"]["render"]),
        V10=_bridge(F["V10"]["right"]["render"], F["V10"]["left"]["render"]),
        concept_front=_bridge(F["V10"]["right"]["concept_front"], F["V10"]["left"]["concept_front"]),
        note="middle_cm: from the face's centre line (+ = toward the creature's left)")
    apart = {v: F[v]["right"]["pupil"]["at"][1] - F[v]["left"]["pupil"]["at"][1] for v in ("V9", "V10")}
    apart["concept"] = F["V10"]["right"]["concept_front_pupil"]["at"][1] - F["V10"]["left"]["concept_front_pupil"]["at"][1]
    summary["pupils_height_apart_cm"] = {k: round(v * K.HW_M * 100, 2) for k, v in apart.items()}
    return dict(summary=summary, detail=m)


# ----------------------------------------------------------------------------- 2. the light round them

def bands(im, pup, frame, thr):
    from scipy import ndimage as ndi
    L = K.lum(im)
    regs = K.openings(im, pup, thr)
    out = {}
    Y, X = np.mgrid[0:L.shape[0], 0:L.shape[1]]
    for side, r in zip(("right", "left"), regs):
        dist = ndi.distance_transform_edt(~r) / frame[0]
        yy, xx = np.nonzero(r)
        cy, cx = yy.mean(), xx.mean()
        near = np.abs(X - cx) < 0.16 * frame[0]
        row = {}
        for where, m in (("above", Y < cy - 0.02 * frame[0]), ("below", Y > cy + 0.02 * frame[0])):
            row[where] = [float(np.median(L[(dist > a) & (dist <= b) & m & near])) for a, b in zip(BANDS[:-1], BANDS[1:])]
        ref = row["above"][1]
        out[side] = {w: [round(v / ref, 2) for v in vals] for w, vals in row.items()}
        out[side]["lit_bone_over_it"] = round(ref, 3)
    return out


def light_section():
    out = {"view": "from 14 degrees round (CLOSE['off_front']), each laid on the concept by the pupils"}
    out["concept head detail"] = bands(K.head_detail(), K.CONCEPT_PUPILS, K.FRAMES["concept"], K.THR["head_detail"])
    for v, path in TURNED.items():
        im = Image.open(path).convert("RGB")
        pp = pupils(v, im.width, CLOSE_TURNED)
        fr = K.pupil_frame(pp)
        im = im.filter(ImageFilter.GaussianBlur(BLUR_HW * fr[0]))
        out[v] = bands(im, pp, fr, K.THR["render"])
    out["bands_head_widths"] = list(BANDS)
    return out


# ----------------------------------------------------------------------------- 3. the skull against V9's

def change_map(V, d, path):
    """V10's skull seen from the front and from its left side, each vertex coloured by d (its distance to
    V9's skull): grey under 0.5 mm, orange to 3 mm, red beyond (as V7's and V9's checks drew theirs)."""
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
    dr.text((pad, size + lab + pad + 4), "V10's skull, each point coloured by its distance to V9's skull:  grey < 0.5 mm (unchanged),  orange 0.5-3 mm,  red > 3 mm",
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

    V9, F9 = rest(V9_HD)
    V10, _ = rest(V10_HD)
    tree = BVHTree.FromPolygons([tuple(v) for v in V9], F9.tolist())
    dist = np.array([tree.find_nearest(Vector(tuple(p)))[3] for p in V10])
    change_map(V10, dist, os.path.join(os.path.dirname(OUT), "skull_change_map.png"))
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    Q = ((V10 - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])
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


SECTIONS = {"openings": "openings_and_pupils", "light": "light_round_the_openings", "skull": "skull_V10_vs_V9_by_region"}


def main(parts=("openings", "light", "skull")):
    res = dict(about=__doc__.strip().split("\n\n", 1)[1])
    if os.path.exists(OUT):
        old = json.load(open(OUT))
        res.update({k: v for k, v in old.items() if k in SECTIONS.values()})
    if "openings" in parts:
        res[SECTIONS["openings"]] = openings_section()
        log(json.dumps(res[SECTIONS["openings"]]["summary"], indent=1))
    if "light" in parts:
        res[SECTIONS["light"]] = light_section()
        log(json.dumps(res[SECTIONS["light"]], indent=1))
    if "skull" in parts:
        res[SECTIONS["skull"]] = skull_section()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    log("wrote", OUT)


if __name__ == "__main__":
    main(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("openings", "light", "skull"))

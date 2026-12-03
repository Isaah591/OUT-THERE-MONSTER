"""Green Stalker v2 refinement - silhouette check against the approved concept.

    bvenv/bin/python green_stalker_v2_refined/src/gsr_silhouette.py

The concept sheet's three views (front, three-quarter, side) are cut into silhouettes (the creature's
warm, saturated pixels against the near-black studio).  Each model - the refinement and, for
reference, the first reconstruction (green_stalker_v2, opened read-only) - is rendered as an alpha
mask by an orthographic camera at the sheet's scale (3.986 mm per pixel: the creature's 2.332 m are
585 px on the sheet) from the azimuths that fit the sheet's views best (front 0 degrees,
three-quarter 20, side 82: the sheet's "side view" is turned about 8 degrees toward the front, its
"3/4 view" is a shallow one - found by sweeping the azimuth and keeping the best overlap).  Each model mask is stood on the sheet's ground line, slid sideways to
its best fit, and compared:

    IoU = shared area / combined area                    (1.0 = identical silhouettes)

Writes analysis/silhouette.json (IoU per view and model; widths at heights) and
renders/GreenStalkerV2R_silhouette_vs_concept.png (grey = both, red = concept only, blue = model only).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONCEPT = os.path.join(ROOT, "reference", "green_stalker_v2_concept_sheet.webp")
REFINED = os.path.join(ROOT, "model", "green_stalker_v2_refined_highdetail.blend")
V2 = os.path.join(os.path.dirname(ROOT), "green_stalker_v2", "model", "green_stalker_v2_highdetail.blend")
WORK = os.path.join(ROOT, "renders", "silhouette")
MPP = 0.003986                                   # metres per sheet pixel
VIEWS = {"front": 0, "three_quarter": 20, "side": 82}
BOXES = {"front": (0, 0, 535, 615), "three_quarter": (536, 0, 1089, 615), "side": (1090, 0, 1586, 615)}
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def concept_masks():
    ref = Image.open(CONCEPT).convert("RGB")
    out = {}
    for nm, box in BOXES.items():
        a = np.asarray(ref.crop(box)).astype(float) / 255
        mx, mn = a.max(2), a.min(2)
        sat = (mx - mn) / np.maximum(mx, 1e-6)
        m = (sat > 0.22) & (mx > 0.035) & (a[..., 0] >= a[..., 2] - 0.005)
        m = ndi.binary_closing(m, iterations=3)
        m = ndi.binary_opening(m, iterations=2)
        out[nm] = ndi.binary_fill_holes(largest(m))
    return out


def largest(m):
    lab, n = ndi.label(m)
    if n <= 1:
        return m
    sizes = ndi.sum(m, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(sizes)))


def render_masks(blend, tag):
    """Alpha masks of every mesh in `blend` (opened read-only, never saved) from each view."""
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    for ob in bpy.data.objects:
        hide = ob.type != "MESH" or ob.name.lower().startswith(("studio", "backdrop", "floor"))
        ob.hide_render = hide
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 1
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.resolution_percentage = 100
    sc.render.resolution_x = sc.render.resolution_y = 640
    os.makedirs(WORK, exist_ok=True)
    out = {}
    for nm, az in VIEWS.items():
        a = np.radians(az)
        tgt = np.array([0.0, 0.0, 1.16])
        cd = bpy.data.cameras.new("SilCam")
        cd.type = "ORTHO"
        cd.ortho_scale = 640 * MPP
        cd.sensor_fit = "HORIZONTAL"
        cd.clip_start, cd.clip_end = 0.05, 100
        co = bpy.data.objects.new("SilCam", cd)
        sc.collection.objects.link(co)
        co.location = tuple(tgt + 20.0 * np.array([np.sin(a), -np.cos(a), 0.0]))
        co.rotation_euler = (Vector(tuple(tgt)) - Vector(tuple(co.location))).to_track_quat("-Z", "Y").to_euler()
        sc.camera = co
        p = os.path.join(WORK, "%s_%s.png" % (tag, nm))
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        A = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127
        out[nm] = ndi.binary_fill_holes(largest(A))
    return out


def fit(A, Cm):
    """Stand the model mask on the concept's ground line and slide it to the best overlap."""
    ys, xs = np.nonzero(A)
    cy, _ = np.nonzero(Cm)
    dy = cy.max() - ys.max()
    best = None
    for dx in range(-200, 200):
        xx, yy = xs + dx, ys + dy
        ok = (xx >= 0) & (xx < Cm.shape[1]) & (yy >= 0) & (yy < Cm.shape[0])
        M = np.zeros_like(Cm)
        M[yy[ok], xx[ok]] = True
        iou = (M & Cm).sum() / (M | Cm).sum()
        if best is None or iou > best[0]:
            best = (float(iou), dx, M)
    return best


def widths(M, Cm):
    """Widths (m) of both silhouettes at a few heights above the ground."""
    ground = np.nonzero(Cm)[0].max()
    rows = {}
    for z in (2.25, 2.10, 1.95, 1.80, 1.55, 1.25, 0.95, 0.60, 0.25):
        r = int(round(ground - z / MPP))
        rows["%.2f" % z] = dict(concept=round(float(Cm[r].sum() * MPP), 3), model=round(float(M[r].sum() * MPP), 3))
    return rows


def overlay(M, Cm):
    img = np.zeros(Cm.shape + (3,), np.uint8) + 12
    img[Cm & ~M] = (215, 60, 50)
    img[M & ~Cm] = (60, 140, 230)
    img[M & Cm] = (150, 150, 140)
    return Image.fromarray(img)


def main():
    cm = concept_masks()
    report = dict(method=__doc__.strip().split("\n\n")[1], azimuths=VIEWS, models={})
    rows = []
    for tag, blend, title in (("refined", REFINED, "REFINED MODEL"), ("v2", V2, "FIRST RECONSTRUCTION (v2)")):
        if not os.path.exists(blend):
            continue
        masks = render_masks(blend, tag)
        res, tiles = {}, []
        for nm in VIEWS:
            iou, dx, M = fit(masks[nm], cm[nm])
            res[nm] = dict(iou=round(iou, 3), widths=widths(M, cm[nm]))
            tiles.append((nm, iou, overlay(M, cm[nm])))
        report["models"][tag] = res
        rows.append((title, tiles))
        print("[gsr_silhouette]", tag, {k: v["iou"] for k, v in res.items()}, flush=True)
    json.dump(report, open(os.path.join(ROOT, "analysis", "silhouette.json"), "w"), indent=1)
    f = ImageFont.truetype(FB, 18)
    W = max(sum(t.width for _, _, t in r) + 8 * len(r) for _, r in rows)
    H = sum(74 + max(t.height for _, _, t in r) for _, r in rows) + 40
    out = Image.new("RGB", (W, H), (11, 12, 13))
    d = ImageDraw.Draw(out)
    d.text((10, 10), "SILHOUETTES vs THE CONCEPT   grey = both   red = concept only   blue = model only", font=f, fill=(214, 214, 210))
    y = 40
    for title, r in rows:
        d.text((10, y + 10), title, font=f, fill=(214, 214, 210))
        x = 0
        for nm, iou, t in r:
            d.text((x + 10, y + 38), "%s  IoU %.3f" % (nm.replace("_", " "), iou), font=f, fill=(230, 230, 225))
            out.paste(t, (x, y + 66))
            x += t.width + 8
        y += 74 + max(t.height for _, _, t in r)
    out.save(os.path.join(ROOT, "renders", "GreenStalkerV2R_silhouette_vs_concept.png"))


if __name__ == "__main__":
    main()

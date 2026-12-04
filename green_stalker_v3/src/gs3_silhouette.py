"""Green Stalker V3 - silhouette check against the approved concept.

    bvenv/bin/python green_stalker_v3/src/gs3_silhouette.py [model.blend]

The concept sheet's four views (front, three-quarter, side, rear) are cut into silhouettes: the
creature's warm, saturated pixels against the near-black studio, cleaned and hole-filled.  The model
is rendered as an alpha mask by an orthographic camera at each panel's own scale (the creature's
2.35 m spans its silhouette's height in that panel) from a sweep of azimuths around each view, since
the sheet's "side" and "three-quarter" panels are not exactly 90 and 45 degrees.  Each mask is stood
on the panel's ground line, slid sideways to its best fit and compared:

    IoU = shared area / combined area                    (1.0 = identical silhouettes)

Writes analysis/silhouette.json (IoU per view and azimuth; widths at heights for the best azimuth)
and renders/GreenStalkerV3_silhouette_vs_concept.png (grey = both, red = concept only, blue = model
only).  The masks themselves go to renders/silhouette/ (not kept in the repository).
"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONCEPT = os.path.join(ROOT, "reference", "green_stalker_v3_concept_sheet.webp")
MODEL = os.path.join(ROOT, "model", "green_stalker_v3_highdetail.blend")
WORK = os.path.join(ROOT, "renders", "silhouette")
HEIGHT = 2.35                                    # the creature's height, metres
PANELS = {"front": (6, 53, 455, 550), "three_quarter": (457, 53, 855, 550), "side": (856, 53, 1200, 550),
          "rear": (1201, 53, 1579, 550)}
SWEEP = {"front": (0,), "three_quarter": (30, 38, 46, 54), "side": (80, 86, 92, 98), "rear": (180,)}
TARGET = (0.0, -0.06, 1.17)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def largest(m):
    lab, n = ndi.label(m)
    if n <= 1:
        return m
    sizes = ndi.sum(m, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(sizes)))


def concept_masks():
    ref = Image.open(CONCEPT).convert("RGB")
    out = {}
    for nm, box in PANELS.items():
        a = np.asarray(ref.crop(box)).astype(float) / 255
        mx, mn = a.max(2), a.min(2)
        sat = (mx - mn) / np.maximum(mx, 1e-6)
        m = (sat > 0.22) & (mx > 0.035) & (a[..., 0] >= a[..., 2] - 0.005)
        m = ndi.binary_closing(m, iterations=3)
        m = ndi.binary_opening(m, iterations=2)
        out[nm] = ndi.binary_fill_holes(largest(m))
    return out


def mpp_of(Cm):
    ys = np.nonzero(Cm.any(1))[0]
    return HEIGHT / (ys.max() - ys.min())


def render_masks(blend, cm):
    """Alpha masks of every mesh in `blend` (opened, never saved) at each panel's scale and azimuth."""
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    for ob in bpy.data.objects:
        ob.hide_render = ob.type != "MESH" or ob.name.lower().startswith(("studio", "backdrop", "floor"))
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 1
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.resolution_percentage = 100
    os.makedirs(WORK, exist_ok=True)
    out = {}
    tgt = np.array(TARGET)
    for nm, azs in SWEEP.items():
        Cm = cm[nm]
        mpp = mpp_of(Cm)
        Wp, Hp = int(Cm.shape[1] * 1.3), int(Cm.shape[0] * 1.3)
        sc.render.resolution_x, sc.render.resolution_y = Wp, Hp
        for az in azs:
            a = math.radians(az)
            cd = bpy.data.cameras.new("SilCam")
            cd.type = "ORTHO"
            cd.ortho_scale = max(Wp, Hp) * mpp
            cd.sensor_fit = "AUTO"
            cd.clip_start, cd.clip_end = 0.05, 100
            co = bpy.data.objects.new("SilCam", cd)
            sc.collection.objects.link(co)
            co.location = tuple(tgt + 20.0 * np.array([math.sin(a), -math.cos(a), 0.0]))
            co.rotation_euler = (Vector(tuple(tgt)) - Vector(tuple(co.location))).to_track_quat("-Z", "Y").to_euler()
            sc.camera = co
            p = os.path.join(WORK, "%s_%d.png" % (nm, az))
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            A = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127
            out[(nm, az)] = ndi.binary_fill_holes(largest(A))
    return out


def fit(A, Cm):
    """Stand the model mask on the concept's ground line and slide it sideways to the best overlap
    (model pixels outside the panel still count against it)."""
    ys, xs = np.nonzero(A)
    dy = np.nonzero(Cm)[0].max() - ys.max()
    nA, nC = len(xs), int(Cm.sum())
    best = None
    for dx in range(-250, 250):
        xx, yy = xs + dx, ys + dy
        ok = (xx >= 0) & (xx < Cm.shape[1]) & (yy >= 0) & (yy < Cm.shape[0])
        inter = int(Cm[yy[ok], xx[ok]].sum())
        iou = inter / (nA + nC - inter)
        if best is None or iou > best[0]:
            best = (float(iou), dx)
    iou, dx = best
    xx, yy = xs + dx, ys + dy
    ok = (xx >= 0) & (xx < Cm.shape[1]) & (yy >= 0) & (yy < Cm.shape[0])
    M = np.zeros_like(Cm)
    M[yy[ok], xx[ok]] = True
    return iou, M


def widths(M, Cm):
    """Widths (m) of both silhouettes at a few heights above the ground."""
    mpp = mpp_of(Cm)
    ground = np.nonzero(Cm)[0].max()
    rows = {}
    for z in (2.25, 2.10, 1.95, 1.80, 1.55, 1.25, 0.95, 0.60, 0.25):
        r = int(round(ground - z / mpp))
        rows["%.2f" % z] = dict(concept=round(float(Cm[r].sum() * mpp), 3), model=round(float(M[r].sum() * mpp), 3))
    return rows


def overlay(M, Cm):
    img = np.zeros(Cm.shape + (3,), np.uint8) + 12
    img[Cm & ~M] = (215, 60, 50)
    img[M & ~Cm] = (60, 140, 230)
    img[M & Cm] = (150, 150, 140)
    return Image.fromarray(img)


def main(blend=MODEL):
    cm = concept_masks()
    masks = render_masks(blend, cm)
    report = dict(method=__doc__.strip().split("\n\n")[1], height_m=HEIGHT, views={})
    tiles = []
    for nm, azs in SWEEP.items():
        res = {}
        best = None
        for az in azs:
            iou, M = fit(masks[(nm, az)], cm[nm])
            res[str(az)] = round(iou, 3)
            if best is None or iou > best[0]:
                best = (iou, az, M)
        iou, az, M = best
        report["views"][nm] = dict(iou_by_azimuth=res, best_azimuth=az, best_iou=round(iou, 3), widths=widths(M, cm[nm]))
        tiles.append((nm, az, iou, overlay(M, cm[nm])))
        print("[gs3_silhouette]", nm, res, flush=True)
    json.dump(report, open(os.path.join(ROOT, "analysis", "silhouette.json"), "w"), indent=1)
    f = ImageFont.truetype(FB, 16)
    W = sum(t.width for *_, t in tiles) + 8 * len(tiles)
    H = 74 + max(t.height for *_, t in tiles)
    out = Image.new("RGB", (W, H), (11, 12, 13))
    d = ImageDraw.Draw(out)
    d.text((10, 10), "SILHOUETTES vs THE CONCEPT   grey = both   red = concept only   blue = model only", font=f, fill=(214, 214, 210))
    x = 0
    for nm, az, iou, t in tiles:
        d.text((x + 10, 42), "%s %d deg  IoU %.3f" % (nm.replace("_", " "), az, iou), font=f, fill=(230, 230, 225))
        out.paste(t, (x, 74))
        x += t.width + 8
    out.save(os.path.join(ROOT, "renders", "GreenStalkerV3_silhouette_vs_concept.png"))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])

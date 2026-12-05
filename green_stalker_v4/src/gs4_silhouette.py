"""Green Stalker V4 - the head's outline against the concept's (front, three-quarter and side views).

    bvenv/bin/python green_stalker_v4/src/gs4_silhouette.py [v4|v3]

Renders alpha masks of the whole figure from the saved file - V4's with the jaw posed by the rig
(Jaw_FullyOpen: the concept's views show the mouth open), or V3's as it was - with orthographic
cameras at the concept panels' scale, fits each to the concept's mask as gs3_silhouette does (stood
on the ground line, slid sideways), and writes the head region enlarged (grey = both, red = the
concept only, blue = the model only; heights in metres) to analysis/silhouette_head_<v4|v3>.png,
and the outline's differences per height (cm; + = the model reaches further) to
analysis/silhouette_head_<v4|v3>.json.
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs4_head as H                                 # (puts V3's src on the path)
import numpy as np
import gs3_silhouette as SIL
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
FILES = {"v4": os.path.join(ROOT, "model", "green_stalker_v4_highdetail.blend"),
         "v3": os.path.join(REPO, "green_stalker_v3", "model", "green_stalker_v3_highdetail.blend")}
VIEWS = (("front", 0), ("three_quarter", 46), ("side", 86))
ZOOM = 4


def masks(which):
    bpy.ops.wm.open_mainfile(filepath=FILES[which])
    if which == "v4":
        ao = bpy.data.objects["GreenStalkerV4_HeadRig"]
        ao.animation_data.action = bpy.data.actions["Jaw_FullyOpen"]
        bpy.context.scene.frame_set(1)
    sc = bpy.context.scene
    for ob in bpy.data.objects:
        ob.hide_render = ob.type != "MESH"
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 1
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.resolution_percentage = 100
    cm = SIL.concept_masks()
    tgt = np.array(SIL.TARGET)
    out = {}
    for nm, az in VIEWS:
        Cm = cm[nm]
        mpp = SIL.mpp_of(Cm)
        Wp, Hp = int(Cm.shape[1] * 1.3), int(Cm.shape[0] * 1.3)
        sc.render.resolution_x, sc.render.resolution_y = Wp, Hp
        a = math.radians(az)
        cd = bpy.data.cameras.new("SilCam_" + nm)
        cd.type = "ORTHO"
        cd.ortho_scale = max(Wp, Hp) * mpp
        cd.clip_start, cd.clip_end = 0.05, 100
        co = bpy.data.objects.new("SilCam_" + nm, cd)
        sc.collection.objects.link(co)
        co.location = tuple(tgt + 20.0 * np.array([math.sin(a), -math.cos(a), 0.0]))
        co.rotation_euler = (Vector(tuple(tgt)) - Vector(tuple(co.location))).to_track_quat("-Z", "Y").to_euler()
        sc.camera = co
        p = os.path.join(ROOT, "analysis", "_mask_%s.png" % nm)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        A = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127
        os.remove(p)
        A = ndi.binary_fill_holes(SIL.largest(A))
        iou, M = SIL.fit(A, Cm)
        out[nm] = (Cm, M, mpp, iou, az)
    return out


def compare(which):
    res = masks(which)
    tiles, report = [], {}
    for nm, (Cm, M, mpp, iou, az) in res.items():
        ground = np.nonzero(Cm)[0].max()
        r0, r1 = max(0, int(ground - 2.42 / mpp)), int(ground - 1.70 / mpp)
        cols = np.nonzero(Cm[r0:int(ground - 2.20 / mpp)].any(0))[0]
        c0 = max(0, int(cols.mean()) - 80)
        c1 = c0 + 160
        img = np.zeros(Cm.shape + (3,), np.uint8) + 12
        img[Cm & ~M] = (215, 60, 50)
        img[M & ~Cm] = (60, 140, 230)
        img[M & Cm] = (150, 150, 140)
        t = Image.fromarray(img[r0:r1, c0:c1]).resize((160 * ZOOM, (r1 - r0) * ZOOM), Image.NEAREST)
        d = ImageDraw.Draw(t)
        for z in np.arange(1.70, 2.43, 0.05):
            y = int((ground - z / mpp - r0) * ZOOM)
            d.line([(0, y), (12, y)], fill=(230, 230, 230))
            d.text((14, y - 6), "%.2f" % z, fill=(200, 200, 200))
        d.text((6, 4), "%s %s (azimuth %d)  whole-figure IoU %.3f" % (which.upper(), nm.replace("_", "-"), az, iou), fill=(240, 240, 240))
        tiles.append(t)
        rows = {}
        for z in np.arange(2.36, 2.045, -0.02):
            r = int(round(ground - z / mpp))
            ci = np.nonzero(Cm[r, c0:c1])[0]
            mi = np.nonzero(M[r, c0:c1])[0]
            if len(ci) and len(mi):
                rows["%.2f" % z] = dict(left_cm=round(float((ci.min() - mi.min()) * mpp * 100), 1),
                                        right_cm=round(float((mi.max() - ci.max()) * mpp * 100), 1))
        report[nm] = dict(azimuth=az, iou_whole_figure=round(float(iou), 4), metres_per_pixel=round(float(mpp), 5),
                          outline_difference_by_height=rows)
    W = sum(t.width + 6 for t in tiles)
    o = Image.new("RGB", (W, max(t.height for t in tiles) + 26), (11, 12, 13))
    x = 0
    for t in tiles:
        o.paste(t, (x, 0))
        x += t.width + 6
    ImageDraw.Draw(o).text((6, o.height - 20), "grey = both, red = concept only, blue = model only; front/three-quarter: left/right = "
                           "the picture's sides; side: left = the face, right = the back", fill=(170, 170, 160))
    png = os.path.join(ROOT, "analysis", "silhouette_head_%s.png" % which)
    o.save(png)
    report["note"] = ("left_cm / right_cm: how far the model's outline reaches beyond (+) or short of (-) the concept's on "
                      "the picture's left and right at each height (world metres); in the side view left is the face, right the back")
    json.dump(report, open(os.path.join(ROOT, "analysis", "silhouette_head_%s.json" % which), "w"), indent=1)
    print("[gs4_silhouette] wrote", png, flush=True)


if __name__ == "__main__":
    compare(sys.argv[1] if len(sys.argv) > 1 else "v4")

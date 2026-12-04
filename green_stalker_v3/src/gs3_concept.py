"""Green Stalker V3 - measurements taken from the approved concept sheet.

    bvenv/bin/python green_stalker_v3/src/gs3_concept.py [model renders...]

The sheet (reference/green_stalker_v3_concept_sheet.webp, 1585 x 992) has four full-figure views in
its top row (front, three-quarter, side, rear) and four detail panels below (head, torso, arm, leg).
For each view the creature's silhouette is cut out (warm, saturated pixels against the near-black
studio; gs3_silhouette.concept_masks) and measured, taking the creature as 2.35 m tall: overall
width, width at a ladder of heights, the head's share of the height, shoulder and hip widths.
For every panel the colour is measured on the creature's pixels: median hue, saturation and value
of the lit half, the share of burgundy pixels (the exposed fibres) and of yellow-green ones (moss).

Writes analysis/concept_measurements.json.  Any image paths given on the command line are measured
the same way (colour only) and printed, to compare renders with the concept.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import gs3_silhouette as SIL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DETAIL_PANELS = {"head": (6, 575, 431, 984), "torso": (433, 575, 855, 984), "arm": (857, 575, 1222, 984),
                 "leg": (1224, 575, 1579, 984)}                     # below the panels' captions


def hsv(px):
    r, g, b = px[:, 0], px[:, 1], px[:, 2]
    mx, mn = px.max(1), px.min(1)
    d = mx - mn + 1e-9
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, (mx - mn) / np.maximum(mx, 1e-6), mx


def colour(im):
    """Colour statistics of a creature-on-black image (sRGB)."""
    a = np.asarray(im.convert("RGB")).astype(float) / 255
    mx, mn = a.max(2), a.min(2)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    fg = (mx > 0.06) & (sat > 0.15)
    h, s, v = hsv(a[fg])
    lit = v > np.percentile(v, 50)
    return dict(hue_lit_deg=round(float(np.median(h[lit])), 1), saturation_lit=round(float(np.median(s[lit])), 3),
                value_lit=round(float(np.median(v[lit])), 3), value_median=round(float(np.median(v)), 3),
                value_p90=round(float(np.percentile(v, 90)), 3),
                burgundy_share=round(float((((h < 22) | (h > 340)) & (s > 0.35)).mean()), 3),
                moss_share=round(float(((h > 45) & (h < 90) & (s > 0.35)).mean()), 3))


def silhouette(Cm):
    mpp = SIL.mpp_of(Cm)
    rows = np.nonzero(Cm.any(1))[0]
    ground = rows.max()
    cols = np.nonzero(Cm.any(0))[0]
    out = dict(metres_per_pixel=round(float(mpp), 5), height_px=int(rows.max() - rows.min()),
               width_m=round(float((cols.max() - cols.min()) * mpp), 3), widths_m={})
    for z in np.arange(2.30, 0.0, -0.05):
        r = int(round(ground - z / mpp))
        i = np.nonzero(Cm[r])[0]
        if len(i) == 0:
            continue
        runs = np.split(i, np.nonzero(np.diff(i) > 1)[0] + 1)
        out["widths_m"]["%.2f" % z] = dict(span=round(float((i.max() - i.min()) * mpp), 3),
                                           runs=[[round(float((q[0] - i.min()) * mpp), 3), round(float((q[-1] - i.min()) * mpp), 3)] for q in runs if len(q) > 2])
    # the head: from the top down to the neck's narrowest row above the shoulders
    top = rows.min()
    w = np.array([Cm[r].sum() for r in range(top, ground)])
    zs = (ground - np.arange(top, ground)) * mpp
    band = (zs > 1.70) & (zs < 2.20)
    neck = int(np.argmin(np.where(band, w, 1e9)))
    out["neck_height_m"] = round(float(zs[neck]), 3)
    out["head_height_m"] = round(float(zs[0] - zs[neck]), 3)
    out["head_max_width_m"] = round(float(w[zs > zs[neck]].max() * mpp), 3)
    out["shoulder_width_m"] = round(float(w[(zs > 1.60) & (zs < 1.85)].max() * mpp), 3)
    out["hip_width_m"] = round(float(w[(zs > 0.95) & (zs < 1.15)].max() * mpp), 3)
    return out


def main(extra=()):
    ref = Image.open(SIL.CONCEPT).convert("RGB")
    cm = SIL.concept_masks()
    report = dict(sheet=os.path.relpath(SIL.CONCEPT, ROOT), size_px=list(ref.size), creature_height_m=SIL.HEIGHT,
                  method=__doc__.strip().split("\n\n")[1], views={}, details={})
    for nm, box in SIL.PANELS.items():
        report["views"][nm] = dict(panel_px=list(box), silhouette=silhouette(cm[nm]), colour=colour(ref.crop(box)))
    for nm, box in DETAIL_PANELS.items():
        report["details"][nm] = dict(panel_px=list(box), colour=colour(ref.crop(box)))
    json.dump(report, open(os.path.join(ROOT, "analysis", "concept_measurements.json"), "w"), indent=1)
    for nm, v in report["views"].items():
        s = v["silhouette"]
        print("%-14s h %4d px  width %.2f m  head %.2f m (max width %.2f)  shoulders %.2f  hips %.2f" % (
            nm, s["height_px"], s["width_m"], s["head_height_m"], s["head_max_width_m"], s["shoulder_width_m"], s["hip_width_m"]))
    for nm, v in list(report["views"].items()) + list(report["details"].items()):
        print("%-14s" % nm, v["colour"])
    for p in extra:
        print("%-14s" % os.path.basename(p), colour(Image.open(p)))


if __name__ == "__main__":
    main(sys.argv[1:])

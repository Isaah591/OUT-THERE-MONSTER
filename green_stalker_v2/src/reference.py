"""Green Stalker v2 - what the approved concept sheet shows, measured.

    bvenv/bin/python green_stalker_v2/src/reference.py

The concept sheet (reference/green_stalker_v2_concept_sheet.webp, 1586 x 992) has seven panels:
front, 3/4 and side views of the whole creature, and close-ups of the head, torso, arm and leg.
Heights and widths were read off the front view (pixel rows and columns in the full sheet, by eye
with a grid, checked against a silhouette mask); the side view gives the hunch and how far the head
sits in front of the chest.  The colours are measured by k-means over regions (sRGB).  Results:
analysis/reference.json and an annotated copy, reference/green_stalker_v2_concept_annotated.png.
"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "reference", "green_stalker_v2_concept_sheet.webp")

PANELS = {"front": (0, 0, 535, 615), "three_quarter": (536, 0, 1089, 615), "side": (1090, 0, 1586, 615),
          "head": (0, 615, 390, 992), "torso": (390, 615, 800, 992), "arm": (800, 615, 1192, 992),
          "leg": (1192, 615, 1586, 992)}

# front view: rows (y) and columns (x) in the sheet, read by eye
FRONT_Y = dict(head_top=12, pupils=73, upper_gum=92, shoulder_top=107, chin=150, chest_tear_top=180,
               chest_tear_bottom=300, crotch=330, hands_bottom=436, plinth_top=535, ground=597)
FRONT_X = dict(centre=281, head=(231, 331), neck=(238, 322), shoulders=(128, 435), torso_chest=(194, 359),
               torso_waist=(202, 350), arm_r_top=(105, 187), arm_l_top=(369, 451), hand_r=(69, 157),
               hand_l=(402, 491), leg_r=(184, 268), leg_l=(298, 384), foot_r=(166, 258), foot_l=(300, 401),
               pupil_r=264, pupil_l=304)
# side view (facing the picture's left)
SIDE_X = dict(face_front=1274, head_back=1406, chest_front=1341, back=1486, hip_front=1322)
SIDE_Y = dict(head_top=22, ground=597)

# colour regions (x0, y0, x1, y1) in the sheet
REGION = {
    "crust_front": (205, 118, 355, 178),       # chest plate above the torn opening (front view)
    "crust_arm": (900, 840, 1000, 960),        # arm close-up, below the opening
    "crust_leg": (1290, 900, 1480, 975),       # leg close-up, the foot block
    "crust_head": (130, 640, 300, 740),        # head close-up, cranium
    "tendon_torso": (540, 765, 690, 915),      # torso close-up, inside the opening
    "tendon_arm": (880, 700, 1050, 830),
    "teeth": (160, 808, 253, 948),
    "mouth": (193, 848, 233, 898),
    "pupils": [(150, 757, 157, 764), (261, 756, 268, 763)],
}


def kmeans(px, k, it=40, seed=0):
    rng = np.random.default_rng(seed)
    c = px[rng.choice(len(px), k, replace=False)]
    for _ in range(it):
        lab = ((px[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
        c = np.array([px[lab == i].mean(0) if (lab == i).any() else c[i] for i in range(k)])
    w = np.bincount(lab, minlength=k) / len(px)
    o = np.argsort(-w)
    return c[o], w[o]


def hexc(v):
    return "#%02X%02X%02X" % tuple(int(round(x)) for x in v)


def hue(v):
    r, g, b = [x / 255 for x in v]
    mx, mn = max(r, g, b), min(r, g, b)
    if mx - mn < 1e-6:
        return 0.0
    if mx == r:
        h = ((g - b) / (mx - mn)) % 6
    elif mx == g:
        h = (b - r) / (mx - mn) + 2
    else:
        h = (r - g) / (mx - mn) + 4
    return round(60 * h, 0)


def colours(a):
    def reg(box):
        x0, y0, x1, y1 = box
        return a[y0:y1, x0:x1].reshape(-1, 3)
    out = {}
    for k in ("crust_front", "crust_arm", "crust_leg", "crust_head", "tendon_torso", "tendon_arm"):
        c, w = kmeans(reg(REGION[k]), 5)
        out[k] = [dict(hex=hexc(ci), share=round(float(wi), 2), hue=hue(ci)) for ci, wi in zip(c, w)]
    t = reg(REGION["teeth"])
    teeth = t[t.mean(1) > 70]
    out["teeth"] = dict(hex=hexc(np.median(teeth, 0)), p20=hexc(np.percentile(teeth, 20, 0)),
                        p80=hexc(np.percentile(teeth, 80, 0)), pixels=int(len(teeth)))
    m = reg(REGION["mouth"])
    out["mouth_interior"] = dict(hex=hexc(np.median(m[m.mean(1) < 25], 0)))
    e = np.concatenate([reg(b) for b in REGION["pupils"]])
    out["pupil_glow"] = dict(hex=hexc(e[np.argsort(-e[:, 0])[:6]].mean(0)))
    return out


def main():
    im = Image.open(SRC).convert("RGB")
    a = np.asarray(im).astype(float)
    cols = colours(a)
    Y, X = FRONT_Y, FRONT_X
    Hpx = Y["ground"] - Y["head_top"]

    def h(y):            # height above the ground as a fraction of the total height
        return round((Y["ground"] - y) / Hpx, 3)

    def w(x01):
        return round((x01[1] - x01[0]) / Hpx, 3)
    ratios = dict(
        height_fractions=dict((k, h(v)) for k, v in Y.items() if k not in ("ground",)),
        width_fractions=dict(head=w(X["head"]), neck=w(X["neck"]), shoulders=w(X["shoulders"]),
                             torso_chest=w(X["torso_chest"]), torso_waist=w(X["torso_waist"]),
                             upper_arm=w(X["arm_r_top"]), hand=w(X["hand_r"]), leg=w(X["leg_r"]), foot=w(X["foot_r"])),
        pupil_spacing=round((X["pupil_l"] - X["pupil_r"]) / Hpx, 3),
        leg_centres_apart=round(((X["leg_l"][0] + X["leg_l"][1]) - (X["leg_r"][0] + X["leg_r"][1])) / 2 / Hpx, 3),
        arm_length_shoulder_top_to_hand_bottom=round((Y["hands_bottom"] - Y["shoulder_top"]) / Hpx, 3),
        head_height_top_to_chin=round((Y["chin"] - Y["head_top"]) / Hpx, 3),
        cranium_height_top_to_upper_gum=round((Y["upper_gum"] - Y["head_top"]) / Hpx, 3),
    )
    Hs = SIDE_Y["ground"] - SIDE_Y["head_top"]
    S = SIDE_X
    side = dict(face_ahead_of_chest=round((S["chest_front"] - S["face_front"]) / Hs, 3),
                head_depth=round((S["head_back"] - S["face_front"]) / Hs, 3),
                chest_front_to_back_incl_arm=round((S["back"] - S["chest_front"]) / Hs, 3),
                head_back_ahead_of_back=round((S["back"] - S["head_back"]) / Hs, 3))
    notes = [
        "A massive, blocky humanoid: R6-like columns for the arms and legs, a broad block torso, plinth-like feet; "
        "about 2.3-2.4 m if the head top is at the top of the frame.",
        "Hunched: the head hangs low and forward, its top only about 0.16 of the height above the shoulders; the jaw "
        "hangs in front of the upper chest; the upper back is a flat, near-vertical slab.",
        "Head: a skull, about 0.17 of the height wide; two deep squarish sockets with a single tiny red point in each; no "
        "nose; a tall open mouth with long, peg-like teeth hanging from the upper jaw and standing on the lower jaw; "
        "the cranium in the sheet is lumpy and overhangs the face (the brief asks for a solid skull, no helmet-like cap, "
        "nothing melting or drooping, a neutral expression and no angry brows).",
        "Surface: a thick crust of plating (about a tenth of a limb's width) - olive and moss green with yellow-green "
        "moss on upward faces, dark crevices and many small pits; its torn edges are jagged, layered and paler; where it is "
        "torn away, bundles of twisted, rope-like dark red-brown tendons run along the limb (diagonally, converging, on the chest).",
        "Openings: a large V-shaped opening on the chest from below the collarbones to the belly; long openings on the outer "
        "upper arms, the forearms, the fronts of the thighs and the shins, and the sides of the torso.",
        "Arms: thick columns from big blocky shoulder masses, hanging a little away from the body, flaring outward "
        "toward the hands; the hands are just the blunt ends of the columns (no fingers).",
        "Legs: thick columns with a gap between them; the feet are wider plinths with a shelf on top.",
    ]
    out = dict(source=os.path.relpath(SRC, ROOT), size=list(im.size), panels=PANELS,
               front_rows=FRONT_Y, front_columns=X, side_columns=SIDE_X, side_rows=SIDE_Y,
               ratios=ratios, side_ratios=side, colours=cols, notes=notes)
    os.makedirs(os.path.join(ROOT, "analysis"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "analysis", "reference.json"), "w"), indent=1)

    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
    x0, x1 = 20, 515
    for k, y in Y.items():
        d.line([(x0, y), (x1, y)], fill=(255, 230, 0), width=1)
        d.text((x1 - 120, y - 12), "%s %.2f" % (k, h(y)), font=f, fill=(255, 230, 0))
    for k, v in X.items():
        if isinstance(v, tuple):
            for x in v:
                d.line([(x, 0), (x, 8)], fill=(0, 230, 255), width=2)
    for k, b in REGION.items():
        for bb in (b if isinstance(b, list) else [b]):
            d.rectangle(bb, outline=(255, 90, 60), width=2)
        bb = b[0] if isinstance(b, list) else b
        d.text((bb[0] + 2, bb[1] + 2), k, font=f, fill=(255, 90, 60))
    for k, x in S.items():
        d.line([(x, 30), (x, 590)], fill=(0, 230, 255), width=1)
        d.text((x + 2, 40 + 14 * list(S).index(k)), k, font=f, fill=(0, 230, 255))
    im.save(os.path.join(ROOT, "reference", "green_stalker_v2_concept_annotated.png"))
    print(json.dumps(ratios, indent=1))
    print(json.dumps(side, indent=1))
    for k, v in cols.items():
        print(k, v)


if __name__ == "__main__":
    main()

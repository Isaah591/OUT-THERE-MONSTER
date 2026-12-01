"""Green Stalker - what the reference screenshot shows, measured.

    bvenv/bin/python green_stalker/src/reference.py

The only reference is one in-game screenshot of the old Green Stalker (reference/
green_stalker_old_game_screenshot.webp, 2000 x 1250).  It shows the head, the torso and the tops
of the arms, seen from slightly above and left of the front; the legs are out of frame.  The
landmarks below were read off the picture by eye (pixel boxes in the full screenshot); the colours
are measured (by colour masks and k-means over regions, sRGB).  Results: analysis/reference.json and an annotated
copy, reference/green_stalker_reference_annotated.png.
"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "reference", "green_stalker_old_game_screenshot.webp")

# landmark boxes (x0, y0, x1, y1) in the screenshot, read by eye
BOX = {
    "head": (827, 272, 1257, 720),            # the drum-shaped head, top rim to the front of its base
    "socket_left_img": (915, 390, 975, 480),  # left of the picture = the creature's right eye
    "socket_right_img": (1150, 382, 1205, 470),
    "pupil_left_img": (938, 430, 962, 454),
    "pupil_right_img": (1163, 425, 1187, 449),
    "mouth": (860, 500, 1222, 650),           # corner to corner, top of the corners to the bottom of the grin
    "chin_band": (900, 650, 1200, 720),
    "torso_front": (745, 690, 1300, 1250),    # the front face (continues below the picture)
    "arm_left_img": (530, 690, 745, 1250),
    "arm_right_img": (1300, 650, 1480, 1250),
    "chest_cavity": (875, 770, 1165, 1250),
    "ribs_pair_1": (810, 760, 1240, 885),
    "ribs_pair_2": (815, 920, 1235, 1055),
    "ribs_pair_3": (820, 1065, 1230, 1200),
}
# colours are measured over regions, by masks (pixels of each kind) and by k-means (the main tones)
REGION = {"torso": (560, 700, 1480, 1150), "head": (840, 285, 1250, 470), "mouth": (870, 505, 1215, 650),
          "ribs": (820, 770, 1230, 1190), "eye_left_img": (938, 430, 962, 454), "eye_right_img": (1163, 425, 1187, 449)}


def kmeans(px, k, it=30, seed=0):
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


def colours(a):
    def reg(k, step=1):
        x0, y0, x1, y1 = REGION[k]
        return a[y0:y1:step, x0:x1:step].reshape(-1, 3)
    out = {}
    for k in ("torso", "head", "ribs"):
        c, w = kmeans(reg(k, 2), 5)
        out[k + "_tones"] = [dict(hex=hexc(ci), share=round(float(wi), 2)) for ci, wi in zip(c, w)]
    m = reg("mouth")
    teeth = m[(m.mean(1) > 90) & (m[:, 0] > m[:, 2] + 25)]
    gum = m[(m[:, 0] > 45) & (m[:, 0] > m[:, 1] * 2.2) & (m[:, 0] > m[:, 2] * 2.0)]
    hole = m[m.mean(1) < 12]
    out["teeth"] = dict(hex=hexc(np.median(teeth, 0)), p25=hexc(np.percentile(teeth, 25, 0)), p75=hexc(np.percentile(teeth, 75, 0)), pixels=len(teeth))
    out["gums"] = dict(hex=hexc(np.median(gum, 0)), pixels=len(gum))
    out["mouth_interior"] = dict(hex=hexc(np.median(hole, 0)), pixels=len(hole))
    eye = np.concatenate([reg("eye_left_img"), reg("eye_right_img")])
    out["eye_glow"] = dict(hex=hexc(np.percentile(eye, 90, 0)))
    return out


def main():
    im = Image.open(SRC).convert("RGB")
    a = np.asarray(im).astype(float)
    cols = colours(a)
    W = BOX["torso_front"][2] - BOX["torso_front"][0]
    hw = BOX["head"][2] - BOX["head"][0]
    hh = BOX["head"][3] - BOX["head"][1]
    hx0, hy0 = BOX["head"][0], BOX["head"][1]
    pl = np.mean(np.array(BOX["pupil_left_img"]).reshape(2, 2), 0)
    pr = np.mean(np.array(BOX["pupil_right_img"]).reshape(2, 2), 0)
    face_c = (pl[0] + pr[0]) / 2
    half = hw / 2

    def ang(x):                    # angle round the drum of a point at picture x (face centre = 0)
        return float(np.degrees(np.arcsin(np.clip((x - face_c) / half, -1, 1))))
    m = BOX["mouth"]
    ratios = dict(
        head_diameter_over_torso_width=round(hw / W, 2),
        head_height_over_head_diameter=round(hh / hw, 2),
        arm_width_over_torso_width=round((BOX["arm_left_img"][2] - BOX["arm_left_img"][0]) / W, 2),
        chest_cavity_width_over_torso_width=round((BOX["chest_cavity"][2] - BOX["chest_cavity"][0]) / W, 2),
        chest_cavity_top_below_torso_top_over_width=round((BOX["chest_cavity"][1] - BOX["torso_front"][1]) / W, 2),
        rib_bar_length_over_torso_width=0.39, rib_bar_thickness_over_torso_width=0.11, rib_pair_pitch_over_torso_width=0.29,
        rib_drop_toward_centre_deg=21,
        pupils_angle_round_head_deg=[round(ang(pl[0]), 1), round(ang(pr[0]), 1)],
        pupils_height_from_head_top=round(((pl[1] + pr[1]) / 2 - hy0) / hh, 2),
        sockets_height_from_head_top=[round((BOX["socket_left_img"][1] - hy0) / hh, 2), round((BOX["socket_left_img"][3] - hy0) / hh, 2)],
        socket_width_over_head_diameter=round((BOX["socket_left_img"][2] - BOX["socket_left_img"][0]) / hw, 2),
        mouth_corners_angle_round_head_deg=[round(ang(m[0]), 1), round(ang(m[2]), 1)],
        mouth_corners_height_from_head_top=round((m[1] - hy0) / hh, 2),
        mouth_upper_edge_centre_from_head_top=round((550 - hy0) / hh, 2),
        mouth_bottom_centre_from_head_top=round((m[3] - hy0) / hh, 2),
        teeth_upper_count=12, teeth_lower_count=14,
    )
    notes = [
        "Blocky R6-like humanoid: a drum (vertical cylinder) head on a wide, shallow box torso; box arms hanging beside it.",
        "The head is about as tall as it is wide and overhangs the front of the torso (its base edge passes in front of the torso's top edge).",
        "The drum is faceted: vertical staves; the stave between the eyes stands slightly proud and runs down into a stepped upper lip.",
        "Eye sockets: dark vertical rectangles, about a third of the way down; a glowing red point deep in each, placed separately "
        "(not mirrored); a dark slanting bar at each socket's top reads as an angry brow; a dark streak runs from each socket down to the mouth.",
        "Mouth: a wide jack-o-lantern grin wrapping about 115 degrees round the drum; both edges stepped like a staircase, the lower "
        "edge a deep U; a dark-red gum ledge along both edges; pitch-black inside.",
        "Teeth: chunky, irregular cuboids (no fangs), each its own size and tilt, about 12 hanging from the top edge and 14 standing "
        "on the bottom one; sand-yellow with dark specks.",
        "Torso front: a deep dark cavity (an elongated octagon) with three pairs of sand-coloured planks slanting down to the centre "
        "over it - a ribcage of chevrons that stop short of the middle.",
        "Surface: corroded metal - dark olive-brown with orange rust blooms (Roblox's CorrodedMetal look); ribs and teeth look like weathered wood/bone.",
        "Not visible: legs, feet, hands (the old model's arms are plain blocks); these are designed to match the block style.",
    ]
    out = dict(source=os.path.relpath(SRC, ROOT), size=list(im.size), boxes=BOX, colours=cols, ratios=ratios, notes=notes)
    os.makedirs(os.path.join(ROOT, "analysis"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "analysis", "reference.json"), "w"), indent=1)
    # annotated copy
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    for k, (x0, y0, x1, y1) in BOX.items():
        c = (255, 230, 0) if "rib" not in k else (0, 230, 255)
        d.rectangle([x0, y0, x1, y1], outline=c, width=3)
        d.text((x0 + 4, y0 + 2), k, font=f, fill=c)
    im.save(os.path.join(ROOT, "reference", "green_stalker_reference_annotated.png"))
    print(json.dumps(cols, indent=1))
    print(json.dumps(ratios, indent=1))


if __name__ == "__main__":
    main()

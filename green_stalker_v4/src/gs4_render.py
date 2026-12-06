"""Green Stalker V4 - head close-ups and comparison sheets, rendered from the saved V4 file.

    bvenv/bin/python green_stalker_v4/src/gs4_render.py [closeups|body|v3|sheets|all]
        env: SAMPLES (default 64), RES (close-up size in pixels, default 1000)

closeups  front, three-quarter and side close-ups of the head in each jaw position, the jaw posed
          through the rig's own actions (Jaw_Neutral, Jaw_PartlyOpen, Jaw_FullyOpen)
          -> renders/closeups/V4_<position>_<view>.png
body      the whole figure (front, three-quarter, side; jaw neutral) -> renders/body/V4_<view>.png
v3        the same head close-ups of V3 (its own file, as it was) -> renders/closeups/V3_<view>.png
sheets    renders/GreenStalkerV4_head_closeups.png (the concept's head on top, then a row per jaw
          position), renders/GreenStalkerV4_vs_V3.png, renders/GreenStalkerV4_body.png
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs4_head as H                                 # (puts V3's src on the path)
import gs3_scene as SC
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V4_HD = os.path.join(ROOT, "model", "green_stalker_v4_highdetail.blend")
V3_HD = os.path.join(REPO, "green_stalker_v3", "model", "green_stalker_v3_highdetail.blend")
CONCEPT = os.path.join(REPO, "green_stalker_v3", "reference", "green_stalker_v3_concept_sheet.webp")
OUT = os.path.join(ROOT, "renders")
RIG = "GreenStalkerV4_HeadRig"
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
POSITIONS = ("Neutral", "PartlyOpen", "FullyOpen")
CLOSE = {   # view: (azimuth, elevation, target, distance, width); V4's crown reaches 2.37 m, the open chin 1.72 m
    "front": (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72),
    "three_quarter": (35, 3, (0.0, -0.38, 2.04), 6.0, 0.76),
    "side": (90, 2, (0.0, -0.32, 2.04), 6.0, 0.82),
}
BODY = {
    "front": (0, 4, (0.0, -0.10, 1.20), 14.0, 2.70),
    "three_quarter": (35, 5, (0.0, -0.10, 1.20), 14.0, 2.70),
    "side": (90, 4, (0.0, -0.10, 1.20), 14.0, 2.70),
}
BG = (11, 12, 13)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def log(*a):
    print("[gs4_render]", *a, flush=True)


def scene(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    SC.studio(sc, mood=True)
    SC.setup_cycles(sc, samples=SAMPLES)
    return sc


def shoot(sc, views, name_fmt, res):
    for nm, (az, el, tgt, dist, width) in views.items():
        v = SC.cam(az, el, tgt, dist, width, (res, res))
        SC.aim_studio(az)
        cam = SC.camera(sc, "cam_" + nm, tuple(v["pos"]), tuple(v["target"]), lens=v["lens"])
        p = os.path.join(OUT, name_fmt.format(view=nm))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        SC.render(sc, cam, p, res=(res, res))
        log("rendered", os.path.relpath(p, ROOT))


def jaw(position):
    """Pose the jaw through the rig's action for that position."""
    ao = bpy.data.objects[RIG]
    ao.animation_data.action = bpy.data.actions["Jaw_" + position]
    bpy.context.scene.frame_set(1)


def closeups():
    sc = scene(V4_HD)
    for pos in POSITIONS:
        jaw(pos)
        shoot(sc, CLOSE, "closeups/V4_" + pos + "_{view}.png", RES)


def body():
    sc = scene(V4_HD)
    jaw("Neutral")
    shoot(sc, BODY, "body/V4_{view}.png", RES)


def v3():
    sc = scene(V3_HD)
    shoot(sc, CLOSE, "closeups/V3_{view}.png", RES)


# ----------------------------------------------------------------------------- sheets

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def concept_heads():
    """The concept's head: the head-detail panel and the head in the front, three-quarter and side views."""
    ref = Image.open(CONCEPT).convert("RGB")
    return [("concept - head detail", ref.crop((6, 556, 430, 984))),      # (the panel, crown included)
            ("concept - front", ref.crop((172, 53, 322, 203))),
            ("concept - three-quarter", ref.crop((592, 53, 742, 203))),   # (clear of the panels' labels)
            ("concept - side", ref.crop((906, 53, 1056, 203)))]


def grid(rows, tile, title, path, note=None):
    """rows: [(row label, [(caption, image)])]."""
    pad, head, lab = 10, 54, 26
    ncol = max(len(r[1]) for r in rows)
    W = pad + ncol * (tile + pad)
    Hh = head + len(rows) * (tile + lab + pad) + (26 if note else 0)
    o = Image.new("RGB", (W, Hh), BG)
    d = ImageDraw.Draw(o)
    d.text((pad, 14), title, fill=(232, 232, 222), font=font(22, True))
    y = head
    for rl, cells in rows:
        x = pad
        for cap, im in cells:
            k = tile / max(im.width, im.height)
            t = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
            o.paste(t, (x + (tile - t.width) // 2, y + lab + (tile - t.height) // 2))
            d.text((x, y + 4), (rl + " - " if rl else "") + cap, fill=(200, 200, 190), font=font(15))
            x += tile + pad
        y += tile + lab + pad
    if note:
        d.text((pad, Hh - 24), note, fill=(150, 150, 140), font=font(13))
    o.save(path)
    log("wrote", os.path.relpath(path, ROOT))


def sheets():
    ld = lambda p: Image.open(os.path.join(OUT, p)).convert("RGB")
    views = ("front", "three_quarter", "side")
    vname = {"front": "front", "three_quarter": "three-quarter", "side": "side"}
    pname = {"Neutral": "neutral", "PartlyOpen": "partly open", "FullyOpen": "fully open"}
    rows = [("", concept_heads())]
    for pos in POSITIONS:
        rows.append((pname[pos], [(vname[v], ld(f"closeups/V4_{pos}_{v}.png")) for v in views]))
    grid(rows, 420, "Green Stalker V4 - head close-ups, three jaw positions (Blender high-detail model)",
         os.path.join(OUT, "GreenStalkerV4_head_closeups.png"),
         "Jaw posed through the rig's actions Jaw_Neutral (0 deg), Jaw_PartlyOpen (18 deg), Jaw_FullyOpen (40 deg); the body is V3's, unchanged.")
    rows = [("V3", [(vname[v], ld(f"closeups/V3_{v}.png")) for v in views]),
            ("V4", [(vname[v] + ", neutral", ld(f"closeups/V4_Neutral_{v}.png")) for v in views]),
            ("V4", [(vname[v] + ", fully open", ld(f"closeups/V4_FullyOpen_{v}.png")) for v in views])]
    grid(rows, 420, "Green Stalker - V3 head (as it was) and the V4 reconstruction",
         os.path.join(OUT, "GreenStalkerV4_vs_V3.png"))
    rows = [("V4", [(vname[v] + ", jaw neutral", ld(f"body/V4_{v}.png")) for v in views])]
    grid(rows, 520, "Green Stalker V4 - the whole figure (body, limbs and materials unchanged from V3)",
         os.path.join(OUT, "GreenStalkerV4_body.png"))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for step, fn in (("closeups", closeups), ("body", body), ("v3", v3), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

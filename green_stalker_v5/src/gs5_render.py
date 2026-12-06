"""Green Stalker V5 - head close-ups and the V4 / V5 comparison sheets, rendered from the saved V5 file.

    bvenv/bin/python green_stalker_v5/src/gs5_render.py [closeups|eyes|sheets|all] [positions]
        env: SAMPLES (default 64), RES (close-up size in pixels, default 1000) - as V4's renders
        positions: for closeups, a comma list (default: Neutral,PartlyOpen,FullyOpen)

closeups  front, three-quarter and side close-ups of the head in each jaw position, the jaw posed
          through the rig's own actions (Jaw_Neutral, Jaw_PartlyOpen, Jaw_FullyOpen), from V4's
          close-up cameras with V4's lighting (gs4_render.CLOSE, SC.studio(mood=True))
          -> renders/closeups/V5_<position>_<view>.png
eyes      tighter front and three-quarter views of the eyes, of V5 and of V4 (from V4's own file, as
          it is), same cameras and lighting -> renders/eyes/V5_<view>.png, renders/eyes/V4_<view>.png
sheets    renders/GreenStalkerV5_vs_V4.png (the concept's head on top; front, three-quarter and side,
          V4 beside V5, jaw neutral), renders/GreenStalkerV5_eyes_vs_V4.png (the eye views, V4 beside
          V5, with the concept's eyes), renders/GreenStalkerV5_head_closeups.png (the concept's head on
          top, then a row per jaw position).  V4's close-ups are V4's own renders
          (green_stalker_v4/renders/closeups), made with the same cameras, lighting and settings.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs5_head as H                                 # (puts V3's src on the path)
import gs3_scene as SC
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V5_HD = os.path.join(ROOT, "model", "green_stalker_v5_highdetail.blend")
V4_HD = os.path.join(REPO, "green_stalker_v4", "model", "green_stalker_v4_highdetail.blend")
V4_CLOSE = os.path.join(REPO, "green_stalker_v4", "renders", "closeups")
CONCEPT = os.path.join(REPO, "green_stalker_v3", "reference", "green_stalker_v3_concept_sheet.webp")
OUT = os.path.join(ROOT, "renders")
RIGS = {V5_HD: "GreenStalkerV5_HeadRig", V4_HD: "GreenStalkerV4_HeadRig"}
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
POSITIONS = ("Neutral", "PartlyOpen", "FullyOpen")
CLOSE = {   # view: (azimuth, elevation, target, distance, width) - V4's close-up cameras (gs4_render.CLOSE)
    "front": (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72),
    "three_quarter": (35, 3, (0.0, -0.38, 2.04), 6.0, 0.76),
    "side": (90, 2, (0.0, -0.32, 2.04), 6.0, 0.82),
}
EYES = {    # the same directions, closer: the sockets and the brow fill the frame
    "front": (0, 2, (0.0, -0.46, 2.11), 6.0, 0.34),
    "three_quarter": (35, 3, (0.02, -0.44, 2.11), 6.0, 0.36),
}
BG = (11, 12, 13)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def log(*a):
    print("[gs5_render]", *a, flush=True)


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


def jaw(path, position):
    """Pose the jaw through the rig's action for that position."""
    ao = bpy.data.objects[RIGS[path]]
    ao.animation_data.action = bpy.data.actions["Jaw_" + position]
    bpy.context.scene.frame_set(1)


def closeups(positions=POSITIONS):
    sc = scene(V5_HD)
    for pos in positions:
        jaw(V5_HD, pos)
        shoot(sc, CLOSE, "closeups/V5_" + pos + "_{view}.png", RES)


def eyes():
    for tag, path in (("V5", V5_HD), ("V4", V4_HD)):
        sc = scene(path)
        jaw(path, "Neutral")
        shoot(sc, EYES, "eyes/" + tag + "_{view}.png", RES)


# ----------------------------------------------------------------------------- sheets

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def concept():
    return Image.open(CONCEPT).convert("RGB")


def concept_heads():
    """The concept's head: the head-detail panel and the head in the front, three-quarter and side views."""
    ref = concept()
    return [("concept - head detail", ref.crop((6, 556, 430, 984))),      # (the panel, crown included)
            ("concept - front", ref.crop((172, 53, 322, 203))),
            ("concept - three-quarter", ref.crop((592, 53, 742, 203))),   # (clear of the panels' labels)
            ("concept - side", ref.crop((906, 53, 1056, 203)))]


def grid(rows, tile, title, path, note=None):
    """rows: [(row label, [(caption, image)])]; each row's tiles are `tile` square, or the row's own
    size (a third element: a number, or (width, height))."""
    pad, head, lab = 10, 54, 26
    sizes = [r[2] if len(r) > 2 else tile for r in rows]
    sizes = [(s, s) if isinstance(s, (int, float)) else tuple(s) for s in sizes]
    W = max(pad + len(r[1]) * (s[0] + pad) for r, s in zip(rows, sizes))
    Hh = head + sum(s[1] + lab + pad for s in sizes) + (26 if note else 0)
    o = Image.new("RGB", (W, Hh), BG)
    d = ImageDraw.Draw(o)
    d.text((pad, 14), title, fill=(232, 232, 222), font=font(22, True))
    y = head
    for r, (sw, sh) in zip(rows, sizes):
        rl, cells = r[0], r[1]
        x = pad
        for cap, im in cells:
            k = min(sw / im.width, sh / im.height)
            t = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
            o.paste(t, (x + (sw - t.width) // 2, y + lab + (sh - t.height) // 2))
            d.text((x, y + 4), (rl + " - " if rl else "") + cap, fill=(200, 200, 190), font=font(15))
            x += sw + pad
        y += sh + lab + pad
    if note:
        d.text((pad, Hh - 24), note, fill=(150, 150, 140), font=font(13))
    o.save(path)
    log("wrote", os.path.relpath(path, ROOT))


def sheets():
    ld = lambda p: Image.open(p).convert("RGB")
    views = ("front", "three_quarter", "side")
    vname = {"front": "front", "three_quarter": "three-quarter", "side": "side"}
    pname = {"Neutral": "neutral", "PartlyOpen": "partly open", "FullyOpen": "fully open"}
    # V4 beside V5, a row per view
    rows = [("", concept_heads(), 300)]
    for v in views:
        rows.append((vname[v], [("V4", ld(os.path.join(V4_CLOSE, f"V4_Neutral_{v}.png"))),
                                ("V5", ld(os.path.join(OUT, "closeups", f"V5_Neutral_{v}.png")))], 640))
    grid(rows, 640, "Green Stalker - V4 (left) and V5 (right): eye sockets, brow and eyes rebuilt",
         os.path.join(OUT, "GreenStalkerV5_vs_V4.png"),
         "Same cameras, lighting and render settings (V4's close-ups); jaw neutral.  Everything but the skull, eyeballs and pupils is V4's, unchanged.")
    ref = concept()
    ceyes = ref.crop((95, 585, 335, 725))                 # the concept's head-detail panel: the eyes
    rows = [("", [("concept - head detail, the eyes", ceyes)], (2 * 640 + 10, 380))]
    for v in ("front", "three_quarter"):
        rows.append((vname[v], [("V4", ld(os.path.join(OUT, "eyes", f"V4_{v}.png"))),
                                ("V5", ld(os.path.join(OUT, "eyes", f"V5_{v}.png")))], 640))
    grid(rows, 640, "Green Stalker - the eyes, V4 (left) and V5 (right), closer",
         os.path.join(OUT, "GreenStalkerV5_eyes_vs_V4.png"),
         "Same lighting as the close-ups; the cameras are the close-ups' front and three-quarter directions, closer in.")
    need = [os.path.join(OUT, "closeups", f"V5_{pos}_{v}.png") for pos in POSITIONS for v in views]
    if not all(os.path.exists(p) for p in need):
        log("head close-ups sheet skipped: not every jaw position is rendered yet")
        return
    rows = [("", concept_heads())]
    for pos in POSITIONS:
        rows.append((pname[pos], [(vname[v], ld(os.path.join(OUT, "closeups", f"V5_{pos}_{v}.png"))) for v in views]))
    grid(rows, 420, "Green Stalker V5 - head close-ups, three jaw positions (Blender high-detail model)",
         os.path.join(OUT, "GreenStalkerV5_head_closeups.png"),
         "Jaw posed through the rig's actions Jaw_Neutral (0 deg), Jaw_PartlyOpen (18 deg), Jaw_FullyOpen (40 deg) - V4's jaw, unchanged.")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    pos = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else POSITIONS
    for step, fn in (("closeups", lambda: closeups(pos)), ("eyes", eyes), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

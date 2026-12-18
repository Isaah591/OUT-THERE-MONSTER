"""Green Stalker V15 - the facial explorations' renders and comparison sheets: V10 and each exploration with
the same cameras, the same lighting and the same settings.

    bvenv/bin/python green_stalker_v15/src/gs15_render.py WHAT [MODELS]
        WHAT: render (MODELS: V10,A,B,C,D by default) | preview (MODELS; GS15_PREVIEW_VIEWS) | sheets
        env: SAMPLES (default 40), RES (pixels, default 720), RESUME=1 keeps the renders already there

The lighting is clear rather than moody, so the face's features read: V3's studio (gs3_scene.studio without
`mood`: a soft key from above at the front left, a cool fill from the right, a soft front light and warm rims),
turned with each camera.  (V4 to V14 used its darker 'mood' version, in which the eyes and the mouth go mostly
to black.)  V10 is rendered here the same way, from its own saved file, which is opened and never saved.
Everything at rest, as the creature stands still: the jaw posed through the rig's Jaw_Neutral, the eyes on
their bones' rest.

render   each model's views -> renders/<X>/<X>_<view>.png:
           the head: the direct front, 14 degrees round (slightly off-centre), three-quarter and the side
           (V4's close-up cameras, as V10's renders);
           the face close: from the front, 14 degrees round and three-quarter; the eyes close and the mouth
           close, from the front (FINAL_CLOSE; face_below, from a player's eye height, is a preview view);
           at a player's distance: 3 m straight on, as a 1080p screen shows it
preview  quick looks (500 px, 32 samples) of the given models -> model/work/preview (or GS15_PREVIEW)
sheets   renders/GreenStalkerV15_heads.png  - the head, V10 and the four explorations side by side
         renders/GreenStalkerV15_faces.png  - the face close, the five side by side
         renders/GreenStalkerV15_details.png - the eyes and the mouth close, and at a player's distance
         renders/GreenStalkerV15_<X>.png    - V10 beside exploration X, every view
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(REPO, "green_stalker_v3", "src"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import gs15_explorations as X

V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
MODELS = os.path.join(ROOT, "model", "explorations")
OUT = os.path.join(ROOT, "renders")
PREVIEW = os.environ.get("GS15_PREVIEW", os.path.join(ROOT, "model", "work", "preview"))   # (not committed)
SAMPLES = int(os.environ.get("SAMPLES", "40"))
RES = int(os.environ.get("RES", "720"))
ALL = ("V10",) + X.ORDER
# view: (azimuth, elevation, target (world m), distance, frame width (m)), pixels (None: RES), rendered finer by
HEAD = {   # V4's close-up cameras (as V10's renders)
    "front": (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72),
    "off_front": (14, 3, (0.0, -0.40, 2.05), 6.0, 0.70),
    "three_quarter": (35, 3, (0.0, -0.38, 2.04), 6.0, 0.76),
    "side": (90, 2, (0.0, -0.32, 2.04), 6.0, 0.82),
}
CLOSE = {  # the face, closer: the eyes and the mouth together
    "face_front": (0, 2, (0.0, -0.48, 2.07), 6.0, 0.46),
    "face_off_front": (14, 2, (0.0, -0.48, 2.07), 6.0, 0.46),
    "face_three_quarter": (35, 2, (0.0, -0.46, 2.07), 6.0, 0.50),
    "face_below": (0, -8, (0.0, -0.48, 2.07), 6.0, 0.48),
    "eyes_front": (0, 2, (0.0, -0.46, 2.12), 6.0, 0.32),
    "mouth_front": (0, 2, (0.0, -0.52, 2.00), 6.0, 0.34),
}
GAME = {"game_3m": ((0, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206)}     # V13's: a 1080p screen, 70 degree field of view
VIEWS = dict(HEAD, **CLOSE)
FINAL_CLOSE = ("face_front", "face_off_front", "face_three_quarter", "eyes_front", "mouth_front")   # (rendered for the sheets)
VNAME = {"front": "the head, direct front", "off_front": "slightly off-centre (14 deg)", "three_quarter": "three-quarter (35 deg)",
         "side": "side", "face_front": "the face, front", "face_off_front": "the face, 14 deg round",
         "face_three_quarter": "the face, three-quarter", "face_below": "the face from a player's eye height (8 deg below)",
         "eyes_front": "the eyes, front", "mouth_front": "the mouth, front", "game_3m": "3 m away, as a 1080p screen shows it"}
BG = (13, 14, 15)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def log(*a):
    print("[gs15_render]", *a, flush=True)


# ----------------------------------------------------------------------------- renders

def model_of(x):
    return V10_HD if x == "V10" else os.path.join(MODELS, f"green_stalker_v15_{x}.blend")


def rig_of(x):
    return "GreenStalkerV10_HeadRig" if x == "V10" else f"GreenStalkerV15{x}_HeadRig"


def scene(x, samples=SAMPLES):
    import bpy
    import gs3_scene as SC
    bpy.ops.wm.open_mainfile(filepath=model_of(x))          # (read only: never saved)
    sc = bpy.context.scene
    SC.studio(sc)                                            # V3's clear studio (not V4's mood)
    SC.setup_cycles(sc, samples=samples)
    ao = bpy.data.objects[rig_of(x)]
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]          # at rest
    sc.frame_set(1)
    return sc


def path_of(x, view):
    return os.path.join(OUT, x, f"{x}_{view}.png")


def shoot(sc, name, view, path, res, down=1):
    import gs3_scene as SC
    if os.environ.get("RESUME") and os.path.exists(path):
        log("kept", os.path.relpath(path, REPO))
        return
    az, el, tgt, dist, width = view
    r = res * down
    v = SC.cam(az, el, tgt, dist, width, (r, r))
    SC.aim_studio(az)
    cam = SC.camera(sc, "cam_" + name, tuple(v["pos"]), tuple(v["target"]), lens=v["lens"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    SC.render(sc, cam, path, res=(r, r))
    if down > 1:                           # averaged down to the screen's pixels
        Image.open(path).convert("RGB").resize((res, res), Image.BOX).save(path)
    log("rendered", os.path.relpath(path, REPO) if path.startswith(REPO) else path)


def render(x):
    sc = scene(x)
    for nm in list(HEAD) + list(FINAL_CLOSE):
        shoot(sc, nm, VIEWS[nm], path_of(x, nm), RES)
    for nm, (view, px) in GAME.items():
        shoot(sc, nm, view, path_of(x, nm), px, down=4)


def preview(xs, views):
    for x in xs:
        sc = scene(x, samples=32)
        for nm in views:
            shoot(sc, nm, VIEWS[nm], os.path.join(PREVIEW, f"{x}_{nm}.png"), 500)


# ----------------------------------------------------------------------------- sheets

def font(n, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, n)


def ld(p, size):
    if not os.path.exists(p):
        im = Image.new("RGB", size, (60, 20, 20))
        ImageDraw.Draw(im).text((10, 10), "missing", fill=(255, 255, 255), font=font(16))
        return im
    im = Image.open(p).convert("RGB")
    return im.resize(size, Image.NEAREST if im.width < size[0] // 2 else Image.LANCZOS)


def wrap(text, f, width, dr):
    out, line = [], ""
    for w in text.split(" "):
        t = (line + " " + w).strip()
        if dr.textlength(t, font=f) > width and line:
            out.append(line)
            line = w
        else:
            line = t
    if line:
        out.append(line)
    return out


def grid(rows, title, path, notes=()):
    """rows: [(row label, [(column label, image)], (w, h))]"""
    pad, lab, head = 10, 22, 44
    W = max(sum(sz[0] + pad for _ in cols) + pad for _, cols, sz in rows)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    note_lines = [l for n in notes for l in wrap(n, font(15), W - 2 * pad, tmp)]
    Hh = head + sum(lab + 20 + sz[1] + pad for _, cols, sz in rows) + 8 + 20 * len(note_lines) + pad
    im = Image.new("RGB", (W, Hh), BG)
    dr = ImageDraw.Draw(im)
    dr.text((pad, 10), title, fill=(236, 236, 236), font=font(22, True))
    y = head
    for rl, cols, sz in rows:
        dr.text((pad, y), rl, fill=(225, 225, 225), font=font(17, True))
        y += lab
        x = pad
        for cl, img in cols:
            dr.text((x, y), cl, fill=(200, 200, 200), font=font(15))
            im.paste(img, (x, y + 20))
            x += sz[0] + pad
        y += 20 + sz[1] + pad
    y += 8
    for l in note_lines:
        dr.text((pad, y), l, fill=(190, 190, 190), font=font(15))
        y += 20
    im.save(path)
    log("sheet", os.path.relpath(path, REPO))


SAME = (f"The same cameras, lighting and settings for V10 and every exploration ({RES} px, {SAMPLES} samples; a clear studio "
        "light, so the features read), everything at rest: the jaw in the rig's neutral position.  V10 is rendered from "
        "its own file, unchanged.")


def lines():
    return [f"{X.NAMES[x]}: {X.SUMMARY[x]}" for x in X.ORDER]


def sheets():
    sz = (380, 380)
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz) for v in HEAD]
    grid(rows, "Green Stalker V15 - the head: V10 and the four facial explorations",
         os.path.join(OUT, "GreenStalkerV15_heads.png"), [SAME] + lines())
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz)
            for v in ("face_front", "face_off_front", "face_three_quarter")]
    grid(rows, "Green Stalker V15 - the face close: V10 and the four facial explorations",
         os.path.join(OUT, "GreenStalkerV15_faces.png"), [SAME] + lines())
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz) for v in ("eyes_front", "mouth_front")]
    rows.append((VNAME["game_3m"] + " (actual pixels, enlarged)", [(X.NAMES[x], ld(path_of(x, "game_3m"), sz)) for x in ALL], sz))
    grid(rows, "Green Stalker V15 - the eyes and the mouth close, and at a player's distance",
         os.path.join(OUT, "GreenStalkerV15_details.png"), [SAME] + lines())
    for x in X.ORDER:
        s2 = (430, 430)
        vs = list(HEAD) + list(FINAL_CLOSE) + list(GAME)
        rows = []
        for i in range(0, len(vs), 2):
            pair = vs[i:i + 2]
            cols = []
            for v in pair:
                cols += [(f"V10 - {VNAME[v]}", ld(path_of("V10", v), s2)), (f"{x} - {VNAME[v]}", ld(path_of(x, v), s2))]
            rows.append(("", cols, s2))
        grid(rows, f"Green Stalker V15 - V10 beside {X.NAMES[x]}", os.path.join(OUT, f"GreenStalkerV15_{x}.png"),
             [SAME, f"{X.NAMES[x]}: {X.SUMMARY[x]}"])


if __name__ == "__main__":
    what = sys.argv[1]
    xs = sys.argv[2].split(",") if len(sys.argv) > 2 else list(ALL)
    if what == "render":
        for x in xs:
            render(x)
    elif what == "preview":
        views = os.environ.get("GS15_PREVIEW_VIEWS", "face_front,face_three_quarter,face_below,side").split(",")
        preview(xs, views)
    elif what == "sheets":
        sheets()

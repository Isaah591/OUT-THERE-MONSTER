"""Green Stalker V16 - the right eye's variations rendered beside V10, and the comparison sheets: V10 and each
variation with the same cameras, the same lighting and the same settings.

    bvenv/bin/python green_stalker_v16/src/gs16_render.py WHAT [MODELS]
        WHAT: render (MODELS: V10,R1,R2,R3,R4 by default) | preview (MODELS; GS16_PREVIEW_VIEWS) | sheets
        env: SAMPLES (default 40), RES (pixels, default 720), RESUME=1 keeps the renders already there

"The right eye" is the eye on the right as one looks at the creature (its own left).  The lighting is V15's
clear studio (gs3_scene.studio without `mood`), turned with each camera, so the eyes' shapes and the plating
round them read.  V10 is rendered here the same way, from its own saved file, which is opened and never saved.
Everything at rest: the jaw posed through the rig's Jaw_Neutral, the eyes on their bones' rest.

render   each model's views -> renders/<X>/<X>_<view>.png:
           straight-on front, slightly off-centre (14 degrees round) and three-quarter (35 degrees round, from the
           creature's left, so the right eye is the nearer): the head (V4's close-up cameras) and the face, closer;
           the face from a player's eye height (8 degrees under the eyes);
           close-ups: both eyes from the front, and the right eye alone from the front and three-quarter;
           at a player's distance, as a 1080p screen (70 degree field of view) shows it: 3 m straight on, 3 m
           14 degrees round, 6 m straight on - each rendered 4 times finer and averaged down to the screen's pixels
preview  quick looks (500 px, 32 samples) of the given models -> model/work/preview (or GS16_PREVIEW)
sheets   renders/GreenStalkerV16_front.png     - straight on: the head, the face, the eyes
         renders/GreenStalkerV16_angles.png    - 14 degrees round, three-quarter, and from a player's eye height
         renders/GreenStalkerV16_closeups.png  - the right eye close, from the front and three-quarter, and both
                                                 eyes with V10's right opening outlined over each variation
         renders/GreenStalkerV16_player_distance.png - at 3 m and 6 m (actual pixels, enlarged)
         renders/GreenStalkerV16_<X>.png       - V10 beside variation X, every view
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(REPO, "green_stalker_v3", "src"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import gs16_variants as X

V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
MODELS = os.path.join(ROOT, "model", "variants")
OUT = os.path.join(ROOT, "renders")
PREVIEW = os.environ.get("GS16_PREVIEW", os.path.join(ROOT, "model", "work", "preview"))   # (not committed)
SAMPLES = int(os.environ.get("SAMPLES", "40"))
RES = int(os.environ.get("RES", "720"))
ALL = ("V10",) + X.ORDER
# view: (azimuth, elevation, target (world m), distance, frame width (m)) - V15's cameras, and the right eye's
REYE = (0.071, -0.56, 2.150)            # between V10's right eye and the variations' (world m)
HEAD = {   # V4's close-up cameras (as V10's and V15's renders)
    "front": (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72),
    "off_front": (14, 3, (0.0, -0.40, 2.05), 6.0, 0.70),
    "three_quarter": (35, 3, (0.0, -0.38, 2.04), 6.0, 0.76),
}
CLOSE = {
    "face_front": (0, 2, (0.0, -0.48, 2.07), 6.0, 0.46),
    "face_off_front": (14, 2, (0.0, -0.48, 2.07), 6.0, 0.46),
    "face_three_quarter": (35, 2, (0.0, -0.46, 2.07), 6.0, 0.50),
    "face_below": (0, -8, (0.0, -0.48, 2.07), 6.0, 0.48),
    "eyes_front": (0, 2, (0.0, -0.46, 2.12), 6.0, 0.32),
    "reye_front": (0, 2, REYE, 6.0, 0.19),
    "reye_three_quarter": (35, 2, REYE, 6.0, 0.21),
}
GAME = {"game_3m": ((0, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206),        # V13's and V15's: 1080p, 70 degree field
        "game_3m_off": ((14, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206),
        "game_6m": ((0, -4, (0.0, -0.45, 2.02), 6.0, 0.8), 103)}
VIEWS = dict(HEAD, **CLOSE)
VNAME = {"front": "the head, straight on", "off_front": "the head, slightly off-centre (14 deg)",
         "three_quarter": "the head, three-quarter (35 deg)", "face_front": "the face, straight on",
         "face_off_front": "the face, slightly off-centre (14 deg)", "face_three_quarter": "the face, three-quarter (35 deg)",
         "face_below": "the face from a player's eye height (8 deg below)", "eyes_front": "both eyes close, straight on",
         "reye_front": "the right eye close, straight on", "reye_three_quarter": "the right eye close, three-quarter (35 deg)",
         "game_3m": "3 m away, straight on, as a 1080p screen shows it", "game_3m_off": "3 m away, 14 deg round (1080p)",
         "game_6m": "6 m away, straight on (1080p)"}
SHORT = {"front": "the head, straight on", "off_front": "the head, 14 deg round", "three_quarter": "the head, three-quarter",
         "face_front": "the face, straight on", "face_off_front": "the face, 14 deg round", "face_three_quarter": "the face, three-quarter",
         "face_below": "the face from 8 deg below", "eyes_front": "both eyes close", "reye_front": "the right eye close",
         "reye_three_quarter": "the right eye close, three-quarter", "game_3m": "3 m away (1080p)", "game_3m_off": "3 m, 14 deg round (1080p)",
         "game_6m": "6 m away (1080p)"}       # VNAME, short enough for the V10-beside-X sheets' half-width labels
BG = (13, 14, 15)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def log(*a):
    print("[gs16_render]", *a, flush=True)


# ----------------------------------------------------------------------------- renders

def model_of(x):
    return V10_HD if x == "V10" else os.path.join(MODELS, f"green_stalker_v16_{x}.blend")


def rig_of(x):
    return "GreenStalkerV10_HeadRig" if x == "V10" else f"GreenStalkerV16{x}_HeadRig"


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
    for nm in list(HEAD) + list(CLOSE):
        shoot(sc, nm, VIEWS[nm], path_of(x, nm), RES)
    for nm, (view, px) in GAME.items():
        shoot(sc, nm, view, path_of(x, nm), px, down=4)


def preview(xs, views):
    for x in xs:
        sc = scene(x, samples=32)
        for nm in views:
            if nm in GAME:
                view, px = GAME[nm]
                shoot(sc, nm, view, os.path.join(PREVIEW, f"{x}_{nm}.png"), px, down=4)
            else:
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


def crop_px(p, box, k):
    """A box of a screen-sized render, each pixel a k x k block."""
    if not os.path.exists(p):
        return ld(p, ((box[2] - box[0]) * k, (box[3] - box[1]) * k))
    im = Image.open(p).convert("RGB").crop(box)
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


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


RIGHT = ("\"The right eye\" is the eye on the right as you look at the creature (its own left eye), the higher one in V10.  "
         "Only it changes; the left eye (on the left as you look at it), the mouth, the jaw, the teeth, the head and the body are V10's.")
SAME = (f"The same cameras, lighting and settings for V10 and every variation ({RES} px, {SAMPLES} samples; V15's clear studio "
        "light), everything at rest.  V10 is rendered from its own file, unchanged.")


def lines():
    return [f"{X.NAMES[x]}: {X.SUMMARY[x]}" for x in X.ORDER]


def measured_lines(x=None):
    """gs16_check's lines: every model's (x None), or V10's and x's."""
    p = os.path.join(ROOT, "analysis", "eye_check.json")
    if not os.path.exists(p):
        return []
    ls = json.load(open(p)).get("lines", {})
    if x is None:
        return ls.get("sheets", [])
    per = ls.get("per", {})
    return per.get("V10", []) + per.get(x, [])


def outlined(x, view, size, ref="V10"):
    """x's render with V10's right opening (its dark round the right pupil, as gs16_check finds it) outlined in cyan."""
    im = ld(path_of(x, view), size)
    p = os.path.join(ROOT, "analysis", f"outline_{ref}_{view}.npy")
    if os.path.exists(p):
        m = np.load(p)
        m = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize(size, Image.NEAREST)) > 127
        edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
        edge = edge | np.roll(edge, 1, 0) | np.roll(edge, 1, 1)
        a = np.asarray(im).copy()
        a[edge] = (0, 230, 255)
        im = Image.fromarray(a)
    return im


def sheets():
    sz = (360, 360)
    notes = [RIGHT, SAME] + lines() + measured_lines()
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz) for v in ("front", "face_front", "eyes_front")]
    grid(rows, "Green Stalker V16 - the right eye, straight on: V10 and four variations", os.path.join(OUT, "GreenStalkerV16_front.png"), notes)
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz)
            for v in ("off_front", "face_off_front", "three_quarter", "face_three_quarter", "face_below")]
    grid(rows, "Green Stalker V16 - the right eye, off-centre, three-quarter and from below", os.path.join(OUT, "GreenStalkerV16_angles.png"), notes)
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz) for v in ("reye_front", "reye_three_quarter")]
    rows.append(("both eyes close - V10's right opening outlined in cyan over each", [(X.NAMES[x], outlined(x, "eyes_front", sz)) for x in ALL], sz))
    grid(rows, "Green Stalker V16 - the right eye close", os.path.join(OUT, "GreenStalkerV16_closeups.png"), notes)
    rows = [(VNAME[v] + " (actual pixels, enlarged)", [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz) for v in GAME]
    # ... and the eyes alone, each screen pixel a block (the boxes hold both pupils in every model: at 3 m they lie
    # about (84, 70) and (117, 65-68) of the 206 px frame, at 6 m (42, 35) and (59, 33-34) of the 103)
    csz = (328, 176)
    for v, box, k in (("game_3m", (60, 48, 142, 92), 4), ("game_3m_off", (58, 48, 140, 92), 4), ("game_6m", (30, 24, 71, 46), 8)):
        rows.append((f"the eyes alone, {VNAME[v].split(',')[0]}{', 14 deg round' if v.endswith('off') else ''} - each screen pixel x{k}",
                     [(X.NAMES[x], crop_px(path_of(x, v), box, k)) for x in ALL], csz))
    grid(rows, "Green Stalker V16 - at a player's distance", os.path.join(OUT, "GreenStalkerV16_player_distance.png"), notes)
    for x in X.ORDER:
        s2 = (400, 400)
        vs = list(HEAD) + list(CLOSE) + list(GAME)
        rows = []
        for i in range(0, len(vs), 2):
            pair = vs[i:i + 2]
            cols = []
            for v in pair:
                cols += [(f"V10 - {SHORT[v]}", ld(path_of("V10", v), s2)), (f"{x} - {SHORT[v]}", ld(path_of(x, v), s2))]
            rows.append(("", cols, s2))
        grid(rows, f"Green Stalker V16 - V10 beside {X.NAMES[x]}", os.path.join(OUT, f"GreenStalkerV16_{x}.png"),
             [RIGHT, SAME, f"{X.NAMES[x]}: {X.SUMMARY[x]}"] + measured_lines(x))


if __name__ == "__main__":
    what = sys.argv[1]
    xs = sys.argv[2].split(",") if len(sys.argv) > 2 else list(ALL)
    if what == "render":
        for x in xs:
            render(x)
    elif what == "preview":
        views = os.environ.get("GS16_PREVIEW_VIEWS", "eyes_front,face_front,face_three_quarter,face_below").split(",")
        preview(xs, views)
    elif what == "sheets":
        sheets()

"""Green Stalker V14 - the explorations' renders and the comparison sheets: V10 beside each exploration at the
same cameras, lighting and settings.  V10's own renders are those cameras, lighting and settings
(green_stalker_v10/renders/{face,eyes}/V10_<view>.png; its game-distance views from V13's renders,
green_stalker_v13/renders/game/V10_<view>.png), so they are used as they are - and one is rendered again
here and checked against its saved copy (`check`).

    bvenv/bin/python green_stalker_v14/src/gs14_render.py WHAT [EXPLORATIONS]
        WHAT: render (EXPLORATIONS: A,B,C,D by default) | check | preview | sheets
        env: SAMPLES (default 64), RES (pixels, default 1000) - as V4's to V13's renders; RESUME=1 keeps
             the renders already there

Everything at rest, as the creature stands still: the jaw posed through the rig's Jaw_Neutral, the eyes on
their bones' rest (V10's).  V4's lighting (gs3_scene.studio(mood=True): a soft key from above at the front
left, little fill, rims), turned with each camera.

render   each exploration's renders: face (V4's close-up cameras: the direct front, 14 degrees round, three-
         quarter, side), eyes (V5's eye cameras: the front, 14 degrees round, three-quarter, from a player's
         eye height, each eye on its own) and game (3 m and 4 m, as a 1080p screen with a 70 degree field of
         view shows the head; V13's) -> renders/<X>/<group>/<X>_<view>.png
check    V10's eyes from the front rendered again from V10's file -> renders/check/V10_eyes_front.png, and
         its difference from V10's saved render
preview  quick looks for the iterations (500 px, 32 samples): V10 and the explorations, the eyes from the
         front, 14 degrees round and from below -> the scratch folder (GS14_PREVIEW)
sheets   renders/GreenStalkerV14_<X>.png - V10 beside exploration X from every angle and the eyes close;
         renders/GreenStalkerV14_eyes.png - the eyes, V10 and the four explorations side by side;
         renders/GreenStalkerV14_heads.png - the whole head, the five side by side;
         renders/GreenStalkerV14_game.png - at a player's distance (3 and 4 m), the five side by side
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(REPO, "green_stalker_v12", "src"))      # V12's cameras and frames (read only)
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont
import gs12_render as R12                                # V10's cameras and pupils (the explorations' pupils are V10's)
import gs3_scene as SC
import gs14_explorations as X

V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
MODELS = os.path.join(ROOT, "model", "explorations")
OUT = os.path.join(ROOT, "renders")
CHECK = os.path.join(ROOT, "analysis", "eye_check.json")
PREVIEW = os.environ.get("GS14_PREVIEW", "/tmp/claude-0/s/221040251144/scratchpad/v14/preview")
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
# view: (azimuth, elevation, target, distance, width) - V10's cameras
CLOSE, EYES = R12.CLOSE, R12.EYES
# the game distances (V13's): as a 1080p screen with a 70 degree vertical field of view shows the head, from a
# player's eye height (1.6 m) - (view, pixels across the 0.8 m frame); rendered 4 times as fine, averaged down
GAME = {
    "game_3m": ((0, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206),
    "game_4m": ((0, -6, (0.0, -0.45, 2.02), 4.0, 0.8), 154),
    "game_3m_14": ((14, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206),
}
GROUPS = {"face": CLOSE, "eyes": EYES}
V10_RENDERS = {"face": os.path.join(REPO, "green_stalker_v10", "renders", "face"),
               "eyes": os.path.join(REPO, "green_stalker_v10", "renders", "eyes"),
               "game": os.path.join(REPO, "green_stalker_v13", "renders", "game")}
PREVIEW_VIEWS = {"eyes_front": EYES["front"], "eyes_off_front": EYES["off_front"], "eyes_from_below": EYES["from_below"],
                 "eyes_three_quarter": EYES["three_quarter"]}
BG = (11, 12, 13)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VNAME = dict(R12.VNAME, game_3m="3 m, straight on", game_4m="4 m, straight on", game_3m_14="3 m, 14 deg round")


def log(*a):
    print("[gs14_render]", *a, flush=True)


# ----------------------------------------------------------------------------- renders

def model_of(x):
    return V10_HD if x == "V10" else os.path.join(MODELS, f"green_stalker_v14_{x}.blend")


def rig_of(x):
    return "GreenStalkerV10_HeadRig" if x == "V10" else f"GreenStalkerV14{x}_HeadRig"


def scene(x, samples=SAMPLES):
    bpy.ops.wm.open_mainfile(filepath=model_of(x))
    sc = bpy.context.scene
    SC.studio(sc, mood=True)
    SC.setup_cycles(sc, samples=samples)
    ao = bpy.data.objects[rig_of(x)]
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]          # at rest
    sc.frame_set(1)
    return sc


def path_of(x, group, view):
    if x == "V10":
        return os.path.join(V10_RENDERS[group], f"V10_{view}.png")
    return os.path.join(OUT, x, group, f"{x}_{view}.png")


def shoot(sc, name, view, path, res, down=1):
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
    for g in ("eyes", "face"):
        for nm, view in GROUPS[g].items():
            shoot(sc, nm, view, path_of(x, g, nm), RES)
    for nm, (view, n) in GAME.items():
        shoot(sc, nm, view, path_of(x, "game", nm), n, down=4)


def check():
    """V10's eyes from the front, rendered again here from V10's file: the same as V10's saved render?"""
    sc = scene("V10")
    p = os.path.join(OUT, "check", "V10_eyes_front.png")
    shoot(sc, "front", EYES["front"], p, RES)
    a = np.asarray(Image.open(p).convert("RGB"), float)
    b = np.asarray(Image.open(path_of("V10", "eyes", "front")).convert("RGB"), float)
    d = np.abs(a - b)
    res = dict(max_abs_diff=float(d.max()), mean_abs_diff=round(float(d.mean()), 4), pixels_differing=int((d.max(2) > 0).sum()),
               pixels=int(d.shape[0] * d.shape[1]))
    log("V10's eyes from the front, again against its saved render:", res)
    os.makedirs(os.path.join(ROOT, "analysis"), exist_ok=True)
    json.dump(res, open(os.path.join(ROOT, "analysis", "render_check.json"), "w"), indent=1)


def preview(xs, res=500, samples=32):
    for x in xs:
        sc = scene(x, samples)
        for nm, view in PREVIEW_VIEWS.items():
            p = os.path.join(PREVIEW, x, f"{nm}.png")
            if x == "V10" and os.path.exists(p):                     # (V10's do not change)
                continue
            shoot(sc, nm, view, p, res)


# ----------------------------------------------------------------------------- sheets

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def grid(rows, title, path, note=None, subtitle=None):
    """rows: [(row label, [(caption, image)], (tile width, tile height))]; note: lines at the foot.  A row's
    label is a line of its own over its tiles' captions (V13's)."""
    pad, head, lab, rlh = 10, 54 + (24 if subtitle else 0), 26, 26
    notes = [note] if isinstance(note, str) else list(note or [])
    W = max(pad + len(r[1]) * (r[2][0] + pad) for r in rows)
    wrapped = []
    for line in notes:
        cur = ""
        for w in line.split(" "):
            t = cur + " " + w if cur else w
            if cur and font(14).getlength(t) > W - 2 * pad:
                wrapped.append(cur)
                cur = "    " + w
            else:
                cur = t
        wrapped.append(cur)
    Hh = head + sum(r[2][1] + lab + pad + (rlh if r[0] else 0) for r in rows) + 21 * len(wrapped) + (8 if wrapped else 0)
    o = Image.new("RGB", (W, Hh), BG)
    d = ImageDraw.Draw(o)
    d.text((pad, 14), title, fill=(232, 232, 222), font=font(22, True))
    if subtitle:
        d.text((pad, 44), subtitle, fill=(200, 200, 190), font=font(15))
    y = head
    for rl, cells, (sw, sh) in rows:
        if rl:
            d.text((pad, y + 6), rl, fill=(232, 232, 222), font=font(17, True))
            y += rlh
        x = pad
        for cap, im in cells:
            if im is not None:
                k = min(sw / im.width, sh / im.height)
                rs = Image.NEAREST if k >= 2 and im.width < 300 else Image.LANCZOS
                t = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), rs)
                o.paste(t, (x + (sw - t.width) // 2, y + lab + (sh - t.height) // 2))
            d.text((x, y + 4), cap, fill=(205, 205, 195), font=font(15))
            x += sw + pad
        y += sh + lab + pad
    for i, line in enumerate(wrapped):
        d.text((pad, Hh - 21 * (len(wrapped) - i) - 4), line, fill=(160, 160, 150), font=font(14))
    o.save(path)
    log("wrote", os.path.relpath(path, REPO))


def ld(p):
    return Image.open(p).convert("RGB")


def box(im, view, half=(330, 170)):
    """The eyes: a box round the pupils' middle (1000 px frame)."""
    pp = np.array(R12.pupils_px("V10", view, im.width))
    cx, cy = pp.mean(0)
    k = im.width / 1000.0
    return im.crop((int(cx - half[0] * k), int(cy - half[1] * k), int(cx + half[0] * k), int(cy + half[1] * k)))


def check_lines(which):
    if not os.path.exists(CHECK):
        return []
    return json.load(open(CHECK)).get("lines", {}).get(which, [])


def label(x):
    return "V10" if x == "V10" else X.TITLE[x]


SAME = ("The same cameras, lighting (V4's) and settings (1000 px, 64 samples) for V10 and the exploration; the jaw at rest.  "
        "Only the top of each eye opening as seen and the broken plating over it differ: the cavities behind, the openings' "
        "sides and bottoms, the eyeballs and pupils, the mouth, the jaw and the body are V10's (gs14_build checks it: "
        "analysis/build_<X>.json).")


def exploration_sheet(x):
    rows = [("The head", [(f"{v} - {VNAME[w]}", ld(path_of(v, "face", w))) for w in ("front", "off_front") for v in ("V10", x)], (470, 470)),
            ("", [(f"{v} - {VNAME[w]}", ld(path_of(v, "face", w))) for w in ("three_quarter", "side") for v in ("V10", x)], (470, 470)),
            ("The eyes, closer", [(f"{v} - {VNAME[w]}", box(ld(path_of(v, "eyes", w)), EYES[w])) for w in ("front", "off_front") for v in ("V10", x)],
             (470, 242)),
            ("", [(f"{v} - {VNAME[w]}", box(ld(path_of(v, "eyes", w)), EYES[w])) for w in ("three_quarter", "from_below") for v in ("V10", x)],
             (470, 242)),
            ("Each opening on its own, from the front", [(f"{v} - {VNAME[w]}", ld(path_of(v, "eyes", w))) for w in ("right_eye", "left_eye") for v in ("V10", x)],
             (470, 470))]
    grid(rows, f"Green Stalker V14 - exploration {label(x)}: V10 beside it",
         os.path.join(OUT, f"GreenStalkerV14_{x}.png"), [SAME] + check_lines(x), subtitle=X.SUMMARY[x])


def eyes_sheet():
    xs = ("V10",) + X.ORDER
    rows = []
    for w in ("front", "off_front", "three_quarter", "from_below"):
        rows.append((VNAME[w], [(label(x), box(ld(path_of(x, "eyes", w)), EYES[w])) for x in xs], (396, 204)))
    grid(rows, "Green Stalker V14 - the eyes: V10 and the four explorations side by side",
         os.path.join(OUT, "GreenStalkerV14_eyes.png"),
         [SAME.replace("V10 and the exploration", "V10 and the explorations").replace("analysis/build_<X>.json", "analysis/build_<X>.json")]
         + [f"{X.TITLE[x]}: {X.SUMMARY[x]}" for x in X.ORDER] + check_lines("eyes"))


def game_sheet():
    xs = ("V10",) + X.ORDER
    rows = []
    for nm, (view, n) in GAME.items():
        cells = [(label(x), ld(path_of(x, "game", nm))) for x in xs]
        cx, cy = np.array(R12.pupils_px("V10", view, n)).mean(0)          # the face: round the eyes, down to the teeth
        bx = (int(round(cx - 0.25 * n)), int(round(cy - 0.14 * n)), int(round(cx + 0.25 * n)), int(round(cy + 0.22 * n)))
        rows.append((VNAME[nm] + f": actual pixels ({n} px across the 0.8 m frame)", cells, (n + 60, n)))
        rows.append((VNAME[nm] + ": the face enlarged 4 times, each pixel kept square", [(c, im.crop(bx)) for c, im in cells],
                     (4 * (bx[2] - bx[0]), 4 * (bx[3] - bx[1]))))
    grid(rows, "Green Stalker V14 - at a player's distance: 3 and 4 m, as a 1080p screen shows the head",
         os.path.join(OUT, "GreenStalkerV14_game.png"),
         ["A 1080p screen with a 70 deg vertical field of view: 3.9 mm a pixel at 3 m (the head about 100 px across), 5.2 mm at 4 m (about 76 px) - "
          "the camera at a player's eye height (1.6 m), looking at the face.  Rendered four times as fine and averaged down to the screen's pixels "
          "(V13's game views); enlarged with each pixel kept square."] + check_lines("game"))


def heads_sheet():
    """The whole head, V10 and the four explorations side by side, from the four angles of the brief."""
    xs = ("V10",) + X.ORDER
    rows = [(VNAME[w], [(label(x), ld(path_of(x, "face", w))) for x in xs], (360, 360))
            for w in ("front", "off_front", "three_quarter", "side")]
    grid(rows, "Green Stalker V14 - the head: V10 and the four explorations side by side",
         os.path.join(OUT, "GreenStalkerV14_heads.png"),
         [SAME.replace("V10 and the exploration", "V10 and the explorations")])


def sheets():
    for x in X.ORDER:
        exploration_sheet(x)
    eyes_sheet()
    heads_sheet()
    game_sheet()


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "sheets"
    xs = sys.argv[2].split(",") if len(sys.argv) > 2 else list(X.ORDER)
    if what == "render":
        for x in xs:
            render(x)
    elif what == "check":
        check()
    elif what == "preview":
        preview(xs)
    elif what == "sheets":
        sheets()
    else:
        raise SystemExit(__doc__)

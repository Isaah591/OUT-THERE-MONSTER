"""Green Stalker V13 - the renders and the comparison sheets: the concept, V10 and V13 at the same angles and
scales.  V10's own renders (green_stalker_v10/renders/{face,eyes,player}/V10_<view>.png) are the same
cameras, lighting and settings, so they are used as they are; the views V10 has none of (the sockets 14
degrees round, the game distances) are rendered here from V10's saved file, which is opened and never saved.

    bvenv/bin/python green_stalker_v13/src/gs13_render.py [v13|v10|sheets|all]
        env: SAMPLES (default 64), RES (pixels, default 1000) - as V4's to V12's renders; RESUME=1 keeps
             the renders already there

Everything at rest, as the creature stands still: the jaw posed through the rig's Jaw_Neutral, the eyes on
their bones' rest (V10's).  V4's lighting (SC.studio(mood=True), turned with each camera).

v13     V13's renders: face (V4's close-up cameras), eyes (V5's eye cameras), player (the player's view
        at 3.2 m), sockets (each eye on its own, 14 degrees round) and game (3 m and 4 m, as a 1080p
        screen with a 70 degree field of view shows the head) -> renders/<group>/V13_<view>.png
v10     V10's renders of the views it has none of: sockets and game -> renders/<group>/V10_<view>.png
sheets  renders/GreenStalkerV13_eyes.png - the concept, V10 and V13: the eyes from the front and 14
            degrees round, as rendered and at the concept's own detail; measured (analysis/eye_check.json);
        renders/GreenStalkerV13_sockets.png - each socket closer, from the front and 14 degrees round,
            V10 beside V13 (and the concept's head detail 14 degrees round), as rendered and brightened;
        renders/GreenStalkerV13_game.png - at 3 m and 4 m, as a player sees the head on a 1080p screen:
            the concept, V10 and V13 at the same size, actual pixels and enlarged;
        renders/GreenStalkerV13_views.png - the rest: V10 beside V13 from the other angles (unchanged but
            for the sockets' insides)
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(REPO, "green_stalker_v12", "src"))      # V12's concept frames (read only)
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont
import gs12_render as R12                                # V10's cameras and pupils (V13's pupils are V10's)
import gs12_concept as K
import gs3_scene as SC

V13_HD = os.environ.get("GS13_OUT", os.path.join(ROOT, "model", "green_stalker_v13_highdetail.blend"))
V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
RENDERS = {"V10": os.path.join(REPO, "green_stalker_v10", "renders"), "V13": os.path.join(ROOT, "renders")}
OUT = RENDERS["V13"]
CHECK = os.path.join(ROOT, "analysis", "eye_check.json")
RIG = {"V10": "GreenStalkerV10_HeadRig", "V13": "GreenStalkerV13_HeadRig"}
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
# view: (azimuth, elevation, target, distance, width) - V10's cameras, and the new ones
CLOSE, EYES, PLAYER = R12.CLOSE, R12.EYES, R12.PLAYER
SOCKETS = {   # each eye on its own (V10's eye cameras' targets), 14 degrees round - the concept's head detail's turn
    "right_eye_14": (14, 2, EYES["right_eye"][2], 6.0, 0.13),
    "left_eye_14": (14, 2, EYES["left_eye"][2], 6.0, 0.13),
}
# the game distances: as a 1080p screen with a 70 degree vertical field of view shows the head, from a
# player's eye height (1.6 m) - (view, pixels across the 0.8 m frame); rendered 4 times as fine, averaged down
GAME = {
    "game_3m": ((0, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206),
    "game_4m": ((0, -6, (0.0, -0.45, 2.02), 4.0, 0.8), 154),
    "game_3m_14": ((14, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206),
}
GROUPS = {"face": CLOSE, "eyes": EYES, "player": PLAYER, "sockets": SOCKETS}
NEW = ("sockets", "game")                 # the groups V10 has no renders of
BG = (11, 12, 13)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VNAME = dict(R12.VNAME, right_eye_14="the creature's right eye, 14 deg round", left_eye_14="the creature's left eye, 14 deg round",
             game_3m="3 m, straight on", game_4m="4 m, straight on", game_3m_14="3 m, 14 deg round")
LIFT = 8.0                                # the brightened views: the light (linear) times this


def log(*a):
    print("[gs13_render]", *a, flush=True)


# ----------------------------------------------------------------------------- renders

def scene(version):
    bpy.ops.wm.open_mainfile(filepath=V13_HD if version == "V13" else V10_HD)
    sc = bpy.context.scene
    SC.studio(sc, mood=True)
    SC.setup_cycles(sc, samples=SAMPLES)
    ao = bpy.data.objects[RIG[version]]
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]          # at rest
    sc.frame_set(1)
    return sc


def path_of(version, group, view):
    base = RENDERS["V13"] if (version == "V13" or group in NEW) else RENDERS[version]
    return os.path.join(base, group, f"{version}_{view}.png")


def shoot(sc, version, group, view, res, down=1):
    p = path_of(version, group, view[0])
    if os.environ.get("RESUME") and os.path.exists(p):
        log("kept", os.path.relpath(p, REPO))
        return
    nm, (az, el, tgt, dist, width) = view
    r = res * down
    v = SC.cam(az, el, tgt, dist, width, (r, r))
    SC.aim_studio(az)
    cam = SC.camera(sc, "cam_" + nm, tuple(v["pos"]), tuple(v["target"]), lens=v["lens"])
    os.makedirs(os.path.dirname(p), exist_ok=True)
    SC.render(sc, cam, p, res=(r, r))
    if down > 1:                           # averaged down to the screen's pixels
        Image.open(p).convert("RGB").resize((res, res), Image.BOX).save(p)
    log("rendered", os.path.relpath(p, REPO))


def render(version):
    sc = scene(version)
    groups = GROUPS if version == "V13" else {g: GROUPS[g] for g in NEW if g in GROUPS}
    for g, views in groups.items():
        for nm, view in views.items():
            shoot(sc, version, g, (nm, view), RES)
    for nm, (view, n) in GAME.items():
        shoot(sc, version, "game", (nm, view), n, down=4)


# ----------------------------------------------------------------------------- the concept, laid out

FACE_PTS = np.array([[0.0, -0.55, 2.10], [0.10, -0.55, 2.10], [0.0, -0.55, 2.20]])      # three points at the face


def relayout(img, img_view, img_res, view, res):
    """An image seen by img_view (at img_res px) laid out as `view` (at res px) would see it, through the
    face's plane (as gs12_concept.concept_like)."""
    pe = K.project(FACE_PTS, view, res)
    pc = K.project(FACE_PTS, img_view, img_res)
    A = np.linalg.solve(np.c_[pe, np.ones(3)], pc).T                                  # view px -> image px
    return img.transform((res, res), Image.AFFINE, tuple(A.ravel()), resample=Image.BICUBIC)


_HD = None


def concept_hd():
    """The concept's head detail (its head about 14 degrees round) laid on V10's 14-degree eye camera by the
    pupils (scale, turn and move), 1000 px - as the review did."""
    global _HD
    if _HD is None:
        sheet = Image.open(K.SHEET).convert("RGB")
        src, dst = np.array(K.HD_PUPILS), np.array(R12.pupils_px("V10", EYES["off_front"], 1000))
        m = complex(*(dst[1] - dst[0])) / complex(*(src[1] - src[0]))
        t = complex(*dst[0]) - m * complex(*src[0])
        inv = 1 / m
        ti = -t * inv
        _HD = sheet.transform((1000, 1000), Image.AFFINE, (inv.real, -inv.imag, ti.real, inv.imag, inv.real, ti.imag),
                              resample=Image.BICUBIC)
    return _HD


def concept_hd_on(view, res):
    """The concept's head-detail panel laid on a wider frame (the game distances) by the pupils, as
    concept_hd: only the panel itself, the rest of the frame left empty."""
    x0, y0, x1, y1 = K.HD_CROP
    panel = Image.open(K.SHEET).convert("RGB").crop(K.HD_CROP)
    src = np.array(K.HD_PUPILS) - np.array([x0, y0])
    dst = np.array(R12.pupils_px("V10", view, res))
    m = complex(*(dst[1] - dst[0])) / complex(*(src[1] - src[0]))
    t = complex(*dst[0]) - m * complex(*src[0])
    inv = 1 / m
    ti = -t * inv
    return panel.transform((res, res), Image.AFFINE, (inv.real, -inv.imag, ti.real, inv.imag, inv.real, ti.imag),
                           resample=Image.BICUBIC, fillcolor=BG)


def concept_like(view, res, turned=False):
    """The concept as `view` sees the face: its front view, or (turned) its head detail, 14 degrees round."""
    if turned:
        if view[4] > EYES["off_front"][4]:         # wider than the eye cameras: straight from the panel
            return concept_hd_on(view, res)
        return relayout(concept_hd(), EYES["off_front"], 1000, view, res)
    return K.concept_like(view, res, CLOSE["front"])


# render px per concept px, at the eye cameras (V13 review: the concept's front, and its head detail)
DETAIL = {"front": 14.97, "off_front": 4.99}


def degrade(im, f):
    """To the concept's own detail (f render px a concept px) and back."""
    w, h = im.size
    return im.resize((max(1, round(w / f)), max(1, round(h / f))), Image.BOX).resize((w, h), Image.BICUBIC)


def lift(im, g=LIFT):
    """Brightened: the light (linear) times g - to see what is in the dark."""
    a = np.asarray(im.convert("RGB")).astype(float) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    lin = np.clip(lin * g, 0, 1)
    s = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return Image.fromarray((s * 255).round().astype(np.uint8))


# ----------------------------------------------------------------------------- sheets

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def grid(rows, title, path, note=None):
    """rows: [(row label, [(caption, image)], (tile width, tile height))]; note: lines at the foot.  A row's
    label is a line of its own over its tiles' captions."""
    pad, head, lab, rlh = 10, 54, 26, 26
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
    c = json.load(open(CHECK))
    return c.get("lines", {}).get(which, [])


def eyes_sheet():
    rows = []
    for view, turned, lab in (("front", False, "from the front"), ("off_front", True, "14 deg round")):
        cam = EYES[view]
        con = concept_like(cam, 1000, turned)
        v10, v13 = ld(path_of("V10", "eyes", view)), ld(path_of("V13", "eyes", view))
        rows.append((lab, [("the concept" + (" (its head detail)" if turned else " (its front view)"), box(con, cam)),
                           ("V10", box(v10, cam)), ("V13", box(v13, cam))], (660, 340)))
        f = DETAIL[view]
        rows.append((lab + ", at the concept's detail (the renders taken down to its pixel size)",
                     [("the concept", box(con, cam)), ("V10", box(degrade(v10, f), cam)), ("V13", box(degrade(v13, f), cam))], (660, 340)))
    grid(rows, "Green Stalker V13 - the eyes: the concept, V10 and V13 at the same angles and scales",
         os.path.join(OUT, "GreenStalkerV13_eyes.png"),
         ["V5's eye cameras (the same for V10 and V13: 1000 px, 64 samples, V4's lighting), the jaw at rest.  The concept laid out as each camera sees the face: "
          "its front view (through the face's plane), and its head detail (the head about 14 deg round: laid on by the pupils).  "
          "'At the concept's detail': the renders taken down to the concept's own pixel size (its front view is small: 15 render px a pixel; the head detail 5) and back, "
          "so the concept's blur is not mistaken for a softer socket.",
          "V13 is V10's model with only the insides of the two eye cavities changed: their walls eroded, and the bone seen inside each opening sinking into the dark "
          "toward a pitch-black core round the eye, in place of V10's flat black lining from the rim in.  The openings' outlines, the rims, the eyeballs and the pupils "
          "(size, place, red, strength) are V10's."] + check_lines("eyes"))


def sockets_sheet():
    rows = []
    for side in ("right_eye", "left_eye"):
        for view, group, turned in ((side, "eyes", False), (side + "_14", "sockets", True)):
            cam = EYES[view] if group == "eyes" else SOCKETS[view]
            v10, v13 = ld(path_of("V10", group, view)), ld(path_of("V13", group, view))
            con = concept_like(cam, 1000, turned)
            cells = [("the concept" + (" (head detail)" if turned else " (front view)"), con), ("V10", v10), ("V13", v13),
                     (f"V10 brightened x{LIFT:g}", lift(v10)), (f"V13 brightened x{LIFT:g}", lift(v13))]
            rows.append((VNAME[view], cells, (430, 430)))
    grid(rows, "Green Stalker V13 - the sockets closer: inside each one, V10 beside V13",
         os.path.join(OUT, "GreenStalkerV13_sockets.png"),
         ["Each eye on its own (V10's eye cameras, 13 cm across), from the front and 14 deg round (the concept's head detail's turn: the camera moved round to the "
          "creature's left, so the inside of the right socket's outer wall and of the left socket's inner wall come into view).  The concept laid out the same "
          "way (its head detail is a small painting: it is "
          "blurred at this scale).",
          f"Brightened: the light times {LIFT:g}, to show what is in the dark - the bone of V13's walls, eroded, going into the shadow, and the black round the eye; "
          "V10's lining is black at any brightness."] + check_lines("sockets"))


def game_sheet():
    rows = []
    for nm, (view, n) in GAME.items():
        turned = nm.endswith("_14")
        con = concept_like(view, n, turned)
        v10, v13 = ld(path_of("V10", "game", nm)), ld(path_of("V13", "game", nm))
        cells = [("the concept" + (" (head detail)" if turned else ""), con), ("V10", v10), ("V13", v13)]
        rows.append((VNAME[nm] + f": actual pixels ({n} px across the 0.8 m frame)", cells, (n + 60, n)))
        cx, cy = np.array(R12.pupils_px("V10", view, n)).mean(0)          # the face: round the eyes, down to the teeth
        bx = (int(round(cx - 0.25 * n)), int(round(cy - 0.14 * n)), int(round(cx + 0.25 * n)), int(round(cy + 0.22 * n)))
        rows.append((VNAME[nm] + ": the face enlarged 4 times, each pixel kept square", [(c, im.crop(bx)) for c, im in cells],
                     (4 * (bx[2] - bx[0]), 4 * (bx[3] - bx[1]))))
    grid(rows, "Green Stalker V13 - at a player's distance: 3 and 4 m, as a 1080p screen shows the head",
         os.path.join(OUT, "GreenStalkerV13_game.png"),
         ["A 1080p screen with a 70 deg vertical field of view: 3.9 mm a pixel at 3 m (the head about 100 px across), 5.2 mm at 4 m (about 76 px) - the camera at a "
          "player's eye height (1.6 m), looking at the face.  Rendered four times as fine and averaged down to the screen's pixels; enlarged with each pixel kept square.",
          "The concept laid out the same way (its front view: the head is 78 px across in the concept sheet - about the 4 m size; at 3 m it is enlarged; its head "
          "detail for 14 deg round)."] + check_lines("game"))


def views_sheet():
    rows = [("", [(f"{v} - {VNAME[w]}", ld(path_of(v, "face", w))) for w in ("front", "off_front") for v in ("V10", "V13")], (470, 470)),
            ("", [(f"{v} - {VNAME[w]}", ld(path_of(v, "face", w))) for w in ("three_quarter", "side") for v in ("V10", "V13")], (470, 470)),
            ("", [(f"{v} - eyes {VNAME[w]}", ld(path_of(v, "eyes", w))) for w in ("three_quarter", "from_below") for v in ("V10", "V13")], (470, 470)),
            ("", [(f"{v} - {VNAME[w]}", ld(path_of(v, "player", w))) for w in ("player", "player_off") for v in ("V10", "V13")], (470, 470))]
    grid(rows, "Green Stalker V13 - V10 beside V13 from the other angles: only the sockets' insides differ",
         os.path.join(OUT, "GreenStalkerV13_views.png"),
         ["V4's close-up cameras, V5's eye cameras and the player's view (3.2 m in front, 8 deg under the eyes), the same for both; the jaw at rest.",
          "The skull outside the eye cavities, the rims and the openings' outlines, the eyeballs and pupils, the mouth, the teeth, the jaw, the cheeks and the body "
          "are V10's (gs13_build checks it: analysis/v13_build.json)."])


def sheets():
    eyes_sheet()
    sockets_sheet()
    game_sheet()
    views_sheet()


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for step, fn in (("v13", lambda: render("V13")), ("v10", lambda: render("V10")), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

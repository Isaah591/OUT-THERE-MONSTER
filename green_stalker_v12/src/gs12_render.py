"""Green Stalker V12 - the face's renders and the V10/V11/V12 comparison sheets, from the saved V12 file.
V10's and V11's renders (green_stalker_v10/renders/{face,eyes,player}/V10_<view>.png, and V11's) are the
same cameras, lighting and settings, so the sheets set them beside V12's as they are.

    bvenv/bin/python green_stalker_v12/src/gs12_render.py [face|eyes|player|sheets|all]
        env: SAMPLES (default 64), RES (pixels, default 1000) - as V4's to V11's renders; RESUME=1 keeps
             the renders already there (to carry on after an interruption)

Everything at rest, as the creature stands still: the jaw posed through the rig's Jaw_Neutral (its rest,
slightly parted), the eye bones at their rest (V12: the pupils looking at the player's eye in the
player's view).  V4's lighting (SC.studio(mood=True), turned with each camera), as V4's to V11's renders.

face    the head close-ups (V4's close-up cameras, CLOSE): direct front, slightly off-centre front (14
        degrees round), three-quarter and side -> renders/face/V12_<view>.png
eyes    the eyes closer (V5's eye cameras, EYES): front, slightly off-centre front, three-quarter, each
        eye on its own from the front, and both from below, at a player's eye height ->
        renders/eyes/V12_<view>.png
player  the stillness test (PLAYER): the head at rest from where a player stands - 3.2 m in front of it,
        8 degrees under its eyes (the camera 1.6 m up), looking straight at the face - and 12 degrees
        round -> renders/player/V12_<view>.png
sheets  renders/GreenStalkerV12_face.png - V10, V11 and V12 side by side, direct front, slightly
            off-centre front, three-quarter and side, under the concept's head;
        renders/GreenStalkerV12_gaze.png - the eyes closer: V10, V11 and V12 from the front and 14 degrees
            round; V12's with the openings as seen (cyan) and V10's pupils' places marked; each eye on
            its own, three-quarter and from below, V10 beside V12; the pupils' places measured
            (analysis/eye_check.json, gs12_eye_check);
        renders/GreenStalkerV12_player_view.png - the stillness test: the concept's front beside V10,
            V11 and V12 at rest from the player's place, the faces closer, and 12 degrees round
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs12_head as H                                 # (puts V3's src on the path)
import gs12_concept as K
import gs3_scene as SC
import gs3_body as B
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V12_HD = os.environ.get("GS12_OUT", os.path.join(ROOT, "model", "green_stalker_v12_highdetail.blend"))
RENDERS = {"V10": os.path.join(REPO, "green_stalker_v10", "renders"),
           "V11": os.path.join(REPO, "green_stalker_v11", "renders"),
           "V12": os.path.join(ROOT, "renders")}
OUT = RENDERS["V12"]
CHECK = os.path.join(ROOT, "analysis", "eye_check.json")
RIG = "GreenStalkerV12_HeadRig"
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
VERSIONS = ("V10", "V11", "V12")
# view: (azimuth, elevation, target, distance, width) - V10's and V11's cameras
CLOSE = {   # V4's close-up cameras (gs4_render.CLOSE), and V10's slightly off-centre front
    "front": (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72),
    "off_front": (14, 3, (0.0, -0.40, 2.05), 6.0, 0.70),
    "three_quarter": (35, 3, (0.0, -0.38, 2.04), 6.0, 0.76),
    "side": (90, 2, (0.0, -0.32, 2.04), 6.0, 0.82),
}
EYES = {    # V5's eye cameras (the same directions, closer: the sockets fill the frame) and V10's
    "front": (0, 2, (0.0, -0.46, 2.11), 6.0, 0.34),
    "off_front": (14, 2, (0.0, -0.46, 2.11), 6.0, 0.34),
    "three_quarter": (35, 3, (0.02, -0.44, 2.11), 6.0, 0.36),
    "right_eye": (0, 2, (-0.0806, -0.58, 2.14), 6.0, 0.13),       # (on each opening's centre)
    "left_eye": (0, 2, (0.0665, -0.57, 2.165), 6.0, 0.13),
    "from_below": (0, -8, (0.0, -0.46, 2.11), 6.0, 0.34),         # (as the player's eye sees them)
}
PLAYER = {  # V10's player's view of the head, standing in front of it
    "player": (0, -8, (0.0, -0.45, 2.02), 3.2, 0.80),
    "player_off": (12, -8, (0.0, -0.45, 2.02), 3.2, 0.80),
}
GROUPS = {"face": CLOSE, "eyes": EYES, "player": PLAYER}
BG = (11, 12, 13)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CYAN, RED, WHITE = (0, 220, 255), (255, 60, 60), (235, 235, 225)
VNAME = {"front": "direct front", "off_front": "slightly off-centre front (14 deg)", "three_quarter": "three-quarter",
         "side": "side", "right_eye": "the creature's right eye", "left_eye": "the creature's left eye",
         "from_below": "from below (a player's eye height)", "player": "player's view, straight on",
         "player_off": "player's view, 12 deg round"}
EYE_BAND = (0.0, 0.235, 1.0, 0.75)          # the eye cameras' band across the eyes (shares of the picture)


def log(*a):
    print("[gs12_render]", *a, flush=True)


def scene(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    SC.studio(sc, mood=True)
    SC.setup_cycles(sc, samples=SAMPLES)
    ao = bpy.data.objects[RIG]
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]          # at rest
    sc.frame_set(1)
    return sc


def shoot(sc, views, name_fmt, res=RES):
    for nm, (az, el, tgt, dist, width) in views.items():
        v = SC.cam(az, el, tgt, dist, width, (res, res))
        SC.aim_studio(az)
        cam = SC.camera(sc, "cam_" + nm, tuple(v["pos"]), tuple(v["target"]), lens=v["lens"])
        p = os.path.join(OUT, name_fmt.format(view=nm))
        if os.environ.get("RESUME") and os.path.exists(p):
            log("kept", os.path.relpath(p, ROOT))
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        SC.render(sc, cam, p, res=(res, res))
        log("rendered", os.path.relpath(p, ROOT))


def render_v12(group):
    sc = scene(V12_HD)
    shoot(sc, GROUPS[group], group + "/V12_{view}.png")


def path_of(version, group, view):
    return os.path.join(RENDERS[version], group, f"{version}_{view}.png")


# ----------------------------------------------------------------------------- sheets

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def concept():
    return Image.open(K.SHEET).convert("RGB")


def concept_heads():
    """The concept's head: the head-detail panel and the head in the front, three-quarter and side views."""
    ref = concept()
    return [("concept - head detail (about 14 deg round)", ref.crop(K.HD_CROP)),     # (the panel, crown included)
            ("concept - front", ref.crop(K.CROP)),
            ("concept - three-quarter", ref.crop((592, 53, 742, 203))),   # (clear of the panels' labels)
            ("concept - side", ref.crop((906, 53, 1056, 203)))]


def grid(rows, tile, title, path, note=None):
    """rows: [(row label, [(caption, image)])]; each row's tiles are `tile` square, or the row's own
    size (a third element: a number, or (width, height)).  note: a line, or a list of lines, at the foot."""
    pad, head, lab = 10, 54, 26
    notes = [note] if isinstance(note, str) else list(note or [])
    sizes = [r[2] if len(r) > 2 else tile for r in rows]
    sizes = [(s, s) if isinstance(s, (int, float)) else tuple(s) for s in sizes]
    W = max(pad + len(r[1]) * (s[0] + pad) for r, s in zip(rows, sizes))
    wrapped = []                                                   # each note wrapped to the sheet's width
    for line in notes:
        cur = ""
        for w in line.split(" "):
            t = cur + " " + w if cur else w
            if cur and font(13).getlength(t) > W - 2 * pad:
                wrapped.append(cur)
                cur = "    " + w
            else:
                cur = t
        wrapped.append(cur)
    notes = wrapped
    Hh = head + sum(s[1] + lab + pad for s in sizes) + 20 * len(notes) + (6 if notes else 0)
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
    for i, line in enumerate(notes):
        d.text((pad, Hh - 20 * (len(notes) - i) - 2), line, fill=(150, 150, 140), font=font(13))
    o.save(path)
    log("wrote", os.path.relpath(path, ROOT))


def pupils_px(version, view, res):
    """The pupils' centres (px at res, the picture's left first) seen by `view` - V10's and V11's are the
    same (V11 carried V10's eyes over), V12's its own."""
    pp = K.project(B.head_to_world(np.array(H.pupil_centres(version))), view, res)
    return sorted(tuple(float(c) for c in p) for p in pp)


def band(im):
    w, h = im.size
    return im.crop((int(EYE_BAND[0] * w), int(EYE_BAND[1] * h), int(EYE_BAND[2] * w), int(EYE_BAND[3] * h)))


def ring(d, p, r, col, width=2):
    d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), outline=col, width=width)


def marked(im12, view):
    """V12's eyes with the openings as seen traced (cyan: the dark round each pupil, luminance under
    0.025 - V10's openings, unchanged), V10's pupils' places (white rings) and V12's pupils (red rings)."""
    pan = im12.copy()
    regs = K.openings(im12, pupils_px("V12", view, im12.width), K.THR["render"])
    K.draw_outlines(pan, regs, lambda p: p, CYAN, 3)
    d = ImageDraw.Draw(pan)
    for p in pupils_px("V10", view, im12.width):
        ring(d, p, 13, WHITE, 3)
    for p in pupils_px("V12", view, im12.width):
        ring(d, p, 13, RED, 3)
    return pan


def eye_crop(im, view, size=(420, 210)):
    """The eyes, closer: a box round the pupils (their middle, V10's and V12's) in a face render."""
    pp = np.array(pupils_px("V10", view, im.width) + pupils_px("V12", view, im.width))
    cx, cy = pp.mean(0)
    w, h = size[0] * im.width / 1000.0, size[1] * im.width / 1000.0
    return im.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2)))


def face_sheet(ld):
    rows = [("", concept_heads(), 352)]
    for w in ("front", "off_front", "three_quarter", "side"):
        rows.append(("", [(f"{v} {VNAME[w]}", ld(path_of(v, "face", w))) for v in VERSIONS], 470))
        if w in ("front", "off_front"):
            rows.append(("closer", [(f"{v} {VNAME[w]}", eye_crop(ld(path_of(v, "face", w)), CLOSE[w])) for v in VERSIONS], (470, 235)))
    grid(rows, 470, "Green Stalker V12 - the face at rest beside V10's and V11's, the concept's head on top",
         os.path.join(OUT, "GreenStalkerV12_face.png"),
         ["The same cameras (V4's close-ups, and a slightly off-centre front 14 deg round), lighting (V4's) and settings (1000 px, 64 samples) for all three; "
          "the jaw at rest (Jaw_Neutral), the eyes on their bones' rest.",
          "V12 is V10's head - its eye cavities, their black interiors and broken edges, the skull, the mouth, the teeth, the jaw and the body (gs12_build checks they are "
          "identical) - with only the eyes rebuilt: the tiny red pupils placed alike in their openings, a little low and in, 1.5 cm deeper, both looking at the player.  "
          "V11 (the openings narrowed by the skull's plating) is shown for comparison only; V12 does not build on it."])


def check_lines():
    """The pupils' places as measured (gs12_eye_check), a line per view."""
    if not os.path.exists(CHECK):
        return []
    c = json.load(open(CHECK)).get("pupils_in_the_openings", {})
    lines = []
    for view in ("eyes from the front", "eyes 14 deg round", "the player's view"):
        if view not in c:
            continue
        parts = []
        for v in ("V10", "V12"):
            r, l = c[view][v]["right"], c[view][v]["left"]
            parts.append(f"{v} right {r['down_pct']}% down, {r['in_pct']}% in - left {l['down_pct']}% down, {l['in_pct']}% in")
        lines.append(f"{view} (share of the way down the dark at the pupil's column, and in from its outer edge toward the nose):  " + ";  ".join(parts))
    return lines


def gaze_sheet(ld):
    e = {v: ld(path_of(v, "eyes", "front")) for v in VERSIONS}
    con = K.concept_like(EYES["front"], RES, CLOSE["front"])
    rows = [("direct front", [(v, band(e[v])) for v in VERSIONS], (720, 372)),
            ("direct front", [("V12 - the openings as seen (cyan, V10's), V10's pupils (white rings), V12's (red rings)", band(marked(e["V12"], EYES["front"]))),
                              ("the concept's front, laid out as this camera sees the face", band(con))], (1090, 562)),
            ("14 deg round", [(v, band(ld(path_of(v, "eyes", "off_front")))) for v in VERSIONS], (720, 372)),
            ("", [(f"{v} " + VNAME[w], ld(path_of(v, "eyes", w))) for w in ("right_eye", "left_eye") for v in ("V10", "V12")], 545),
            ("", [(f"{v} " + VNAME[w], ld(path_of(v, "eyes", w))) for w in ("three_quarter", "from_below") for v in ("V10", "V12")], 545)]
    grid(rows, 545, "Green Stalker V12 - the gaze: the pupils placed alike, deeper, looking at the player",
         os.path.join(OUT, "GreenStalkerV12_gaze.png"),
         ["V5's eye cameras (the same for all three; 1000 px, 64 samples), the jaw at rest.  The openings and the cavities are V10's in V12; V11's are narrowed by its plating.  "
          "Traced: each opening's dark round its pupil (luminance under 0.025) in V12's render.",
          "V12's pupils: each 55 % of the way down its opening's dark and 65 % of the way in toward the bridge, seen from the front (V10's: the right in the middle, "
          "the left low and far in, the pair 9 mm off the face's centre line), 1.5 cm deeper, both eyes looking at the player's eye in the player's view.  "
          "Same size (1.7 mm), red and strength as V10's."]
         + check_lines())


def player_sheet(ld):
    con = concept().crop((152, 54, 342, 244))                  # the concept's front view: head and shoulders
    rows = [("", [("concept - front", con)] + [(f"{v} - " + VNAME["player"], ld(path_of(v, "player", "player"))) for v in VERSIONS], 430)]
    crop = lambda im: im.crop((int(im.width * 0.22), int(im.height * 0.13), int(im.width * 0.78), int(im.height * 0.47)))
    rows.append(("closer", [(v, crop(ld(path_of(v, "player", "player")))) for v in VERSIONS], (580, 352)))
    rows.append(("", [(f"{v} - " + VNAME["player_off"], ld(path_of(v, "player", "player_off"))) for v in VERSIONS], 580))
    grid(rows, 430, "Green Stalker V12 - the stillness test: at rest, mouth resting, eyes on the player",
         os.path.join(OUT, "GreenStalkerV12_player_view.png"),
         ["The player's view: 3.2 m in front of the head, 8 deg under its eyes (a camera 1.6 m up), looking straight at the face - V4's lighting turned with the camera.",
          "The jaw at rest (Jaw_Neutral, slightly parted) and the eye bones at their rest: V12's look at the player's eye here (V10's and V11's straight ahead)."])


def sheets():
    ld = lambda p: Image.open(p).convert("RGB")
    face_sheet(ld)
    gaze_sheet(ld)
    player_sheet(ld)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for step, fn in (("face", lambda: render_v12("face")), ("eyes", lambda: render_v12("eyes")),
                     ("player", lambda: render_v12("player")), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

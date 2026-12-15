"""Green Stalker V11 - the face's renders and the V10/V11 comparison sheets, from the saved V11 file.  V10's
renders (green_stalker_v10/renders/{face,eyes,player}/V10_<view>.png) are the same cameras, lighting and
settings, so the sheets set them beside V11's as they are.

    bvenv/bin/python green_stalker_v11/src/gs11_render.py [face|eyes|player|sheets|all]
        env: SAMPLES (default 64), RES (pixels, default 1000) - as V4's to V10's renders; RESUME=1 keeps
             the renders already there (to carry on after an interruption)

Everything at rest, as the creature stands still: the jaw posed through the rig's Jaw_Neutral (its rest,
slightly parted), the eye bones at their rest (the pupils looking straight ahead).  V4's lighting
(SC.studio(mood=True), turned with each camera), as V4's to V10's renders.

face    the head close-ups (V4's close-up cameras, CLOSE): direct front, slightly off-centre front (14
        degrees round), three-quarter and side -> renders/face/V11_<view>.png
eyes    the eyes closer (V5's eye cameras, EYES): front, slightly off-centre front, three-quarter, each
        eye on its own from the front, and both from below, at a player's eye height ->
        renders/eyes/V11_<view>.png
player  the stillness test (PLAYER): the head at rest from where a player stands - 3.2 m in front of it,
        8 degrees under its eyes (the camera 1.6 m up), looking straight at the face - and 12 degrees
        round -> renders/player/V11_<view>.png
sheets  renders/GreenStalkerV11_face.png - V10 and V11 side by side, direct front, slightly off-centre
            front, three-quarter and side, under the concept's head;
        renders/GreenStalkerV11_gaze.png - the eyes closer: V10 and V11 from the front and 14 degrees
            round, V10's openings as seen (cyan) traced over V11's (red), each eye on its own, in
            three-quarter and from below, the concept's front beside them; the openings measured
            (analysis/eye_check.json, gs11_eye_check);
        renders/GreenStalkerV11_player_view.png - the stillness test: the concept's front beside V10 and
            V11 at rest from the player's place, the faces closer, and 12 degrees round
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs11_head as H                                 # (puts V3's src on the path)
import gs11_concept as K
import gs3_scene as SC
import gs3_body as B
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V11_HD = os.environ.get("GS11_OUT", os.path.join(ROOT, "model", "green_stalker_v11_highdetail.blend"))
V10_RENDERS = os.path.join(REPO, "green_stalker_v10", "renders")
OUT = os.path.join(ROOT, "renders")
CHECK = os.path.join(ROOT, "analysis", "eye_check.json")
RIG = "GreenStalkerV11_HeadRig"
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
# view: (azimuth, elevation, target, distance, width) - V10's cameras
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
CYAN, RED = (0, 220, 255), (255, 60, 60)
VNAME = {"front": "direct front", "off_front": "slightly off-centre front (14 deg)", "three_quarter": "three-quarter",
         "side": "side", "right_eye": "the creature's right eye", "left_eye": "the creature's left eye",
         "from_below": "from below (a player's eye height)", "player": "player's view, straight on",
         "player_off": "player's view, 12 deg round"}
EYE_BAND = (0.0, 0.235, 1.0, 0.75)          # the eye cameras' band across the eyes (shares of the picture)


def log(*a):
    print("[gs11_render]", *a, flush=True)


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


def render_v11(group):
    sc = scene(V11_HD)
    shoot(sc, GROUPS[group], group + "/V11_{view}.png")


def path_of(version, group, view):
    if version == "V11":
        return os.path.join(OUT, group, f"V11_{view}.png")
    return os.path.join(V10_RENDERS, group, f"V10_{view}.png")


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


def pupils_px(view, res):
    """The pupils' centres (px at res, the picture's left first) seen by `view` - V10's and V11's are the
    same (V11 carries V10's eyes over)."""
    pp = K.project(B.head_to_world(np.array(H.pupil_centres())), view, res)
    return sorted(tuple(float(c) for c in p) for p in pp)


def band(im):
    w, h = im.size
    return im.crop((int(EYE_BAND[0] * w), int(EYE_BAND[1] * h), int(EYE_BAND[2] * w), int(EYE_BAND[3] * h)))


def traced(im10, im11, view):
    """V11's eyes with the openings as seen traced: V10's dark (cyan) and V11's (red), each the dark round
    its pupil (gs11_concept.openings, luminance under 0.025) - the same camera, so the same place."""
    pp = pupils_px(view, im11.width)
    r10 = K.openings(im10, pp, K.THR["render"])
    r11 = K.openings(im11, pp, K.THR["render"])
    pan = im11.copy()
    K.draw_outlines(pan, r10, lambda p: p, CYAN, 3)
    K.draw_outlines(pan, r11, lambda p: p, RED, 3)
    return band(pan)


def face_sheet(ld):
    rows = [("", concept_heads(), 430)]
    for pair in (("front", "off_front"), ("three_quarter", "side")):
        rows.append(("", [(f"V{v} {VNAME[w]}", ld(path_of(f"V{v}", "face", w))) for w in pair for v in (10, 11)], 470))
    grid(rows, 470, "Green Stalker V11 - the face at rest beside V10's, the concept's head on top",
         os.path.join(OUT, "GreenStalkerV11_face.png"),
         ["The same cameras (V4's close-ups, and a slightly off-centre front 14 deg round), lighting (V4's) and settings (1000 px, 64 samples) for both; "
          "the jaw at rest (Jaw_Neutral), the eyes on their bones' rest.",
          "V11 changes only the visible tops of the eye openings - the skull's broken plating brought down over them, falling toward the nose: the cavities, the eyes "
          "and pupils, the mouth, the teeth, the jaw and the body are V10's (gs11_build checks they are identical; gs11_eye_check measures the skull's change)."])


def check_lines():
    """The openings as measured (gs11_eye_check), a line per view and eye."""
    if not os.path.exists(CHECK):
        return []
    c = json.load(open(CHECK)).get("visible_openings_V10_vs_V11", {})
    lines = []
    for view in ("eyes from the front", "the player's view"):
        for side, nm in (("right", "the creature's right"), ("left", "the creature's left")):
            if view not in c:
                continue
            a, b = c[view]["V10"][side], c[view]["V11"][side]
            e = b["edges_moved_from_V10_cm"]
            lines.append(f"{view}, {nm} opening, V10 -> V11:  {a['width_cm']} x {a['height_cm']} cm -> {b['width_cm']} x {b['height_cm']} cm "
                         f"(wide over tall {a['aspect']} -> {b['aspect']}), area {a['area_cm2']} -> {b['area_cm2']} cm2, dark over the pupil "
                         f"{a['dark_over_pupil_cm']} -> {b['dark_over_pupil_cm']} cm, top edge {a['top_edge_slope_deg']} -> {b['top_edge_slope_deg']} deg "
                         f"toward the nose;  edges moved in: top {e['top_down']}, outer {e['outer_in']}, inner {e['inner_out']}, bottom {e['bottom_up']} cm")
    return lines


def gaze_sheet(ld):
    e10, e11 = ld(path_of("V10", "eyes", "front")), ld(path_of("V11", "eyes", "front"))
    con = K.concept_like(EYES["front"], RES, CLOSE["front"])
    rows = [("direct front", [("V10", band(e10)), ("V11", band(e11))], (940, 485)),
            ("direct front", [("V10's openings as seen (cyan), V11's (red)", traced(e10, e11, EYES["front"])),
                              ("the concept's front, laid out as this camera sees the face", band(con))], (940, 485)),
            ("14 deg round", [("V10", band(ld(path_of("V10", "eyes", "off_front")))),
                              ("V11", band(ld(path_of("V11", "eyes", "off_front"))))], (940, 485)),
            ("", [(f"V{v} " + VNAME[w], ld(path_of(f"V{v}", "eyes", w))) for w in ("right_eye", "left_eye") for v in (10, 11)], 470),
            ("", [(f"V{v} " + VNAME[w], ld(path_of(f"V{v}", "eyes", w))) for w in ("three_quarter", "from_below") for v in (10, 11)], 470)]
    grid(rows, 470, "Green Stalker V11 - the gaze: V10's eyes and V11's, closer",
         os.path.join(OUT, "GreenStalkerV11_gaze.png"),
         ["V5's eye cameras (the same for both; 1000 px, 64 samples), the jaw at rest.  Traced: each opening's dark round its pupil (luminance under 0.025) in V10's render "
          "(cyan) and V11's (red), on V11's.",
          "The pupils, the eyes and the cavities behind the plates are V10's, unchanged; the skull's plating comes down over the top of each opening."]
         + check_lines())


def player_sheet(ld):
    con = concept().crop((152, 54, 342, 244))                  # the concept's front view: head and shoulders
    rows = [("", [("concept - front", con)] + [(f"V{v} - " + VNAME["player"], ld(path_of(f"V{v}", "player", "player"))) for v in (10, 11)], 470)]
    crop = lambda im: im.crop((int(im.width * 0.22), int(im.height * 0.13), int(im.width * 0.78), int(im.height * 0.47)))
    rows.append(("closer", [(f"V{v}", crop(ld(path_of(f"V{v}", "player", "player")))) for v in (10, 11)], (950, 577)))
    rows.append(("", [(f"V{v} - " + VNAME["player_off"], ld(path_of(f"V{v}", "player", "player_off"))) for v in (10, 11)], 470))
    grid(rows, 470, "Green Stalker V11 - the stillness test: at rest, mouth resting, eyes on the player",
         os.path.join(OUT, "GreenStalkerV11_player_view.png"),
         ["The player's view: 3.2 m in front of the head, 8 deg under its eyes (a camera 1.6 m up), looking straight at the face - V4's lighting turned with the camera.",
          "The jaw at rest (Jaw_Neutral, slightly parted) and the eye bones at their rest: the pupils look straight ahead, toward a player in front of the creature."])


def sheets():
    ld = lambda p: Image.open(p).convert("RGB")
    face_sheet(ld)
    gaze_sheet(ld)
    player_sheet(ld)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for step, fn in (("face", lambda: render_v11("face")), ("eyes", lambda: render_v11("eyes")),
                     ("player", lambda: render_v11("player")), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

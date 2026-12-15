"""Green Stalker V10 - the face's renders and the comparison sheets, from the saved V10 file (and, for the
views V9 did not render, from V9's own file with the same cameras - it is only read).

    bvenv/bin/python green_stalker_v10/src/gs10_render.py [face|eyes|player|v9|sheets|all]
        env: SAMPLES (default 64), RES (pixels, default 1000) - as V4's to V9's renders; RESUME=1 keeps
             the renders already there (to carry on after an interruption)

Everything at rest, as the creature stands still: the jaw posed through the rig's Jaw_Neutral (its rest,
slightly parted), the eye bones at their rest (the pupils looking straight ahead).  V4's lighting
(SC.studio(mood=True), turned with each camera), as V4's to V9's renders.

face    the head close-ups (V4's close-up cameras, CLOSE): direct front, slightly off-centre front (14
        degrees round), three-quarter and side -> renders/face/V10_<view>.png
eyes    the eyes closer (V5's eye cameras, EYES): front, slightly off-centre front, three-quarter, each
        eye on its own from the front, and both from below, at a player's eye height ->
        renders/eyes/V10_<view>.png
player  the stillness test (PLAYER): the head at rest from where a player stands - 3.2 m in front of it,
        8 degrees under its eyes (the camera 1.6 m up), looking straight at the face - and 12 degrees
        round -> renders/player/V10_<view>.png
v9      V9's model in the views V9 did not render (the off-centre fronts, each eye, from below, the
        player's) -> renders/v9/V9_<group>_<view>.png.  V9's own close-ups at rest and eye views
        (green_stalker_v9/renders/closeups/V9_Neutral_*.png, eyes/V9_*.png) are the same cameras,
        lighting and settings; the sheets use them
sheets  renders/GreenStalkerV10_face.png - the concept's head over V9 and V10 in the four views;
        renders/GreenStalkerV10_eyes_vs_concept.png - the close-up comparison against the concept: its
            front beside V9's and V10's eyes from the front, and its head detail - the head about 14
            degrees round (gs10_head.TURN) - beside them from 14 degrees round, laid on by the pupils;
            V9's and V10's close-ups with the openings' dark traced (red) over the concept's (cyan), from
            the front over its front's and from 14 degrees round over its head detail's; each eye on its
            own and in three-quarter; the openings and the pupils measured (gs10_concept.measure);
        renders/GreenStalkerV10_player_view.png - the stillness test: the concept's front beside V9 and
            V10 at rest from the player's place, the faces closer, and the eyes from below
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs10_head as H                                 # (puts V3's src on the path)
import gs10_concept as K
import gs3_scene as SC
import gs3_body as B
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V10_HD = os.environ.get("GS10_OUT", os.path.join(ROOT, "model", "green_stalker_v10_highdetail.blend"))
V9_HD = os.path.join(REPO, "green_stalker_v9", "model", "green_stalker_v9_highdetail.blend")
V9_RENDERS = os.path.join(REPO, "green_stalker_v9", "renders")
OUT = os.path.join(ROOT, "renders")
RIGS = {V10_HD: "GreenStalkerV10_HeadRig", V9_HD: "GreenStalkerV9_HeadRig"}
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
# view: (azimuth, elevation, target, distance, width)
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
PLAYER = {  # V10: a player's view of the head, standing in front of it
    "player": (0, -8, (0.0, -0.45, 2.02), 3.2, 0.80),
    "player_off": (12, -8, (0.0, -0.45, 2.02), 3.2, 0.80),
}
V9_OWN = {("face", "front"): "closeups/V9_Neutral_front.png", ("face", "three_quarter"): "closeups/V9_Neutral_three_quarter.png",
          ("face", "side"): "closeups/V9_Neutral_side.png", ("eyes", "front"): "eyes/V9_front.png",
          ("eyes", "three_quarter"): "eyes/V9_three_quarter.png"}
GROUPS = {"face": CLOSE, "eyes": EYES, "player": PLAYER}
BG = (11, 12, 13)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CYAN, RED, YELLOW = (0, 220, 255), (255, 60, 60), (255, 210, 0)
VNAME = {"front": "direct front", "off_front": "slightly off-centre front (14 deg)", "three_quarter": "three-quarter",
         "side": "side", "right_eye": "the creature's right eye", "left_eye": "the creature's left eye",
         "from_below": "from below (a player's eye height)", "player": "player's view, straight on",
         "player_off": "player's view, 12 deg round"}


def log(*a):
    print("[gs10_render]", *a, flush=True)


def scene(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    SC.studio(sc, mood=True)
    SC.setup_cycles(sc, samples=SAMPLES)
    ao = bpy.data.objects[RIGS[path]]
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


def render_v10(group):
    sc = scene(V10_HD)
    shoot(sc, GROUPS[group], group + "/V10_{view}.png")


def render_v9():
    sc = scene(V9_HD)
    for group, views in GROUPS.items():
        todo = {k: v for k, v in views.items() if (group, k) not in V9_OWN}
        shoot(sc, todo, "v9/V9_" + group + "_{view}.png")


def path_of(version, group, view):
    if version == "V10":
        return os.path.join(OUT, group, f"V10_{view}.png")
    if (group, view) in V9_OWN:
        return os.path.join(V9_RENDERS, V9_OWN[(group, view)])
    return os.path.join(OUT, "v9", f"V9_{group}_{view}.png")


# ----------------------------------------------------------------------------- sheets

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def concept():
    return Image.open(K.SHEET).convert("RGB")


def concept_heads():
    """The concept's head: the head-detail panel and the head in the front, three-quarter and side views."""
    ref = concept()
    return [("concept - head detail", ref.crop(K.HD_CROP)),                # (the panel, crown included)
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


def pupils_px(path, res, view=None):
    """The pupils' centres (px at res, the picture's left first) of the model in `path` seen by `view`
    (default: the front close-up, CLOSE['front'])."""
    at = None if path == V10_HD else H.EYE_V9_AT
    pp = K.project(B.head_to_world(np.array(H.pupil_centres(at))), view or CLOSE["front"], res)
    return sorted(tuple(float(c) for c in p) for p in pp)


def traced(im, pupils, frame=None, against="concept_front", hw=900):
    """The eyes of a close-up on gs10_concept's frame (hw px to the head's width; frame: the render's, by
    default the front close-up's), the openings' dark outlined - the render's red, the concept's (its
    front, or its head detail) cyan - and measured."""
    nums, regs, cregs, hregs, fr = K.measure(im, pupils, res_frame=frame)
    pan, f = K.to_panel(im, fr, hw=hw, above=-0.30, below=0.72, half=0.42)
    on = K.concept_on(fr)
    K.draw_outlines(pan, hregs if against == "head_detail" else cregs, lambda p: f(on(p)), CYAN, 2)
    K.draw_outlines(pan, regs, f, RED, 2)
    return pan, nums


def face_sheet(ld):
    heads = concept_heads()
    heads[0] = ("concept - head detail (about 14 deg round)", heads[0][1])
    rows = [("", heads, 430)]
    for pair in (("front", "off_front"), ("three_quarter", "side")):
        rows.append(("", [(f"V{v} {VNAME[w]}", ld(path_of(f"V{v}", "face", w))) for w in pair for v in (9, 10)], 470))
    grid(rows, 470, "Green Stalker V10 - the face at rest beside V9's, the concept's head on top",
         os.path.join(OUT, "GreenStalkerV10_face.png"),
         ["The same cameras (V4's close-ups, and a slightly off-centre front 14 deg round), lighting (V4's) and settings (1000 px, 64 samples) for both; "
          "the jaw at rest (Jaw_Neutral), the eyes on their bones' rest.",
          "V10 changes the eye openings, the plates over them, the darkness round them and the pupils' places only: the mouth, the teeth, the jaw and the body "
          "are V9's objects (gs10_build checks they are identical), and away from the eyes the rebuilt skull is V9's (gs10_eye_check)."])


def eyes_sheet(ld):
    pp10 = pupils_px(V10_HD, RES, EYES["off_front"])
    rows = [("front", [("concept front", K.concept_like(EYES["front"], RES, CLOSE["front"])),
                       ("V9", ld(path_of("V9", "eyes", "front"))), ("V10", ld(path_of("V10", "eyes", "front")))], 470),
            ("14 deg round", [("concept head detail (laid on by the pupils)", K.concept_on_frame(K.pupil_frame(pp10), RES)),
                              ("V9", ld(path_of("V9", "eyes", "off_front"))), ("V10", ld(path_of("V10", "eyes", "off_front")))], 470)]
    nums = {"front": {}, "turned": {}}
    for key, view, against, label in (("front", "front", "concept_front", "the concept front's"),
                                      ("turned", "off_front", "head_detail", "the head detail's")):
        cells = []
        for v, path in (("V9", V9_HD), ("V10", V10_HD)):
            im = ld(path_of(v, "face", view))
            pp = pupils_px(path, im.width, CLOSE[view])
            pan, nums[key][v] = traced(im, pp, None if key == "front" else K.pupil_frame(pp), against)
            cells.append((f"{v}: its dark red, {label} cyan", pan))
        rows.append(("traced, " + ("front" if key == "front" else "14 deg round"), cells, (950, 475)))
    for v in ("V10", "V9"):
        rows.append((v, [(VNAME[w], ld(path_of(v, "eyes", w))) for w in ("right_eye", "left_eye", "three_quarter", "from_below")], 470))
    lines = []
    for side, nm in (("right", "the creature's right"), ("left", "the creature's left")):
        for v in ("V9", "V10"):
            f, t = nums["front"][v][side], nums["turned"][v][side]
            a, b = f["against_concept_front"], t["against_concept_head_detail"]
            lines.append(f"{nm} opening, {v}: from the front, overlap with the concept front's dark {a['overlap']:.2f} (intersection over union), "
                         f"solidity {f['render']['solidity']:.2f}, pupil {f['pupil']['down']:.2f} of the way down its dark and {f['pupil']['toward_bridge']:.2f} in toward the bridge;")
            lines.append(f"      14 deg round, overlap with the head detail's dark {b['overlap']:.2f}, middles {b['middles_apart']:.3f} head widths apart, "
                         f"area x{b['area_ratio']:.2f}, solidity {t['render']['solidity']:.2f}, pupil {t['pupil']['down']:.2f} down and {t['pupil']['toward_bridge']:.2f} in")
        cf, cfp = nums["front"]["V10"][side]["concept_front"], nums["front"]["V10"][side]["concept_front_pupil"]
        hd, hdp = nums["turned"]["V10"][side]["concept_head_detail"], nums["turned"]["V10"][side]["concept_head_detail_pupil"]
        lines.append(f"{nm} opening, concept: front - solidity {cf['solidity']:.2f}, pupil {cfp['down']:.2f} down and {cfp['toward_bridge']:.2f} in; "
                     f"head detail - solidity {hd['solidity']:.2f}, pupil {hdp['down']:.2f} down and {hdp['toward_bridge']:.2f} in")
    grid(rows, 470, "Green Stalker V10 - the eyes against the concept (the visual authority) and V9",
         os.path.join(OUT, "GreenStalkerV10_eyes_vs_concept.png"),
         ["The concept's head detail shows the head about 14 deg round, so it is set beside the renders from 14 deg round (laid on them by the pupils);",
          "its front is set beside the front views (laid out as V5's eye camera sees the face - the same scale and place).",
          "Traced: the close-ups (V4's cameras) on gs10_concept's frame (the head's width at the eyes, its middle, the top of its crown; 14 deg round, by the pupils);",
          "each opening's dark (luminance under 0.025; the concept front's under 0.045, its head detail's under 0.06) traced round its pupil."]
         + lines)


def player_sheet(ld):
    con = concept().crop((152, 54, 342, 244))                  # the concept's front view: head and shoulders
    rows = [("", [("concept - front", con)] + [(f"V{v} - " + VNAME["player"], ld(path_of(f"V{v}", "player", "player"))) for v in (9, 10)], 470)]
    crop = lambda im: im.crop((int(im.width * 0.22), int(im.height * 0.13), int(im.width * 0.78), int(im.height * 0.47)))
    rows.append(("closer", [(f"V{v}", crop(ld(path_of(f"V{v}", "player", "player")))) for v in (9, 10)], (950, 577)))
    rows.append(("", [(f"V{v} - " + VNAME["player_off"], ld(path_of(f"V{v}", "player", "player_off"))) for v in (9, 10)]
                 + [(f"V{v} - the eyes " + VNAME["from_below"], ld(path_of(f"V{v}", "eyes", "from_below"))) for v in (9, 10)], 470))
    grid(rows, 470, "Green Stalker V10 - the stillness test: at rest, mouth resting, eyes on the player",
         os.path.join(OUT, "GreenStalkerV10_player_view.png"),
         ["The player's view: 3.2 m in front of the head, 8 deg under its eyes (a camera 1.6 m up), looking straight at the face - V4's lighting turned with the camera.",
          "The jaw at rest (Jaw_Neutral, slightly parted) and the eye bones at their rest: the pupils look straight ahead, 6 deg down, toward a player in front of the creature."])


def sheets():
    ld = lambda p: Image.open(p).convert("RGB")
    face_sheet(ld)
    eyes_sheet(ld)
    player_sheet(ld)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for step, fn in (("face", lambda: render_v10("face")), ("eyes", lambda: render_v10("eyes")),
                     ("player", lambda: render_v10("player")), ("v9", render_v9), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

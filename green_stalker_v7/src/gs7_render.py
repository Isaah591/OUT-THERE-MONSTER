"""Green Stalker V7 - head close-ups and the comparison sheets, rendered from the saved V7 file: the
concept-front beside V7's front first, then V6 beside V7.

    bvenv/bin/python green_stalker_v7/src/gs7_render.py [closeups|eyes|sheets|all] [positions]
        env: SAMPLES (default 64), RES (close-up size in pixels, default 1000) - as V4's to V6's renders
        positions: for closeups, a comma list (default: Neutral,PartlyOpen,FullyOpen)

closeups  front, three-quarter and side close-ups of the head in each jaw position, the jaw posed
          through the rig's own actions (Jaw_Neutral, Jaw_PartlyOpen, Jaw_FullyOpen), from V4's
          close-up cameras with V4's lighting (gs4_render.CLOSE, SC.studio(mood=True)), as V5's and
          V6's were -> renders/closeups/V7_<position>_<view>.png
eyes      tighter front and three-quarter views of the eyes, from V5's eye cameras, same lighting
          -> renders/eyes/V7_<view>.png
sheets    renders/GreenStalkerV7_concept_front.png - the concept-front beside V7's front close-up at
              the same head width (gs7_concept's frame), jaw fully open as the concept's is and jaw
              neutral; each with the concept's eye openings traced over V7's (concept cyan, V7 red) and
              V6's front for reference; then the eyes closer, the concept-front laid out as the eye
              camera would see it.  Under it, how far V7's openings overlap the concept's (also written
              to analysis/concept_front_openings.json).
          renders/GreenStalkerV7_vs_V6.png (the concept's head on top; front, three-quarter and side,
              V6 beside V7, jaw neutral), renders/GreenStalkerV7_eyes_vs_V6.png (the eye views, V6
              beside V7, with the concept's eyes), renders/GreenStalkerV7_head_closeups.png (the
              concept's head on top, then a row per jaw position).  V6's close-ups and eye views are
              V6's own renders (green_stalker_v6/renders), made with the same cameras, lighting and
              settings.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs7_head as H                                 # (puts V3's src on the path)
import gs7_concept as K
import gs3_scene as SC
import gs3_body as B
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V7_HD = os.environ.get("GS7_OUT", os.path.join(ROOT, "model", "green_stalker_v7_highdetail.blend"))
V6_CLOSE = os.path.join(REPO, "green_stalker_v6", "renders", "closeups")
V6_EYES = os.path.join(REPO, "green_stalker_v6", "renders", "eyes")
OUT = os.path.join(ROOT, "renders")
ANALYSIS = os.path.join(ROOT, "analysis")
RIGS = {V7_HD: "GreenStalkerV7_HeadRig"}
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
POSITIONS = ("Neutral", "PartlyOpen", "FullyOpen")
CLOSE = {   # view: (azimuth, elevation, target, distance, width) - V4's close-up cameras (gs4_render.CLOSE)
    "front": (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72),
    "three_quarter": (35, 3, (0.0, -0.38, 2.04), 6.0, 0.76),
    "side": (90, 2, (0.0, -0.32, 2.04), 6.0, 0.82),
}
EYES = {    # the same directions, closer: the sockets fill the frame (V5's eye cameras)
    "front": (0, 2, (0.0, -0.46, 2.11), 6.0, 0.34),
    "three_quarter": (35, 3, (0.02, -0.44, 2.11), 6.0, 0.36),
}
BG = (11, 12, 13)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def log(*a):
    print("[gs7_render]", *a, flush=True)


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
    sc = scene(V7_HD)
    for pos in positions:
        jaw(V7_HD, pos)
        shoot(sc, CLOSE, "closeups/V7_" + pos + "_{view}.png", RES)


def eyes():
    sc = scene(V7_HD)
    jaw(V7_HD, "Neutral")
    shoot(sc, EYES, "eyes/V7_{view}.png", RES)


def pupils_px(view, res):
    """V7's pupils (their middles) in px of a camera (the pupils follow the head, not the jaw)."""
    import numpy as np
    return K.project(B.head_to_world(np.array(H.pupil_centres())), view, res).tolist()


# ----------------------------------------------------------------------------- sheets

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def concept():
    return Image.open(K.SHEET).convert("RGB")


def concept_heads():
    """The concept's head: the head-detail panel and the head in the front, three-quarter and side views."""
    ref = concept()
    return [("concept - head detail", ref.crop((6, 556, 430, 984))),      # (the panel, crown included)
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


def concept_front_sheet(ld):
    """The concept-front beside V7's front (gs7_concept): jaw fully open and neutral, the openings traced
    over each other, V6's front for reference; then the eyes closer."""
    con = K.concept_front()
    cregs = K.openings(con, K.CONCEPT_PUPILS, K.THR["concept"])
    cpan, _ = K.to_panel(con, K.FRAMES["concept"])
    rows, found = [], {}
    for pos, label in (("FullyOpen", "jaw fully open"), ("Neutral", "jaw neutral")):
        v7 = ld(os.path.join(OUT, "closeups", f"V7_{pos}_front.png"))
        v6 = ld(os.path.join(V6_CLOSE, f"V6_{pos}_front.png"))
        s7 = v7.width / 1000.0
        fr7 = tuple(v * s7 for v in K.FRAMES["front"])
        m, regs, _, _ = K.measure(v7, pupils_px(CLOSE["front"], v7.width))
        found[pos] = m
        p7, f7 = K.to_panel(v7, fr7)
        q = p7.copy()
        on7 = K.concept_on(fr7)
        K.draw_outlines(q, cregs, lambda pt: f7(on7(pt)), (0, 220, 255), 2)
        K.draw_outlines(q, regs, f7, (255, 60, 60), 2)
        s6 = v6.width / 1000.0
        p6, _ = K.to_panel(v6, tuple(v * s6 for v in K.FRAMES["front"]))
        rows.append((label, [("concept - front", cpan), ("V7", p7), ("openings: concept cyan, V7 red", q), ("V6", p6)],
                     (cpan.width, cpan.height)))
    e7 = ld(os.path.join(OUT, "eyes", "V7_front.png"))
    e6 = ld(os.path.join(V6_EYES, "V6_front.png")).resize((e7.width, e7.height), Image.LANCZOS)
    ce = K.concept_like(EYES["front"], e7.width, CLOSE["front"])
    rows.append(("the eyes, closer", [("concept - front, upscaled 6x, as the front eye camera sees it", ce),
                                      ("V7, jaw neutral", e7), ("V6", e6)], 600))
    o = found["FullyOpen"]
    line = "; ".join("creature's %s: overlap %.2f, middles %.3f apart, area x %.2f" % (
        side, o[side]["against_concept"]["overlap"], o[side]["against_concept"]["middles_apart"],
        o[side]["against_concept"]["area_ratio"]) for side in ("right", "left") if o[side]["against_concept"])
    grid(rows, 600, "Green Stalker V7 - the face against the concept-front (the definitive target)",
         os.path.join(OUT, "GreenStalkerV7_concept_front.png"),
         ["Same head width, middle and crown (gs7_concept.FRAMES); V4's close-up front camera and lighting, as V5's and V6's.  "
          "The openings: the dark round each pupil (concept: luminance < 0.045, its blacks are lifted; renders: < 0.025).",
          "V7's eye openings against the concept's (jaw fully open; head widths): " + line + "."])
    os.makedirs(ANALYSIS, exist_ok=True)
    path = os.path.join(ANALYSIS, "concept_front_openings.json")
    json.dump(found, open(path, "w"), indent=1)
    log("wrote", os.path.relpath(path, ROOT))


def sheets():
    ld = lambda p: Image.open(p).convert("RGB")
    concept_front_sheet(ld)
    views = ("front", "three_quarter", "side")
    vname = {"front": "front", "three_quarter": "three-quarter", "side": "side"}
    pname = {"Neutral": "neutral", "PartlyOpen": "partly open", "FullyOpen": "fully open"}
    # V6 beside V7, a row per view
    rows = [("", concept_heads(), 300)]
    for v in views:
        rows.append((vname[v], [("V6", ld(os.path.join(V6_CLOSE, f"V6_Neutral_{v}.png"))),
                                ("V7", ld(os.path.join(OUT, "closeups", f"V7_Neutral_{v}.png")))], 640))
    grid(rows, 640, "Green Stalker - V6 (left) and V7 (right): the concept-front's eye openings and face",
         os.path.join(OUT, "GreenStalkerV7_vs_V6.png"),
         "Same cameras, lighting and render settings (V4's close-up cameras, as V5's and V6's); jaw neutral.  Everything but the skull, eyeballs and pupils is V6's, unchanged.")
    ref = concept()
    ceyes = ref.crop((95, 585, 335, 725))                 # the concept's head-detail panel: the eyes
    rows = [("", [("concept - front, the eyes, as the front eye camera sees it", K.concept_like(EYES["front"], 640, CLOSE["front"])),
                  ("concept - head detail, the eyes", ceyes)], (640, 380))]
    for v in ("front", "three_quarter"):
        rows.append((vname[v], [("V6", ld(os.path.join(V6_EYES, f"V6_{v}.png"))),
                                ("V7", ld(os.path.join(OUT, "eyes", f"V7_{v}.png")))], 640))
    grid(rows, 640, "Green Stalker - the eyes, V6 (left) and V7 (right), closer",
         os.path.join(OUT, "GreenStalkerV7_eyes_vs_V6.png"),
         "Same lighting as the close-ups; the cameras are the close-ups' front and three-quarter directions, closer in.")
    need = [os.path.join(OUT, "closeups", f"V7_{pos}_{v}.png") for pos in POSITIONS for v in views]
    if not all(os.path.exists(p) for p in need):
        log("head close-ups sheet skipped: not every jaw position is rendered yet")
        return
    rows = [("", concept_heads())]
    for pos in POSITIONS:
        rows.append((pname[pos], [(vname[v], ld(os.path.join(OUT, "closeups", f"V7_{pos}_{v}.png"))) for v in views]))
    grid(rows, 420, "Green Stalker V7 - head close-ups, three jaw positions (Blender high-detail model)",
         os.path.join(OUT, "GreenStalkerV7_head_closeups.png"),
         "Jaw posed through the rig's actions Jaw_Neutral (0 deg), Jaw_PartlyOpen (18 deg), Jaw_FullyOpen (40 deg) - V4's jaw, unchanged.")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    pos = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else POSITIONS
    for step, fn in (("closeups", lambda: closeups(pos)), ("eyes", eyes), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

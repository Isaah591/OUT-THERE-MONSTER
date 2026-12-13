"""Green Stalker V8 - mouth and head close-ups and the comparison sheets, rendered from the saved V8 file
(and, for the V7 comparison, V7's own file with the same cameras - it is only read).

    bvenv/bin/python green_stalker_v8/src/gs8_render.py [closeups|mouth|v7mouth|eyes|sheets|all] [positions]
        env: SAMPLES (default 64), RES (close-up size in pixels, default 1000) - as V4's to V7's renders
        positions: for closeups and mouth, a comma list (default: Neutral,PartlyOpen,FullyOpen)

closeups  front, three-quarter and side close-ups of the head in each jaw position, the jaw posed
          through the rig's own actions (Jaw_Neutral, Jaw_PartlyOpen, Jaw_FullyOpen), from V4's
          close-up cameras with V4's lighting (CLOSE, SC.studio(mood=True)), as V5's to V7's were
          -> renders/closeups/V8_<position>_<view>.png
mouth     the mouth closer: front, three-quarter and side (MOUTH), same lighting, in each jaw position
          -> renders/mouth/V8_<position>_<view>.png
v7mouth   the same mouth views of V7's model, from V7's file -> renders/mouth/V7_<position>_<view>.png
eyes      V5's eye cameras, as V7's eye views (renders/eyes/V8_<view>.png): the eyes are V7's
sheets    renders/GreenStalkerV8_mouth_vs_concept.png - the concept's head (front, head detail,
              three-quarter, side) over V8's mouth: front in the three jaw positions, three-quarter and
              side; the concept-front beside V8's front close-ups at the same head width, the mouth's
              dark traced (V8 red; the concept's cyan over V8's open positions), each jaw position
              (gs8_mouth_check)
          renders/GreenStalkerV8_vs_V7.png - the mouth views, V7 beside V8, jaw neutral and fully open
          renders/GreenStalkerV8_head_closeups.png - the concept's head on top, then a row per jaw position
          renders/GreenStalkerV8_eyes_vs_V7.png - the eye views, V7 beside V8 (unchanged)
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs8_head as H                                 # (puts V3's src on the path)
import gs8_concept as K
import gs3_scene as SC
import gs3_body as B
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V8_HD = os.environ.get("GS8_OUT", os.path.join(ROOT, "model", "green_stalker_v8_highdetail.blend"))
V7_HD = os.path.join(REPO, "green_stalker_v7", "model", "green_stalker_v7_highdetail.blend")
V7_CLOSE = os.path.join(REPO, "green_stalker_v7", "renders", "closeups")
V7_EYES = os.path.join(REPO, "green_stalker_v7", "renders", "eyes")
OUT = os.path.join(ROOT, "renders")
ANALYSIS = os.path.join(ROOT, "analysis")
RIGS = {V8_HD: "GreenStalkerV8_HeadRig", V7_HD: "GreenStalkerV7_HeadRig"}
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RES = int(os.environ.get("RES", "1000"))
POSITIONS = ("Neutral", "PartlyOpen", "FullyOpen")
CLOSE = {   # view: (azimuth, elevation, target, distance, width) - V4's close-up cameras (gs4_render.CLOSE)
    "front": (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72),
    "three_quarter": (35, 3, (0.0, -0.38, 2.04), 6.0, 0.76),
    "side": (90, 2, (0.0, -0.32, 2.04), 6.0, 0.82),
}
MOUTH = {   # the mouth closer: front, three-quarter and side (V8)
    "front": (0, 2, (0.0, -0.50, 1.99), 6.0, 0.40),
    "three_quarter": (35, 3, (0.0, -0.46, 2.00), 6.0, 0.50),
    "side": (90, 2, (0.0, -0.40, 1.99), 6.0, 0.52),
}
EYES = {    # the same directions, closer: the sockets fill the frame (V5's eye cameras)
    "front": (0, 2, (0.0, -0.46, 2.11), 6.0, 0.34),
    "three_quarter": (35, 3, (0.02, -0.44, 2.11), 6.0, 0.36),
}
BG = (11, 12, 13)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def log(*a):
    print("[gs8_render]", *a, flush=True)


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
    sc = scene(V8_HD)
    for pos in positions:
        jaw(V8_HD, pos)
        shoot(sc, CLOSE, "closeups/V8_" + pos + "_{view}.png", RES)


def mouth(positions=POSITIONS, path=V8_HD, tag="V8"):
    sc = scene(path)
    for pos in positions:
        jaw(path, pos)
        shoot(sc, MOUTH, "mouth/" + tag + "_" + pos + "_{view}.png", RES)


def eyes():
    sc = scene(V8_HD)
    jaw(V8_HD, "Neutral")
    shoot(sc, EYES, "eyes/V8_{view}.png", RES)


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


CYAN, RED = (0, 220, 255), (255, 60, 60)


def traced(im, frame, reg, ref=None, col=RED):
    """The front on gs8_concept's panel with its mouth's dark outlined (red: V8's), and the concept's
    (ref, cyan) laid over it at the same head width."""
    pan, f = K.to_panel(im, frame, below=1.55)
    if ref is not None:
        on = K.concept_on(frame)
        K.draw_outlines(pan, [ref], lambda pt: f(on(pt)), CYAN, 2)
    K.draw_outlines(pan, [reg], f, col, 2)
    return pan


def mouth_sheet(ld):
    import gs8_mouth_check as MC
    pname = {"Neutral": "neutral (at rest)", "PartlyOpen": "partly open", "FullyOpen": "fully open"}
    con = K.concept_front()
    creg = MC.mouth_dark(con, K.FRAMES["concept"], K.THR["concept"])
    cpan, _ = K.to_panel(con, K.FRAMES["concept"], below=1.55)
    rows = [("", concept_heads(), 420)]
    rows.append(("front", [(pname[p], ld(os.path.join(OUT, "mouth", f"V8_{p}_front.png"))) for p in POSITIONS], 560))
    rows.append(("", [(f"three-quarter, {pname[p]}", ld(os.path.join(OUT, "mouth", f"V8_{p}_three_quarter.png"))) for p in ("Neutral", "FullyOpen")]
                 + [(f"side, {pname[p]}", ld(os.path.join(OUT, "mouth", f"V8_{p}_side.png"))) for p in ("Neutral", "FullyOpen")], 420))
    cells, lines = [("concept - front: its mouth's dark, cyan", traced(con, K.FRAMES["concept"], creg, col=CYAN))], []
    d = MC.describe_mouth(creg, K.FRAMES["concept"])
    lines.append("concept (open): %.1f x %.1f cm (w x h), h/w %.2f, dark %.0f%% of its outline" % (
        d["width_cm"], d["height_cm"], d["height_over_width"], 100 * d["dark_share_of_outline"]))
    for p in POSITIONS:
        im = ld(os.path.join(OUT, "closeups", f"V8_{p}_front.png"))
        fr = tuple(v * im.width / 1000.0 for v in K.FRAMES["front"])
        reg = MC.mouth_dark(im, fr, K.THR["render"])
        cells.append((f"V8 {pname[p].split(' (')[0]}: red" + (", concept cyan" if p != "Neutral" else ""),
                      traced(im, fr, reg, creg if p != "Neutral" else None)))
        d = MC.describe_mouth(reg, fr)
        if d:
            cm = MC.on_frame(creg, fr, reg.shape, K.FRAMES["concept"])
            over = float((K.lum(im) < K.THR["render"])[cm].mean())
            lines.append("V8 %s: %.1f x %.1f cm (its largest piece), h/w %.2f, dark %.0f%% of its outline; dark over %.0f%% of the concept's mouth" % (
                pname[p], d["width_cm"], d["height_cm"], d["height_over_width"], 100 * d["dark_share_of_outline"], 100 * over))
    rows.append(("", cells, (int(cpan.width * 0.72), int(cpan.height * 0.72))))
    grid(rows, 560, "Green Stalker V8 - the mouth and the lower jaw against the concept (the visual authority)",
         os.path.join(OUT, "GreenStalkerV8_mouth_vs_concept.png"),
         ["V8's jaw at rest hangs %.0f deg open (the Jaw bone's rest); partly / fully open are the rig's actions, "
          "%.0f / %.0f deg further (V7's).  Lighting: V4's (SC.studio(mood=True)); the mouth cameras are V8's (gs8_render.MOUTH)."
          % (H.REST_OPEN, H.JAW_POSES["PartlyOpen"], H.JAW_POSES["FullyOpen"]),
          "Bottom row: the concept-front and V8's front close-ups at the same head width (gs8_concept's frame), the mouth's dark traced (V8 red, the concept's cyan).",
          "The mouth's dark, measured so (gs8_mouth_check; the teeth crossing V8's mouth split its dark, and the largest piece is measured):"]
         + ["    " + ln for ln in lines])


def sheets():
    ld = lambda p: Image.open(p).convert("RGB")
    mouth_sheet(ld)
    views = ("front", "three_quarter", "side")
    vname = {"front": "front", "three_quarter": "three-quarter", "side": "side"}
    pname = {"Neutral": "neutral", "PartlyOpen": "partly open", "FullyOpen": "fully open"}
    rows = [("", concept_heads(), 300)]
    for pos in ("Neutral", "FullyOpen"):
        for v in views:
            rows.append((f"{vname[v]}, {pname[pos]}", [("V7", ld(os.path.join(OUT, "mouth", f"V7_{pos}_{v}.png"))),
                                                       ("V8", ld(os.path.join(OUT, "mouth", f"V8_{pos}_{v}.png")))], 520))
    grid(rows, 520, "Green Stalker - V7 (left) and V8 (right): the mouth and the lower jaw",
         os.path.join(OUT, "GreenStalkerV8_vs_V7.png"),
         ["Same cameras, lighting and render settings.  V8's neutral is its jaw's rest, %.0f deg open; V7's was closed.  "
          "Fully open: the rig's action, 40 deg from the rest (V8: %.0f deg from closed)." % (H.REST_OPEN, H.REST_OPEN + 40.0),
          "Everything but the skull's upper jaw and the mouth's pieces is V7's, unchanged (the eyes, the forehead, the body)."])
    rows = [("", [("concept - head detail, the eyes", concept().crop((95, 585, 335, 725)))], (640, 380))]
    for v in ("front", "three_quarter"):
        rows.append((vname[v], [("V7", ld(os.path.join(V7_EYES, f"V7_{v}.png"))),
                                ("V8", ld(os.path.join(OUT, "eyes", f"V8_{v}.png")))], 640))
    grid(rows, 640, "Green Stalker - the eyes, V7 (left) and V8 (right): unchanged",
         os.path.join(OUT, "GreenStalkerV8_eyes_vs_V7.png"),
         "V5's eye cameras and V4's lighting, as V7's eye views.  The eyeballs, pupils and eye bones are V7's objects; the skull round them is V7's code.")
    need = [os.path.join(OUT, "closeups", f"V8_{pos}_{v}.png") for pos in POSITIONS for v in views]
    if not all(os.path.exists(p) for p in need):
        log("head close-ups sheet skipped: not every jaw position is rendered yet")
        return
    rows = [("", concept_heads())]
    for pos in POSITIONS:
        rows.append((pname[pos], [(vname[v], ld(os.path.join(OUT, "closeups", f"V8_{pos}_{v}.png"))) for v in views]))
    grid(rows, 420, "Green Stalker V8 - head close-ups, three jaw positions (Blender high-detail model)",
         os.path.join(OUT, "GreenStalkerV8_head_closeups.png"),
         "Jaw posed through the rig's actions Jaw_Neutral (the rest: %.0f deg open), Jaw_PartlyOpen (+18 deg), Jaw_FullyOpen (+40 deg) - V4's rig and actions, unchanged." % H.REST_OPEN)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    pos = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else POSITIONS
    for step, fn in (("closeups", lambda: closeups(pos)), ("mouth", lambda: mouth(pos)),
                     ("v7mouth", lambda: mouth(pos, V7_HD, "V7")), ("eyes", eyes), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

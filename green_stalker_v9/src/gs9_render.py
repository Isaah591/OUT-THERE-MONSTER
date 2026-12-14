"""Green Stalker V9 - mouth and head close-ups and the comparison sheets, rendered from the saved V9 file
(and, for the comparison, V7's own file with the same cameras - it is only read).

    bvenv/bin/python green_stalker_v9/src/gs9_render.py [closeups|mouth|v7mouth|eyes|sheets|all] [positions]
        env: SAMPLES (default 64), RES (close-up size in pixels, default 1000) - as V4's to V8's renders
        positions: a comma list (default: Neutral,PartlyOpen,FullyOpen; for v7mouth, PartlyOpen)

closeups  front, three-quarter and side close-ups of the head in each jaw position, the jaw posed
          through the rig's own actions (Jaw_Neutral, Jaw_PartlyOpen, Jaw_FullyOpen), from V4's
          close-up cameras with V4's lighting (CLOSE, SC.studio(mood=True)), as V5's to V8's were
          -> renders/closeups/V9_<position>_<view>.png
mouth     the mouth closer (V8's MOUTH cameras): front, three-quarter and side, same lighting, in each
          jaw position -> renders/mouth/V9_<position>_<view>.png
v7mouth   the same mouth views of V7's model, from V7's file, partly open ->
          renders/mouth/V7_PartlyOpen_<view>.png.  V8 rendered V7's at rest and fully open, and its
          own in all three positions, with the same cameras, lighting and settings
          (green_stalker_v8/renders/mouth: V7_*, V8_*); the sheets use those
eyes      V5's eye cameras, as V7's and V8's eye views (renders/eyes/V9_<view>.png): the eyes are V7's
sheets    renders/GreenStalkerV9_V7_V8_V9_<view>.png (front, three_quarter, side) - V7, V8 and V9 side by
              side in each jaw position, the concept's head in the same view on top;
          renders/GreenStalkerV9_V7_V8_V9.png - all of them on one sheet, smaller;
          renders/GreenStalkerV9_mouth_vs_concept.png - the concept's head (front, head detail,
              three-quarter, side) over V9's mouth: front in the three jaw positions, three-quarter and
              side; the concept-front beside V9's front close-ups at the same head width, the mouth's
              dark traced (V9 red; the concept's cyan over V9's open positions), each jaw position
              (gs9_mouth_check)
          renders/GreenStalkerV9_head_closeups.png - the concept's head on top, then a row per jaw position
          renders/GreenStalkerV9_eyes_vs_V7.png - the eye views, V7 beside V9 (unchanged)
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs9_head as H                                 # (puts V3's src on the path)
import gs9_concept as K
import gs3_scene as SC
import gs3_body as B
import bpy
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V9_HD = os.environ.get("GS9_OUT", os.path.join(ROOT, "model", "green_stalker_v9_highdetail.blend"))
V7_HD = os.path.join(REPO, "green_stalker_v7", "model", "green_stalker_v7_highdetail.blend")
V7_CLOSE = os.path.join(REPO, "green_stalker_v7", "renders", "closeups")
V7_EYES = os.path.join(REPO, "green_stalker_v7", "renders", "eyes")
V8_MOUTH = os.path.join(REPO, "green_stalker_v8", "renders", "mouth")      # V8's mouth views, and V7's at rest and fully open
OUT = os.path.join(ROOT, "renders")
ANALYSIS = os.path.join(ROOT, "analysis")
RIGS = {V9_HD: "GreenStalkerV9_HeadRig", V7_HD: "GreenStalkerV7_HeadRig"}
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
    print("[gs9_render]", *a, flush=True)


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
    sc = scene(V9_HD)
    for pos in positions:
        jaw(V9_HD, pos)
        shoot(sc, CLOSE, "closeups/V9_" + pos + "_{view}.png", RES)


def mouth(positions=POSITIONS, path=V9_HD, tag="V9"):
    sc = scene(path)
    for pos in positions:
        jaw(path, pos)
        shoot(sc, MOUTH, "mouth/" + tag + "_" + pos + "_{view}.png", RES)


def eyes():
    sc = scene(V9_HD)
    jaw(V9_HD, "Neutral")
    shoot(sc, EYES, "eyes/V9_{view}.png", RES)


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
PNAME = {"Neutral": "neutral (at rest)", "PartlyOpen": "partly open", "FullyOpen": "fully open"}
VNAME = {"front": "front", "three_quarter": "three-quarter", "side": "side"}
REST = {"V7": 0.0, "V8": 12.0}                  # each version's jaw at rest, degrees from closed (V9: gs9_head.REST_OPEN)


def traced(im, frame, reg, ref=None, col=RED):
    """The front on gs9_concept's panel with its mouth's dark outlined (red: V9's), and the concept's
    (ref, cyan) laid over it at the same head width."""
    pan, f = K.to_panel(im, frame, below=1.55)
    if ref is not None:
        on = K.concept_on(frame)
        K.draw_outlines(pan, [ref], lambda pt: f(on(pt)), CYAN, 2)
    K.draw_outlines(pan, [reg], f, col, 2)
    return pan


def mouth_view(version, pos, view):
    """A mouth view (MOUTH cameras, 1000 px, 64 samples, V4's lighting) of V7, V8 or V9."""
    if version == "V9" or (version == "V7" and pos == "PartlyOpen"):
        return os.path.join(OUT, "mouth", f"{version}_{pos}_{view}.png")
    return os.path.join(V8_MOUTH, f"{version}_{pos}_{view}.png")


def angles():
    r = dict(REST, V9=H.REST_OPEN)
    return "; ".join("%s %.0f / %.0f / %.0f" % (v, r[v], r[v] + H.JAW_POSES["PartlyOpen"], r[v] + H.JAW_POSES["FullyOpen"])
                     for v in ("V7", "V8", "V9"))


def mouth_sheet(ld):
    import gs9_mouth_check as MC
    con = K.concept_front()
    creg = MC.mouth_dark(con, K.FRAMES["concept"], K.THR["concept"], MC.across_for("concept"))
    across = MC.across_for("V9")
    cpan, _ = K.to_panel(con, K.FRAMES["concept"], below=1.55)
    rows = [("", concept_heads(), 420)]
    rows.append(("front", [(PNAME[p], ld(mouth_view("V9", p, "front"))) for p in POSITIONS], 560))
    rows.append(("", [(f"three-quarter, {PNAME[p]}", ld(mouth_view("V9", p, "three_quarter"))) for p in ("Neutral", "FullyOpen")]
                 + [(f"side, {PNAME[p]}", ld(mouth_view("V9", p, "side"))) for p in ("Neutral", "FullyOpen")], 420))
    cells, lines = [("concept - front: its mouth's dark, cyan", traced(con, K.FRAMES["concept"], creg, col=CYAN))], []
    d = MC.describe_mouth(creg, K.FRAMES["concept"])
    lines.append("concept (open): %.1f x %.1f cm (w x h), h/w %.2f, dark %.0f%% of its outline" % (
        d["width_cm"], d["height_cm"], d["height_over_width"], 100 * d["dark_share_of_outline"]))
    for p in POSITIONS:
        im = ld(os.path.join(OUT, "closeups", f"V9_{p}_front.png"))
        fr = tuple(v * im.width / 1000.0 for v in K.FRAMES["front"])
        reg = MC.mouth_dark(im, fr, K.THR["render"], across)
        cells.append((f"V9 {PNAME[p].split(' (')[0]}: red" + (", concept cyan" if p != "Neutral" else ""),
                      traced(im, fr, reg, creg if p != "Neutral" else None)))
        d = MC.describe_mouth(reg, fr)
        if d:
            cm = MC.on_frame(creg, fr, reg.shape, K.FRAMES["concept"])
            over = float((K.lum(im) < K.THR["render"])[cm].mean())
            lines.append("V9 %s: %.1f x %.1f cm (its largest piece), h/w %.2f, dark %.0f%% of its outline; dark over %.0f%% of the concept's mouth" % (
                PNAME[p], d["width_cm"], d["height_cm"], d["height_over_width"], 100 * d["dark_share_of_outline"], 100 * over))
    rows.append(("", cells, (int(cpan.width * 0.72), int(cpan.height * 0.72))))
    grid(rows, 560, "Green Stalker V9 - the mouth and the lower jaw against the concept (the visual authority)",
         os.path.join(OUT, "GreenStalkerV9_mouth_vs_concept.png"),
         ["V9's jaw at rest is %.0f deg open from closed - slightly parted (the Jaw bone's rest); partly / fully open are the rig's actions, "
          "%.0f / %.0f deg further (V7's).  Lighting: V4's (SC.studio(mood=True)); the mouth cameras are V8's (gs9_render.MOUTH)."
          % (H.REST_OPEN, H.JAW_POSES["PartlyOpen"], H.JAW_POSES["FullyOpen"]),
          "Bottom row: the concept-front and V9's front close-ups at the same head width (gs9_concept's frame), the mouth's dark traced (V9 red, the concept's cyan).",
          "The mouth's dark, measured so (gs9_mouth_check: between the outermost upper teeth; the teeth crossing the mouth split its dark, and the largest piece is measured):"]
         + ["    " + ln for ln in lines])


def compare_sheets(ld):
    """V7, V8 and V9 side by side: one sheet per view (the concept's head in that view on top), and all
    of them on one smaller sheet."""
    heads = dict((k.split(" - ")[1], im) for k, im in concept_heads())
    con = {"front": [("concept - front", heads["front"]), ("concept - head detail", heads["head detail"])],
           "three_quarter": [("concept - three-quarter", heads["three-quarter"])],
           "side": [("concept - side", heads["side"])]}
    note = ["The same cameras (V8's mouth cameras), lighting (V4's) and render settings (1000 px, 64 samples) for all three; "
            "V7's and V8's are renders of their own files (green_stalker_v8/renders/mouth, and V7 partly open here).",
            "The jaw posed through the rig's actions Jaw_Neutral, Jaw_PartlyOpen and Jaw_FullyOpen - the same for the three "
            "(18 and 40 deg about the same hinge).",
            "Each version's jaw at rest is modelled into its mesh, so rest / partly / fully open, in degrees from closed: " + angles() + "."]
    allrows = []
    for v in ("front", "three_quarter", "side"):
        rows = [("", con[v], 420)]
        for pos in POSITIONS:
            rows.append((PNAME[pos], [(ver, ld(mouth_view(ver, pos, v))) for ver in ("V7", "V8", "V9")], 520))
            allrows.append((f"{VNAME[v]}, {PNAME[pos]}", [(ver, ld(mouth_view(ver, pos, v))) for ver in ("V7", "V8", "V9")], 330))
        grid(rows, 520, f"Green Stalker - V7, V8 and V9 side by side: the mouth, {VNAME[v]}",
             os.path.join(OUT, f"GreenStalkerV9_V7_V8_V9_{v}.png"), note)
    grid(allrows, 330, "Green Stalker - V7, V8 and V9: the mouth from the front, three-quarter and side, in each jaw position",
         os.path.join(OUT, "GreenStalkerV9_V7_V8_V9.png"), note)


def sheets():
    ld = lambda p: Image.open(p).convert("RGB")
    mouth_sheet(ld)
    compare_sheets(ld)
    views = ("front", "three_quarter", "side")
    rows = [("", [("concept - head detail, the eyes", concept().crop((95, 585, 335, 725)))], (640, 380))]
    for v in ("front", "three_quarter"):
        rows.append((VNAME[v], [("V7", ld(os.path.join(V7_EYES, f"V7_{v}.png"))),
                                ("V9", ld(os.path.join(OUT, "eyes", f"V9_{v}.png")))], 640))
    grid(rows, 640, "Green Stalker - the eyes, V7 (left) and V9 (right): unchanged",
         os.path.join(OUT, "GreenStalkerV9_eyes_vs_V7.png"),
         "V5's eye cameras and V4's lighting, as V7's and V8's eye views.  The eyeballs, pupils and eye bones are V7's objects; the skull round them is V7's code.")
    need = [os.path.join(OUT, "closeups", f"V9_{pos}_{v}.png") for pos in POSITIONS for v in views]
    if not all(os.path.exists(p) for p in need):
        log("head close-ups sheet skipped: not every jaw position is rendered yet")
        return
    rows = [("", concept_heads())]
    pname = {"Neutral": "neutral", "PartlyOpen": "partly open", "FullyOpen": "fully open"}
    for pos in POSITIONS:
        rows.append((pname[pos], [(VNAME[v], ld(os.path.join(OUT, "closeups", f"V9_{pos}_{v}.png"))) for v in views]))
    grid(rows, 420, "Green Stalker V9 - head close-ups, three jaw positions (Blender high-detail model)",
         os.path.join(OUT, "GreenStalkerV9_head_closeups.png"),
         "Jaw posed through the rig's actions Jaw_Neutral (the rest: %.0f deg open from closed), Jaw_PartlyOpen (+18 deg), Jaw_FullyOpen (+40 deg) - V4's rig and actions, unchanged." % H.REST_OPEN)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    pos = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    for step, fn in (("closeups", lambda: closeups(pos or POSITIONS)), ("mouth", lambda: mouth(pos or POSITIONS)),
                     ("v7mouth", lambda: mouth(pos or ("PartlyOpen",), V7_HD, "V7")), ("eyes", eyes), ("sheets", sheets)):
        if what in (step, "all"):
            fn()

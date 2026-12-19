"""Green Stalker V17 - the left eye's variations rendered beside V16 R4 (the starting point), and the comparison
sheets: V16 R4 and each variation with the same cameras, the same lighting and the same settings.

    bvenv/bin/python green_stalker_v17/src/gs17_render.py WHAT [MODELS]
        WHAT: render (MODELS: V16_R4,L1,L2,L3,L4 by default) | preview (MODELS; GS17_PREVIEW_VIEWS) | sheets
        env: SAMPLES (default 40), RES (pixels, default 720), RESUME=1 keeps the renders already there

"The left eye" is the eye on the left as one looks at the creature (its own right).  The lighting is V15's and
V16's clear studio (gs3_scene.studio without `mood`), turned with each camera, so the eyes' shapes and the plating
round them read.  V16 R4 is rendered here the same way, from V16's own saved file
(green_stalker_v16/model/variants/green_stalker_v16_R4.blend), which is opened and never saved; so is V10, from its
own file, if asked for.  Everything at rest: the jaw posed through the rig's Jaw_Neutral, the eyes on their bones'
rest.

render   each model's views -> renders/<X>/<X>_<view>.png:
           straight on; slightly off-centre (14 degrees round) and three-quarter (35 degrees round), from the
           creature's right, so the left eye is the nearer - the head (V4's close-up cameras) and the face, closer;
           the face 14 degrees round from the other side (the right eye nearer), for the two eyes together; the
           face from a player's eye height (8 degrees under the eyes);
           close-ups: both eyes from the front, and the left eye alone from the front and three-quarter;
           at a player's distance, as a 1080p screen (70 degree field of view) shows it: 3 m straight on, 3 m
           14 degrees round (the left eye nearer), 6 m straight on - each rendered 4 times finer and averaged
           down to the screen's pixels
preview  quick looks (500 px, 32 samples) of the given models -> model/work/preview (or GS17_PREVIEW)
sheets   renders/GreenStalkerV17_front.png     - straight on: the head, the face, the eyes
         renders/GreenStalkerV17_angles.png    - 14 degrees round, three-quarter, from a player's eye height, and
                                                 14 degrees round from the other side
         renders/GreenStalkerV17_closeups.png  - the left eye close, from the front and three-quarter, and both
                                                 eyes with V16 R4's left opening outlined over each variation
         renders/GreenStalkerV17_player_distance.png - at 3 m and 6 m (actual pixels, enlarged)
         renders/GreenStalkerV17_lineage.png   - V10, V16's four variations and V17's four, both eyes and the face
                                                 straight on (V10's and V16's from V16's renders: the same cameras)
         renders/GreenStalkerV17_<X>.png       - V16 R4 beside variation X, every view
         and round 2's (also alone: WHAT = pair): L4 (as in round 1) against L1 + L3, beside V16 R4 -
         renders/GreenStalkerV17_pair_front.png, _pair_angles.png, _pair_closeups.png (with each opening's top and
         lower edge as measured, and the right eye's opening mirrored onto the left), _pair_player_distance.png, and
         renders/GreenStalkerV17_L1L3.png (V16 R4 beside L1 + L3, every view)
         and round 3's (also alone: WHAT = trio): A (L1 + L3), B (L4) and C (L4 + L1) side by side, beside V16 R4 -
         renders/GreenStalkerV17_trio_overview.png (one row of each kind), _trio_front.png, _trio_off_centre.png,
         _trio_three_quarter.png, _trio_eyes.png (both eyes close, with the overlays), _trio_3m.png (at a player's
         distance), and renders/GreenStalkerV17_L4L1.png (V16 R4 beside L4 + L1, every view)
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(REPO, "green_stalker_v3", "src"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import gs17_variants as X

V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
R4_HD = os.path.join(REPO, "green_stalker_v16", "model", "variants", "green_stalker_v16_R4.blend")
V16_RENDERS = os.path.join(REPO, "green_stalker_v16", "renders")
MODELS = os.path.join(ROOT, "model", "variants")
OUT = os.path.join(ROOT, "renders")
PREVIEW = os.environ.get("GS17_PREVIEW", os.path.join(ROOT, "model", "work", "preview"))   # (not committed)
SAMPLES = int(os.environ.get("SAMPLES", "40"))
RES = int(os.environ.get("RES", "720"))
ALL = (X.START,) + X.ORDER
# view: (azimuth, elevation, target (world m), distance, frame width (m)) - V15's and V16's cameras, turned the other
# way round (negative azimuth: from the creature's right, the left eye nearer), and the left eye's
LEYE = (-0.074, -0.56, 2.138)            # the left eye's opening (world m)
HEAD = {   # V4's close-up cameras (as V10's to V16's renders)
    "front": (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72),
    "off_left": (-14, 3, (0.0, -0.40, 2.05), 6.0, 0.70),
    "three_quarter_left": (-35, 3, (0.0, -0.38, 2.04), 6.0, 0.76),
}
CLOSE = {
    "face_front": (0, 2, (0.0, -0.48, 2.07), 6.0, 0.46),
    "face_off_left": (-14, 2, (0.0, -0.48, 2.07), 6.0, 0.46),
    "face_three_quarter_left": (-35, 2, (0.0, -0.46, 2.07), 6.0, 0.50),
    "face_off_front": (14, 2, (0.0, -0.48, 2.07), 6.0, 0.46),          # (V16's: from the creature's left)
    "face_below": (0, -8, (0.0, -0.48, 2.07), 6.0, 0.48),
    "eyes_front": (0, 2, (0.0, -0.46, 2.12), 6.0, 0.32),
    "leye_front": (0, 2, LEYE, 6.0, 0.21),
    "leye_three_quarter": (-35, 2, LEYE, 6.0, 0.23),
}
GAME = {"game_3m": ((0, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206),        # V13's to V16's: 1080p, 70 degree field
        "game_3m_left": ((-14, -8, (0.0, -0.45, 2.02), 3.0, 0.8), 206),
        "game_6m": ((0, -4, (0.0, -0.45, 2.02), 6.0, 0.8), 103)}
VIEWS = dict(HEAD, **CLOSE)
VNAME = {"front": "the head, straight on", "off_left": "the head, slightly off-centre (14 deg, the left eye nearer)",
         "three_quarter_left": "the head, three-quarter (35 deg, the left eye nearer)", "face_front": "the face, straight on",
         "face_off_left": "the face, slightly off-centre (14 deg, the left eye nearer)",
         "face_three_quarter_left": "the face, three-quarter (35 deg, the left eye nearer)",
         "face_off_front": "the face, 14 deg round the other way (the right eye nearer)",
         "face_below": "the face from a player's eye height (8 deg below)", "eyes_front": "both eyes close, straight on",
         "leye_front": "the left eye close, straight on", "leye_three_quarter": "the left eye close, three-quarter (35 deg)",
         "game_3m": "3 m away, straight on, as a 1080p screen shows it", "game_3m_left": "3 m away, 14 deg round (1080p)",
         "game_6m": "6 m away, straight on (1080p)"}
SHORT = {"front": "the head, straight on", "off_left": "the head, 14 deg round", "three_quarter_left": "the head, three-quarter",
         "face_front": "the face, straight on", "face_off_left": "the face, 14 deg round", "face_three_quarter_left": "the face, three-quarter",
         "face_off_front": "the face, 14 deg the other way", "face_below": "the face from 8 deg below", "eyes_front": "both eyes close",
         "leye_front": "the left eye close", "leye_three_quarter": "the left eye close, three-quarter", "game_3m": "3 m away (1080p)",
         "game_3m_left": "3 m, 14 deg round (1080p)", "game_6m": "6 m away (1080p)"}       # for the R4-beside-X sheets' half-width labels
BG = (13, 14, 15)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def log(*a):
    print("[gs17_render]", *a, flush=True)


# ----------------------------------------------------------------------------- renders

def model_of(x):
    return {"V10": V10_HD, X.START: R4_HD}.get(x) or os.path.join(MODELS, f"green_stalker_v17_{x}.blend")


def rig_of(x):
    return {"V10": "GreenStalkerV10_HeadRig", X.START: "GreenStalkerV16R4_HeadRig"}.get(x) or f"GreenStalkerV17{x}_HeadRig"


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


LEFT = ("\"The left eye\" is the eye on the left as you look at the creature (its own right eye), the larger and lower one.  "
        "Only it changes; the right eye (on the right as you look at it) is V16 R4's, and the mouth, the jaw, the teeth, the head "
        "and the body are V10's, as in V16 R4.")
SAME = (f"The same cameras, lighting and settings for V16 R4 and every variation ({RES} px, {SAMPLES} samples; V15's and V16's clear "
        "studio light), everything at rest.  V16 R4 is rendered from V16's own file, unchanged.  \"14 deg round\" and "
        "\"three-quarter\" turn toward the left eye, so it is the nearer.")


def lines():
    return [f"{X.NAMES[x]}: {X.SUMMARY[x]}" for x in X.ORDER]


def measured_lines(x=None, pair=False, trio=False):
    """gs17_check's lines: round 1's models' (x None), V16 R4's and x's, round 2's (pair) or round 3's (trio)."""
    p = os.path.join(ROOT, "analysis", "eye_check.json")
    if not os.path.exists(p):
        return []
    ls = json.load(open(p)).get("lines", {})
    if pair:
        return ls.get("pair", [])
    if trio:
        return ls.get("trio", [])
    if x is None:
        return ls.get("sheets", [])
    per = ls.get("per", {})
    return per.get(X.START, []) + per.get(x, [])


def outlined(x, view, size, ref=X.START):
    """x's render with V16 R4's left opening (its dark round the left pupil, as gs17_check finds it) outlined in cyan."""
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


# the eyes alone at a player's distance: boxes of the screen-sized renders holding both pupils in every model
EYE_BOXES = (("game_3m", (58, 46, 144, 94), 4), ("game_3m_left", (56, 46, 142, 94), 4), ("game_6m", (29, 23, 72, 47), 8))


def sheets():
    sz = (360, 360)
    notes = [LEFT, SAME] + lines() + measured_lines()
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz) for v in ("front", "face_front", "eyes_front")]
    grid(rows, "Green Stalker V17 - the left eye, straight on: V16 R4 and four variations", os.path.join(OUT, "GreenStalkerV17_front.png"), notes)
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz)
            for v in ("off_left", "face_off_left", "three_quarter_left", "face_three_quarter_left", "face_below", "face_off_front")]
    grid(rows, "Green Stalker V17 - the left eye, off-centre, three-quarter and from below", os.path.join(OUT, "GreenStalkerV17_angles.png"), notes)
    rows = [(VNAME[v], [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz) for v in ("leye_front", "leye_three_quarter")]
    rows.append(("both eyes close - V16 R4's left opening outlined in cyan over each", [(X.NAMES[x], outlined(x, "eyes_front", sz)) for x in ALL], sz))
    grid(rows, "Green Stalker V17 - the left eye close, and both eyes together", os.path.join(OUT, "GreenStalkerV17_closeups.png"), notes)
    rows = [(VNAME[v] + " (actual pixels, enlarged)", [(X.NAMES[x], ld(path_of(x, v), sz)) for x in ALL], sz) for v in GAME]
    for v, box, k in EYE_BOXES:
        csz = ((box[2] - box[0]) * k, (box[3] - box[1]) * k)
        rows.append((f"the eyes alone, {VNAME[v].split(',')[0]}{', 14 deg round' if v.endswith('left') else ''} - each screen pixel x{k}",
                     [(X.NAMES[x], crop_px(path_of(x, v), box, k)) for x in ALL], csz))
    grid(rows, "Green Stalker V17 - at a player's distance", os.path.join(OUT, "GreenStalkerV17_player_distance.png"), notes)
    lineage()
    for x in X.ORDER:
        s2 = (400, 400)
        vs = list(HEAD) + list(CLOSE) + list(GAME)
        rows = []
        for i in range(0, len(vs), 2):
            pair = vs[i:i + 2]
            cols = []
            for v in pair:
                cols += [(f"V16 R4 - {SHORT[v]}", ld(path_of(X.START, v), s2)), (f"{x} - {SHORT[v]}", ld(path_of(x, v), s2))]
            rows.append(("", cols, s2))
        grid(rows, f"Green Stalker V17 - V16 R4 beside {X.NAMES[x]}", os.path.join(OUT, f"GreenStalkerV17_{x}.png"),
             [LEFT, SAME, f"{X.NAMES[x]}: {X.SUMMARY[x]}"] + measured_lines(x))


def lineage():
    """V10, V16's four right-eye variations (V16's renders) and V17's four left-eye variations from V16 R4: both eyes
    close, the face straight on and at 3 m - the same cameras and light throughout."""
    sz = (300, 300)
    v16 = [("V10", os.path.join(V16_RENDERS, "V10", "V10_{}.png"))] + [
        (f"V16 {r}", os.path.join(V16_RENDERS, r, r + "_{}.png")) for r in ("R1", "R2", "R3", "R4")]
    v17 = [("V16 R4 (start)", path_of(X.START, "{}"))] + [(X.NAMES[x], path_of(x, "{}")) for x in X.ORDER]
    rows = []
    for v in ("eyes_front", "face_front"):
        rows.append((f"{VNAME[v]} - V10 and V16 (the right eye)", [(n, ld(p.format(v), sz)) for n, p in v16], sz))
        rows.append((f"{VNAME[v]} - V17 (the left eye, from V16 R4)", [(n, ld(p.format(v), sz)) for n, p in v17], sz))
    box, k = EYE_BOXES[0][1], 3
    csz = ((box[2] - box[0]) * k, (box[3] - box[1]) * k)
    rows.append(("the eyes at 3 m (1080p) - V10 and V16", [(n, crop_px(p.format("game_3m"), box, k)) for n, p in v16], csz))
    rows.append(("the eyes at 3 m (1080p) - V17", [(n, crop_px(p.format("game_3m"), box, k)) for n, p in v17], csz))
    grid(rows, "Green Stalker V17 - the lineage: V10, V16's right-eye variations, V17's left-eye variations",
         os.path.join(OUT, "GreenStalkerV17_lineage.png"),
         ["V10 and V16's four variations are V16's renders (green_stalker_v16/renders), with the same cameras, light and settings "
          "as V17's.  V16 changed the right eye (V16 R4 was judged the strongest); V17 starts from V16 R4 and changes the left eye."]
         + [f"V16 {r}: {X.X16.SUMMARY[r]}" for r in ("R1", "R2", "R3", "R4")] + lines())


# ----------------------------------------------------------------------------- round 2: L4 against L1 + L3, beside V16 R4

PAIR_ALL = (X.START,) + X.PAIR


def pair_lines():
    return [f"{X.NAMES[x]}: {X.SUMMARY[x]}" for x in X.PAIR]


def eyes_npz(x, view):
    p = os.path.join(ROOT, "analysis", f"eyes_{x}_{view}.npz")
    return np.load(p) if os.path.exists(p) else None


def edge_of(m):
    e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    return e | np.roll(e, 1, 0) | np.roll(e, 1, 1)


def edges(x, view, size):
    """x's render with each opening's top (yellow) and lower edge (orange) drawn as gs17_check fitted them."""
    im = ld(path_of(x, view), size)
    d = eyes_npz(x, view)
    if d is None:
        return im
    k = size[0] / d["left"].shape[1]
    dr = ImageDraw.Draw(im)
    for (b, a, c0, c1), colour in zip(d["lines"], ((255, 222, 0), (255, 130, 20), (255, 222, 0), (255, 130, 20))):
        dr.line([(c0 * k, (a + b * c0) * k), ((c1 + 1) * k, (a + b * (c1 + 1)) * k)], fill=colour, width=4)
    return im


def mirrored(x, view, size):
    """x's render with the right eye's opening mirrored onto the left eye, matched at the pupils, outlined in magenta
    (gs17_check's mirrored overlap)."""
    im = ld(path_of(x, view), size)
    d = eyes_npz(x, view)
    if d is None:
        return im
    L, R, pp = d["left"], d["right"], d["pupils"]
    ys, xs = np.nonzero(R)
    col = np.floor(pp[1][0] + pp[0][0] - (xs + 0.5)).astype(int)
    row = np.floor(ys + 0.5 + pp[0][1] - pp[1][1]).astype(int)
    ok = (col >= 0) & (col < L.shape[1]) & (row >= 0) & (row < L.shape[0])
    M = np.zeros_like(L, bool)
    M[row[ok], col[ok]] = True
    M = np.asarray(Image.fromarray(M.astype(np.uint8) * 255).resize(size, Image.NEAREST)) > 127
    a = np.asarray(im).copy()
    a[edge_of(M)] = (255, 60, 230)
    return Image.fromarray(a)


def pair_sheets():
    """Round 2: L4 (as in round 1) and L1 + L3 side by side, beside V16 R4 - the same renders, cameras and light."""
    sz = (480, 480)
    nm = lambda x: X.NAMES[x]
    notes = [LEFT, SAME] + pair_lines() + measured_lines(pair=True)
    title = "Green Stalker V17 - L4 against L1 + L3, beside V16 R4"
    rows = [(VNAME[v], [(nm(x), ld(path_of(x, v), sz)) for x in PAIR_ALL], sz) for v in ("front", "face_front", "eyes_front")]
    grid(rows, title + ": straight on", os.path.join(OUT, "GreenStalkerV17_pair_front.png"), notes)
    rows = [(VNAME[v], [(nm(x), ld(path_of(x, v), sz)) for x in PAIR_ALL], sz)
            for v in ("off_left", "face_off_left", "three_quarter_left", "face_three_quarter_left", "face_below", "face_off_front")]
    grid(rows, title + ": off-centre, three-quarter and from below", os.path.join(OUT, "GreenStalkerV17_pair_angles.png"), notes)
    rows = [(VNAME[v], [(nm(x), ld(path_of(x, v), sz)) for x in PAIR_ALL], sz) for v in ("leye_front", "leye_three_quarter", "eyes_front")]
    rows.append(("both eyes close - each opening's top (yellow) and lower edge (orange) as measured", [(nm(x), edges(x, "eyes_front", sz)) for x in PAIR_ALL], sz))
    rows.append(("both eyes close - the right eye's opening mirrored onto the left eye, matched at the pupils (magenta)",
                 [(nm(x), mirrored(x, "eyes_front", sz)) for x in PAIR_ALL], sz))
    rows.append(("both eyes close - V16 R4's left opening outlined in cyan over each", [(nm(x), outlined(x, "eyes_front", sz)) for x in PAIR_ALL], sz))
    grid(rows, title + ": the eyes close", os.path.join(OUT, "GreenStalkerV17_pair_closeups.png"),
         notes + ["Yellow and orange: lines fitted to each opening's top and lower edge across the middle 80 % of its width.  Both tops falling "
                  "toward the nose (a V) is the angry direction; a lower edge rising toward its outer corner is a squint's.  Magenta: the right "
                  "eye's opening turned over, left for right, and laid on the left eye with the two pupils matched - where it follows the left "
                  "eye's own edge, the two eyes are alike."])
    szp = ((EYE_BOXES[0][1][2] - EYE_BOXES[0][1][0]) * EYE_BOXES[0][2] * 3 // 2,) * 2          # (as wide as the eyes' rows)
    rows = [(VNAME[v] + " (actual pixels, enlarged)", [(nm(x), ld(path_of(x, v), szp)) for x in PAIR_ALL], szp) for v in GAME]
    for v, box, k in EYE_BOXES:
        k2 = k * 3 // 2
        csz = ((box[2] - box[0]) * k2, (box[3] - box[1]) * k2)
        rows.append((f"the eyes alone, {VNAME[v].split(',')[0]}{', 14 deg round' if v.endswith('left') else ''} - each screen pixel x{k2}",
                     [(nm(x), crop_px(path_of(x, v), box, k2)) for x in PAIR_ALL], csz))
    grid(rows, title + ": at a player's distance", os.path.join(OUT, "GreenStalkerV17_pair_player_distance.png"), notes)
    for x in X.PAIR:
        if x in X.ORDER:
            continue                                     # (round 1's sheet of it stands)
        s2 = (400, 400)
        vs = list(HEAD) + list(CLOSE) + list(GAME)
        rows = []
        for i in range(0, len(vs), 2):
            cols = []
            for v in vs[i:i + 2]:
                cols += [(f"V16 R4 - {SHORT[v]}", ld(path_of(X.START, v), s2)), (f"{x} - {SHORT[v]}", ld(path_of(x, v), s2))]
            rows.append(("", cols, s2))
        grid(rows, f"Green Stalker V17 - V16 R4 beside {X.NAMES[x]}", os.path.join(OUT, f"GreenStalkerV17_{x}.png"),
             [LEFT, SAME, f"{X.NAMES[x]}: {X.SUMMARY[x]}"] + measured_lines(x))


# ----------------------------------------------------------------------------- round 3: A, B and C, beside V16 R4

TRIO_ALL = (X.START,) + X.TRIO
OVERLAYS = ("Yellow and orange: lines fitted to each opening's top and lower edge across the middle 80 % of its width.  Both tops falling "
            "toward the nose (a V) is the angry direction; a lower edge rising toward its outer corner is a squint's.  Magenta: the right "
            "eye's opening turned over, left for right, and laid on the left eye with the two pupils matched - where it follows the left "
            "eye's own edge, the two eyes are alike.  Cyan: V16 R4's left opening, where the left eye's dark was before.")


def trio_name(x):
    return "V16 R4 - unchanged baseline" if x == X.START else X.TRIO_NAMES[x]


def trio_lines():
    return [f"{X.TRIO_NAMES[x]} ({X.NAMES[x].split(' - ')[1]}): {X.SUMMARY[x]}" for x in X.TRIO]


def trio_sheets():
    """Round 3: A (L1 + L3) and B (L4), as in round 2, and C (L4 + L1), side by side beside V16 R4 - the same
    renders, cameras and light."""
    sz = (480, 480)
    notes = [LEFT, SAME] + trio_lines() + measured_lines(trio=True)
    title = "Green Stalker V17 round 3 - A, B and C beside V16 R4"

    def row(v, size=sz, label=None, draw=None):
        draw = draw or (lambda x: ld(path_of(x, v), size))
        return (label or VNAME[v], [(trio_name(x), draw(x)) for x in TRIO_ALL], size)

    def eyes_alone(i):
        v, box, k = EYE_BOXES[i]
        k2 = k * 3 // 2
        csz = ((box[2] - box[0]) * k2, (box[3] - box[1]) * k2)
        return row(v, size=csz, label=f"the eyes alone, {VNAME[v].split(',')[0]}{', 14 deg round' if v.endswith('left') else ''} (1080p) - "
                                        f"each screen pixel x{k2}", draw=lambda x: crop_px(path_of(x, v), box, k2))

    szp = ((EYE_BOXES[0][1][2] - EYE_BOXES[0][1][0]) * EYE_BOXES[0][2] * 3 // 2,) * 2          # (as wide as the eyes' rows)
    grid([row(v, size=szp) for v in ("face_front", "face_off_left", "face_three_quarter_left", "eyes_front")] + [eyes_alone(0)],
         title + ": at a glance", os.path.join(OUT, "GreenStalkerV17_trio_overview.png"), notes)
    grid([row(v) for v in ("front", "face_front", "face_below")], title + ": front views",
         os.path.join(OUT, "GreenStalkerV17_trio_front.png"), notes)
    grid([row(v) for v in ("off_left", "face_off_left", "face_off_front")], title + ": slightly off-centre views (14 deg round)",
         os.path.join(OUT, "GreenStalkerV17_trio_off_centre.png"), notes)
    grid([row(v) for v in ("three_quarter_left", "face_three_quarter_left", "leye_three_quarter")], title + ": three-quarter views (35 deg round)",
         os.path.join(OUT, "GreenStalkerV17_trio_three_quarter.png"), notes)
    rows = [row("eyes_front"), row("leye_front"),
            row("eyes_front", label="both eyes close - each opening's top (yellow) and lower edge (orange) as measured",
                draw=lambda x: edges(x, "eyes_front", sz)),
            row("eyes_front", label="both eyes close - the right eye's opening mirrored onto the left eye, matched at the pupils (magenta)",
                draw=lambda x: mirrored(x, "eyes_front", sz)),
            row("eyes_front", label="both eyes close - V16 R4's left opening outlined in cyan over each", draw=lambda x: outlined(x, "eyes_front", sz))]
    grid(rows, title + ": close-ups of both eyes", os.path.join(OUT, "GreenStalkerV17_trio_eyes.png"), notes + [OVERLAYS])
    rows = []
    for i, v in enumerate(GAME):
        rows += [row(v, size=szp, label=VNAME[v] + " (actual pixels, enlarged)"), eyes_alone(i)]
    grid(rows, title + ": at a player's distance (3 m, and 6 m)", os.path.join(OUT, "GreenStalkerV17_trio_3m.png"), notes)
    for x in X.TRIO:
        if x in X.ORDER or x in X.PAIR:
            continue                                     # (round 1's or round 2's sheet of it stands)
        s2 = (400, 400)
        vs = list(HEAD) + list(CLOSE) + list(GAME)
        rows = []
        for i in range(0, len(vs), 2):
            cols = []
            for v in vs[i:i + 2]:
                cols += [(f"V16 R4 - {SHORT[v]}", ld(path_of(X.START, v), s2)), (f"{x} - {SHORT[v]}", ld(path_of(x, v), s2))]
            rows.append(("", cols, s2))
        grid(rows, f"Green Stalker V17 - V16 R4 beside {X.NAMES[x]}", os.path.join(OUT, f"GreenStalkerV17_{x}.png"),
             [LEFT, SAME, f"{X.NAMES[x]}: {X.SUMMARY[x]}"] + measured_lines(x))


if __name__ == "__main__":
    what = sys.argv[1]
    xs = sys.argv[2].split(",") if len(sys.argv) > 2 else list(ALL)
    if what == "render":
        for x in xs:
            render(x)
    elif what == "preview":
        views = os.environ.get("GS17_PREVIEW_VIEWS", "eyes_front,face_front,face_three_quarter_left,face_below").split(",")
        preview(xs, views)
    elif what == "sheets":
        sheets()
        pair_sheets()
        trio_sheets()
    elif what == "pair":
        pair_sheets()
    elif what == "trio":
        trio_sheets()

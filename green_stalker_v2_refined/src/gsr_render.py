"""Green Stalker v2 refinement - renders of the refined high-detail model for comparison with the
approved concept.

    bvenv/bin/python green_stalker_v2_refined/src/gsr_render.py [model.blend]      (env: SAMPLES, RES, ONLY)

renders/highdetail/GreenStalkerV2R_<view>.png for every view below (front, three-quarter, side, rear
three-quarter, rear, and close-ups like the concept's panels), a contact sheet
(renders/GreenStalkerV2R_highdetail_sheet.png), and the comparison: the concept's front,
three-quarter and side views above the refined model's, with the first reconstruction's below for
reference (renders/GreenStalkerV2R_vs_concept.png).

The three-quarter and side cameras are turned to the azimuths that fit the concept's own views best
(25 and 80 degrees - see gsr_silhouette.py), so the rows line up with the sheet.  For the bottom row
the first reconstruction's high-detail model (green_stalker_v2/model, opened read-only, never saved)
is rendered again from the same cameras into renders/v2_same_views/.
    bvenv/bin/python green_stalker_v2_refined/src/gsr_render.py v2     (only that re-render)
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image, ImageDraw, ImageFont
import gsr_scene as SC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "model", "green_stalker_v2_refined_highdetail.blend")
V2_MODEL = os.path.join(os.path.dirname(ROOT), "green_stalker_v2", "model", "green_stalker_v2_highdetail.blend")
V2_RENDERS = os.path.join(ROOT, "renders", "v2_same_views")
OUT = os.path.join(ROOT, "renders", "highdetail")
CONCEPT = os.path.join(ROOT, "reference", "green_stalker_v2_concept_sheet.webp")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# name: (azimuth, elevation, target, distance, width of view at the target (m), size)
VIEWS = {
    "front": (0, 2, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
    "three_quarter": (25, 4, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
    "side": (80, 2, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
    "side_90": (90, 2, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
    "rear_three_quarter": (145, 5, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
    "rear": (180, 3, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
    "head": (8, 2, (0, -0.30, 2.05), 6.0, 0.78, (800, 800)),
    "mouth": (-14, -4, (0, -0.40, 1.93), 5.0, 0.50, (900, 640)),
    "torso": (12, 4, (0, -0.15, 1.52), 6.0, 0.95, (820, 820)),
    "arm": (55, 3, (0.53, -0.02, 1.25), 6.0, 0.95, (700, 900)),
    "leg": (-25, 4, (-0.21, 0.0, 0.42), 5.0, 0.90, (760, 900)),
}


def open_model(path, samples):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    SC.studio(sc, mood=True)
    SC.setup_cycles(sc, samples=samples)
    return sc


def shoot(sc, view, path, res):
    az, el, tgt, dist, width, size = view
    v = SC.cam(az, el, tgt, dist, width, size)
    w, h = size
    k = res / max(w, h)
    SC.aim_studio(az)
    cam = SC.camera(sc, "PreviewCam", tuple(v["pos"]), tuple(v["target"]), lens=v["lens"])
    SC.render(sc, cam, path, res=(int(w * k), int(h * k)))
    return Image.open(path).convert("RGB")


def label(d, xy, text, font):
    d.text(xy, text, font=font, fill=(214, 214, 210))


def sheet(tiles, th=640, gap=2):
    """Every view in a row (th px high) above every close-up, the close-ups at the one height that
    makes their row exactly as wide as the views'."""
    fb, fr = ImageFont.truetype(FB, 22), ImageFont.truetype(FR, 16)
    top = [n for n in ("front", "three_quarter", "side", "side_90", "rear_three_quarter", "rear") if n in tiles]
    bot = [n for n in ("head", "mouth", "torso", "arm", "leg") if n in tiles]
    row1 = [tiles[n].resize((int(tiles[n].width * th / tiles[n].height), th), Image.LANCZOS) for n in top]
    W = sum(t.width for t in row1) + gap * (len(row1) - 1)
    bh = round((W - gap * (len(bot) - 1)) / sum(tiles[n].width / tiles[n].height for n in bot))
    row2 = [tiles[n].resize((round(tiles[n].width * bh / tiles[n].height), bh), Image.LANCZOS) for n in bot]
    out = Image.new("RGB", (max(W, sum(t.width for t in row2) + gap * (len(row2) - 1)), 56 + th + 6 + bh), (11, 12, 13))
    d = ImageDraw.Draw(out)
    label(d, (14, 14), "GREEN STALKER v2 REFINED - HIGH-DETAIL MODEL", fb)
    x = 0
    for t, n in zip(row1, top):
        out.paste(t, (x, 56))
        label(d, (x + 12, 64), {"side_90": "SIDE (90 DEG)", "side": "SIDE (AS THE SHEET)"}.get(n, n.replace("_", " ").upper()), fr)
        x += t.width + gap
    x = 0
    for t, n in zip(row2, bot):
        out.paste(t, (x, 56 + th + 6))
        label(d, (x + 12, 56 + th + 14), (n + " detail").upper(), fr)
        x += t.width + gap
    return out


def versus(tiles, with_v2=True):
    """The concept's three views; the refined model's; the first reconstruction's (if its renders exist)."""
    fb = ImageFont.truetype(FB, 20)
    ref = Image.open(CONCEPT).convert("RGB").crop((0, 0, 1586, 615))
    rh = 520
    a = ref.resize((int(ref.width * rh / ref.height), rh), Image.LANCZOS)
    rows = [("REFINED BLENDER MODEL (high detail, same three views)", [tiles[n] for n in ("front", "three_quarter", "side") if n in tiles])]
    old = [os.path.join(V2_RENDERS, f"GreenStalkerV2_{n}.png") for n in ("front", "three_quarter", "side")]
    if with_v2 and all(os.path.exists(p) for p in old):
        rows.append(("FIRST RECONSTRUCTION (v2, unchanged; same cameras and lights - for reference)", [Image.open(p).convert("RGB") for p in old]))
    rows = [(t, [i.resize((int(i.width * rh / i.height), rh), Image.LANCZOS) for i in r]) for t, r in rows]
    W = max([a.width] + [sum(i.width for i in r) + 4 * len(r) for _, r in rows])
    out = Image.new("RGB", (W, 44 + rh + len(rows) * (rh + 48)), (11, 12, 13))
    d = ImageDraw.Draw(out)
    label(d, (12, 12), "APPROVED CONCEPT (the visual authority)", fb)
    out.paste(a, (0, 44))
    y = 44 + rh
    for title, r in rows:
        label(d, (12, y + 14), title, fb)
        x = 0
        for i in r:
            out.paste(i, (x, y + 48))
            x += i.width + 4
        y += rh + 48
    return out


def render_v2(samples, res):
    """The first reconstruction from the comparison cameras (its .blend is opened, never saved)."""
    if not os.path.exists(V2_MODEL):
        return
    os.makedirs(V2_RENDERS, exist_ok=True)
    sc = open_model(V2_MODEL, samples)
    for name in ("front", "three_quarter", "side"):
        shoot(sc, VIEWS[name], os.path.join(V2_RENDERS, f"GreenStalkerV2_{name}.png"), res)
        print(f"[gsr_render] v2 {name}", flush=True)


def main(path=MODEL):
    t0 = time.time()
    samples = int(os.environ.get("SAMPLES", "64"))
    res = int(os.environ.get("RES", "1000"))
    only = os.environ.get("ONLY")
    os.makedirs(OUT, exist_ok=True)
    sc = open_model(path, samples)
    tiles = {}
    for name, view in VIEWS.items():
        p = os.path.join(OUT, f"GreenStalkerV2R_{name}.png")
        if only and name not in only.split(","):
            if os.path.exists(p):
                tiles[name] = Image.open(p).convert("RGB")
            continue
        tiles[name] = shoot(sc, view, p, res)
        print(f"[gsr_render] {name} ({time.time() - t0:.0f} s)", flush=True)
    sheet(tiles).save(os.path.join(ROOT, "renders", "GreenStalkerV2R_highdetail_sheet.png"))
    versus(tiles).save(os.path.join(ROOT, "renders", "GreenStalkerV2R_vs_concept.png"))
    print(f"[gsr_render] done ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args[:1] == ["v2"]:
        render_v2(int(os.environ.get("SAMPLES", "64")), int(os.environ.get("RES", "1000")))
    else:
        main(*args[:1])

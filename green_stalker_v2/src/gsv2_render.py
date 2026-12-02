"""Green Stalker v2 - preview renders of the high-detail model.

    bvenv/bin/python green_stalker_v2/src/gsv2_render.py [model.blend]      (env: SAMPLES, RES, ONLY)

renders/highdetail/GreenStalkerV2_<view>.png for every view below (front, side, rear, three-quarter,
rear three-quarter, and close-ups like the concept's panels), a contact sheet laid out like the
concept sheet (renders/GreenStalkerV2_highdetail_sheet.png) and the concept beside the model
(renders/GreenStalkerV2_vs_concept.png).
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image, ImageDraw, ImageFont
import gsv2_scene as SC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "model", "green_stalker_v2_highdetail.blend")
OUT = os.path.join(ROOT, "renders", "highdetail")
CONCEPT = os.path.join(ROOT, "reference", "green_stalker_v2_concept_sheet.webp")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# name: (azimuth, elevation, target, distance, width of view at the target (m), size)
VIEWS = {
    "front": (0, 2, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
    "three_quarter": (35, 4, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
    "side": (90, 2, (0, -0.02, 1.17), 6.5, 2.60, (760, 920)),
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
    top = [n for n in ("front", "three_quarter", "side", "rear_three_quarter", "rear") if n in tiles]
    bot = [n for n in ("head", "mouth", "torso", "arm", "leg") if n in tiles]
    row1 = [tiles[n].resize((int(tiles[n].width * th / tiles[n].height), th), Image.LANCZOS) for n in top]
    W = sum(t.width for t in row1) + gap * (len(row1) - 1)
    bh = round((W - gap * (len(bot) - 1)) / sum(tiles[n].width / tiles[n].height for n in bot))
    row2 = [tiles[n].resize((round(tiles[n].width * bh / tiles[n].height), bh), Image.LANCZOS) for n in bot]
    out = Image.new("RGB", (max(W, sum(t.width for t in row2) + gap * (len(row2) - 1)), 56 + th + 6 + bh), (11, 12, 13))
    d = ImageDraw.Draw(out)
    label(d, (14, 14), "GREEN STALKER v2 - HIGH-DETAIL MODEL", fb)
    x = 0
    for t, n in zip(row1, top):
        out.paste(t, (x, 56))
        label(d, (x + 12, 64), n.replace("_", " ").upper(), fr)
        x += t.width + gap
    x = 0
    for t, n in zip(row2, bot):
        out.paste(t, (x, 56 + th + 6))
        label(d, (x + 12, 56 + th + 14), (n + " detail").upper(), fr)
        x += t.width + gap
    return out


def versus(tiles):
    fb = ImageFont.truetype(FB, 20)
    ref = Image.open(CONCEPT).convert("RGB").crop((0, 0, 1586, 615))
    rh = 520
    a = ref.resize((int(ref.width * rh / ref.height), rh), Image.LANCZOS)
    row = [tiles[n] for n in ("front", "three_quarter", "side") if n in tiles]
    row = [t.resize((int(t.width * rh / t.height), rh), Image.LANCZOS) for t in row]
    W = max(a.width, sum(t.width for t in row) + 4 * len(row))
    out = Image.new("RGB", (W, 2 * rh + 110), (11, 12, 13))
    d = ImageDraw.Draw(out)
    label(d, (12, 12), "APPROVED CONCEPT", fb)
    out.paste(a, (0, 44))
    label(d, (12, rh + 60), "BLENDER MODEL (high detail, same three views)", fb)
    x = 0
    for t in row:
        out.paste(t, (x, rh + 92))
        x += t.width + 4
    return out


def main(path=MODEL):
    t0 = time.time()
    samples = int(os.environ.get("SAMPLES", "64"))
    res = int(os.environ.get("RES", "1000"))
    only = os.environ.get("ONLY")
    os.makedirs(OUT, exist_ok=True)
    sc = open_model(path, samples)
    tiles = {}
    for name, view in VIEWS.items():
        p = os.path.join(OUT, f"GreenStalkerV2_{name}.png")
        if only and name not in only.split(","):
            if os.path.exists(p):
                tiles[name] = Image.open(p).convert("RGB")
            continue
        tiles[name] = shoot(sc, view, p, res)
        print(f"[gsv2_render] {name} ({time.time() - t0:.0f} s)", flush=True)
    sheet(tiles).save(os.path.join(ROOT, "renders", "GreenStalkerV2_highdetail_sheet.png"))
    versus(tiles).save(os.path.join(ROOT, "renders", "GreenStalkerV2_vs_concept.png"))
    print(f"[gsv2_render] done ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])

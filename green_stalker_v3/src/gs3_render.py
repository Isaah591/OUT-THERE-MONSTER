"""Green Stalker V3 - renders of the high-detail model, and the comparison with the approved concept.

    bvenv/bin/python green_stalker_v3/src/gs3_render.py [model.blend]      (env: SAMPLES, RES, ONLY)

renders/highdetail/GreenStalkerV3_<view>.png for every view below: the concept's four views (front,
three-quarter, side, rear) from the cameras that fit the concept's panels best (gs3_silhouette.py),
a rear three-quarter, and close-ups framed like the concept's detail panels (head, mouth, torso, arm,
leg).  Then:
    renders/GreenStalkerV3_highdetail_sheet.png   every view above every close-up
    renders/GreenStalkerV3_vs_concept.png         the concept's views above the model's, and the
                                                  concept's detail panels above the model's close-ups
    analysis/render_colour.json                   colour of each concept panel and of the matching render
                                                  (gs3_concept.colour: hue, saturation, value, burgundy
                                                  and moss shares)
"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image, ImageDraw, ImageFont
import gs3_scene as SC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "model", "green_stalker_v3_highdetail.blend")
OUT = os.path.join(ROOT, "renders", "highdetail")
CONCEPT = os.path.join(ROOT, "reference", "green_stalker_v3_concept_sheet.webp")
PREFIX = "GreenStalkerV3"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# the concept sheet's panels (pixels): the four views, then the four detail panels
PANELS = {"front": (6, 53, 455, 550), "three_quarter": (457, 53, 854, 550), "side": (856, 53, 1199, 550),
          "rear": (1201, 53, 1579, 550), "head": (6, 555, 431, 984), "torso": (433, 555, 855, 984),
          "arm": (857, 555, 1222, 984), "leg": (1224, 555, 1579, 984)}

# name: (azimuth, elevation, target, distance, width of view at the target (m), size)
VIEWS = {
    "front": (0, 2, (0, -0.06, 1.17), 6.5, 2.20, (760, 920)),
    "three_quarter": (38, 3, (0, -0.06, 1.17), 6.5, 2.20, (760, 920)),
    "side": (92, 2, (0, -0.06, 1.17), 6.5, 2.20, (760, 920)),
    "rear": (180, 2, (0, -0.06, 1.17), 6.5, 2.20, (760, 920)),
    "rear_three_quarter": (145, 4, (0, -0.06, 1.17), 6.5, 2.20, (760, 920)),
    "head": (6, 2, (0, -0.42, 2.02), 6.0, 0.80, (800, 800)),
    "mouth": (-14, -3, (0, -0.47, 1.96), 5.0, 0.46, (900, 700)),
    "torso": (10, 3, (0, -0.15, 1.52), 6.0, 0.95, (820, 820)),
    "arm": (-40, -10, (-0.56, -0.08, 1.00), 3.4, 0.85, (700, 860)),      # the forearm and stump from below, as on the sheet
    "leg": (-25, 4, (-0.22, 0.0, 0.44), 5.0, 0.90, (720, 900)),
}
TOP = ("front", "three_quarter", "side", "rear", "rear_three_quarter")
BOTTOM = ("head", "mouth", "torso", "arm", "leg")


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


def fit_h(im, h):
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)


def strip(ims, h, gap):
    ims = [fit_h(i, h) for i in ims]
    out = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) - 1), h), (11, 12, 13))
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + gap
    return out, ims


def sheet(tiles, th=640, gap=2):
    """Every view in a row (th px high) above every close-up, the close-ups at the one height that
    makes their row as wide as the views'."""
    fb, fr = ImageFont.truetype(FB, 22), ImageFont.truetype(FR, 16)
    top = [n for n in TOP if n in tiles]
    bot = [n for n in BOTTOM if n in tiles]
    row1, r1 = strip([tiles[n] for n in top], th, gap)
    bh = round((row1.width - gap * (len(bot) - 1)) / sum(tiles[n].width / tiles[n].height for n in bot))
    row2, r2 = strip([tiles[n] for n in bot], bh, gap)
    out = Image.new("RGB", (max(row1.width, row2.width), 56 + th + 6 + bh), (11, 12, 13))
    d = ImageDraw.Draw(out)
    label(d, (14, 14), "GREEN STALKER V3 - HIGH-DETAIL BLENDER MODEL", fb)
    out.paste(row1, (0, 56))
    out.paste(row2, (0, 56 + th + 6))
    x = 0
    for t, n in zip(r1, top):
        label(d, (x + 12, 64), n.replace("_", " ").upper(), fr)
        x += t.width + gap
    x = 0
    for t, n in zip(r2, bot):
        label(d, (x + 12, 56 + th + 14), (n + " detail").upper(), fr)
        x += t.width + gap
    return out


def versus(tiles, rh=500, gap=4):
    """The concept's four views above the model's from the same angles; the concept's detail panels
    above the model's close-ups."""
    fb, fr = ImageFont.truetype(FB, 20), ImageFont.truetype(FR, 15)
    ref = Image.open(CONCEPT).convert("RGB")
    blocks = []
    for title, names in (("VIEWS", ("front", "three_quarter", "side", "rear")), ("DETAILS", ("head", "torso", "arm", "leg"))):
        names = [n for n in names if n in tiles]
        c, ci = strip([ref.crop(PANELS[n]) for n in names], rh, gap)
        m, mi = strip([tiles[n] for n in names], rh, gap)
        blocks.append((title, names, c, ci, m, mi))
    W = max(max(b[2].width, b[4].width) for b in blocks)
    H = sum(2 * (rh + 40) for _ in blocks) + 10 * len(blocks)
    out = Image.new("RGB", (W, H), (11, 12, 13))
    d = ImageDraw.Draw(out)
    y = 0
    for title, names, c, ci, m, mi in blocks:
        for lab, row, items, own in (("APPROVED CONCEPT - " + title, c, ci, False), ("BLENDER MODEL (high detail) - " + title, m, mi, True)):
            label(d, (12, y + 10), lab, fb)
            out.paste(row, (0, y + 40))
            x = 0
            for i, n in zip(items, names):
                if own:                                    # the concept's panels carry their own captions
                    label(d, (x + 10, y + 46), n.replace("_", " ").upper(), fr)
                x += i.width + gap
            y += rh + 40
        y += 10
    return out


def colour_report(tiles):
    """The colour of the concept's panels and of the matching renders, measured the same way."""
    import gs3_concept as GC
    ref = Image.open(CONCEPT).convert("RGB")
    boxes = dict(PANELS)
    boxes.update(GC.DETAIL_PANELS)                     # the detail panels without their captions
    out = {n: dict(concept=GC.colour(ref.crop(boxes[n])), model=GC.colour(tiles[n]))
           for n in ("front", "three_quarter", "side", "rear", "head", "torso", "arm", "leg") if n in tiles}
    json.dump(out, open(os.path.join(ROOT, "analysis", "render_colour.json"), "w"), indent=1)
    for n, c in out.items():
        print(f"[gs3_render] colour {n:<14} concept hue {c['concept']['hue_lit_deg']:5.1f} burgundy {c['concept']['burgundy_share']:.3f} "
              f"moss {c['concept']['moss_share']:.3f} | model hue {c['model']['hue_lit_deg']:5.1f} burgundy "
              f"{c['model']['burgundy_share']:.3f} moss {c['model']['moss_share']:.3f}", flush=True)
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
        p = os.path.join(OUT, f"{PREFIX}_{name}.png")
        if only and name not in only.split(","):
            if os.path.exists(p):
                tiles[name] = Image.open(p).convert("RGB")
            continue
        tiles[name] = shoot(sc, view, p, res)
        print(f"[gs3_render] {name} ({time.time() - t0:.0f} s)", flush=True)
    sheet(tiles).save(os.path.join(ROOT, "renders", f"{PREFIX}_highdetail_sheet.png"))
    versus(tiles).save(os.path.join(ROOT, "renders", f"{PREFIX}_vs_concept.png"))
    colour_report(tiles)
    print(f"[gs3_render] done ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])

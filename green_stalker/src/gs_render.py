"""Green Stalker - preview renders of the high-detail model.

    bvenv/bin/python green_stalker/src/gs_render.py [model.blend]      (env: SAMPLES, RES)

renders/highdetail/GreenStalker_<view>.png for every view below, a contact sheet of them, and
renders/GreenStalker_vs_reference.png: the old game's screenshot beside the new model seen from
about the same place.
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image, ImageDraw, ImageFont
import gs_scene as SC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "model", "green_stalker_highdetail.blend")
OUT = os.path.join(ROOT, "renders", "highdetail")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# name: (azimuth, elevation, target, distance, width of view at the target (m), size)
VIEWS = {
    "front": (0, 4, (0, 0, 1.14), 12.0, 2.55, (760, 900)),
    "three_quarter": (35, 8, (0, 0, 1.14), 12.0, 2.55, (760, 900)),
    "side": (90, 4, (0, 0, 1.14), 12.0, 2.55, (760, 900)),
    "back_three_quarter": (145, 8, (0, 0, 1.14), 12.0, 2.55, (760, 900)),
    "back": (180, 5, (0, 0, 1.14), 12.0, 2.55, (760, 900)),
    "head": (10, 6, (0, -0.02, 1.99), 6.0, 0.80, (800, 800)),
    "mouth": (-18, 2, (0, -0.10, 1.90), 5.0, 0.52, (900, 600)),
    "chest": (16, 6, (0, -0.10, 1.32), 6.0, 0.95, (800, 860)),
    "hand": (60, 4, (0.525, -0.02, 0.76), 4.0, 0.45, (700, 760)),
    "foot": (-40, 18, (-0.19, -0.14, 0.12), 4.0, 0.62, (800, 560)),
}
# about where the old screenshot was taken from: Roblox's camera (70 degrees vertical field of view,
# so a 16.5 mm lens across a 1.6:1 frame) about 1.3 m in front of the head, a little above its top
# and a little to the creature's right
REF_VIEW = dict(pos=(-0.15, -1.12, 2.33), target=(0.0, -0.15, 1.70), lens=16.5, size=(1000, 625))


def open_model(path, samples):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name.endswith("_HD") is False and o.users_collection and o.users_collection[0].name == "GreenStalker_Base":
            o.hide_render = True
    SC.studio(sc)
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


def main(path=MODEL):
    t0 = time.time()
    samples = int(os.environ.get("SAMPLES", "48"))
    res = int(os.environ.get("RES", "900"))
    os.makedirs(OUT, exist_ok=True)
    sc = open_model(path, samples)
    tiles = {}
    for name, view in VIEWS.items():
        p = os.path.join(OUT, f"GreenStalker_{name}.png")
        tiles[name] = shoot(sc, view, p, res)
        print(f"[gs_render] {name} ({time.time() - t0:.0f} s)", flush=True)
    # the reference angle
    SC.aim_studio(-10)
    cam = SC.camera(sc, "RefCam", REF_VIEW["pos"], REF_VIEW["target"], lens=REF_VIEW["lens"])
    p = os.path.join(OUT, "GreenStalker_reference_angle.png")
    w, h = REF_VIEW["size"]
    k = res / max(w, h) * 1.2
    SC.render(sc, cam, p, res=(int(w * k), int(h * k)))
    ref_new = Image.open(p).convert("RGB")
    # contact sheet
    fb, fr = ImageFont.truetype(FB, 22), ImageFont.truetype(FR, 15)
    order = ["front", "three_quarter", "side", "back_three_quarter", "back"]
    th = 520
    row1 = [tiles[n].resize((int(tiles[n].width * th / tiles[n].height), th), Image.LANCZOS) for n in order]
    row2n = ["head", "mouth", "chest", "hand", "foot"]
    row2 = [tiles[n].resize((int(tiles[n].width * 380 / tiles[n].height), 380), Image.LANCZOS) for n in row2n]
    W = max(sum(t.width for t in row1), sum(t.width for t in row2))
    sheet = Image.new("RGB", (W, 60 + th + 380 + 10), (13, 14, 15))
    d = ImageDraw.Draw(sheet)
    d.text((14, 12), "GREEN STALKER - HIGH-DETAIL MODEL", font=fb, fill=(236, 236, 232))
    x = 0
    for t, n in zip(row1, order):
        sheet.paste(t, (x, 60))
        d.text((x + 8, 66), n.replace("_", " "), font=fr, fill=(220, 220, 216))
        x += t.width
    x = 0
    for t, n in zip(row2, row2n):
        sheet.paste(t, (x, 60 + th + 10))
        d.text((x + 8, 60 + th + 16), n, font=fr, fill=(220, 220, 216))
        x += t.width
    sheet.save(os.path.join(ROOT, "renders", "GreenStalker_highdetail_sheet.png"))
    # beside the reference
    ref = Image.open(os.path.join(ROOT, "reference", "green_stalker_old_game_screenshot.webp")).convert("RGB")
    rh = 620
    a = ref.resize((int(ref.width * rh / ref.height), rh), Image.LANCZOS)
    b = ref_new.resize((int(ref_new.width * rh / ref_new.height), rh), Image.LANCZOS)
    cmp_ = Image.new("RGB", (a.width + b.width + 12, rh + 50), (13, 14, 15))
    d = ImageDraw.Draw(cmp_)
    d.text((12, 12), "OLD GAME (screenshot)", font=fb, fill=(236, 236, 232))
    d.text((a.width + 24, 12), "NEW HIGH-DETAIL MODEL (about the same viewpoint)", font=fb, fill=(236, 236, 232))
    cmp_.paste(a, (0, 50))
    cmp_.paste(b, (a.width + 12, 50))
    cmp_.save(os.path.join(ROOT, "renders", "GreenStalker_vs_reference.png"))
    print(f"[gs_render] done ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])

"""python make_video.py <frames folder> <preview folder>      the rendered frames -> two videos and the contact sheet"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1:3]
FPS, FLASH = 30, {"door": 3.7, "side": 6.2}
font = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
count = lambda v: len([f for f in os.listdir(src) if f.startswith(v) and f.endswith(".png")])


def label(im, t, flash, full=.95):
    d = ImageDraw.Draw(im)
    text = "PHASE 1  blind walk" if t < flash else "FLASH" if t < flash + .25 else "PHASE 2  sprint"
    d.text((14, im.height - 32), text, font=font(18), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    return im


def video(name, frame, n, slow=None):
    p = subprocess.Popen(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % frame(0).size, "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(out, name)], stdin=subprocess.PIPE)
    order = list(range(n)) + [n - 1] * 12
    if slow:                                                             # the change once more, four times slower
        order += [i for i in range(*slow) for _ in range(4)] + [n - 1] * 6
    for i in order:
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    print("[video]", name, len(order) / FPS, "s")


def door(i):
    return label(Image.open(f"{src}/door{i:04d}.png").convert("RGB"), i / FPS, FLASH["door"])


def both(i):
    a, b = (Image.open(f"{src}/{v}{i:04d}.png").convert("RGB") for v in ("q", "side"))
    I = Image.new("RGB", (a.width + b.width, a.height)); I.paste(a, (0, 0)); I.paste(b, (a.width, 0))
    return label(I, i / FPS, FLASH["side"])


os.makedirs(out, exist_ok=True)
nd, ns = count("door"), min(count("side"), count("q"))
video("1_FromThePlayersDoor.mp4", door, nd)
f = round(FLASH["side"] * FPS)
video("2_SideViews_WalkFlashSprint.mp4", both, ns, (f - 6, min(f + 40, ns)))
walk, run = [0, 24, 45, 66, 84, 110, 120, 140], [f + k for k in (0, 3, 6, 10, 14, 20, 28, 36)]
w, h = Image.open(f"{src}/side0000.png").size
I = Image.new("RGB", (w // 2 * 8, h // 2 * 4 + 60), (20, 20, 22)); d = ImageDraw.Draw(I)
for r, (title, fs) in enumerate((("PHASE 1: the blind walk, one loop = 6 seconds, four steps that are all different", walk), ("PHASE 2: the flash, and the next 1.2 seconds", run))):
    y = r * (h + 30)
    d.text((10, y + 6), title, font=font(15), fill=(255, 255, 255))
    for c, k in enumerate(fs):
        for j, v in enumerate(("q", "side")):
            I.paste(Image.open(f"{src}/{v}{k:04d}.png").convert("RGB").resize((w // 2, h // 2), Image.LANCZOS), (c * (w // 2), y + 30 + j * (h // 2)))
        d.text((c * (w // 2) + 6, y + 34), f"{k / FPS if r == 0 else (k - f) / FPS:.2f} s", font=font(12), fill=(255, 220, 120), stroke_width=2, stroke_fill=(0, 0, 0))
I.save(os.path.join(out, "Overview.png"))

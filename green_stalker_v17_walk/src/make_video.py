"""Puts the rendered frames (preview.py) together.

    python make_video.py <frames_dir> <preview_dir>

StalkWalk_preview.mp4   front and side, three loops, then one at half speed, with a bar showing which foot is in the air
StalkWalk_approach.mp4  the player's view, the creature really travelling
StalkWalk_frames.png    one loop as stills
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
T, S0 = 96, 16                                          # as in walk.py
AIR = {"Left foot": (0, 34), "Right foot": (48, 84)}
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
load = lambda v, f: Image.open(f"{SRC}/{v}_{f + 100:03d}.png").convert("RGB")


def bar(d, f, y, w, size=15):
    s, x = (f + S0) % T, 12
    for name, (a, b) in AIR.items():
        up = a <= s < b
        text = f"{name}: {'IN THE AIR' if up else 'planted'}"
        d.rounded_rectangle((x, y, x + w, y + size + 13), 6, fill=(178, 58, 40) if up else (52, 55, 60))
        d.text((x + 10, y + 5), text, font=F(size), fill=(255, 255, 255) if up else (185, 185, 185))
        x += w + 10
    return x


def panel(f, note):
    a, b = load("front", f), load("side", f)
    im = Image.new("RGB", (a.width + b.width, a.height + 44), (14, 15, 18))
    im.paste(a, (0, 0)); im.paste(b, (a.width, 0))
    d = ImageDraw.Draw(im)
    x = bar(d, f, a.height + 8, 205)
    d.text((x + 8, a.height + 14), note, font=F(14), fill=(170, 170, 170))
    return im


def film(images, name):
    with tempfile.TemporaryDirectory() as t:
        for i, im in enumerate(images):
            im.save(f"{t}/{i:04d}.png", compress_level=1)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{t}/%04d.png", "-c:v", "libx264", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OUT, name)], check=True)


full, half = [panel(f, "real speed; floor moves 1 stud/s") for f in range(T)], [panel(f, "half speed") for f in range(T)]
film(full * 3 + [im for im in half for _ in range(2)], "StalkWalk_preview.mp4")
film([load("approach", f) for f in range(2 * T)] + [load("approach", 2 * T - 1)] * 10, "StalkWalk_approach.mp4")

show = [84, 0, 8, 17, 26, 34, 42, 52, 62, 70]
w, h = 220, 298
S = Image.new("RGB", (5 * w, 4 * (h + 20)), (14, 15, 18))
for i, f in enumerate(show):
    r, c = i // 5, i % 5
    for k, v in enumerate(("front", "side")):
        im = load(v, f)
        im = im.crop(((im.width - 340) // 2, 0, (im.width + 340) // 2, 460)).resize((w, h), Image.LANCZOS)
        S.paste(im, (c * w, (2 * r + k) * (h + 20)))
    s = (f + S0) % T
    up = [n for n, (a, b) in AIR.items() if a <= s < b]
    ImageDraw.Draw(S).text((c * w + 6, 2 * r * (h + 20) + h + 2), f"{((f - 84) % T) / 30:.1f} s  {up[0] + ' up' if up else 'both planted'}", font=F(13), fill=(255, 150, 120) if up else (190, 190, 190))
S.save(os.path.join(OUT, "StalkWalk_frames.png"))

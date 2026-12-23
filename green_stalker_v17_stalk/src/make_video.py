"""Puts the rendered frames (preview.py: views player and body) side by side into Stalk_preview.mp4, and a contact sheet.

    python make_video.py <frames_dir> <preview_dir>
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
load = lambda v, f: Image.open(f"{SRC}/{v}_{f + 100:03d}.png").convert("RGB")


def panel(f):
    a, b = load("player", f), load("body", max(f, 0))
    im = Image.new("RGB", (a.width + b.width, a.height + 40), (14, 15, 18))
    im.paste(a, (0, 0)); im.paste(b, (a.width, 0))
    d = ImageDraw.Draw(im)
    d.text((12, a.height + 10), "What the player sees" + (f"   {f / 30:.1f} s" if f >= 0 else "   light off"), font=F(16), fill=(225, 225, 225))
    d.text((a.width + 12, a.height + 10), "Same moment, from its left", font=F(16), fill=(170, 170, 170))
    return im


seq = ([-1] * 25 + list(range(61)) + [60] * 40) * 2
with tempfile.TemporaryDirectory() as t:
    cache = {}
    for i, k in enumerate(seq):
        cache.setdefault(k, None)
        cache[k] = cache[k] or panel(k)
        cache[k].save(f"{t}/{i:04d}.png", compress_level=1)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{t}/%04d.png", "-c:v", "libx264", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OUT, "Stalk_preview.mp4")], check=True)

show = [0, 15, 25, 35, 60]
w, h = load("player", 0).size
S = Image.new("RGB", (len(show) * 300, 368 + 450))
for i, f in enumerate(show):
    a, b = load("player", f).resize((300, 368), Image.LANCZOS), load("body", f).resize((300, 450), Image.LANCZOS)
    S.paste(a, (i * 300, 0)); S.paste(b, (i * 300, 368))
    ImageDraw.Draw(S).text((i * 300 + 8, 6), f"{f / 30:.1f} s", font=F(15), fill=(255, 230, 120))
S.save(os.path.join(OUT, "Stalk_frames.png"))

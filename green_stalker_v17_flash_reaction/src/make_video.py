"""Puts the rendered frames (preview.py) side by side into preview/FlashReact_preview.mp4 and a contact sheet.

    python make_video.py <frames_dir> <preview_dir>
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)


def panel(f, note):
    a = Image.open(f"{SRC}/headfront_{f + 100:03d}.png").convert("RGB")
    b = Image.open(f"{SRC}/three_{max(f, 0) + 100:03d}.png").convert("RGB")
    im = Image.new("RGB", (a.width + b.width, a.height + 40), (14, 15, 18))
    im.paste(a, (0, 0)); im.paste(b, (a.width, 0))
    d = ImageDraw.Draw(im)
    d.text((12, a.height + 10), f"What the player sees   {max(f, 0) / 30:.2f} s   {note}", font=F(16), fill=(225, 225, 225))
    d.text((a.width + 12, a.height + 10), "Same moment, plain light", font=F(16), fill=(170, 170, 170))
    return im


seq = []
for _ in range(2):
    seq += [(-1, "")] * 20 + [(f, "") for f in range(31)] + [(30, "")] * 20
seq += [(-1, "quarter speed")] * 15 + [(f, "quarter speed") for f in range(31) for _ in range(4)] + [(30, "quarter speed")] * 20
with tempfile.TemporaryDirectory() as t:
    cache = {}
    for i, k in enumerate(seq):
        if k not in cache:
            cache[k] = panel(*k)
        cache[k].save(f"{t}/{i:04d}.png", compress_level=1)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{t}/%04d.png", "-c:v", "libx264", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OUT, "FlashReact_preview.mp4")], check=True)

show = [0, 1, 2, 4, 6, 9, 13, 17, 21, 30]
a = [Image.open(f"{SRC}/headfront_{f + 100:03d}.png").convert("RGB").crop((60, 40, 480, 460)).resize((300, 300), Image.LANCZOS) for f in show]
S = Image.new("RGB", (5 * 300, 2 * 300))
for i, (f, im) in enumerate(zip(show, a)):
    ImageDraw.Draw(im).text((8, 6), f"{f / 30:.2f} s", font=F(15), fill=(255, 230, 120))
    S.paste(im, (i % 5 * 300, i // 5 * 300))
S.save(os.path.join(OUT, "FlashReact_frames.png"))

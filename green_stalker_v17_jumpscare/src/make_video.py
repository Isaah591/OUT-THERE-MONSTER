"""Puts the rendered frames (preview.py: player 1280x720, side 640x360) together.

    python make_video.py <frames_dir> <preview_dir>

Jumpscare_preview.mp4   the player's view twice at real speed (a still lead-in, then black, as in the game), then once at a sixth of the
                        speed with the side view in the corner
Jumpscare_frames.png    the key moments, player's view and side
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
T = 42
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
load = lambda v, f: Image.open(f"{SRC}/{v}_{f + 100:03d}.png").convert("RGB")
STAGE = [(0, "Hold"), (6, "Coil"), (14, "Freeze"), (16, "Launch"), (22, "Impact"), (25, "Final hold")]
stage = lambda f: [n for a, n in STAGE if f >= a][-1]


def label(im, text, size=20, at=(18, 14)):
    d = ImageDraw.Draw(im)
    b = d.textbbox(at, text, font=F(size))
    d.rectangle((b[0] - 8, b[1] - 6, b[2] + 8, b[3] + 6), fill=(0, 0, 0))
    d.text(at, text, font=F(size), fill=(225, 225, 225))
    return im


def slow(f):
    im, s = load("player", f), load("side", f).crop((0, 0, 640, 360)).resize((480, 270), Image.LANCZOS)
    im.paste((0, 0, 0), (im.width - 488, im.height - 278, im.width, im.height))
    im.paste(s, (im.width - 484, im.height - 274))
    return label(im, f"Slow motion   {f / 30:.2f} s   {stage(f)}")


P = [load("player", f) for f in range(T + 1)]
black = Image.new("RGB", P[0].size)
real = [P[0]] * 20 + P + [black] * 24
seq = real + real + [im for f in range(T + 1) for im in [slow(f)] * 6] + [slow(T)] * 20
with tempfile.TemporaryDirectory() as t:
    for i, im in enumerate(seq):
        im.save(f"{t}/{i:04d}.jpg", quality=96)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{t}/%04d.jpg", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", os.path.join(OUT, "Jumpscare_preview.mp4")], check=True)

show = [0, 15, 18, 20, 21, 22, 24, 42]
w, h = 480, 270
S = Image.new("RGB", (4 * w, 4 * h), (14, 15, 18))
for i, f in enumerate(show):
    r, c = i // 4, i % 4
    S.paste(label(load("player", f).resize((w, h), Image.LANCZOS), f"{f / 30:.2f} s  {stage(f)}", 14, (10, 8)), (c * w, 2 * r * h))
    S.paste(load("side", f).resize((w, h), Image.LANCZOS), (c * w, (2 * r + 1) * h))
S.save(os.path.join(OUT, "Jumpscare_frames.png"))

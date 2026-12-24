"""Puts the rendered frames (preview.py: player and side, 960x540, frames 0-27) together.

    python make_video.py <frames_dir> <preview_dir>

JumpscareV2_player_view.mp4   what the player sees: three times at real speed (a still lead-in, then black, as in the game), then slow motion
JumpscareV2_side_view.mp4     the same from the side
JumpscareV2_frames.png        the key moments, player's view above side view
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
T, SLOW = 27, 8
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
load = lambda v, f: Image.open(f"{SRC}/{v}_{f + 100:03d}.png").convert("RGB")
STAGE = [(0, "Standing"), (4, "Rush"), (7, "Impact"), (13, "In your face")]
stage = lambda f: [n for a, n in STAGE if f >= a][-1]


def label(im, text, size=20, at=(18, 14)):
    im = im.copy()
    d = ImageDraw.Draw(im)
    b = d.textbbox(at, text, font=F(size))
    d.rectangle((b[0] - 8, b[1] - 6, b[2] + 8, b[3] + 6), fill=(0, 0, 0))
    d.text(at, text, font=F(size), fill=(225, 225, 225))
    return im


for v in ("player", "side"):
    P = [load(v, f) for f in range(T + 1)]
    end = [Image.new("RGB", P[0].size)] * 24 if v == "player" else [P[-1]] * 24
    seq = []
    for lead in (40, 25, 32):                                  # uneven, so the attack is not in time with the last one
        seq += [P[0]] * lead + P + end
    seq += [im for f in range(T + 1) for im in [label(P[f], f"Slow motion   {f / 30:.2f} s   {stage(f)}")] * SLOW]
    seq += seq[-1:] * 20
    with tempfile.TemporaryDirectory() as t:
        for i, im in enumerate(seq):
            im.save(f"{t}/{i:04d}.jpg", quality=96)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{t}/%04d.jpg", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", os.path.join(OUT, f"JumpscareV2_{v}_view.mp4")], check=True)

show = [0, 5, 6, 7, 8, 10, 16, 27]
w, h = 480, 270
S = Image.new("RGB", (4 * w, 4 * h), (14, 15, 18))
for i, f in enumerate(show):
    r, c = i // 4, i % 4
    S.paste(label(load("player", f).resize((w, h), Image.LANCZOS), f"{f / 30:.2f} s  {stage(f)}", 14, (10, 8)), (c * w, 2 * r * h))
    S.paste(load("side", f).resize((w, h), Image.LANCZOS), (c * w, (2 * r + 1) * h))
S.save(os.path.join(OUT, "JumpscareV2_frames.png"))

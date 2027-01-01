"""python make_video.py <frames folder> <preview folder>      puts the frames from look.py together (player 0-90, shake 18-32, lead 1-36, side 0-90)"""
import math, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import jumpscare as J
N, SLOW = round(J.T * J.FPS), 6
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
BEATS = [(0, "still charging"), (J.RUSH, "the lunge"), (J.IMPACT, "the face hits"), (.35, "in your face"), (1.38, "the last bite")]
stage = lambda f: [n for a, n in BEATS if f / J.FPS >= a - 1e-6][-1]


def label(im, text, size=20):
    im = im.copy()
    at, d = (size, im.height - 2 * size), ImageDraw.Draw(im)
    b = d.textbbox(at, text, font=F(size))
    d.rectangle((b[0] - 8, b[1] - 6, b[2] + 8, b[3] + 6), fill=(0, 0, 0))
    d.text(at, text, font=F(size), fill=(225, 225, 225))
    return im


def video(seq, path):
    with tempfile.TemporaryDirectory() as t:
        done = {}
        for i, im in enumerate(seq):
            if id(im) in done:
                os.link(done[id(im)], f"{t}/{i:04d}.jpg")
            else:
                im.save(f"{t}/{i:04d}.jpg", quality=96)
                done[id(im)] = f"{t}/{i:04d}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(J.FPS), "-i", f"{t}/%04d.jpg", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], check=True)


def main(src, out):
    load = lambda v, f: Image.open(f"{src}/{v}_{f:03d}.png").convert("RGB")
    still = [load("player", f) for f in range(N + 1)]
    shaken = [load("shake", f) if 18 <= f <= 32 else still[f] for f in range(N + 1)]
    lead = [load("lead", f) for f in range(36, 0, -1)]
    side = [load("side", f) for f in range(N + 1)]
    slow = lambda P: [im for f in range(N + 1) for im in [label(P[f], f"Slow motion   {f / J.FPS:.2f} s   {stage(f)}")] * SLOW]
    black = Image.new("RGB", still[0].size)
    alone = [label(im, "The animation alone, without the camera jolt") for im in lead + still]
    video([black] * 30 + (lead + shaken + [black] * 54) * 2 + alone + [black] * 40 + slow(still) + [still[-1]] * 40, f"{out}/1_PlayersView.mp4")
    video(([side[0]] * 30 + side + [side[-1]] * 40) * 3 + slow(side) + [side[-1]] * 40, f"{out}/2_SideView.mp4")
    w, h, n, every = 400, 225, 6, list(range(0, N + 1, 2))
    S = Image.new("RGB", (n * w, 2 * h * math.ceil(len(every) / n)), (14, 15, 18))
    for i, f in enumerate(every):
        r, c = divmod(i, n)
        S.paste(label(still[f].resize((w, h), Image.LANCZOS), f"{f / J.FPS:.2f} s   {stage(f)}", 13), (c * w, 2 * r * h))
        S.paste(side[f].resize((w, h), Image.LANCZOS), (c * w, (2 * r + 1) * h))
    S.save(f"{out}/3_FrameByFrame.png")


if __name__ == "__main__":
    main(*sys.argv[1:3])

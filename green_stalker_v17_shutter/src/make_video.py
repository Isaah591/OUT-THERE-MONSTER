"""The rough motion as one labelled video: normal speed, then half speed.   python make_video.py <frame dir> <out.mp4>"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]
F = lambda s: ImageFont.load_default(size=s)
N = [(0, "Shutter starts to fall"), (6, "Reaches"), (14, "1. Catch: one hand, slight lean"), (18, "2. One-handed struggle"), (51, "2. One hand forces it up"), (73, "3. Second hand comes in"),
     (80, "3. Both hands load up"), (87, "4. Explosive two-handed lift"), (93, "5. Thrown open"), (96, "Your approved jumpscare")]
fr = len([n for n in os.listdir(D) if n.startswith("side_")])
w, h = Image.open(f"{D}/side_000.png").size
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * w}x{h + 70}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for rep, name in ((1, "normal speed"), (2, "half speed")):
    for f in range(fr):
        I = Image.new("RGB", (2 * w, h + 70), (18, 19, 21))
        I.paste(Image.open(f"{D}/player_{f:03d}.png").convert("RGB"), (0, 70))
        I.paste(Image.open(f"{D}/side_{f:03d}.png").convert("RGB"), (w, 70))
        d = ImageDraw.Draw(I)
        d.text((14, 8), [t for a, t in N if a <= f][-1], font=F(27), fill=(255, 205, 90))
        d.text((14, 42), f"What the player sees      {f / 30:.2f} s, {name}", font=F(19), fill=(215, 215, 210))
        d.text((w + 14, 8), "ROUGH MOVEMENT, NOT THE FINAL ANIMATION", font=F(27), fill=(235, 235, 230))
        d.text((w + 14, 42), "Side view, wall cut away", font=F(19), fill=(215, 215, 210))
        n = rep * (10 if f in (0, fr - 1) else 1)
        for _ in range(n):
            ff.stdin.write(I.tobytes())
ff.stdin.close()
ff.wait()

"""The rough motion as one labelled video: normal speed twice, then a third of the speed.   python make_video.py <frame dir> <out.mp4>"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]
F = lambda s: ImageFont.load_default(size=s)
N = [(0, "Before: his head is hidden by the doorway"), (6, "Shutter falls, he drops behind it"), (15, "1. Catch: reaches down with one arm"), (20, "2. One-handed struggle"), (34, "2. One hand forces it up"),
     (41, "2. One hand is not enough"), (45, "3. Second hand grips: the trigger"), (46, "4. Throws it up with both arms"), (50, "5. Fully open: his face"), (54, "Your approved jumpscare")]
fr = len([n for n in os.listdir(D) if n.startswith("side_")])
w, h = Image.open(f"{D}/side_000.png").size
top = 70 + h % 2                                                           # the encoder wants an even height
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * w}x{h + top}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for rep, name in ((1, "normal speed"), (1, "normal speed"), (3, "slowed down 3 times")):
    for f in range(fr):
        I = Image.new("RGB", (2 * w, h + top), (18, 19, 21))
        I.paste(Image.open(f"{D}/player_{f:03d}.png").convert("RGB"), (0, top))
        I.paste(Image.open(f"{D}/side_{f:03d}.png").convert("RGB"), (w, top))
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

"""The rough motion as one labelled video: normal speed twice, then slowed down 4 times; 60 frames a second.   python make_video.py <frame dir> <out.mp4> <rough_motion_every_frame.json>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]
F = lambda s: ImageFont.load_default(size=s)
ZERO = 28                                                                # frame of his first movement: 0.00 s
N = [(0, "The shutter falls. Arms at rest"), (29, "1. HE STOPS IT at 2 studs"), (34, "2. Its weight forces him down"), (41, "2. Fights it with legs, back and shoulder"), (69, "2. It drags his shoulder down"), (84, "2. Works it a little higher"),
     (115, "2. Still holding as the second hand comes"), (129, "3. SECOND HAND GRIPS"), (131, "4. Throws it up with his whole body"), (156, "5. Fully open: his face"), (179, "Your approved jumpscare")]
edge = {int(k): v["edge"] for k, v in json.load(open(sys.argv[3])).items()}
fr = len([n for n in os.listdir(D) if n.startswith("side_")])
w, h = Image.open(f"{D}/side_000.png").size
top = 70 + h % 2                                                           # the encoder wants an even height
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * w}x{h + top}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for rep, name in ((1, "normal speed"), (1, "normal speed"), (4, "slowed down 4 times")):
    for f in range(fr):
        I = Image.new("RGB", (2 * w, h + top), (18, 19, 21))
        I.paste(Image.open(f"{D}/player_{f:03d}.png").convert("RGB"), (0, top))
        I.paste(Image.open(f"{D}/side_{f:03d}.png").convert("RGB"), (w, top))
        d = ImageDraw.Draw(I)
        d.text((14, 8), [t for a, t in N if a <= f][-1], font=F(27), fill=(255, 205, 90))
        d.text((14, 42), f"What the player sees      {(f - ZERO) / 60:.2f} s, {name}", font=F(19), fill=(215, 215, 210))
        d.text((w + 14, 8), "ROUGH MOVEMENT, NOT THE FINAL ANIMATION", font=F(27), fill=(235, 235, 230))
        d.text((w + 14, 42), f"Side view, wall cut away      shutter at {edge.get(f, 8.1):.1f} studs", font=F(19), fill=(215, 215, 210))
        n = rep if 0 < f < fr - 1 else 20 + rep
        for _ in range(n):
            ff.stdin.write(I.tobytes())
ff.stdin.close()
ff.wait()

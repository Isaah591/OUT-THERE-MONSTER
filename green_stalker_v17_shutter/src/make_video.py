"""One ending as a labelled video: normal speed twice, then slowed down 4 times; 60 frames a second.

    python make_video.py <fail|safe> <frame dir> <motion_every_frame .json> <out.mp4>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
end, D, data, out = sys.argv[1:5]
F = lambda s: ImageFont.load_default(size=s)
ZERO = 0                                                                 # the clock is the animation's own: 0.00 s is when the shutter starts to fall
N = [(0, "The shutter falls. Arms at rest"), (31, "1. HE STOPS IT at 2 studs"), (36, "2. One arm slowly forces it up")]
N += [(112, "3. Second hand comes, still pushing"), (129, "3. SECOND HAND GRIPS"), (131, "4. Hurls it open with his whole body"), (148, "4. Fully open, arms overhead"), (163, "5. His face"), (179, "Your approved jumpscare")] if end == "fail" else \
     [(112, "2. Still pushing: nearly there"), (127, "3. HIS HAND SLIPS OFF"), (131, "4. The shutter drops"), (139, "5. SLAMMED SHUT: the player survives")]
name = "ENDING B: THE MONSTER WINS" if end == "fail" else "ENDING A: THE PLAYER WINS"
edge = {int(k): v["edge"] for k, v in json.load(open(data)).items()}
fr = len([n for n in os.listdir(D) if n.startswith("side_")])
w, h = Image.open(f"{D}/side_000.png").size
top = 70 + h % 2                                                         # the encoder wants an even height
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * w}x{h + top}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for rep, speed in ((1, "normal speed"), (1, "normal speed"), (4, "slowed down 4 times")):
    for f in range(fr):
        I = Image.new("RGB", (2 * w, h + top), (18, 19, 21))
        I.paste(Image.open(f"{D}/player_{f:03d}.png").convert("RGB"), (0, top))
        I.paste(Image.open(f"{D}/side_{f:03d}.png").convert("RGB"), (w, top))
        d = ImageDraw.Draw(I)
        d.text((14, 8), [t for a, t in N if a <= f][-1], font=F(27), fill=(255, 205, 90))
        d.text((14, 42), f"What the player sees      {(f - ZERO) / 60:.2f} s of the animation, {speed}", font=F(19), fill=(215, 215, 210))
        d.text((w + 14, 8), f"{name}", font=F(27), fill=(255, 150, 135) if end == "fail" else (150, 225, 175))
        d.text((w + 14, 42), f"Side view, wall cut away      shutter at {edge.get(f, 8.1):.1f} studs", font=F(19), fill=(215, 215, 210))
        n = rep if 0 < f < fr - 1 else 20 + rep
        for _ in range(n):
            ff.stdin.write(I.tobytes())
ff.stdin.close()
ff.wait()

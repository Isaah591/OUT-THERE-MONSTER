"""One ending as a labelled video: normal speed twice, then slowed down 4 times; 60 frames a second.

    python make_video.py <fail|safe> <frames of look.py> <out.mp4>

The approved jumpscare after ending B is shown with every second frame, at normal speed only.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
import closecall as K
end, D, out = sys.argv[1:4]
F = {s: ImageFont.load_default(size=s) for s in (19, 27)}
N = [(0, "The shutter falls. He stands completely still"), (31, "1. RIGHT ARM CROSSES HIM, claw hooks on his left"), (38, "2. The claw slides across to his right side")]
N += [(112, "3. Second claw comes, still sliding"), (130, "3. SECOND CLAW GRIPS"), (131, "4. Hurls it open with his whole body"), (148, "4. Fully open, arms overhead"), (163, "5. His face"), (179, "Your approved jumpscare")] if end == "fail" else \
     [(112, "2. Almost at his right side"), (127, "3. HIS CLAW LOSES ITS GRIP"), (131, "4. The shutter drops"), (139, "5. SLAMMED SHUT: the player survives")]
name = "ENDING B: THE MONSTER WINS" if end == "fail" else "ENDING A: THE PLAYER WINS"
LAST = K.LAST + (76 if end == "fail" else 0)
w, h, top = 720, 405, 71


def view(v, f):
    e, f = ("safe", f) if f <= K.SPLIT else (end, f if f <= K.LAST else K.LAST + 1 + (f - K.LAST - 1) // 2 * 2)
    I = Image.open(f"{D}/{e}_{v}_{f:03d}.png").convert("RGB")
    return I if I.size == (w, h) else I.resize((w, h), Image.LANCZOS)


PIC = {(v, f): view(v, f) for f in range(LAST + 1) for v in ("player", "left")}
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * w}x{h + top}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for rep, speed in ((1, "normal speed"), (1, "normal speed"), (4, "slowed down 4 times")):
    stop = LAST if rep == 1 else K.LAST
    for f in range(stop + 1):
        I = Image.new("RGB", (2 * w, h + top), (18, 19, 21))
        I.paste(PIC["player", f], (0, top))
        I.paste(PIC["left", f], (w, top))
        d = ImageDraw.Draw(I)
        d.text((14, 8), [t for a, t in N if a <= f][-1], font=F[27], fill=(255, 205, 90))
        d.text((14, 42), f"What the player sees      {f / 60:.2f} s, {speed}", font=F[19], fill=(215, 215, 210))
        d.text((w + 14, 8), name, font=F[27], fill=(255, 150, 135) if end == "fail" else (150, 225, 175))
        d.text((w + 14, 42), f"Seen from his left, wall cut away      shutter at {K.HEIGHT[end][min(f, K.LAST)]:.1f} studs", font=F[19], fill=(215, 215, 210))
        for _ in range(rep if 0 < f < stop else 20 + rep):
            ff.stdin.write(I.tobytes())
ff.stdin.close()
assert ff.wait() == 0
print("[video]", out, os.path.getsize(out) // 1024, "KB")

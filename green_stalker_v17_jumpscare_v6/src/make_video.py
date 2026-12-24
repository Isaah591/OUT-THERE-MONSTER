"""Puts the rendered frames together, and shakes the camera with scripts/JumpscareCameraShake.lua itself (run here by lupa).

    python make_video.py <frames_dir> <preview_dir>

Needs, from preview.py:   player frames 0-30 at PW x PH with a field of view WIDE times the player's (the margin is for the shake), side frames 960x540.

JumpscareV6_player_view.mp4      what the player sees at real speed: twice the animation alone, twice with the camera jolt; then the animation alone in slow motion
JumpscareV6_side_view.mp4        the same attack from the side: three times at real speed, then slow motion
JumpscareV6_frame_by_frame.mp4   every frame for half a second, player's view above side view
JumpscareV6_every_frame.png      the same as one picture
"""
import math, os, subprocess, sys, tempfile
import numpy as np
import lupa.lua51 as lupa
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumpscare as J

T, SLOW, W, H, PW, PH = J.T, 6, 960, 540, 1080, 720
WIDE = PH / H                      # 1.33333: give this to preview.py
TAN = lambda f: math.tan(math.radians(J.CAM_FOV[0] + (J.CAM_FOV[1] - J.CAM_FOV[0]) * J.share(f)) / 2)
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
HERE = os.path.dirname(os.path.abspath(__file__))
stage = lambda f: [n for a, n in J.BEATS if f >= a][-1]


def shake_script():
    lua = lupa.LuaRuntime()
    lua.execute('game = {GetService = function() return {} end}')
    return lua.eval("function(c) return assert(loadstring(c))() end")(open(os.path.join(HERE, "..", "scripts", "JumpscareCameraShake.lua")).read()).offsetAt


def turned(angles, tan):
    """Where each pixel of the player's picture lies in the wide picture, for a camera turned by up, side, roll (CFrame.Angles)."""
    x, y, z = (math.radians(a) for a in angles)
    c, s = math.cos, math.sin
    R = (np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]]) @ np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]) @ np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]))
    v, u = np.mgrid[0:H, 0:W]
    k = 2 * tan / H
    d = np.stack([(u + 0.5 - W / 2) * k, -(v + 0.5 - H / 2) * k, -np.ones_like(u, float)], -1) @ R.T
    k = 2 * tan * WIDE / PH
    return -d[..., 1] / -d[..., 2] / k + PH / 2 - 0.5, d[..., 0] / -d[..., 2] / k + PW / 2 - 0.5


def neon(im):
    """The soft halo Studio's Neon material gives the pupils: the pure red pixels, blurred and added."""
    hot = (im[..., 0] > 225) & (im[..., 1] < 150) & (im[..., 2] < 135)
    halo = 2.2 * gaussian_filter(hot.astype(float), 5) + 1.2 * gaussian_filter(hot.astype(float), 11)
    return (im + halo[..., None] * np.array([255, 26, 14])).clip(0, 255)


def view(im, angles, f):
    r, c = turned(angles, TAN(f))
    assert r.min() >= 0 and c.min() >= 0 and r.max() <= PH - 1 and c.max() <= PW - 1, f"the margin is too small: rows {r.min():.0f} {r.max():.0f} columns {c.min():.0f} {c.max():.0f}"
    return Image.fromarray(np.stack([map_coordinates(im[..., i], [r, c], order=1) for i in range(3)], -1).round().clip(0, 255).astype(np.uint8))


def label(im, text, size=20):
    """In the bottom left corner: at the top it would hide an eye."""
    im = im.copy()
    at = size, im.height - 2 * size
    d = ImageDraw.Draw(im)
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
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{t}/%04d.jpg", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], check=True)


def main(src, out):
    load = lambda v, f: Image.open(f"{src}/{v}_{f + 100:03d}.png").convert("RGB")
    offset = shake_script()
    wide = [neon(np.asarray(load("player", f), float)) for f in range(T + 1)]
    still = [view(im, (0, 0, 0), f) for f, im in enumerate(wide)]
    shaken = [view(im, offset(f / 30), f) for f, im in enumerate(wide)]
    side = [load("side", f) for f in range(T + 1)]
    slow = lambda P: [im for f in range(T + 1) for im in [label(P[f], f"Slow motion   {f / 30:.2f} s   {stage(f)}")] * SLOW]
    black = Image.new("RGB", (W, H))
    seq = []
    for P, text, leads in ((still, "Animation only", (40, 26)), (shaken, "With the camera jolt", (40, 30))):
        for lead in leads:                                              # uneven, so the attack is not in time with the last one
            t = label(P[0], text)
            seq += [t] * lead + P + [black] * 24
    video(seq + slow(still) + [still[-1]] * 20, os.path.join(out, "JumpscareV6_player_view.mp4"))
    seq = []
    for lead in (40, 26, 32):
        seq += [side[0]] * lead + side + [side[-1]] * 20
    video(seq + slow(side) + [side[-1]] * 20, os.path.join(out, "JumpscareV6_side_view.mp4"))
    name = lambda f: f"Frame {f} of {T}   {f / 30:.2f} s   {stage(f)}"
    pair = []
    for f in range(T + 1):
        p = Image.new("RGB", (W, 2 * H))
        p.paste(label(still[f], name(f)), (0, 0))
        p.paste(side[f], (0, H))
        pair.append(p)
    video([im for im in pair for _ in range(15)] + [pair[-1]] * 15, os.path.join(out, "JumpscareV6_frame_by_frame.mp4"))
    w, h, n = 400, 225, 6
    S = Image.new("RGB", (n * w, 2 * h * math.ceil((T + 1) / n)), (14, 15, 18))
    for f in range(T + 1):
        r, c = divmod(f, n)
        S.paste(label(still[f].resize((w, h), Image.LANCZOS), f"{f}   {f / 30:.2f} s   {stage(f)}", 13), (c * w, 2 * r * h))
        S.paste(side[f].resize((w, h), Image.LANCZOS), (c * w, (2 * r + 1) * h))
    S.save(os.path.join(out, "JumpscareV6_every_frame.png"))


if __name__ == "__main__":
    main(*sys.argv[1:3])

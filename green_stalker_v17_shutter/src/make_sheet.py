"""Labelled review images from the renders.   python make_sheet.py <render dir> <preview dir>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from poses import POSES
D, O = sys.argv[1:3]
F = lambda s: ImageFont.load_default(size=s)
V = (("player", "What the player sees"), ("ghost", "Same view, shutter see-through"), ("side", "From his right side, wall cut away"))
w, h, top, bar = 960, 540, 56, 50
S = Image.new("RGB", (w * 3, top + len(POSES) * (h + bar)), (18, 19, 21))
d = ImageDraw.Draw(S)
for c, (v, t) in enumerate(V):
    d.text((c * w + 18, 12), t, font=F(28), fill=(235, 235, 230))
for r, (n, p) in enumerate(POSES.items()):
    y = top + r * (h + bar)
    text = f"{p['time']}   {p['title']}   (bottom edge at {p['edge']} studs)"
    d.text((18, y + 9), text, font=F(26), fill=(255, 205, 90))
    for c, (v, _) in enumerate(V):
        S.paste(Image.open(f"{D}/{v}_{n}.png").convert("RGB").resize((w, h), Image.LANCZOS), (c * w, y + bar))
    I = Image.new("RGB", (1280, 768), (18, 19, 21))
    I.paste(Image.open(f"{D}/player_{n}.png").convert("RGB"), (0, 48))
    ImageDraw.Draw(I).text((16, 9), text, font=F(25), fill=(255, 205, 90))
    I.save(f"{O}/PlayerView_{p['frame']}_{p['time'].replace(' s', 's')}_{n}.png")
S.save(f"{O}/Overview_all_poses.png")

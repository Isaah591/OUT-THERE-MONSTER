"""Labelled review images from the renders.   python make_sheet.py <render dir> <preview dir>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from poses import MAIN, POSES
D, O = sys.argv[1:3]
F = lambda s: ImageFont.load_default(size=s)
V = (("player", "What the player sees"), ("side", "Side view, wall cut away"), ("inside", "From behind him, shutter see-through"))
w, h, top, bar = 1100, 619, 60, 56
S = Image.new("RGB", (w * 3, top + len(MAIN) * (h + bar)), (18, 19, 21))
d = ImageDraw.Draw(S)
for c, (v, t) in enumerate(V):
    d.text((c * w + 18, 12), t, font=F(32), fill=(235, 235, 230))
for r, n in enumerate(MAIN):
    p, y = POSES[n], top + r * (h + bar)
    d.text((18, y + 9), f"{p['title']}      {p['time']}, shutter's bottom edge at {p['edge']} studs", font=F(31), fill=(255, 205, 90))
    for c, (v, _) in enumerate(V):
        I = Image.open(f"{D}/{v}_{n}.png").convert("RGB")
        S.paste(I.resize((w, h), Image.LANCZOS), (c * w, y + bar))
S.save(f"{O}/Movement_Overview.png")

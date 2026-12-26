"""Labelled moments of the rough motion.   python make_sheet.py <render dir> <out.png>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]
F = lambda s: ImageFont.load_default(size=s)
M = [(24, "Shutter falling, arms at rest"), (28, "Still at rest: 1/20 s before"), (31, "THE HIT: stopped at 2 studs"), (36, "Its weight forces him down"), (52, "He forces it up"),
     (62, "It pushes him back down"), (89, "Slowly gaining ground"), (96, "Losing ground, second hand coming"), (100, "SECOND HAND GRIPS"), (103, "Explodes up from the legs"), (108, "One heave: legs, back, both arms"), (115, "Fully open: his face")]
if __name__ == "__main__":
    w, h, bar, n = 800, 450, 74, 4
    S = Image.new("RGB", (w * n, (2 * h + bar) * (len(M) // n)), (18, 19, 21))
    d = ImageDraw.Draw(S)
    for i, (f, t) in enumerate(M):
        x, y = i % n * w, i // n * (2 * h + bar)
        d.text((x + 14, y + 8), t, font=F(28), fill=(255, 205, 90))
        d.text((x + 14, y + 44), f"{f / 60:.2f} s     top: what the player sees, below: from the side", font=F(20), fill=(215, 215, 210))
        for k, v in enumerate(("player", "side")):
            S.paste(Image.open(f"{D}/{v}_{f:03d}.png").convert("RGB").resize((w - 6, h - 6), Image.LANCZOS), (x + 3, y + bar + k * h))
    S.save(out)

"""Labelled moments of the rough motion.   python make_sheet.py <render dir> <out.png>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]
F = lambda s: ImageFont.load_default(size=s)
ZERO = 28                                                                # frame of his first movement: 0.00 s
M = [(28, "Arms at rest, not a hint"), (31, "THE HIT: stopped at 2 studs"), (36, "Its weight forces him down"), (53, "Gets his legs under it"), (65, "Heaves with back and shoulder"),
     (76, "It drags his shoulder down"), (110, "Legs again: a little higher"), (122, "Still holding, second hand comes"), (130, "SECOND HAND GRIPS"), (143, "EXPLODES: legs, hips, back"), (156, "Thrown fully open"), (178, "His face")]
if __name__ == "__main__":
    w, h, bar, n = 800, 450, 74, 4
    S = Image.new("RGB", (w * n, (2 * h + bar) * (len(M) // n)), (18, 19, 21))
    d = ImageDraw.Draw(S)
    for i, (f, t) in enumerate(M):
        x, y = i % n * w, i // n * (2 * h + bar)
        d.text((x + 14, y + 8), t, font=F(28), fill=(255, 205, 90))
        d.text((x + 14, y + 44), f"{(f - ZERO) / 60:.2f} s     top: what the player sees, below: from the side", font=F(20), fill=(215, 215, 210))
        for k, v in enumerate(("player", "side")):
            S.paste(Image.open(f"{D}/{v}_{f:03d}.png").convert("RGB").resize((w - 6, h - 6), Image.LANCZOS), (x + 3, y + bar + k * h))
    S.save(out)

"""The storyboard: the shared part, then each ending.   python make_sheet.py <renders fail> <renders safe> <out.png>"""
import sys
from PIL import Image, ImageDraw, ImageFont
fail, safe, out = sys.argv[1:4]
F = lambda s: ImageFont.load_default(size=s)
ZERO = 0                                                                 # the clock is the animation's own: 0.00 s is when the shutter starts to fall
ROWS = [("THE SAME IN BOTH ENDINGS: the catch", fail, [(28, "Arms at rest, not a hint"), (30, "1/60 s before the hit: no hand yet"), (31, "THE HIT: stopped at 2 studs"), (36, "Its whole weight is on one arm")]),
        ("THE SAME IN BOTH ENDINGS: one arm slowly forces it up", fail, [(56, "Pushes from the legs"), (72, "Back and shoulder follow"), (88, "Up again, a little higher"), (104, "Slowly winning")]),
        ("ENDING A: the player wins", safe, [(120, "Still forcing it up, one hand"), (129, "HIS HAND SLIPS OFF"), (135, "Nothing holds it: it drops"), (139, "SLAMMED SHUT")]),
        ("ENDING B: the monster wins", fail, [(114, "Still pushing, second hand comes"), (122, "No pause: the shutter keeps rising"), (130, "SECOND HAND GRIPS"), (138, "EXPLODES: legs, hips, back")]),
        ("ENDING B: the throw", fail, [(144, "Leaves his hands"), (148, "Fully open"), (155, "Arms overhead"), (178, "His face")])]
w, h, bar, head, n = 800, 450, 74, 58, 4
S = Image.new("RGB", (w * n, (2 * h + bar + head) * len(ROWS)), (18, 19, 21))
d = ImageDraw.Draw(S)
for j, (title, D, M) in enumerate(ROWS):
    y = j * (2 * h + bar + head)
    d.rectangle((0, y, w * n, y + head - 6), fill=(120, 40, 34) if "B:" in title else (38, 92, 62) if "A:" in title else (58, 62, 70))
    d.text((14, y + 8), title, font=F(32), fill=(245, 245, 240))
    y += head
    for i, (f, t) in enumerate(M):
        x = i * w
        d.text((x + 14, y + 8), t, font=F(28), fill=(255, 205, 90))
        d.text((x + 14, y + 44), f"{(f - ZERO) / 60:.2f} s     top: what the player sees, below: from the side", font=F(20), fill=(215, 215, 210))
        for k, v in enumerate(("player", "side")):
            S.paste(Image.open(f"{D}/{v}_{f:03d}.png").convert("RGB").resize((w - 6, h - 6), Image.LANCZOS), (x + 3, y + bar + k * h))
S.resize((S.width * 3 // 4, S.height * 3 // 4), Image.LANCZOS).save(out)

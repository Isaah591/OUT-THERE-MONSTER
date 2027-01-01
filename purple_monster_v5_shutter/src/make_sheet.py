"""The storyboard: the shared part, then each ending.   python make_sheet.py <frames of look.py> <out.png>"""
import sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]
F = lambda s: ImageFont.load_default(size=s)
ROWS = [("THE SAME IN BOTH ENDINGS: the catch", "safe", [(28, "Standing still, not a hint"), (30, "1/60 s before the hit"), (31, "RIGHT ARM CROSSES, claw hooks it"), (44, "The door sits inside his claw")]),
        ("THE SAME IN BOTH ENDINGS: the claw drags across to his right side and forces it up", "safe", [(56, "It starts to slide"), (70, "Slowly, without stopping"), (84, "Getting to the middle"), (100, "The shutter keeps rising")]),
        ("CLOSE-UP: the claw holds the door, and the arm behind it", "safe", [(31, "Hooked on, on his left"), (56, "The claw starts to drag"), (80, "In the middle"), (120, "At his right side")], (("claw", "ghost"), "close to the claw", "through a see-through door")),
        ("ENDING A: the player wins", "safe", [(122, "Almost at his right side"), (129, "HIS CLAW LOSES ITS GRIP"), (135, "Nothing holds it: it drops"), (139, "SLAMMED SHUT")]),
        ("ENDING B: the monster wins", "fail", [(116, "Still sliding, second claw comes"), (130, "SECOND CLAW GRIPS"), (138, "EXPLODES: legs, hips, back"), (144, "Leaves his hands")]),
        ("ENDING B: the throw and his face", "fail", [(148, "Fully open"), (156, "Arms overhead"), (170, "He comes down into the opening"), (178, "His face: the jumpscare goes on from here")])]
w, h, bar, head, n = 720, 405, 74, 58, 4
S = Image.new("RGB", (w * n, (2 * h + bar + head) * len(ROWS)), (18, 19, 21))
d = ImageDraw.Draw(S)
for j, (title, e, M, *other) in enumerate(ROWS):
    views, ABOVE, BELOW = other[0] if other else (("player", "left"), "what the player sees", "from his left side")
    y = j * (2 * h + bar + head)
    d.rectangle((0, y, w * n, y + head - 6), fill=(120, 40, 34) if "B:" in title else (38, 92, 62) if "A:" in title else (58, 62, 70))
    d.text((14, y + 8), title, font=F(32), fill=(245, 245, 240))
    y += head
    for i, (f, t) in enumerate(M):
        x = i * w
        d.text((x + 14, y + 8), t, font=F(28), fill=(255, 205, 90))
        d.text((x + 14, y + 44), f"{f / 60:.2f} s     top: {ABOVE}, below: {BELOW}", font=F(20), fill=(215, 215, 210))
        for k, v in enumerate(views):
            S.paste(Image.open(f"{D}/{e}_{v}_{f:03d}.png").convert("RGB").resize((w - 6, h - 6), Image.LANCZOS), (x + 3, y + bar + k * h))
S.resize((S.width * 3 // 4, S.height * 3 // 4), Image.LANCZOS).save(out)

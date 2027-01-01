"""ASTRA R08, third round: comparison sheets from work/view.    python a_sheets.py -> renders/*.png"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); D = ROOT + '/work/view/'; O = ROOT + '/renders/'; BG, FG, DIM = (18, 19, 21), (236, 234, 230), (150, 148, 144)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)


def sheet(out, title, sub, rows, S=900):
    """rows of (label, [(file, caption)]); each picture S high"""
    P = [[(Image.open(D + f + '.png').convert('RGB'), c) for f, c in r] for _, r in rows]; P = [[(i.resize((round(i.width * S / i.height), S), Image.LANCZOS), c) for i, c in r] for r in P]; m, g, head, cap = 36, 14, 132, 46; W = max(max(sum(i.width for i, _ in r) + g * (len(r) - 1) for r in P) + 2 * m, 1500); H = head + sum(S + cap + 10 for _ in P) + m; o = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(o); d.text((m, 26), title, FG, F(40, True)); d.text((m, 82), sub, DIM, F(23)); y = head
    for (lab, _), r in zip(rows, P):
        x = m
        for i, c in r: n = 'NEW' in lab + c; d.text((x + 2, y + 8), (lab + ' · ' if lab else '') + c, FG if n else DIM, F(24, n)); o.paste(i, (x, y + cap)); x += i.width + g
        y += S + cap + 10
    o.save(O + out, quality=90, subsampling=0); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); three = (('In your game today', 'game'), ('Before (second round)', 'cur'), ('NEW', 'new')); two = three[1:]; same = 'Same camera and same light in every picture.'
    v = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')); R = lambda who, light, views: [(l, [(f'{w}_{light}_{a}', b) for a, b in views]) for l, w in who]
    sheet('1_all_sides.jpg', 'ASTRA R08, full refinement: front, three-quarter, side, back', same + ' Top: the model in your game. Middle: my last version. Bottom: new.', R(three, 'day', v), 760)
    sheet('2_night.jpg', 'ASTRA R08, full refinement: at night, by torch', same + ' Torch, moon and darkness are an approximation of the game.', R(three, 'night', v), 760)
    sheet('3_head_mouth.jpg', 'ASTRA R08, full refinement: head, mouth and teeth', same + ' All 67 teeth keep their place, length and direction.', R(two, 'day', (('face', 'face'), ('mouth', 'mouth'), ('profile', 'side of the head'))), 820)
    sheet('4_back_shoulders.jpg', 'ASTRA R08, full refinement: back, shoulders, waist', same, R(two, 'day', (('backtop', 'back'), ('shoulderR', 'shoulder of the long arm'), ('shoulderL', 'shoulder of the short arm'), ('hips', 'waist'))), 760)
    sheet('5_legs_feet.jpg', 'ASTRA R08, full refinement: legs and feet', same, R(two, 'day', (('legs', 'three-quarter'), ('legsS', 'side'), ('legsB', 'back'), ('toes', 'foot'))), 820)
    sheet('6_arms.jpg', 'ASTRA R08, full refinement: both arms', same + ' The long arm is as long as it was.', R(two, 'day', (('arm', 'long arm'), ('hand', 'end of the long arm'), ('handL', 'end of the short arm'))), 820)
    sheet('7_ingame_camera.jpg', 'ASTRA R08, full refinement: with the camera of your in-game picture', 'Worked out from your picture; all three stand in the rest pose here. Same torch.', [('', [(f'{w}_night_ingame', l) for l, w in three])], 900)

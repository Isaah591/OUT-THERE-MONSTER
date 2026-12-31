"""ASTRA R08, refinement: comparison sheets from work/view.    python a_sheets.py -> renders/*.png"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); D = ROOT + '/work/view/'; O = ROOT + '/renders/'; BG, FG, DIM = (18, 19, 21), (236, 234, 230), (150, 148, 144)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)


def sheet(out, title, sub, rows, S=900, cols=None):
    """rows of (label, [(file, caption)]); each picture S high"""
    P = [[(Image.open(D + f + '.png').convert('RGB'), c) for f, c in r] for _, r in rows]; P = [[(i.resize((round(i.width * S / i.height), S), Image.LANCZOS), c) for i, c in r] for r in P]; m, g = 36, 14; head, cap = 132, 46; W = max(sum(i.width for i, _ in r) + g * (len(r) - 1) for r in P) + 2 * m; H = head + sum(S + cap + 10 for _ in P) + m; o = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(o); d.text((m, 26), title, FG, F(40, True)); d.text((m, 82), sub, DIM, F(23)); y = head
    for (lab, _), r in zip(rows, P):
        x = m
        for i, c in r: d.text((x + 2, y + 8), (lab + ' · ' if lab else '') + c, FG if 'REFINED' in (lab + c).upper() else DIM, F(24, 'REFINED' in (lab + c).upper())); o.paste(i, (x, y + cap)); x += i.width + g
        y += S + cap + 10
    o.save(O + out, optimize=True); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); same = 'Same camera, same light. Top: original high-detail model. Bottom: refined exploration.'
    sheet('r1_front_threequarter.png', 'ASTRA R08 – front and three-quarter', same, [('Original', [('high_day_front', 'front'), ('high_day_q34', 'three-quarter')]), ('REFINED', [('new_day_front', 'front'), ('new_day_q34', 'three-quarter')])])
    sheet('r2_side_back.png', 'ASTRA R08 – side and back', same, [('Original', [('high_day_side', 'side'), ('high_day_back', 'back')]), ('REFINED', [('new_day_side', 'side'), ('new_day_back', 'back')])])
    v = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back'))
    sheet('r3_night.png', 'ASTRA R08 – at night, by torch', 'Same torch, moon and camera in every picture. Top: the model that is in your game today. Middle: its high-detail original. Bottom: refined exploration (high detail, not yet a game model).', [(l, [(f'{w}_night_{a}', b) for a, b in v]) for l, w in (('In the game today', 'game'), ('Original', 'high'), ('REFINED', 'new'))], 700)
    sheet('r4_head_mouth.png', 'ASTRA R08 – face and mouth', 'Same camera, same light. All 67 teeth keep their place, length and direction.', [('Original', [('high_day_face', 'face'), ('high_day_mouth', 'mouth'), ('high_night_head', 'by torch')]), ('REFINED', [('new_day_face', 'face'), ('new_day_mouth', 'mouth'), ('new_night_head', 'by torch')])], 800)
    sheet('r5_details.png', 'ASTRA R08 – shoulders, back, arm end', 'Same camera, same light.', [('Original', [('high_day_shoulderR', 'long arm, shoulder'), ('high_day_backtop', 'back'), ('high_day_hand', 'end of the long arm'), ('high_day_hips', 'waist')]), ('REFINED', [('new_day_shoulderR', 'long arm, shoulder'), ('new_day_backtop', 'back'), ('new_day_hand', 'end of the long arm'), ('new_day_hips', 'waist')])], 700)

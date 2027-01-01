"""ASTRA R08, refinement: comparison sheets from work/view.    python a_sheets.py [1] -> renders/*.png      (1: the sheets of the first round, whose pictures are kept in work/r1)"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); D = ROOT + '/work/view/'; O = ROOT + '/renders/'; BG, FG, DIM = (18, 19, 21), (236, 234, 230), (150, 148, 144)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)

new = lambda t: 'REFINED' in t or 'NEW' in t


def sheet(out, title, sub, rows, S=900, cols=None):
    """rows of (label, [(file, caption)]); each picture S high"""
    P = [[(Image.open(D + f + '.png').convert('RGB'), c) for f, c in r] for _, r in rows]; P = [[(i.resize((round(i.width * S / i.height), S), Image.LANCZOS), c) for i, c in r] for r in P]; m, g = 36, 14; head, cap = 132, 46; W = max(sum(i.width for i, _ in r) + g * (len(r) - 1) for r in P) + 2 * m; H = head + sum(S + cap + 10 for _ in P) + m; o = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(o); d.text((m, 26), title, FG, F(40, True)); d.text((m, 82), sub, DIM, F(23)); y = head
    for (lab, _), r in zip(rows, P):
        x = m
        for i, c in r: d.text((x + 2, y + 8), (lab + ' · ' if lab else '') + c, FG if new(lab + c) else DIM, F(24, new(lab + c))); o.paste(i, (x, y + cap)); x += i.width + g
        y += S + cap + 10
    o.save(O + out, optimize=True); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


def first():
    same = 'Same camera, same light. Top: original high-detail model. Bottom: refined exploration.'
    sheet('r1_front_threequarter.png', 'ASTRA R08 – front and three-quarter', same, [('Original', [('high_day_front', 'front'), ('high_day_q34', 'three-quarter')]), ('REFINED', [('../r1/new_day_front', 'front'), ('../r1/new_day_q34', 'three-quarter')])])
    sheet('r2_side_back.png', 'ASTRA R08 – side and back', same, [('Original', [('high_day_side', 'side'), ('high_day_back', 'back')]), ('REFINED', [('../r1/new_day_side', 'side'), ('../r1/new_day_back', 'back')])])
    v = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back'))
    sheet('r3_night.png', 'ASTRA R08 – at night, by torch', 'Same torch, moon and camera in every picture. Top: the model that is in your game today. Middle: its high-detail original. Bottom: refined exploration (high detail, not yet a game model).', [(l, [(f'{w}_night_{a}', b) for a, b in v]) for l, w in (('In the game today', 'game'), ('Original', 'high'), ('REFINED', '../r1/new'))], 700)
    sheet('r4_head_mouth.png', 'ASTRA R08 – face and mouth', 'Same camera, same light. All 67 teeth keep their place, length and direction.', [('Original', [('high_day_face', 'face'), ('high_day_mouth', 'mouth'), ('high_night_head', 'by torch')]), ('REFINED', [('../r1/new_day_face', 'face'), ('../r1/new_day_mouth', 'mouth'), ('../r1/new_night_head', 'by torch')])], 800)
    sheet('r5_details.png', 'ASTRA R08 – shoulders, back, arm end', 'Same camera, same light.', [('Original', [('high_day_shoulderR', 'long arm, shoulder'), ('high_day_backtop', 'back'), ('high_day_hand', 'end of the long arm'), ('high_day_hips', 'waist')]), ('REFINED', [('../r1/new_day_shoulderR', 'long arm, shoulder'), ('../r1/new_day_backtop', 'back'), ('../r1/new_day_hand', 'end of the long arm'), ('../r1/new_day_hips', 'waist')])], 700)


def second():
    g, r, n = 'in the game today', 'first round', 'NEW'; L = (('legs', 'Three-quarter'), ('legsS', 'Side'), ('legsB', 'Back'))
    sheet('round2_1_legs.png', 'ASTRA R08 – the legs', 'Same camera, same light. Left: the model in your game. Middle: my first round, too thick and rounded. Right: the new legs.', [(b, [(f'game_day_{a}', g), (f'r1_day_{a}', r), (f'new_day_{a}', n)]) for a, b in L], 760)
    v = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back'))
    sheet('round2_2_all_sides.png', 'ASTRA R08 – front, three-quarter, side, back', 'Same camera, same light. Top: the model in your game. Bottom: refined, with the new legs and the limbs back to their in-game thickness.', [(l, [(f'{w}_day_{a}', b) for a, b in v]) for l, w in (('In the game today', 'game'), ('NEW', 'new'))], 800)
    sheet('round2_3_ingame_camera.png', 'ASTRA R08 – seen with the camera of your picture', 'Worked out from your picture. Both stand in the rest pose here, so the head sits higher than in your picture. Same torch for both.', [('', [('game_night_ingame', 'In the game today'), ('new_night_ingame', 'NEW')])], 1000)
    sheet('round2_4_night.png', 'ASTRA R08 – at night, by torch', 'Same torch, moon and camera. Top: the model in your game. Bottom: refined, with the new legs (high detail, not yet a game model).', [(l, [(f'{w}_night_{a}', b) for a, b in v]) for l, w in (('In the game today', 'game'), ('NEW', 'new'))], 760)


if __name__ == '__main__': import sys; os.makedirs(O, exist_ok=True); first() if sys.argv[1:] == ['1'] else second()

"""ASTRA R08, feral rework, fifth round: the sheets for review, from work/view.    python g_sheets.py -> renders/*.jpg   (only pictures of the models themselves, never the pictures from the game)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); D = ROOT + '/work/view/'; O = ROOT + '/renders/'; REPO = os.path.dirname(ROOT); GV, CV, OV = REPO + '/astra_r08_feral_r2/work/view/', REPO + '/astra_r08_feral_r4/work/view/', REPO + '/astra_r08_feral_r3/work/view/'; BG, FG, DIM = (18, 19, 21), (238, 236, 232), (152, 150, 146)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)


def sheet(out, title, sub, rows, S=900):
    """rows of (label, [(file, caption)]); each picture S high"""
    P = [[((f if isinstance(f, Image.Image) else Image.open((f if f[0] == '/' else D + f) + '.png')).convert('RGB'), c) for f, c in r] for _, r in rows]; P = [[(i.resize((round(i.width * S / i.height), S), Image.LANCZOS), c) for i, c in r] for r in P]; m, g, head, cap = 36, 14, 132, 46; W = max(max(sum(i.width for i, _ in r) + g * (len(r) - 1) for r in P) + 2 * m, 1500); H = head + sum(S + cap + 10 for _ in P) + m; o = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(o); d.text((m, 26), title, FG, F(40, True)); d.text((m, 82), sub, DIM, F(23)); y = head
    for (lab, _), r in zip(rows, P):
        x = m
        for i, c in r: n = 'NEW' in lab + c; d.text((x + 2, y + 8), (lab + ' · ' if lab else '') + c, FG if n else DIM, F(24, n)); o.paste(i, (x, y + cap)); x += i.width + g
        y += S + cap + 10
    o.save(O + out, quality=90, subsampling=0); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


MASK = dict(game=REPO + '/astra_r08_feral_r2/work/mask_game.npz', cur=REPO + '/astra_r08_feral_r4/work/mask_new.npz', new=ROOT + '/work/mask_new.npz')
def shape(v, who): return Image.fromarray(np.where(np.load(MASK[who])[v][..., None], np.uint8([14, 14, 15]), np.uint8([196, 194, 190])).astype(np.uint8).repeat(1, 2))


def pic(who, light, a):
    """one picture with one camera: in the game (made in round 2), the crowded mouth of round 3, the current version (round 4; its close view of the eye is made here), the new one, the other eye"""
    if who == 'game': return GV + f'game_{light}_{a}'
    if who == 'old': return next(f for f in (CV + f'cur_{light}_{a}', OV + f'C_{light}_{a}') if os.path.exists(f + '.png'))
    if who == 'cur': return D + f'cur_{light}_{a}' if os.path.exists(D + f'cur_{light}_{a}.png') else CV + f'new_{light}_{a}'
    return D + f'{who}_{light}_{a}'


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); v = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')); T = 'ASTRA R08, feral rework, round 5: '; same = 'Same camera and same light in every picture.'; G_, P_, L_, N_, B_ = ('In your game', 'game'), ('Two rounds ago (crowded)', 'old'), ('Current', 'cur'), ('NEW', 'new'), ('NEW, other eye', 'B'); R = lambda who, light, views: [(l, [(pic(w, light, a), b) for a, b in views]) for l, w in who]
    sheet('1_all_sides.jpg', T + 'front, three-quarter, side, back', same + ' Top: in your game. Middle: the current version, unchanged. Bottom: with the three changes.', R((G_, L_, N_), 'day', v), 820)
    sheet('2_teeth.jpg', T + 'the teeth', same, [('', [(pic(w, 'day', 'mouth'), l) for l, w in (P_, L_, N_)])], 1100)
    sheet('3_eye.jpg', T + 'the eye', same + ' Top: close up by day. Bottom: the head by torchlight.', [('', [(pic(w, 'day', 'eye'), l) for l, w in (L_, N_, B_)]), ('', [(pic(w, 'night', 'head'), l + ', by torch') for l, w in (L_, N_, B_)])], 900)
    sheet('4_short_arm.jpg', T + 'the severed arm', same, R((L_, N_), 'day', (('stumpF', 'front'), ('stump', 'three-quarter'), ('stumpS', 'side'))), 900)
    sheet('5_head.jpg', T + 'the head from four sides', same, R((L_, N_), 'day', (('face', 'front'), ('head', 'three-quarter'), ('profile', 'side'), ('headr', 'other side'))), 900)
    sheet('6_head_neck_upper_body.jpg', T + 'from the head over the neck into the upper body', same, R((L_, N_), 'day', (('neckL', 'side'), ('neck34', 'three-quarter'), ('neckR', 'other side'), ('nape', 'nape from behind'))), 900)
    sheet('7_by_torch.jpg', T + 'by torchlight', same + ' Torch, moon and darkness are an approximation of your game.', R((L_, N_), 'night', (('face', 'face'), ('front', 'front'), ('q34', 'three-quarter'), ('stump', 'short arm'))), 900)
    sheet('8_silhouette.jpg', T + 'silhouette only', 'Same camera in every picture. No colour, no light: only proportions and outline.', [(l, [(shape(a, w), b) for a, b in v]) for l, w in (G_, L_, N_)], 620)

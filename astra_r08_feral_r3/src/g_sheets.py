"""ASTRA R08, feral rework, third round: the sheets for review, from work/view.    python g_sheets.py -> renders/*.jpg   (only pictures of the models themselves, never the pictures from the game)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); D = ROOT + '/work/view/'; O = ROOT + '/renders/'; OLD = os.path.dirname(ROOT) + '/astra_r08_feral_r2/work/'; OLDV = OLD + 'view/'; BG, FG, DIM = (18, 19, 21), (238, 236, 232), (152, 150, 146)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)


def sheet(out, title, sub, rows, S=900):
    """rows of (label, [(file, caption)]); each picture S high"""
    P = [[((f if isinstance(f, Image.Image) else Image.open((f if f[0] == '/' else D + f) + '.png')).convert('RGB'), c) for f, c in r] for _, r in rows]; P = [[(i.resize((round(i.width * S / i.height), S), Image.LANCZOS), c) for i, c in r] for r in P]; m, g, head, cap = 36, 14, 132, 46; W = max(max(sum(i.width for i, _ in r) + g * (len(r) - 1) for r in P) + 2 * m, 1500); H = head + sum(S + cap + 10 for _ in P) + m; o = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(o); d.text((m, 26), title, FG, F(40, True)); d.text((m, 82), sub, DIM, F(23)); y = head
    for (lab, _), r in zip(rows, P):
        x = m
        for i, c in r: n = 'NEW' in lab + c; d.text((x + 2, y + 8), (lab + ' · ' if lab else '') + c, FG if n else DIM, F(24, n)); o.paste(i, (x, y + cap)); x += i.width + g
        y += S + cap + 10
    o.save(O + out, quality=90, subsampling=0); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


def shape(v, who): return Image.fromarray(np.where(np.load(f"{ROOT}/work/mask_new.npz" if who == 'new' else f"{OLD}mask_{dict(last='new').get(who, who)}.npz")[v][..., None], np.uint8([14, 14, 15]), np.uint8([196, 194, 190])).astype(np.uint8).repeat(1, 2))


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); v = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')); hv = (('face', 'front'), ('head', 'three-quarter'), ('profile', 'side')); T = 'ASTRA R08, feral rework, round 3: '; same = 'Same camera and same light in every picture.'
    here = {f[:-4] for f in os.listdir(D)}; pic = lambda who, light, a: f'{who}_{light}_{a}' if f'{who}_{light}_{a}' in here and who != 'last_' else (OLDV + f"{dict(last='new').get(who, who)}_{light}_{a}")          # the game and round 2: the pictures made with the same cameras in round 2
    R = lambda who, light, views: [(l, [(pic(w, light, a), b) for a, b in views]) for l, w in who]; G_, L_, N_ = ('In your game', 'game'), ('Current (round 2)', 'last'), ('NEW', 'new'); three = (('NEW A, the burst helm', 'new'), ('NEW B, the trap', 'B'), ('NEW C, the wrung skull', 'C'))
    sheet('1_all_sides.jpg', T + 'front, three-quarter, side, back', same + ' Top: in your game. Middle: the current version (round 2). Bottom: new neck and new head (A).', R((G_, L_, N_), 'day', v), 800)
    sheet('2_new_head_against_current.jpg', T + 'the new head against the current one', same + ' All at true size: the new head is slightly smaller than the one in your game.', R((G_, L_, N_), 'day', hv), 820)
    sheet('3_head_and_neck.jpg', T + 'head and neck together', same, R((L_, N_), 'day', (('neckL', 'side'), ('neck34', 'three-quarter'), ('neckR', 'other side'), ('nape', 'nape from behind'))), 860)
    sheet('4_three_heads.jpg', T + 'three directions for the head', same + ' Same neck and body under all three.', R(three, 'day', hv), 860)
    sheet('5_three_heads_on_the_body.jpg', T + 'the three heads on the whole creature', same, [('', [(pic(w, 'day', 'q34'), l) for l, w in three]), ('', [(pic(w, 'day', 'side'), l) for l, w in three])], 800)
    sheet('6_faces_by_torch.jpg', T + 'the faces by torchlight', same + ' The torch is an approximation of your game.', [('', [(pic(w, 'night', 'face'), l) for l, w in (G_, L_, *three)])], 900)
    sheet('7_night.jpg', T + 'by torchlight', same + ' Torch, moon and darkness are an approximation of your game.', R((L_, N_), 'night', v), 860)
    sheet('8_details_of_the_new_head.jpg', T + 'the new head A from closer', 'Even light.', [('', [('new_day_mouth', 'mouth'), ('new_day_headr', 'the side where the mask still holds'), ('new_day_profile', 'the side where it is torn off')])], 1000)
    sheet('9_silhouette.jpg', T + 'silhouette only', 'Same camera in every picture. No colour, no light: only proportions and outline.', [(l, [(shape(a, w), b) for a, b in v]) for l, w in (G_, L_, N_)], 620)
    sheet('10_ingame_camera.jpg', T + 'with the camera of your in-game picture', 'Camera worked out from your picture; both stand in the rest pose here. Same torch.', [('', [(pic('game', 'night', 'gameL'), 'In your game'), (pic('new', 'night', 'gameL'), 'NEW'), (pic('game', 'night', 'gameR'), 'In your game'), (pic('new', 'night', 'gameR'), 'NEW')])], 900)

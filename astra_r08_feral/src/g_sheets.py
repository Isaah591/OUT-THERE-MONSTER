"""ASTRA R08, feral rework: the sheets for review, from work/view.    python g_sheets.py -> renders/*.jpg   (only pictures of the models themselves, never the pictures from the game)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); D = ROOT + '/work/view/'; O = ROOT + '/renders/'; BG, FG, DIM = (18, 19, 21), (238, 236, 232), (152, 150, 146)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)


def sheet(out, title, sub, rows, S=900):
    """rows of (label, [(file, caption)]); each picture S high"""
    P = [[((f if isinstance(f, Image.Image) else Image.open(D + f + '.png')).convert('RGB'), c) for f, c in r] for _, r in rows]; P = [[(i.resize((round(i.width * S / i.height), S), Image.LANCZOS), c) for i, c in r] for r in P]; m, g, head, cap = 36, 14, 132, 46; W = max(max(sum(i.width for i, _ in r) + g * (len(r) - 1) for r in P) + 2 * m, 1500); H = head + sum(S + cap + 10 for _ in P) + m; o = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(o); d.text((m, 26), title, FG, F(40, True)); d.text((m, 82), sub, DIM, F(23)); y = head
    for (lab, _), r in zip(rows, P):
        x = m
        for i, c in r: n = 'NEW' in lab + c; d.text((x + 2, y + 8), (lab + ' · ' if lab else '') + c, FG if n else DIM, F(24, n)); o.paste(i, (x, y + cap)); x += i.width + g
        y += S + cap + 10
    o.save(O + out, quality=90, subsampling=0); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


def shape(v, who): return Image.fromarray(np.where(np.load(f'{ROOT}/work/mask_{who}.npz')[v][..., None], np.uint8([14, 14, 15]), np.uint8([196, 194, 190])).astype(np.uint8).repeat(1, 2))


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); two = (('In your game', 'game'), ('NEW', 'new')); v = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')); R = lambda who, light, views: [(l, [(f'{w}_{light}_{a}', b) for a, b in views]) for l, w in who]; T = 'ASTRA R08, feral rework: '; same = 'Same camera and same light in every picture.'
    sheet('1_all_sides.jpg', T + 'front, three-quarter, side, back', same + ' Top: the model in your game, its head at the size it has in your screenshot. Bottom: the new creature.', R(two, 'day', v), 860)
    sheet('2_night.jpg', T + 'by torchlight', same + ' Torch, moon and darkness are an approximation of your game.', R(two, 'night', v), 860)
    sheet('3_silhouette.jpg', T + 'silhouette only', 'Same camera in every picture. No colour, no light: only proportions and outline.', [(l, [(shape(a, w), b) for a, b in v]) for l, w in two], 700)
    sheet('4_head_size.jpg', T + 'the size of the head', same + ' Left: your game. Middle: my last version, with the head too large. Right: new.', [('', [('game_day_front', 'In your game'), ('r3_day_front', 'My last version'), ('new_day_front', 'NEW')])], 1000)
    sheet('5_face.jpg', T + 'face, mouth and teeth', 'The new creature by torchlight and in even light.', [('By torch', [('new_night_face', 'face'), ('new_night_mouth', 'mouth'), ('new_night_profile', 'side of the head')]), ('Even light', [('new_day_face', 'face'), ('new_day_mouth', 'mouth'), ('new_day_headr', 'from his right')])], 900)
    sheet('6_details.jpg', T + 'damage, arms, back, feet', 'The new creature in even light.', [('', [('new_day_chest', 'burst chest'), ('new_day_shoulderL', 'shoulder of the short arm'), ('new_day_backtop', 'hump and spine'), ('new_day_flank', 'flank')]), ('', [('new_day_handR', 'end of the long arm'), ('new_day_handL', 'end of the short arm'), ('new_day_feet', 'feet')])], 860)
    sheet('7_ingame_camera.jpg', T + 'with the camera of your in-game picture', 'Camera worked out from your picture; both stand in the rest pose here. Same torch.', [('', [('game_night_gameL', 'In your game'), ('new_night_gameL', 'NEW'), ('game_night_gameR', 'In your game'), ('new_night_gameR', 'NEW')])], 900)

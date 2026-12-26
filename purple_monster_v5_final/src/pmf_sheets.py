"""Purple Monster V5 final: the comparison sheets (pictures from pmf_view.py).    python pmf_sheets.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pmf_shape as S
R = os.path.join(S.WORK, 'renders'); O = os.path.join(S.ROOT, 'renders')
pic = lambda p: Image.open(f'{R}/{p}.png')
def font(s, bold=False):
    import glob
    p = sorted(glob.glob('/usr/share/fonts/**/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), recursive=True)); return ImageFont.truetype(p[0], s) if p else ImageFont.load_default(s)
def lit(i, gain=2.0):          # every picture on every sheet with the same extra light
    a = np.asarray(i.convert('RGB')).astype(float) / 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) * gain; a = np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, 1) ** (1 / 2.4) - .055); return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def sheet(name, title, sub, rows, H=1000, gap=14):
    fit = lambda i: i if i.height == H else i.resize((round(i.width * H / i.height), H), Image.LANCZOS); rows = [[(fit(lit(pic(p))), t) for p, t in r] for r in rows]; w = max(sum(i.width + gap for i, _ in r) + gap for r in rows); h = 110 + sum(max(i.height for i, _ in r) + 52 for r in rows); o = Image.new('RGB', (w, h), (17, 17, 18)); d = ImageDraw.Draw(o); d.text((20, 18), title, font=font(38), fill=(232, 230, 236)); d.text((20, 70), sub, font=font(20), fill=(150, 147, 156)); y = 110
    for r in rows:
        x = gap
        for i, t in r: o.paste(i, (x, y)); d.text((x + 6, y + i.height + 10), t, font=font(24), fill=(225, 222, 230)); x += i.width + gap
        y += max(i.height for i, _ in r) + 52
    o.save(f'{O}/{name}.png', optimize=True); print(name, o.size)
if __name__ == '__main__':
    A, B = 'Approved sculpt', 'Roblox game model'; T = 'PURPLE MONSTER V5  -  GAME MODEL AGAINST THE APPROVED SCULPT'; row = lambda k, n, V: [(f'{k}_{v}', f'{n}: {t}') for v, t in V]
    V4 = [('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')]; F = [('face', 'face'), ('face34', 'face, three-quarter'), ('faceside', 'face, side')]; J = [('armpit', 'shoulder and armpit'), ('hipf', 'hips')]
    sheet('game_1_body', T, 'Both rendered with the same cameras and the same light. Top: 2,411,988 triangles. Bottom: 118,012 triangles with its own textures', [row('sculpt', A, V4), row('game', B, V4)])
    sheet('game_2_face', T + ': THE FACE', 'Same cameras, same light', [row('sculpt', A, F), row('game', B, F)])
    sheet('game_3_night', T + ': AT NIGHT', 'Forest, hand torch from about 5 m', [row('sculpt', A, [('torch', 'front')]) + row('game', B, [('torch', 'front')])])
    sheet('game_4_joins', T + ': WHERE THE PARTS MEET', 'Torso to arm and torso to leg: no line should show', [row('sculpt', A, J) + row('game', B, J)], 800)

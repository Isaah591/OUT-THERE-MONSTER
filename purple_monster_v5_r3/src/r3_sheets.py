"""Purple Monster V5 R3: the before/after sheets.    bash r3_pictures.sh first (and r3_view.py game front,q34,side,back 1000 64), then python r3_sheets.py [PART OF A NAME]

Both sides are the exported Roblox files themselves, drawn like Roblox does (only the front of a surface), with the same cameras and the same light. Only the first sheet shows the game models they were exported from.
"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import r3_shape as S
R = os.path.join(S.WORK, 'renders'); O = os.path.join(S.ROOT, 'renders'); OLD = os.path.join(S.ROOT, '..', 'purple_monster_v5_face', 'model', 'work', 'renders')
pic = lambda p: Image.open(p if os.path.isabs(p) or p.startswith('..') else f'{R}/{p}.png').convert('RGB')


def font(s, bold=False): p = sorted(glob.glob('/usr/share/fonts/**/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), recursive=True)); return ImageFont.truetype(p[0], s) if p else ImageFont.load_default(s)


def lit(i, gain):          # the same extra light on every picture of a sheet
    a = np.asarray(i).astype(float) / 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) * gain; a = np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, 1) ** (1 / 2.4) - .055); return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))


def sheet(name, title, sub, rows, H, gain=1.0, gap=14):
    """rows: (label, [(picture, caption)])"""
    fit = lambda i: i if i.height == H else i.resize((round(i.width * H / i.height), H), Image.LANCZOS); rows = [(l, [(fit(lit(pic(p), gain)), t) for p, t in r]) for l, r in rows]; w = max(sum(i.width + gap for i, _ in r) + gap for _, r in rows); h = 112 + sum(H + 48 + (46 if l else 0) for l, _ in rows); o = Image.new('RGB', (w, h), (17, 17, 18)); d = ImageDraw.Draw(o); d.text((18, 16), title, font=font(36, True), fill=(232, 230, 236)); d.text((18, 68), sub, font=font(21), fill=(160, 157, 166)); y = 112
    for l, r in rows:
        x = gap
        if l: d.text((18, y + 4), l, font=font(28, True), fill=(255, 176, 120) if l.startswith('BEFORE') else (150, 222, 160)); y += 46
        for i, t in r: o.paste(i, (x, y)); d.text((x + 6, y + H + 9), t, font=font(23), fill=(225, 222, 230)); x += i.width + gap
        y += H + 48
    o.save(f'{O}/{name}.png', optimize=True); print(name, o.size)


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); B, A = 'BEFORE: corrected version (R2)', 'AFTER: scarred hide, borrowed teeth (R3)'; T = 'PURPLE MONSTER V5 R3: '; only = sys.argv[1] if len(sys.argv) > 1 else ''
    two = lambda m, views: [(l, [(f'{k}_{m}_{v}', t) for v, t in views]) for l, k in ((B, 'r2'), (A, 'r3'))]; files = 'Both are the Roblox files themselves. '; night = files + 'Forest at night, hand torch from about 5 m, both brightened equally to show the forms'; day = files + 'Same camera, same daylight, both brightened equally'
    V4 = [('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')]
    for a in (('r3_1_body', T + 'THE WHOLE BODY', 'Both are the game models with their own textures. Same cameras, same studio light, both brightened equally', [(B, [(f'{OLD}/game_{v}.png', t) for v, t in V4]), (A, [(f'game_{v}', t) for v, t in V4])], 1000, 4.5),
              ('r3_2_night', T + 'AT NIGHT', night, two('torch', [('front', 'whole body'), ('q34', 'three-quarter'), ('bust', 'head and shoulders')]), 900, 2.4),
              ('r3_3_face_night', T + 'THE FACE AT NIGHT', night, two('torch', [('face', 'full face'), ('close', 'mouth'), ('closeq', 'from its left'), ('closeql', 'from its right')]), 760, 2.0),
              ('r3_4_hide', T + 'THE HIDE CLOSE UP', day, two('day', [('chest', 'chest and belly'), ('bback', 'back'), ('thigh', 'thigh and knee'), ('arm', 'arm')]), 800, 2.8),
              ('r3_5_mouth_day', T + 'THE MOUTH IN DAYLIGHT', day, two('day', [('close', 'front'), ('closeq', 'from its left'), ('under', 'from below'), ('hinge', 'the hinge of the jaw')]), 760, 1.6)):
        if only in a[0]: sheet(*a)

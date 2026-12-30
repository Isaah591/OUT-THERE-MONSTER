"""Purple Monster V5 R4: the before/after sheets.    bash r4_pictures.sh first, then python r4_sheets.py [PART OF A NAME]

Both sides are the exported Roblox files themselves, drawn like Roblox does (only the front of a surface), with the same cameras and the same light. The last sheet compares the file with the sculpt it was made from.
"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import r4_shape as S
R = os.path.join(S.WORK, 'renders'); O = os.path.join(S.ROOT, 'renders')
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
    os.makedirs(O, exist_ok=True); B, A = 'BEFORE: version R3', 'AFTER: long teeth, healed body, one hide from head to claws (R4)'; T = 'PURPLE MONSTER V5 R4: '; only = sys.argv[1] if len(sys.argv) > 1 else ''
    row = lambda k, m, views: [(f'{k}_{m}_{v}', t) for v, t in views]; two = lambda m, views: [(B, row('r3', m, views)), (A, row('r4', m, views))]; files = 'Both are the Roblox files themselves. '; night = files + 'Forest at night, hand torch from about 5 m, both brightened equally to show the forms'; day = files + 'Same camera, same daylight, both brightened equally'; like = [('bfront', 'whole body'), ('skull', 'head'), ('handR', 'its right hand'), ('close', 'mouth')]
    for a in (('r4_1_body', T + 'THE WHOLE BODY', day, two('day', [('bfront', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')]), 1000, 2.5),
              ('r4_2_night', T + 'AT NIGHT', night, two('torch', [('bfront', 'whole body'), ('q34', 'three-quarter'), ('bust', 'head and shoulders')]), 900, 2.4),
              ('r4_3_face_night', T + 'THE FACE AT NIGHT', night, two('torch', [('face', 'full face'), ('close', 'mouth'), ('closeq', 'from its left'), ('closeql', 'from its right')]), 760, 2.0),
              ('r4_4_head_hands', T + 'HEAD AND HANDS', day, two('day', [('skull', 'head'), ('skullq', 'from its left'), ('handR', 'its right hand'), ('handL', 'its left hand')]), 760, 2.4),
              ('r4_5_mouth_day', T + 'THE MOUTH IN DAYLIGHT', day, two('day', [('close', 'front'), ('closeq', 'from its left'), ('under', 'from below'), ('hinge', 'the hinge of the jaw')]), 760, 1.6),
              ('r4_6_as_approved', T + 'THE LOOK YOU APPROVED AND THE FILE FOR ROBLOX', 'Top: the full sculpt with the long teeth. Bottom: the Roblox file. Same camera, same daylight, both brightened equally', [('THE APPROVED SCULPT', row('s', 'day', like)), ('THE ROBLOX FILE (R4)', row('r4', 'day', like))], 760, 2.4)):
        if only in a[0]: sheet(*a)

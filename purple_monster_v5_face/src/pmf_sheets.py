"""Purple Monster V5, corrected face: the before/after sheets.    python pmf_sheets.py

Both sides are the exported Roblox files themselves, drawn like Roblox does (only the front of a surface), with the same cameras and the same light:
    face/look.py FILE.fbx day|torch VIEWS OUT HEIGHT SAMPLES  -> model/work/renders/{before,after}_{day,torch}_VIEW.png
    face/look.py MESH.npz back VIEWS OUT HEIGHT SAMPLES       -> model/work/renders/{before,after}_back_VIEW.png      (MESH: the seven parts of work/game_mesh.blend, before the closing pieces are added)
    pmf_view.py game VIEWS HEIGHT SAMPLES                     -> model/work/renders/game_VIEW.png      (before: the same script in purple_monster_v5_final)
"""
import glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pmf_shape as S
R = os.path.join(S.WORK, 'renders'); O = os.path.join(S.ROOT, 'renders'); OLD = os.path.join(S.ROOT, '..', 'purple_monster_v5_final', 'model', 'work', 'renders')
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
    os.makedirs(O, exist_ok=True); B, A = 'BEFORE: the file you imported', 'AFTER: corrected'; T = 'PURPLE MONSTER V5: '; day = lambda views, m='day': [(l, [(f'{k}_{m}_{v}', t) for v, t in views]) for l, k in ((B, 'before'), (A, 'after'))]; day_ = 'Both are the Roblox files themselves. Same camera, same bright daylight, as on a Baseplate'
    sheet('fix_1_face_front', T + 'THE FACE FROM THE FRONT', day_, [('', [('before_day_face', B), ('after_day_face', A)])], 1100)
    sheet('fix_2_mouth', T + 'THE MOUTH', day_, day([('mouth', 'front'), ('mouthup', 'from below'), ('mouthside', 'its left side'), ('mouthsidel', 'its right side')]), 760)
    sheet('fix_3_eyes', T + 'THE THREE EYE SOCKETS', day_, day([('eyes', 'front'), ('eyesq', 'its left'), ('eyesql', 'its right')]), 900)
    sheet('fix_4_cause', T + 'WHERE THE HOLES CAME FROM', 'Plain grey material. Red: a surface seen from behind. Roblox does not draw those. Blue inside the mouth: sky through the cheek. (The hidden pieces that close each part are left out here)', day([('mouthside', 'its left side'), ('mouthsidel', 'its right side'), ('face', 'face and chest')], 'back'), 900)
    sheet('fix_5_night', T + 'AT NIGHT', 'Forest, hand torch from about 5 m', [(B, [(f'{OLD}/game_torch.png', 'whole body'), ('before_torch_nface', 'the face')]), (A, [('game_torch', 'whole body'), ('after_torch_nface', 'the face')])], 900, 2.0)
    V4 = [('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')]; sheet('fix_6_body', T + 'THE WHOLE BODY, UNCHANGED', 'Same cameras, same studio light', [(B, [(f'{OLD}/game_{v}.png', t) for v, t in V4]), (A, [(f'game_{v}', t) for v, t in V4])], 1000, 2.0)

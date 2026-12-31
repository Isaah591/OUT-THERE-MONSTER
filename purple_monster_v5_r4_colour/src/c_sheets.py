"""Purple Monster V5 R4, colour tests: the comparison sheets.    bash c_pictures.sh first, then python c_sheets.py [PART OF A NAME]    -> renders/

Nothing is brightened, except in the one picture that shows what brightening does, and there it is written on it.
"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from c_look import show, ROOT
O = os.path.join(ROOT, 'renders'); BG, INK, SOFT, GOOD, WARN = (17, 17, 18), (232, 230, 236), (165, 162, 171), (150, 222, 160), (255, 176, 120)


def font(s, bold=False): p = sorted(glob.glob('/usr/share/fonts/**/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), recursive=True)); return ImageFont.truetype(p[0], s) if p else ImageFont.load_default(s)


def pic(name, H, gain=1.0, curve='plain', crop=None):
    a = np.load(f'{ROOT}/work/look/{name}.npy').astype(float) * gain; i = Image.fromarray((show(a, curve) * 255 + .5).astype(np.uint8))
    if crop: w, h = i.size; i = i.crop((round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h)))
    return i.resize((round(i.width * H / i.height), H), Image.LANCZOS)


def sheet(name, title, sub, rows, gap=14):
    """rows: (label, colour, height, [(picture options, caption, second line)])"""
    if len(sys.argv) > 1 and sys.argv[1] not in name: return
    R = []
    for l, c, H, r in rows: R.append((l, c, H, [(pic(H=H, **p), t, u) for p, t, u in r]))
    m = ImageDraw.Draw(Image.new('RGB', (8, 8))); wide = lambda t, f: m.textlength(t, font=f); w = max([sum(i.width + gap for i, _, _ in r) + gap for _, _, _, r in R] + [36 + wide(title, font(34, True))] + [36 + wide(s, font(20)) for s in sub]); top = 72 + 30 * len(sub); h = top + sum(H + 82 + (46 if l else 0) for l, _, H, _ in R); o = Image.new('RGB', (int(w), h), BG); d = ImageDraw.Draw(o); d.text((18, 16), title, font=font(34, True), fill=INK); y = top
    for k, s in enumerate(sub): d.text((18, 62 + 30 * k), s, font=font(20), fill=SOFT)
    for l, c, H, r in R:
        x = gap
        if l: d.text((18, y + 4), l, font=font(26, True), fill=c); y += 46
        for i, t, u in r:
            assert wide(t, font(22, True)) <= i.width and wide(u, font(18)) <= i.width, ('caption too long', name, t, u, i.width); o.paste(i, (x, y)); d.text((x + 4, y + H + 8), t, font=font(22, True), fill=INK); d.text((x + 4, y + H + 38), u, font=font(18), fill=SOFT); x += i.width + gap
        y += H + 82
    os.makedirs(O, exist_ok=True); o.save(f'{O}/{name}.png', optimize=True); print(name, o.size)


T = 'PURPLE MONSTER V5 R4: '; p = lambda n, **k: dict(name=n, **k); NOTE = 'Same model, same camera, same light in every picture of a row. Nothing is brightened afterwards. My own night scene, not Roblox: the real comparison happens in your place.'
CAP = dict(r4=('A: R4 as imported', 'what you have now'), B=('B: metalness off', 'colours unchanged'), C=('C: darker', 'a third less light than D'), D=('D: as approved', 'as light as in my pictures'), E=('E: D, violet kept', 'holds against blue light'))
row = lambda ks, l, v, **k: [(p(f'{a}_{l}_{v}' + k.get('end', ''), **{x: y for x, y in k.items() if x != 'end'}), *CAP[a]) for a in ks]; ALL = ('r4', 'B', 'C', 'D', 'E'); FILES = ('r4', 'C', 'D', 'E'); LIGHT = dict(torch='A PLAYER\'S TORCH', dim='A WEAK OR DISTANT TORCH (a quarter of the light)', moon='MOONLIGHT ONLY, NO TORCH')
if __name__ == '__main__':
    sheet('1_why', T + 'WHY IT LOOKS NAVY AND BLACK IN YOUR GAME', ['The grey square is a photographer\'s grey card. When a scene has the right amount of light, the card looks middle grey.', 'It is the same card in all four pictures. My own night scene, not Roblox.'],
          [('THE SAME IMPORTED FILE, TWO AMOUNTS OF LIGHT', WARN, 720, [(p('r4_torch_wide', gain=4.8), 'How my earlier pictures showed it', 'far too much light: the grey card turns white'), (p('r4_torch_wide'), 'The same file, right amount of light', 'close to what you describe in your game')]),
           ('YOUR OTHER MONSTERS IN THAT SAME LIGHT', GOOD, 720, [(p('gs_torch_wide'), 'Green Stalker V17', 'its hide reflects 2 to 3 % of the light'), (p('astra_torch_wide'), 'ASTRA R08', 'about 3 % (taller than the picture). Purple Monster: 0.3 %')])])
    sheet('2_tests_body', T + 'THE COLOUR TESTS, WHOLE BODY', [NOTE], [(LIGHT[l], GOOD, 640, row(ALL, l, 'body')) for l in ('torch', 'dim', 'moon')])
    sheet('3_tests_face', T + 'THE COLOUR TESTS, FACE AND HAND', [NOTE], [(LIGHT[l], GOOD, 560, row(FILES, l, 'face')) for l in ('torch', 'dim')] + [('ITS RIGHT HAND, TORCH', GOOD, 560, row(FILES, 'torch', 'hand'))])
    sheet('4_beside_the_others', T + 'BESIDE YOUR OTHER MONSTERS', [NOTE], [(LIGHT[l], GOOD, 560, [(p(f'{a}_{l}_wide'), CAP[a][0], CAP[a][1]) for a in FILES] + [(p(f'gs_{l}_wide'), 'Green Stalker V17', 'your second monster'), (p(f'astra_{l}_wide'), 'ASTRA R08', 'your first monster')]) for l in ('torch', 'dim')])
    sheet('5_other_settings', T + 'IF YOUR LIGHTING IS SET DIFFERENTLY', ['Each row changes one thing about the scene, never the monster. The weak torch is used, because that is the hard case.'],
          [('AS BEFORE', GOOD, 560, row(FILES, 'dim', 'body')), ('A STRONG CONTRAST CURVE OVER THE PICTURE (my stand-in for Roblox\'s own, which is not published)', GOOD, 560, row(FILES, 'dim', 'body', curve='contrast')), ('NO SKY REFLECTIONS (EnvironmentSpecularScale 0)', GOOD, 560, row(FILES, 'dim', 'body', end='_sky0'))])

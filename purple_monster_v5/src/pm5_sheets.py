"""Purple Monster V5: puts the preview pictures on labelled sheets.   python pm5_sheets.py      (model/work/renders/*.png -> renders/*.png)"""
import os, shutil
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); R, OUT = os.path.join(ROOT, 'model', 'work', 'renders'), os.path.join(ROOT, 'renders')
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s); BG, FG, DIM = (17, 16, 19), (226, 220, 226), (152, 144, 154)
SKINS = (('crust', 'A  Cracked hide'), ('fibre', 'B  Root and sinew'), ('blight', 'C  Blistered hide'))


def sheet(out, title, note, rows):
    """rows: lists of (picture or file name, label), all pictures of a row at one height"""
    g = 14; load = lambda q, h: (lambda i: i.resize((round(i.width * h / i.height), h), Image.LANCZOS))((q if isinstance(q, Image.Image) else Image.open(os.path.join(R, q + '.png'))).convert('RGB')); K = [(h, [(load(q, h), t) for q, t in r]) for h, r in rows]
    W = max(sum(i.width + g for i, _ in r) for _, r in K) + g; S = Image.new('RGB', (W, 112 + sum(h + 60 for h, _ in K)), BG); d = ImageDraw.Draw(S); d.text((g + 6, 20), title, FG, F(38)); d.text((g + 6, 70), note, DIM, F(22)); y = 112
    for h, r in K:
        x = (W - sum(i.width + g for i, _ in r) + g) // 2
        for i, t in r: S.paste(i, (x, y)); d.text((x + 6, y + h + 9), t, FG, F(25)); x += i.width + g
        y += h + 60
    os.makedirs(os.path.dirname(out) or OUT, exist_ok=True); S.save(out if os.path.isabs(out) else os.path.join(OUT, out), optimize=True); print(os.path.basename(out), S.size)


if __name__ == '__main__':
    T = 'PURPLE MONSTER V5  -  PREVIEW'
    sheet('preview_1_design.png', T, 'Skin B. High-detail sculpt in studio light, not yet the game model', [(1100, [('fibre_front', 'Front'), ('fibre_q34', 'Three-quarter'), ('fibre_side', 'Side'), ('fibre_back', 'Back')])])
    sheet('preview_2_skins.png', T + ': three skins', 'The same body under all three. Only the surface and the colours differ', [(1000, [(k + '_front', t) for k, t in SKINS]), (560, [(k + '_chest', t.split('  ')[0] + '  chest') for k, t in SKINS])])
    sheet('preview_3_heads.png', T + ': the head in the three skins', 'Three empty sockets, a torn upper lip instead of real teeth, a thin hanging jaw', [(860, [(k + '_face', t) for k, t in SKINS])])
    sheet('preview_4_details.png', T + ': hand and feet', 'Skin B. Fingers of the same torn hide down to their tips', [(800, [('fibre_hand', 'Its left hand'), ('fibre_feet', 'Feet')])])
    shutil.copy(os.path.join(R, 'fibre_torch.png'), os.path.join(OUT, 'preview_5_night.png'))

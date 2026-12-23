"""Purple Monster V1: puts the final renders on labelled sheets (our own renders only; the concept is not in the repository).

    python pm1_sheets.py   model/work/renders/*.png -> renders/sheet_*.png and a few single pictures
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
R, OUT = os.path.join(ROOT, 'model', 'work', 'renders'), os.path.join(ROOT, 'renders')
LIFT = 4.2                                                    # exposure: the renders are nearly as dark as the concept; the sheets are not
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
BG, FG, DIM = (17, 16, 19), (222, 214, 224), (150, 142, 154)


def load(n):
    a = np.asarray(Image.open(os.path.join(R, n + '.png')).convert('RGB')).astype(float); a /= 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) * LIFT
    a = np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, None) ** (1 / 2.4) - .055); return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))


def sheet(out, title, note, items, h=1100, cols=None):
    ims = []
    for n, t in items:
        i = load(n); ims.append((i.resize((round(i.width * h / i.height), h), Image.LANCZOS), t))
    cols = cols or len(ims); rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]; g = 14
    W = max(sum(i.width + g for i, _ in r) for r in rows) + g; H = 110 + sum(h + 62 for _ in rows)
    S = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(S); d.text((g + 6, 22), title, FG, F(36)); d.text((g + 6, 70), note, DIM, F(21)); y = 110
    for r in rows:
        x = (W - sum(i.width + g for i, _ in r) + g) // 2
        for i, t in r: S.paste(i, (x, y)); d.text((x + 6, y + h + 10), t, FG, F(25)); x += i.width + g
        y += h + 62
    S.save(os.path.join(OUT, out), optimize=True); print(out, S.size)


def cctv():
    """the renders as a security camera would send them: soft, noisy, nearly without colour"""
    a = np.asarray(Image.open(os.path.join(R, 'game_cctv.png')).convert('RGB')).astype(float) / 255; rng = np.random.default_rng(1)
    s = Image.fromarray((a * 255).astype(np.uint8)); s = s.resize((s.width * 2 // 5, s.height * 2 // 5), Image.BILINEAR); a = np.asarray(s).astype(float) / 255
    g = a.mean(2, keepdims=True); a = g * .55 + a * .45; a = np.clip(a * 1.15 + rng.normal(0, .020, a.shape[:2] + (1,)), 0, 1); a[::2] *= .86
    H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W]; a *= (1 - .45 * (((x / W - .5) * 2) ** 2 + ((y / H - .5) * 2) ** 2) / 2)[..., None]
    Image.fromarray((a * 255).astype(np.uint8)).resize((W * 5 // 2, H * 5 // 2), Image.NEAREST).save(os.path.join(OUT, 'cctv_camera.png'), optimize=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in ('front', 'q34', 'head'): load(n).save(os.path.join(OUT, n + '.png'), optimize=True)
    N = 'High-detail model, lit brighter than the concept so that the forms can be judged'
    sheet('sheet_1_body.png', 'Purple Monster V1', N, [('front', 'Front'), ('side', 'Side'), ('back', 'Back'), ('q34', 'Three-quarter')])
    sheet('sheet_2_head.png', 'Purple Monster V1: head', N, [('head', 'Close-up, as in the concept'), ('headf', 'From the front'), ('heads', 'From the side')], 1000)
    sheet('sheet_3_details.png', 'Purple Monster V1: hand, chest, feet', N, [('hand', 'Hand'), ('chest', 'Chest and shoulders'), ('feet', 'Feet')], 900)
    sheet('sheet_4_turnaround.png', 'Purple Monster V1: every angle', N, [(f'turn{k}', f'{k}°') for k in range(0, 360, 45)], 800, 4)
    sheet('sheet_5_game_model.png', 'Purple Monster V1: game model for Roblox', 'The FBX version: about 110,000 triangles in six MeshParts, 1024 px textures',
          [('game_front', 'Front'), ('game_back', 'Back'), ('game_q34', 'Three-quarter'), ('game_head', 'Head')])
    sheet('sheet_6_pose_test.png', 'Purple Monster V1: posing test', 'The game model bent by a temporary skeleton, to show that it can be rigged. No skeleton is delivered yet',
          [('pose_front', 'Front'), ('pose_q34', 'Three-quarter'), ('pose_side', 'Side')])
    cctv()

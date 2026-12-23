"""Livid (Purple Monster V2): puts the final renders on labelled sheets.   python pm2_sheets.py
model/work/renders/*.png and model/work/clay/*.png -> renders/*.png, exploration/three_body_plans.png
"""
import os, shutil
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); R, OUT = os.path.join(ROOT, 'model', 'work', 'renders'), os.path.join(ROOT, 'renders')
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s); BG, FG, DIM = (17, 16, 19), (226, 220, 226), (152, 144, 154)


def sheet(out, title, note, items, h=1000, cols=None, src=R):
    ims = []
    for n, t in items: i = Image.open(os.path.join(src, n + '.png')).convert('RGB'); ims.append((i.resize((round(i.width * h / i.height), h), Image.LANCZOS), t))
    cols = cols or len(ims); rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]; g = 14; W = max(sum(i.width + g for i, _ in r) for r in rows) + g; S = Image.new('RGB', (W, 112 + len(rows) * (h + 60)), BG); d = ImageDraw.Draw(S)
    d.text((g + 6, 20), title, FG, F(38)); d.text((g + 6, 70), note, DIM, F(22)); y = 112
    for r in rows:
        x = (W - sum(i.width + g for i, _ in r) + g) // 2
        for i, t in r: S.paste(i, (x, y)); d.text((x + 6, y + h + 9), t, FG, F(25)); x += i.width + g
        y += h + 60
    S.save(os.path.join(OUT, out), optimize=True); print(out, S.size)


if __name__ == '__main__':
    N = 'High-detail model in studio light. In the game it would mostly be seen in the dark'
    sheet('sheet_1_design.png', 'LIVID', N, [('hd_front', 'Front'), ('hd_q34', 'Three-quarter'), ('hd_side', 'Side'), ('hd_back', 'Back: one hind limb')])
    sheet('sheet_2_face.png', 'LIVID: the face is on upside down', 'Mouth on top, three blind eyes in one shared socket below it, crown towards the ground', [('hd_face', 'Front'), ('hd_face34', 'Three-quarter'), ('hd_faces', 'Side')])
    sheet('sheet_3_movement.png', 'LIVID: how it moves', 'The game model bent by a temporary skeleton, to test the body plan. No skeleton is delivered yet', [('pose_reach_side', '1  Reach: both fists are thrown forward'), ('pose_vault_side', '2  Vault: the single leg swings in behind them'), ('pose_listen_q34', '3  Listen: still, one fist raised'), ('pose_strike_q34', '4  Strike: rears up on its one leg')], 800)
    sheet('sheet_4_details.png', 'LIVID: fist, foot and the joined leg', N, [('hd_fist', 'It runs on clenched fists'), ('hd_foot', 'Forearm and foot'), ('hd_seam', 'Two legs grown into one; the spine runs on down it')], 900)
    sheet('sheet_5_turnaround.png', 'LIVID: every angle', N, [(f'hd_turn{k}', f'{k}°') for k in range(0, 360, 45)], 640, 4)
    sheet('sheet_6_game_model.png', 'LIVID: game model for Roblox', 'The FBX version: 91,596 triangles in five MeshParts, 1024 px textures', [('game_front', 'Front'), ('game_q34', 'Three-quarter'), ('game_back2', 'Back'), ('game_face', 'Face')])
    sheet('sheet_7_lineup.png', 'Beside the other monsters', 'Green Stalker V17, Purple Monster V1, Livid. Same scale', [('lineup_lit', 'Lit'), ('lineup_shape', 'Outline only')], 640, 1)
    OUT_ = OUT; OUT = os.path.join(ROOT, 'exploration'); sheet('three_body_plans.png', 'The three body plans tested first', 'Rough clay. A was chosen', [('A', 'A: three limbs, head hanging upside down'), ('B', 'B: long runner, head split upright, eyes in the split'), ('C', 'C: a head that is only a mouth, eyes in the shoulders and throat')], 520, 1, os.path.join(ROOT, 'model', 'work', 'clay')); OUT = OUT_
    for n in ('torch', 'strike', 'moon', 'watch', 'reach'):
        if os.path.exists(os.path.join(R, f'night_{n}.png')): shutil.copy(os.path.join(R, f'night_{n}.png'), os.path.join(OUT, f'night_{n}.png'))
    shutil.copy(os.path.join(R, 'pose_strike_front.png'), os.path.join(OUT, 'strike_front.png'))

"""Purple Monster V3: puts the final renders on labelled sheets.   python pm3_sheets.py      (model/work/renders/*.png -> renders/*.png)"""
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
    import json
    T = 'PURPLE MONSTER V3'; N = 'High-detail model in studio light. In the game it would mostly be seen in the dark'; tri = json.load(open(os.path.join(ROOT, 'analysis', 'game_mesh.json')))['triangles']
    sheet('sheet_1_design.png', T, N, [('hd_front', 'Front'), ('hd_q34', 'Three-quarter'), ('hd_side', 'Side'), ('hd_back', 'Back')], 1100)
    sheet('sheet_2_head.png', T + ': the head', 'Three blind eyes, shrivelled like dried grapes, deep in black sockets. No pupils, no glow', [('hd_face', 'Front'), ('hd_face34', 'Three-quarter'), ('hd_faces', 'Side')])
    sheet('sheet_3_material.png', T + ': the hide', 'One thick hide that dried, split where the body bends and hardened into pale ridges along every tear. The tissue underneath is almost black', [('hd_bust', 'Chest and shoulders'), ('hd_back2', 'Upper back'), ('hd_leg', 'Leg')], 900)
    sheet('sheet_4_details.png', T + ': arms, hands and feet', N, [('hd_arm', 'Heavy forearm'), ('hd_hand', 'Its left hand'), ('hd_handr', 'Its right hand'), ('hd_feet', 'Feet')], 900)
    sheet('sheet_5_turnaround.png', T + ': every angle', N, [(f'hd_turn{k}', f'{k}°') for k in range(0, 360, 45)], 760, 8)
    sheet('sheet_6_movement.png', T + ': how it moves', 'The game model bent by a temporary skeleton, to test the body. No skeleton is delivered yet', [('pose_stalk_q34', '1  Stalk'), ('pose_grab_q34l', '2  Grab'), ('pose_roar_front', '3  Roar')], 1000)
    sheet('sheet_7_game_model.png', T + ': game model for Roblox', f'The FBX version: {tri:,} triangles in six MeshParts, 1024 px textures', [('game_front', 'Front'), ('game_q34', 'Three-quarter'), ('game_back', 'Back'), ('game_face34', 'Head')])
    sheet('sheet_8_versions.png', 'The three versions side by side', 'V1 (first model of the concept), V2 (drifted away from it), V3 (this one). Same scale', [('lineup_lit', 'Lit'), ('lineup_shape', 'Outline only')], 640, 1)
    for n in ('torch', 'grab', 'stalk', 'moon'):
        if os.path.exists(os.path.join(R, f'night_{n}.png')): shutil.copy(os.path.join(R, f'night_{n}.png'), os.path.join(OUT, f'night_{n}.png'))

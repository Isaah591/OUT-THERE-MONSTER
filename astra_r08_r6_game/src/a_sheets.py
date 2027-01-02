"""ASTRA R08, Roblox model from the approved sixth round: the sheets for review.    python a_sheets.py -> renders/*.jpg, *.png
Above: the approved Blender sculpt (the pictures of round 6 itself).  Below: the exported Roblox file, read back, drawn as Roblox draws it (fronts only), same cameras and light."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
D = W + 'view/'; A = R6 + '/work/view/'; O = ROOT + '/renders/'; BG, FG, DIM = (18, 19, 21), (238, 236, 232), (160, 158, 152)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)


def sheet(out, title, sub, rows, S=620):
    """rows of (label, [(file, caption)])"""
    P = [[(Image.open(f + '.png').convert('RGB'), c) for f, c in r] for _, r in rows]; P = [[(i.resize((round(i.width * S / i.height), S), Image.LANCZOS), c) for i, c in r] for r in P]; m, g, head, cap = 30, 12, 118, 42; w = max(max(sum(i.width for i, _ in r) + g * (len(r) - 1) for r in P) + 2 * m, 1300); o = Image.new('RGB', (w, head + len(P) * (S + cap + 8) + m), BG); d = ImageDraw.Draw(o); d.text((m, 22), title, FG, F(34, True)); d.text((m, 72), sub, DIM, F(21)); y = head
    for (lab, _), r in zip(rows, P):
        x = m
        for i, c in r: d.text((x + 2, y + 8), f'{lab}: {c}', FG if 'Roblox' in lab else DIM, F(20, 'Roblox' in lab)); o.paste(i, (x, y + cap)); x += i.width + g
        y += S + cap + 8
    os.makedirs(O, exist_ok=True); o.save(O + out, quality=90, subsampling=0); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


if __name__ == '__main__':
    SUB = 'same cameras, same light. The Roblox file is read back from the FBX and drawn as Roblox draws it: fronts only'; B = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')); T = ((0, 'shut, 0°'), (17, 'partly open, 17°'), (34, 'as he stands, 34°'), (43, 'wide open, 43°'))
    sheet('1_whole_figure.jpg', 'ASTRA R08: the approved design and the Roblox file', SUB, [('Approved', [(f'{A}new_day_{v}_34', c) for v, c in B]), ('Roblox file', [(f'{D}game_day_{v}_34', c) for v, c in B])])
    sheet('2_head.jpg', 'Head, by day and by torch at night', SUB, [('Approved', [(f'{A}new_day_head_34', 'day'), (f'{A}new_night_head_34', 'torch'), (f'{A}new_day_eye_34', 'eye')]), ('Roblox file', [(f'{D}game_day_head_34', 'day'), (f'{D}game_night_head_34', 'torch'), (f'{D}game_day_eye_34', 'eye')])], 760)
    sheet('3_jaw.jpg', 'The jaw of the Roblox model, turned in Blender', 'tested at 44 angles, every degree from shut to wide open: nothing touches. This file itself has no skeleton yet; it comes next', [('Approved', [(f'{A}s_day_jawS_{a}', c) for a, c in T]), ('Roblox model', [(f'{D}game_day_jawS_{a}', c) for a, c in T]), ('Roblox model', [(f'{D}game_day_jawQ_{a}', c) for a, c in T])], 560)
    sheet('4_stump.jpg', 'The torn arm', SUB, [('Approved', [(f'{D}sculpt_day_stump', 'day')]), ('Roblox file', [(f'{D}game_day_stump_34', 'day')])][:0] or [('Approved / Roblox file', [(f'{D}sculpt_day_stump', 'the approved design'), (f'{D}game_day_stump_34', 'the Roblox file')])], 760)

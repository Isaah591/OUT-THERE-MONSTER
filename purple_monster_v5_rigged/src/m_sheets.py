"""Purple Monster V5, rigged: the film and the picture sheet, from the frames of m_film.py.    python m_sheets.py -> renders/PurpleMonsterV5_Animations.mp4, renders/m1_animations.png"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m_clips as C  # noqa: E402
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); F = ROOT + '/model/work/film'; font = lambda n, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), n); INK, SOFT, BG = (232, 230, 236), (164, 160, 174), (17, 16, 20)
SIDE = dict(Idle=[('torch', 'front')], Walk=[('clear', 'q34'), ('torch', 'front')], Attack=[('clear', 'wide'), ('torch', 'front')]); WHAT = dict(clear='bright test light, only to judge the movement', torch='my night scene with a torch, not Roblox'); mem = {}


def pic(clip, light, view, f):
    f = f // 2 * 2 if clip == 'Idle' else f; k = (clip, light, view, f)          # Idle is slow: drawn at 15 pictures per second, the others at 30
    if k not in mem: mem[k] = Image.open(f'{F}/{clip}_{light}_{view}/{f:04d}.png').convert('RGB')
    return mem[k]


def frame(clip, f, note):
    W, H = 1032, 560; o = Image.new('RGB', (W, H + 64), BG); d = ImageDraw.Draw(o); s = SIDE[clip]; x = (W - 516 * len(s)) // 2; d.text((18, 9), clip, INK, font(24, True)); d.text((150, 15), note, SOFT, font(16))
    for l, v in s: o.paste(pic(clip, l, v, f), (x, 40)); d.text((x + 12, H + 43), WHAT[l], SOFT, font(13)); x += 516
    return o


def film():
    out = f'{ROOT}/renders/PurpleMonsterV5_Animations.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1032x624', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE); n = 0; seq = [('Idle', f, 'loops every 6 seconds') for f in range(180)] + [('Walk', f % 36, 'loops; the floor moves at the walking speed') for f in range(36 * 6)]
    for _ in range(2): seq += [('Attack', 0, 'normal speed')] * 12 + [('Attack', f, 'normal speed') for f in range(46)] + [('Attack', 45, 'normal speed')] * 12
    seq += [('Attack', f // 4, 'four times slower') for f in range(46 * 4)] + [('Attack', 45, 'four times slower')] * 20
    for s in seq: p.stdin.write(frame(*s).tobytes()); n += 1
    p.stdin.close(); assert p.wait() == 0; print('film', n / 30, 's', round(os.path.getsize(out) / 1e6, 1), 'MB')


def sheet():
    w, h = 344, 373; rows = [('Idle', 'torch', 'front', (0, 40, 78, 86, 110, 150), '6 seconds, loops. Laboured breathing; the blind head listens, then jerks round; the pincers clack.'), ('Walk', 'clear', 'q34', (0, 6, 12, 18, 24, 30), '1.2 seconds, loops. A heavy limp: the right foot comes down late and drags low.'), ('Attack', 'clear', 'wide', (0, 8, 13, 18, 24, 34), '1.5 seconds, once. Rears back with the mouth open, lunges a step, both pincers snap shut at 0.60 s, bites, steps back.'), ('Attack', 'torch', 'front', (0, 8, 13, 18, 24, 34), 'The same moments from the front, in my night scene.')]; o = Image.new('RGB', (w * 6 + 40, 92 + (h + 74) * len(rows)), BG); d = ImageDraw.Draw(o); d.text((20, 14), 'Purple Monster V5: idle, walk and attack', INK, font(30, True)); d.text((20, 56), 'The approved model and skeleton, unchanged. The bright light is only there to judge the movement; it is much brighter than the game.', SOFT, font(17)); y = 92
    for c, l, v, fs, t in rows:
        d.text((20, y + 8), c, INK, font(21, True)); d.text((112, y + 12), t, SOFT, font(16))
        for i, f in enumerate(fs): o.paste(pic(c, l, v, f).resize((w - 6, h - 6), Image.LANCZOS), (20 + i * w, y + 40)); d.text((28 + i * w, y + 44), f'{f / C.FPS:.2f} s', INK, font(14))
        y += h + 74
    o.save(f'{ROOT}/renders/m1_animations.png', optimize=True); print('sheet', o.size)


if __name__ == '__main__': sheet(); film()

"""ASTRA R08, feral rework, sixth round: the sheets for review and the film, from work/view.    python g_sheets.py -> renders/*.jpg, *.mp4, *.gif   (only pictures of the models themselves, never the pictures from the game)"""
import json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); D = ROOT + '/work/view/'; O = ROOT + '/renders/'; REPO = os.path.dirname(ROOT); GV, CV, OV = REPO + '/astra_r08_feral_r2/work/view/', REPO + '/astra_r08_feral_r5/work/view/', REPO + '/astra_r08_feral_r4/work/view/'; BG, FG, DIM = (18, 19, 21), (238, 236, 232), (152, 150, 146)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)


def sheet(out, title, sub, rows, S=900):
    """rows of (label, [(file, caption)]); each picture S high"""
    P = [[((f if isinstance(f, Image.Image) else Image.open((f if f[0] == '/' else D + f) + '.png')).convert('RGB'), c) for f, c in r] for _, r in rows]; P = [[(i.resize((round(i.width * S / i.height), S), Image.LANCZOS), c) for i, c in r] for r in P]; m, g, head, cap = 36, 14, 132, 46; W = max(max(sum(i.width for i, _ in r) + g * (len(r) - 1) for r in P) + 2 * m, 1500); H = head + sum(S + cap + 10 for _ in P) + m; o = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(o); d.text((m, 26), title, FG, F(40, True)); d.text((m, 82), sub, DIM, F(23)); y = head
    for (lab, _), r in zip(rows, P):
        x = m
        for i, c in r: n = 'NEW' in lab + c; d.text((x + 2, y + 8), (lab + ' · ' if lab else '') + c, FG if n else DIM, F(24, n)); o.paste(i, (x, y + cap)); x += i.width + g
        y += S + cap + 10
    o.save(O + out, quality=90, subsampling=0); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


MASK = dict(cur=REPO + '/astra_r08_feral_r5/work/mask_new.npz', new=ROOT + '/work/mask_new.npz')
def shape(v, who): return Image.fromarray(np.where(np.load(MASK[who])[v][..., None], np.uint8([14, 14, 15]), np.uint8([196, 194, 190])).astype(np.uint8).repeat(1, 2))


def pic(who, light, a):
    """one picture with one camera: round 4 (the original eye), round 5 (the last version), the new one"""
    if who == 'r4': return next(f for f in (CV + f'cur_{light}_{a}', OV + f'new_{light}_{a}') if os.path.exists(f + '.png'))
    return CV + f'new_{light}_{a}' if who == 'r5' else D + f'new_{light}_{a}_34'


OPEN = ((0, 'fully closed, 0°'), (17, 'partly open, 17°'), (34, 'open as he stands in all pictures, 34°'), (43, 'fully open, 43°'))
def row(view, light='day', A=OPEN): return [(f's_{light}_{view}_{a}', t) for a, t in A]


def film(out, fps=14, S=480):
    """the jaw from shut to wide open and back, from the side and from three quarters"""
    A = [*range(0, 43, 2), 43]; T = ROOT + '/work/film/'; os.makedirs(T, exist_ok=True); F_ = []
    for a in A:
        I = [Image.open(D + f'f_day_{v}_{a}.png').convert('RGB') for v in ('jawS', 'jawQ')]; o = Image.new('RGB', ((sum(i.width for i in I) + 12) // 2 * 2, S + 44), BG); x = 0
        for i in I: o.paste(i, (x, 44)); x += i.width + 12
        d = ImageDraw.Draw(o); d.text((14, 10), f'{a}°', FG, F(22, True)); d.rectangle((90, 18, 90 + 430, 26), (52, 54, 58)); d.rectangle((90, 18, 90 + 10 * a, 26), (224, 98, 40)); d.text((540, 10), 'shut 0°, wide open 43°', DIM, F(18)); F_.append(o)
    seq = [F_[0]] * 8 + F_ + [F_[-1]] * 10 + F_[::-1]; [f.save(f'{T}{i:03d}.png') for i, f in enumerate(seq)]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '2', '-framerate', str(fps), '-i', T + '%03d.png', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', O + out + '.mp4'], check=True); G_ = [f.resize((f.width * 3 // 4, f.height * 3 // 4), Image.LANCZOS).quantize(160) for f in seq]; G_[0].save(O + out + '.gif', save_all=True, append_images=G_[1:], duration=1000 // fps, loop=0); [print(out + e, os.path.getsize(O + out + e) // 1024, 'kB') for e in ('.mp4', '.gif')]


def table(out):
    """what g_jaw.py measured, at some of the 44 angles"""
    J = json.load(open(ROOT + '/analysis/jaw.json')); A = [q for q in J['table'] if q['angle'] in (0, 5, 10, 17, 25, 34, 43)]; X = (40, 560, 760, 960, 1160, 1360, 1560, 1760); H = 122; n = J['triangles_that_cut_at_any_angle']; rows = [('opening', [f"{q['angle']:g}°" for q in A]), ('upper teeth cutting lower teeth', [str(q['upper_lower']) for q in A]), ('closest upper to lower tooth', [f"{q['gap_teeth_mm']} mm" for q in A]), ('closest upper tooth to the lower jaw', [f"{q['gap_upper_teeth_jaw_mm']} mm" for q in A]), ('closest lower tooth to the skull', [f"{q['gap_lower_teeth_skull_mm']} mm" for q in A]), ('play in the joint, his right / left', [f"{q['joint_gap_mm'][0]} / {q['joint_gap_mm'][1]}" for q in A]), ('muscles, length of their edges (98 of 100)', [f"{q['muscle_edges'][2]:.2f} to {q['muscle_edges'][4]:.2f}" for q in A])]
    o = Image.new('RGB', (1960, H + 52 * len(rows) + 60), BG); d = ImageDraw.Draw(o); d.text((40, 30), 'The jaw test in Blender', FG, F(34, True)); d.text((40, 76), f"44 angles, every whole degree from 0° to 43°; {len(n)} pairs of parts at each; triangles that cut through one another, all angles together: {sum(n.values())}", DIM, F(21)); y = H
    for k, (a, r) in enumerate(rows): d.rectangle((30, y, 1930, y + 50), (28, 30, 33) if k % 2 == 0 else BG); d.text((X[0], y + 12), a, FG if k == 0 else DIM, F(21, k == 0)); [d.text((x, y + 12), t, FG, F(21, k == 0)) for x, t in zip(X[1:], r)]; y += 52
    o.save(O + out, quality=92, subsampling=0); print(out, o.size)


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); T = 'ASTRA R08, feral rework, round 6: '; same = 'Same camera and same light in every picture.'
    sheet('1_face_red_eye.jpg', T + 'the original red eye is back', same + ' Left: round 4, where the eye comes from. Middle: round 5, the pale eye. Right: now.', [('by day', [(pic(w, 'day', 'face'), l) for l, w in (('round 4 (original eye)', 'r4'), ('round 5', 'r5'), ('NEW', 'new'))]), ('by torch', [(pic(w, 'night', 'face'), l) for l, w in (('round 4 (original eye)', 'r4'), ('round 5', 'r5'), ('NEW', 'new'))])], 900)
    for i, (n, (a, t)) in enumerate(zip(('2_mouth_closed', '3_mouth_partly_open', '4_mouth_open_resting_pose', '5_mouth_fully_open'), OPEN)): sheet(n + '.jpg', T + 'the mouth ' + t, 'The same model in each picture; only the jaw bone is turned.', [('', [(f's_day_{v}_{a}', l) for v, l in (('jawF', 'front'), ('jawQ', 'three-quarter'), ('jawS', 'his left side'), ('jawR', 'his right side'))])], 900)
    sheet('6_side_opening.jpg', T + 'the jaw opening, close up from the side', same + ' The upper teeth stand still, the lower teeth turn with the jaw.', [('', [(f's_day_jawS_{a}', f'{a}°') for a in A]) for A in ((0, 8, 17), (26, 34, 43))], 900)
    sheet('7_what_moves.jpg', T + 'what belongs to what', 'Blue: teeth fixed in the skull. Orange: teeth fixed in the lower jaw. Brown: lower jaw. Dark red: chewing muscles and throat, the only soft parts of the head.', [('', [(f's_parts_jawS_{a}', f'{a}°') for a in A]) for A in ((0, 8, 17), (26, 34, 43))], 760)
    sheet('8_by_torch.jpg', T + 'the mouth by torchlight', same + ' Torch, moon and darkness are an approximation of your game.', [('', row('jawQ', 'night'))], 900)
    v = (('front', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')); sheet('9_whole_figure.jpg', T + 'the whole figure, body unchanged', same, [(l, [(pic(w, 'day', a), b) for a, b in v]) for l, w in (('round 5', 'r5'), ('NEW', 'new'))], 820)
    sheet('10_silhouette.jpg', T + 'silhouette only', 'Same camera in every picture.', [(l, [(shape(a, w), b) for a, b in v]) for l, w in (('round 5', 'cur'), ('NEW', 'new'))], 620); table('11_jaw_test.jpg'); film('jaw_movement')

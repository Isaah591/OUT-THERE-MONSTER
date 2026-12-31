"""Purple Monster V5 R5, rig: the sheets.    python k_sheets.py [name] -> renders/*.png"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k_mesh as M, k_rig as R, k_shots as S  # noqa: E402
from c_sheets import BG, INK, SOFT, GOOD, WARN, font  # noqa: E402
O = f'{M.ROOT}/renders'; T = 'PURPLE MONSTER V5, SKELETON TEST: '; CLEAR = 'Bright test light, only so that you can see the skin bend. It is not the game light, and the colour looks lighter here than it is.'
pic = lambda j: Image.open(f'{S.OUT}/{S.key(j)}.png').convert('RGB'); wide = lambda t, f: ImageDraw.Draw(Image.new('RGB', (8, 8))).textlength(t, font=f)


def sheet(name, title, sub, rows, gap=12):
    """rows: (label, [(picture, caption, second line)])"""
    if len(sys.argv) > 1 and sys.argv[1] not in name: return
    w = max([sum(i.width + gap for i, *_ in r) + gap for _, r in rows] + [40 + wide(title, font(34, True))] + [40 + wide(s, font(20)) for s in sub]); cap = 68 if any(u for _, r in rows for *_, u in r) else 42; y = 72 + 30 * len(sub); o = Image.new('RGB', (int(w), y + sum((46 if l else 0) + max(i.height for i, *_ in r) + cap for l, r in rows)), BG); d = ImageDraw.Draw(o); d.text((18, 16), title, font=font(34, True), fill=INK); [d.text((18, 62 + 30 * k), s, font=font(20), fill=SOFT) for k, s in enumerate(sub)]
    for l, r in rows:
        x = gap; h = max(i.height for i, *_ in r)
        if l: d.text((18, y + 4), l, font=font(26, True), fill=GOOD); y += 46
        for i, t, u in r: assert wide(t, font(20, True)) <= i.width and wide(u, font(17)) <= i.width, ('caption too long', name, t, u, i.width); o.paste(i, (x, y)); d.text((x + 4, y + h + 6), t, font=font(20, True), fill=INK); d.text((x + 4, y + h + 34), u, font=font(17), fill=SOFT); x += i.width + gap
        y += h + cap
    os.makedirs(O, exist_ok=True); o.save(f'{O}/{name}.png', optimize=True); print(name, o.size, round(os.path.getsize(f'{O}/{name}.png') / 1e6, 1), 'MB')


def skeleton(j, names):
    """the bones drawn over a picture of the rest pose, with their names at the sides"""
    im = pic(j); w, h = im.size; g = Image.blend(im, Image.new('RGB', im.size, (20, 20, 24)), .35); eye, at, fov = S.camera(j[2], j[3], j[4]); eye, at = np.array(eye), np.array(at); f = (at - eye) / np.linalg.norm(at - eye); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); k = h / 2 / math.tan(math.radians(fov / 2)); proj = lambda p: (w / 2 + (p - eye) @ r / ((p - eye) @ f) * k, h / 2 - (p - eye) @ u / ((p - eye) @ f) * k); side = 215 if names else 0; o = Image.new('RGB', (w + 2 * side, h), (24, 24, 28)); o.paste(g, (side, 0)); d = ImageDraw.Draw(o); tint = lambda n: (120, 220, 255) if n.startswith('Left') else (255, 170, 110) if n.startswith('Right') else (190, 240, 140); L = []
    for n, p, a, b in R.BONES:
        if n == 'Root': a, b = R.A(0, 0, 0), R.A(0, 0, .12)
        A, B = np.array(proj(a)) + (side, 0), np.array(proj(b)) + (side, 0); v = B - A; l = np.linalg.norm(v); q = np.array((-v[1], v[0])) / max(l, 1e-6) * min(9, l * .13); m = A + v * .14; d.polygon([tuple(A), tuple(m + q), tuple(B), tuple(m - q)], outline=tint(n), width=3); d.ellipse((A[0] - 6, A[1] - 6, A[0] + 6, A[1] + 6), fill=tint(n), outline=(0, 0, 0)); L.append((n, A + v * .3))
    if names:
        for s in (0, 1):
            k_ = sorted([(p[1], n, p) for n, p in L if (n.startswith('Left') if s else n.startswith('Right')) or (not n.startswith(('Left', 'Right')) and (n in ('Head', 'UpperTorso', 'LowerTorso')) == bool(s))]); y = 30; ys = []
            for yy, n, p in k_: y = max(y, yy - 12); ys.append(y); y += 34
            over = max(0, ys[-1] + 34 - h) if ys else 0
            for (yy, n, p), y in zip(k_, ys): y -= over * (y / max(ys[-1], 1)); t = font(19, True); x = side + w + 10 if s else side - 10 - wide(n, t); d.text((x, y), n, font=t, fill=tint(n)); d.line([(x - 5 if s else side - 5, y + 13), tuple(p)], fill=tuple(int(c * .65) for c in tint(n)), width=1)
    return o


if __name__ == '__main__':
    Z = S.SETS; c = Z['combined']; pr = lambda J, caps: [(pic(j), t, u) for j, (t, u) in zip(J, caps)]; f, l, b = Z['rig']
    sheet('k1_skeleton', T + 'THE 20 BONES', ['Same bones, same names as the Green Stalker (without its eye bones), plus one for each small claw. Blue: its left. Orange: its right. Green: the middle.'], [('', [(skeleton(f, True), 'front', ''), (skeleton(l, False), 'from its left', ''), (skeleton(b, False), 'back', '')])])
    sheet('k2_whole_body', T + 'WHOLE-BODY POSES', [CLEAR, 'Test poses only, not animations yet.'], [('', pr(c[:4], [('standing, as approved', 'three-quarter'), ('standing, as approved', 'the other side'), ('lunging and reaching', 'three-quarter'), ('lunging and reaching', 'from its left')])), ('', pr(c[4:], [('crouching, arms spread', 'three-quarter'), ('crouching, arms spread', 'the other side'), ('a stalking step', 'three-quarter'), ('a stalking step', 'the other side')]))])
    sheet('k3_night', T + 'THE SAME POSES BY TORCHLIGHT', ['The night light of my colour tests, nothing brightened. My own night scene, not Roblox.'], [('', pr(Z['night'], [('standing', ''), ('lunging', ''), ('crouching', ''), ('a stalking step', ''), ('rearing up, arms raised', '')]))])
    t = Z['trunk']; cap = [('head to its left', ''), ('head to its right', ''), ('head down', ''), ('head up', ''), ('head tilted', ''), ('mouth wider open', ''), ('bent forward', ''), ('bent back', ''), ('waist turned', ''), ('leaning', '')]; a, g = Z['arms'], Z['legs']; n = [('arm forward', ''), ('arm back', ''), ('arm out', ''), ('arm high, elbow bent', ''), ('arm twisted', ''), ('elbow bent', ''), ('elbow straightened', ''), ('wrist in', ''), ('wrist out', '')]; q = [('leg forward', ''), ('leg back', ''), ('leg out', ''), ('knee bent', ''), ('toes down', ''), ('toes up', '')]
    sheet('k4_head_waist_legs', T + 'HEAD, MOUTH, WAIST AND LEGS, ONE JOINT AT A TIME', [CLEAR], [('HEAD, MOUTH AND WAIST', pr(t[:5], cap[:5])), ('', pr(t[5:], cap[5:])), ('LEFT LEG', pr(g[:6], q)), ('RIGHT LEG', pr(g[6:], q))])
    sheet('k5_arms', T + 'BOTH ARMS, ONE JOINT AT A TIME', [CLEAR], [('LEFT ARM', pr(a[:5], n[:5])), ('', pr(a[5:9], n[5:])), ('RIGHT ARM', pr(a[9:14], n[:5])), ('', pr(a[14:], n[5:]))])
    k = Z['close']; e = [('mouth as approved', ''), ('mouth wider open', 'cheeks stretch, teeth stay rigid'), ('mouth wider open', 'three-quarter'), ('head turned', 'the collar folds'), ('left arm out', 'front'), ('left arm out', 'back'), ('right arm forward', 'shoulder'), ('left elbow', ''), ('right elbow', ''), ('left knee', ''), ('right knee', ''), ('right leg forward', 'hip from behind'), ('right pincer open', ''), ('right pincer closed', ''), ('left pincer open', ''), ('left pincer closed', '')]
    sheet('k6_close', T + 'THE JOINTS UP CLOSE', [CLEAR], [('', pr(k[i:i + 4], e[i:i + 4])) for i in range(0, 16, 4)])

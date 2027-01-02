"""ASTRA R08, skeleton for the Roblox model of round 6: the sheets for review.    python s_sheets.py [number ...] -> renders/*.jpg"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_mesh as M, s_bones as R, s_shots as S          # noqa
O = M.ROOT + '/renders/'; BG, FG, DIM = (18, 19, 21), (238, 236, 232), (165, 163, 157); F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s); pic = lambda j: Image.open(f'{S.OUT}/{S.key(j)}.png').convert('RGB')
DAY = 'Bright studio light, only to judge how he bends; not the light of the game. Test poses, not animations.'
ONE = DAY + ' In a few pictures the elbow or knee bends too, to keep hand or foot off the floor.'


def sheet(out, title, sub, rows, head=118, cap=40, g=12, m=30):
    """rows of (label, [(picture, caption)])"""
    if sys.argv[1:] and not any(out.startswith(x) for x in sys.argv[1:]): return
    wide = lambda t, f: ImageDraw.Draw(Image.new('RGB', (8, 8))).textlength(t, font=f); w = int(max(max(sum(i.width for i, _ in r) + g * (len(r) - 1) for _, r in rows), wide(title, F(34, True)), wide(sub, F(21))) + 2 * m); H = head + sum((44 if l else 0) + max(i.height for i, _ in r) + cap + 10 for l, r in rows) + 14; o = Image.new('RGB', (w, H), BG); d = ImageDraw.Draw(o); d.text((m, 22), title, FG, F(34, True)); d.text((m, 72), sub, DIM, F(21)); y = head
    for l, r in rows:
        if l: d.text((m, y + 4), l, FG, F(25, True)); y += 44
        x = m
        for i, c in r: assert wide(c, F(20)) <= i.width, (out, c); d.text((x + 2, y + 6), c, DIM, F(20)); o.paste(i, (x, y + cap)); x += i.width + g
        y += max(i.height for i, _ in r) + cap + 10
    os.makedirs(O, exist_ok=True); o.save(O + out, quality=90, subsampling=0); print(out, o.size, os.path.getsize(O + out) // 1024, 'kB')


def skeleton(j, names):
    """the bones drawn over a picture of him as he stands, their names at the sides"""
    im = pic(j); w, h = im.size; g = Image.blend(im, Image.new('RGB', im.size, (18, 19, 21)), .30); az, el, at, size, _ = S.A.V[j[1]]; a, e = math.radians(az), math.radians(el); d_ = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); at = np.array(at, float); eye = at + d_ * 14; r = np.cross(-d_, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, -d_); k = h / 2 / (size / 2 / 14); proj = lambda p: np.array([w / 2 + (p - eye) @ r / ((eye - p) @ d_) * k, h / 2 - (p - eye) @ u / ((eye - p) @ d_) * k]); side = 220 if names else 0; o = Image.new('RGB', (w + 2 * side, h), BG); o.paste(g, (side, 0)); d = ImageDraw.Draw(o); tint = lambda n: (120, 215, 255) if n.startswith('Left') else (255, 190, 90) if n.startswith('Right') else (170, 240, 140); L = []
    for n, p, a_, b_ in R.BONES:
        if n == 'Root': a_, b_ = R.A(0, 0, 0), R.A(0, 0, .14)
        P, Q = proj(a_) + (side, 0), proj(b_) + (side, 0); v = Q - P; l = np.linalg.norm(v); q = np.array((-v[1], v[0])) / max(l, 1e-6) * min(10, l * .13); c = P + v * .14; d.polygon([tuple(P), tuple(c + q), tuple(Q), tuple(c - q)], outline=tint(n), width=3); z = 4 if 'Claw' in n else 7; d.ellipse((P[0] - z, P[1] - z, P[0] + z, P[1] + z), fill=tint(n), outline=(0, 0, 0)); L.append((n, P + v * .3))
    if names:
        for s in (0, 1):
            K = sorted([(p[1], n, p) for n, p in L if (n.startswith('Left') if s else n.startswith('Right')) or (not n.startswith(('Left', 'Right')) and (n in ('Head', 'Neck', 'Spine', 'Root')) == bool(s))]); y = 20; ys = []
            for yy, n, p in K: y = max(y, yy - 12); ys.append(y); y += 32
            over = max(0, ys[-1] + 32 - h)
            for (yy, n, p), y in zip(K, ys): y -= over * (y / max(ys[-1], 1)); t = F(19, True); x = side + w + 12 if s else side - 12 - d.textlength(n, font=t); d.text((x, y), n, tint(n), t); d.line([(x - 6 if s else side - 6, y + 12), tuple(p)], fill=tuple(int(c * .6) for c in tint(n)), width=1)
    return o


if __name__ == '__main__':
    if sys.argv[1:]:          # only some sheets: pictures that are not needed may be missing
        real = pic; pic = lambda j: real(j) if os.path.exists(f'{S.OUT}/{S.key(j)}.png') else Image.new('RGB', (480, 480))
    Z = S.SETS; C = lambda J, caps: [(pic(j), c) for j, c in zip(J, caps)]; f, l, b = Z['rig']; w = Z['whole']
    sheet('1_skeleton.jpg', 'ASTRA R08: the skeleton, 30 bones', 'Same bone names as the ASTRA in the game; the short arm now ends after the elbow, and each long claw has a bone of its own. Orange: his right. Blue: his left. Green: the middle.', [('', [(skeleton(f, True), 'front'), (skeleton(l, False), 'from his left'), (skeleton(b, False), 'back')])])
    sheet('2_whole_body.jpg', 'ASTRA R08: whole-body test poses', DAY, [('', C(w[0:10:2], ['as he stands (approved)', 'stalking step', 'claw strike', 'crouched, threatening', 'rearing up'])), ('', C(w[1:10:2], ['as he stands (approved)', 'stalking step', 'claw strike', 'crouched, threatening', 'rearing up']))])
    sheet('3_night.jpg', 'ASTRA R08: the same poses by torch at night', 'My own night scene with torch and moon, nothing brightened; not Roblox itself.', [('', C(Z['night'], ['as he stands', 'stalking step', 'claw strike', 'crouched', 'rearing up']))])
    j = Z['jaw']; a = ['shut, 0°', 'partly open, 17°', 'as he stands, 34°', 'wide open, 43°']; sheet('4_jaw.jpg', 'ASTRA R08: the jaw, moved by the full skeleton', 'Tested at 44 angles, degree by degree, with the head still, and 88 more times with head, neck and body moving: no teeth, gums or skull touch.', [('Head still', C(j[:4], a)), ('Head turned to his left', C(j[4:8], a)), ('Crouched', C(j[8:], a))])
    t = Z['trunk']; sheet('5_head_and_waist.jpg', 'ASTRA R08: head and waist, one movement at a time', ONE, [('', C(t[:5], ['head to his left', 'head to his right', 'head tilted', 'head down', 'head up'])), ('', C(t[5:], ['bent forward', 'bent back', 'waist turned', 'leaning to the side']))])
    r = Z['arms']; n = ['arm forward', 'arm back', 'arm outwards', 'arm high, elbow bent', 'elbow bent']; sheet('6_arms.jpg', 'ASTRA R08: both arms, one joint at a time', ONE, [('Long arm (his right)', C(r[:5], n)), ('', C(r[5:10], ['elbow straightened', 'shoulder raised', 'hand bent in', 'hand bent out', 'arm twisted'])), ('Short arm (his left)', C(r[10:], n))])
    q = Z['legs']; n = ['leg forward', 'leg back', 'leg outwards', 'knee bent', 'toes down', 'toes up']; sheet('7_legs.jpg', 'ASTRA R08: both legs, one joint at a time', ONE, [('Right leg', C(q[:6], n)), ('Left leg', C(q[6:], n))])
    k = Z['close']; n = ['short arm high, from behind', 'long arm high, from behind', 'short arm, elbow bent', 'long arm, elbow bent', 'right leg forward, groin', 'left leg forward, behind', 'left knee bent', 'right knee bent', 'head turned, throat', 'head up, throat', 'head down, nape', 'head turned, nape', 'claws spread', 'claws as he stands', 'claws closed', 'hand bent in']; sheet('8_joints_close.jpg', 'ASTRA R08: the joints up close', DAY, [('', C(k[i:i + 4], n[i:i + 4])) for i in range(0, 16, 4)])

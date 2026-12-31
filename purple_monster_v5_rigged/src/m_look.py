"""quick clay strips of a clip, for judging the movement.    python m_look.py CLIP VIEW[,VIEW] FRAMES(first:last:step) OUT.png"""
import os, sys
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m_clips as C  # noqa: E402
import k_view as V  # noqa: E402
F = C._m['f'][~C._m['cap']]; W = C._w.astype(float)
def one(a): (p, mv), v, i, px = a; from PIL import ImageDraw; q = C.P.skin(C._m['v'], W, C.P.frames(p, mv)); im = V.look(q, F, v, at=(0, -.1, 1.2), size=2.9, px=px, aspect=.95); d = ImageDraw.Draw(im); y = im.proj((0, 0, 0))[1]; d.line((0, y, im.width, y), fill=(120, 90, 60)); d.text((5, 4), f'{i}  {i / C.FPS:.2f} s', fill=(255, 220, 120)); return im
if __name__ == '__main__':
    n, vs, fr, out = sys.argv[1:5]; c, _ = C.clip(n); a, b, s = (int(x) for x in fr.split(':')); I = list(range(a, min(b, len(c) - 1) + 1, s)); px = int(sys.argv[5]) if len(sys.argv) > 5 else 330; per = int(sys.argv[6]) if len(sys.argv) > 6 else 8
    with Pool(4) as p: ims = p.map(one, [(c[i], v, i, px) for v in vs.split(',') for i in I])
    V.rows([V.row(ims[k * len(I) + j:min(k * len(I) + j + per, (k + 1) * len(I))], 3) for k in range(len(vs.split(','))) for j in range(0, len(I), per)], 3).save(out)

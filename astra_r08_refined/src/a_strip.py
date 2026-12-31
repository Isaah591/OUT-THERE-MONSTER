"""joins pictures of work/view (or any paths) side by side.    python a_strip.py OUT.png PER_ROW NAME [NAME ...]"""
import os, sys
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/work/view/'
if __name__ == '__main__':
    out, per, L = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = [Image.open(n if n.endswith('.png') else D + n + '.png').convert('RGB') for n in L]; R = [I[i:i + per] for i in range(0, len(I), per)]; W = max(sum(i.width for i in r) for r in R); H = sum(max(i.height for i in r) for r in R); o = Image.new('RGB', (W, H)); y = k = 0
    for r in R:
        x = 0
        for i in r: o.paste(i, (x, y)); ImageDraw.Draw(o).text((x + 6, y + 4), os.path.basename(L[k]), fill=(200, 200, 200)); x += i.width; k += 1
        y += max(i.height for i in r)
    o.save(out)

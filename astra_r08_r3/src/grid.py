"""python grid.py OUT HEIGHT COLS FILE...   pictures side by side (paths without .png)"""
import sys
from PIL import Image
out, h, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(f + '.png').convert('RGB') for f in sys.argv[4:]]; I = [i.resize((round(i.width * h / i.height), h)) for i in I]; w = max(i.width for i in I); o = Image.new('RGB', (c * (w + 6), -(-len(I) // c) * (h + 6)))
for k, i in enumerate(I): o.paste(i, ((k % c) * (w + 6), (k // c) * (h + 6)))
o.save(out); print(o.size)

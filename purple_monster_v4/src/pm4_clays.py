"""python pm4_clays.py OUT.png HEIGHT VIEWS A.npz B.npz ..: several bare shapes, one per column, lit like the final pictures; a view called `shape` gives the black outline"""
import os, sys
import numpy as np, scipy.spatial  # noqa
import bpy
import pm4_view as V
from PIL import Image, ImageDraw, ImageFont
out, h, views, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(','), sys.argv[4:]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20); cols = []
V.VIEWS.update(hb=(-140, 24, (0, -.10, 2.10), .98, .98), shape=(0, -1, (0, -.18, 2.03), .98, .98), hf=(0, -1, (0, -.18, 2.03), .98, .98), h34=(40, 2, (0, -.16, 2.03), .98, .98), hs=(90, 0, (0, -.12, 2.03), .98, .98), shape34=(40, 2, (0, -.16, 2.03), .98, .98), shapes=(90, 0, (0, -.12, 2.03), .98, .98))
for f in fs:
    V.scene(8); d = np.load(f); ob = V.mesh_from(d['v'], d['f'], 'clay'); m = bpy.data.materials.new('clay'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.32, .29, .34, 1); b.inputs['Roughness'].default_value = .62; k = bpy.data.materials.new('k'); k.use_nodes = True; q = k.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (0, 0, 0, 1); q.inputs['Specular IOR Level'].default_value = 0; ob.data.materials.append(m); ims = []
    for v in views:
        sil = v.startswith('shape'); V.world((.42, .43, .45) if sil else (.03, .03, .033)); ob.data.materials[0] = k if sil else m; p = f'{out}.{os.path.basename(f)}.{v}.png'; V.shoot(v, p, h, 0.001 if sil else 1.0); ims.append(Image.open(p).convert('RGB').copy()); os.remove(p)
    C = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims) + 28), (24, 24, 26)); ImageDraw.Draw(C).text((8, 3), os.path.basename(f)[:-4], (230, 230, 230), F); y = 28
    for i in ims: C.paste(i, (0, y)); y += i.height
    cols.append(C)
S = Image.new('RGB', (sum(c.width + 6 for c in cols), max(c.height for c in cols)), (60, 60, 62)); x = 0
for c in cols: S.paste(c, (x, 0)); x += c.width + 6
S.save(out); print(S.size)

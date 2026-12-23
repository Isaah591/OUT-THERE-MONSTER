"""python pm4_clay.py IN.npz OUT.png HEIGHT view,view [gain]: grey pictures of a bare shape, side by side"""
import sys
import numpy as np, scipy.spatial  # noqa
import bpy
import pm4_view as V
from PIL import Image
d = np.load(sys.argv[1]); h = int(sys.argv[3]); g = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
V.scene(10); V.world((.03, .03, .033)); ob = V.mesh_from(d['v'], d['f'], 'clay'); m = bpy.data.materials.new('clay'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.32, .30, .33, 1); b.inputs['Roughness'].default_value = .6; ob.data.materials.append(m); ims = []
for v in sys.argv[4].split(','):
    p = f'{sys.argv[2]}.{v}.png'; V.shoot(v, p, h, g); ims.append(Image.open(p).convert('RGB').copy()); __import__('os').remove(p)
S = Image.new('RGB', (sum(i.width + 6 for i in ims), h), (60, 60, 62)); x = 0
for i in ims: S.paste(i, (x, 0)); x += i.width + 6
S.save(sys.argv[2])

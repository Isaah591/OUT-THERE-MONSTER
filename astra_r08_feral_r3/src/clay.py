"""quick clay pictures of work/*.npz.    python clay.py OUTNAME HEIGHT SAMPLES FILE[,FILE] VIEW..."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import g_view as A, bpy  # noqa: E402
from r_look import mesh  # noqa: E402
bpy.ops.wm.read_factory_settings(use_empty=True); out, h, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for f in sys.argv[4].split(','):
    p = f if '/' in f else f'{ROOT}/work/{f}.npz'; z = np.load(p); c = z['col'] if 'col' in z else np.float32([(.26, .13, .07), (.16, .03, .03), (.50, .42, .30), (.45, .36, .15), (.30, .17, .10), (.9, .05, .02)])[z['mat']] if 'mat' in z else None; o = mesh(os.path.basename(f), z['V'], z['Q'], c); m = bpy.data.materials.new(f); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .75; b.inputs['Base Color'].default_value = (.55, .48, .30, 1) if 'teeth' in f else (.30, .28, .26, 1); o.data.materials.append(m)
    if c is not None: a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'col'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
os.makedirs(ROOT + '/work/view', exist_ok=True)
for v in sys.argv[5:]: A.shoot(bpy.context.scene, os.environ.get('LIGHT', 'day'), v, h, n, f'{ROOT}/work/view/{out}_{v}', int(os.environ.get('THREADS', 4)))

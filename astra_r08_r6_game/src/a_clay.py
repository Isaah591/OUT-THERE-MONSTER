"""quick clay pictures: the simplified parts beside the sculpt.    python a_clay.py FILE.npz|solid HEIGHT SAMPLES VIEW [VIEW ...]    -> work/view/NAME_VIEW.png"""
import os, sys
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
sys.path.insert(0, R6 + '/src'); import g_view as A, bpy          # noqa
from r_look import mesh          # noqa
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); who, h, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); m = A.L.plain('clay', (.30, .28, .26), 0); os.makedirs(W + 'view', exist_ok=True)
    if who == 'sculpt':
        nk = np.load(SC + 'neck.npz')
        for f in ('skin_body', 'skin_stump', 'skin_head_U', 'skin_head_L', 'skin_head_S', 'teeth_C', 'eyes_C', 'hrods_C', 'claws', 'rods', 'sinew'):
            z = np.load(SC + f + '.npz'); v = z['V'].copy()
            if f == 'skin_body': v[nk['i']] = nk['V']
            mesh(f, v, z['Q']).data.materials.append(m)
    else:
        z = np.load(W + who + '.npz')
        for p in PARTS: mesh(p, z[p + '_v'], z[p + '_f']).data.materials.append(m)
    for v in sys.argv[4:]: A.shoot(bpy.context.scene, 'day', v, h, n, f'{W}view/{who}_{v}', int(os.environ.get('THREADS', 4)))

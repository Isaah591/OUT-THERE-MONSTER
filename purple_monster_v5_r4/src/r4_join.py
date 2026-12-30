"""the approved look as the source of the game model     python r4_join.py APPROVED.npz      APPROVED: purple_monster_v5_one_hide/src/build.sh with the teeth "A: Long" (purple_monster_v5_long_teeth)

-> model/work/s_r4.npz, with `tooth` added: the teeth and the new gum round their roots. Nothing is moved or recoloured."""
import sys
import numpy as np
import r4_shape as S
z = dict(np.load(sys.argv[1])); z['tooth'] = (z['zone'] == 4) | ((z['zone'] == 2) & (z['src'] == -1)); np.savez(S.SCULPT, **z); print('points of teeth and new gum', int(z['tooth'].sum()), 'content', S.content(z))

"""the chosen hide and the chosen mouth in one sculpt     python r3_join.py JOINED.npz MOUTH.npz      JOINED: purple_monster_v5_study/both.py H_scarred.npz s_HUMAN.npz JOINED.npz      -> model/work/s_r3.npz (with `tooth`: new teeth and new gum)"""
import os, sys
import numpy as np
import r3_shape as S
z = dict(np.load(sys.argv[1])); m = np.load(sys.argv[2]); key = lambda a: np.ascontiguousarray(a).view('V12').ravel(); z['tooth'] = (z['src'] < 0) & np.isin(key(z['v']), key(m['v'][m['src'] < 0])); np.savez(S.SCULPT, **z); print('new points of the mouth', int(z['tooth'].sum()), 'content', S.content(z))

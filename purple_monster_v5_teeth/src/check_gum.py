"""the gums alone: python check_gum.py TEETH.npz OUT.npz   takes the teeth out, so that check_pinholes.py (purple_monster_v5_face/src/face) and check_behind.py show what lies behind them"""
import sys,numpy as np
z=np.load(sys.argv[1]); n=(z['tooth']<0).sum(); f=z['f']; np.savez(sys.argv[2],v=z['v'][:n],f=f[(f<n).all(1)],grid=z['grid'][:n])

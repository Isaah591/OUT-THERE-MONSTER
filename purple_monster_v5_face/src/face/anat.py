import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import sys,time; sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np; t=time.time()
import pm5_dread as D
D.T.setup('twin') if len(sys.argv)>1 else None
D.anatomy(); S=D.S; print('anatomy',round(time.time()-t),'rim',D.G['rim'],'step',S.STEP,S.LO,S._G['D'].shape)
z=np.load('box.npz'); F=z['F']; ax=[z['lo'][k]+.0035*np.arange(F.shape[k]) for k in range(3)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
np.savez('anat.npz',D=S.look(P).reshape(F.shape).astype(np.float32),m=D.G['muzzle'](P).reshape(F.shape).astype(np.float32),rim=np.array(D.G['rim'])); print(D.MUZZLE if len(str(D.MUZZLE))<900 else str(D.MUZZLE)[:900], round(time.time()-t))

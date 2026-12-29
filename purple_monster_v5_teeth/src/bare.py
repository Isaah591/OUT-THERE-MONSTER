"""the approved head's volume round the mouth, once with its teeth (to prove it is the stored one) and once without"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..')); FACE=REPO+'/purple_monster_v5_face/src/face'
import sys,time; sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np; from multiprocessing import Pool; import pm5_dread as D, pm5_shape as S, pm5_build as B, pm5_polish as Q; from pm5_build import G
if __name__=='__main__':
    OUT=os.getcwd(); os.chdir(REPO+'/purple_monster_v5/src')          # its helpers read their files from there
    t0=time.time(); H=.0035; z=np.load(OUT+'/box.npz'); F0,LO=z['F'],z['lo']; D.prepare(); print('ready',round(time.time()-t0),flush=True)
    with Pool(4) as p: Q.settle(p)
    S._G['M']=G['M']; print('settled',round(time.time()-t0),flush=True)
    lo=np.round((np.array((-.085,-.42,1.86))-LO)/H).astype(int); hi=np.round((np.array((.13,-.22,2.11))-LO)/H).astype(int); P=np.stack(np.meshgrid(*[LO[k]+H*np.arange(lo[k],hi[k]) for k in range(3)],indexing='ij'),-1); sh=P.shape[:3]; P=P.reshape(-1,3); print(sh,len(P))
    f=lambda: np.concatenate([D.join(q)[0] for q in np.array_split(P,4)]).reshape(sh)
    a=np.clip(f(),-.03,.03); st=F0[tuple(slice(i,j) for i,j in zip(lo,hi))].astype(float); e=np.abs(a-st)*1000; T=D.teeth(); far=[type(T[0])((9,9,9),(9,9,9.02),.01,1)]; t=np.stack([k(P) for k in T],0); G['teeth']=far; b=np.clip(f(),-.03,.03); near=np.abs(a)<.01
    print('with teeth against the stored volume, mm near the surface: median %.4f 99%% %.4f max %.3f'%tuple(np.percentile(e[near],[50,99,100])),'cells the teeth added',((a<0)&(b>=0)).sum()); np.savez(OUT+'/bare.npz',a=a,b=b,st=st,lo=lo,hi=hi,t=t.reshape(len(T),*sh).astype(np.float32)); print('done',round(time.time()-t0))

"""keeps the outline: the old folds stood out from the body, a smooth surface through their middle makes the creature narrower. This works out, softly over a hand's breadth, how far the outer side of the approved surface stands above the clean one, so that the hide can start from there
    python keep.py [SHARE]     needs field.npz and the approved sculpt O.npz in the work folder; writes keep.npz (metres, one number per point)"""
import os,sys,time; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..')); sys.path[:0]=[HERE,REPO+'/purple_monster_v5/src']; sys.dont_write_bytecode=True
import numpy as np, scipy.spatial, pm5_build as B; from concurrent.futures import ThreadPoolExecutor as TP
KD=scipy.spatial.cKDTree; t0=time.time(); share=float(sys.argv[1]) if len(sys.argv)>1 else 1.
z=np.load('field.npz'); v,n,f=z['v'].astype(float),z['n'].astype(float),z['f']; o=np.load('O.npz'); b,bn=o['v'].astype(float),o['n'].astype(float); C=460025; p=np.random.default_rng(1).choice(C,42000,replace=False)
R=.032; K=90; r=np.random.default_rng(2); bi=r.choice(len(b),len(b)//3,replace=False); si=np.arange(0,C,2)
def high(S,Sn):
    T=KD(S)
    def one(q):
        e,j=T.query(v[q],k=K*3,distance_upper_bound=R); ok=np.isfinite(e); j=np.where(ok,j,0); ok&=(Sn[j]*n[q][:,None]).sum(2)>.15; h=((S[j]-v[q][:,None])*n[q][:,None]).sum(2); h=np.where(ok,h,np.nan); u=np.nanquantile(np.where(ok.sum(1)[:,None]>12,h,0),.90,axis=1); u[ok.sum(1)<=12]=np.nan; return u
    with TP(4) as ex: return np.concatenate(list(ex.map(one,np.array_split(p,16))))
l=high(b[bi],bn[bi])-high(v[si],n[si]); g=np.isfinite(l); print('approved surface above the clean one, mm: 5, 50, 95 %',np.nanquantile(l,[.05,.5,.95])*1000)
l=np.clip(l[g],-.002,.018); q=p[g]; e,j=KD(v[q]).query(v[:C],k=24,workers=4); w=np.exp(-(e/.022)**2)*(((n[q][j]*n[:C][:,None]).sum(2)>.2)+1e-6); L=(w*l[j]).sum(1)/w.sum(1)          # soft, and only from the same side of a limb
e,j=KD(v[:C]).query(v,k=4,workers=4); L=L[j].mean(1); A=B.laplace(f,len(v)).tocsr()
for _ in range(80): L=A@L
np.savez('keep.npz',lift=(L*share).astype(np.float32)); print('lift mm: 5, 50, 95 %',(np.quantile(L,[.05,.5,.95])*share*1000).round(1),round(time.time()-t0),'s')

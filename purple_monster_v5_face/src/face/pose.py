"""into the approved pose: old points take their approved place, new ones follow the skull, inside-out folds are laid flat again"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import sys,time; sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.sparse as sp, pm5_build as B; from scipy.sparse.linalg import splu
t=time.time(); W=REPO+'/purple_monster_v5/model/work/'; z=np.load('whole.npz'); a,f,src=z['v'],z['f'],z['src']; M=np.load('head_base.npz')['M']; old=np.load(W+'s_x_arms.npz')['v'].astype(float); n=len(a); has=src>=0
A=B.laplace(f,n).tocsr().astype(float); Adj=(A>0).astype(float)
def ring(m,k):
    m=m.astype(float)
    for _ in range(k): m=((Adj@m)+m>0).astype(float)
    return m>0
def solve(d,free,soft=0):
    """displacement of the free points: as smooth as possible (its curvature is kept low, not only its slope) and tied to the fixed ones"""
    i=np.flatnonzero(free); L=(sp.identity(n,format='csr')-A); near=np.flatnonzero(ring(free,1)); K=L[near]; Q=(K.T@K).tocsr(); S=Q[i][:,i]+1e-9*sp.identity(len(i)); r=-(Q[i][:,np.flatnonzero(~free)]@d[~free]); lu=splu(S.tocsc()); o=d.copy(); o[i]=np.stack([lu.solve(r[:,k]) for k in range(3)],1); return o
base=np.c_[a,np.ones(n)]@M; d=np.zeros((n,3)); d[has]=old[src[has]]-base[has]
T0=a[f]; N0=np.cross(T0[:,1]-T0[:,0],T0[:,2]-T0[:,0])
def turned(b): T=b[f]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); return (N*N0).sum(1)<.05*np.linalg.norm(N,axis=1)*np.linalg.norm(N0,axis=1)
new=~has; d=solve(d,new); b=base+d; print('new points posed',new.sum(),round(time.time()-t),'s; turned',turned(b).sum())
free=np.zeros(n,bool); bent=b.copy()
import scipy.sparse.csgraph as cg
for it in range(7):
    k=turned(bent); print('round',it,'turned over',k.sum(),'points freed',free.sum(),round(time.time()-t),'s',flush=True)
    if not k.any(): break
    s=np.zeros(n,bool); s[f[k].ravel()]=1; free|=ring(s,3 if it<4 else 6); D=bent-a; D=solve(np.where(free[:,None],0,(b-a)),free); bent=a+D
mv=np.linalg.norm(bent-b,axis=1)*1000; print('points moved by the untangling',(mv>1e-3).sum(),f'= {(mv>1e-3).mean():.2%}','how far mm',np.percentile(mv[mv>1e-3],[50,90,99,100]).round(2))
np.savez('posed.npz',v=bent,b0=b,free=free,new=new); print(round(time.time()-t))

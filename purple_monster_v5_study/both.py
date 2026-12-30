"""a new mouth on a new hide, to look at them together. Both keep the approved points' numbers, so the mouth's patch is exchanged triangle for triangle.     python both.py SEWN_HIDE.npz MOUTH.npz OUT.npz"""
import os,sys; import numpy as np
REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); o=np.load(REPO+'/purple_monster_v5_face/model/work/s_x_face.npz'); h,m=np.load(sys.argv[1]),np.load(sys.argv[2]); nb=len(o['v'])
def key(F): F=np.sort(F.astype(np.int64),1); return (F[:,0]*nb+F[:,1])*2**21+F[:,2]
def named(z): s=z['src'].astype(np.int64); F=z['f'].astype(np.int64); a=(s[F]>=0).all(1); return s,F,a,key(s[F[a]])
assert nb<2**21; bk=np.sort(key(o['f'])); hs,hf,ha,hk=named(h); ms,mf,ma,mk=named(m); isin=lambda x,y:np.isin(x,y)
gone=np.setdiff1d(bk,mk); drop=np.zeros(len(hf),bool); drop[np.flatnonzero(ha)[isin(hk,gone)]]=1; assert drop.sum()==len(gone),'the mouth lies outside the approved head'
new=np.ones(len(mf),bool); new[np.flatnonzero(ma)[isin(mk,bk)]]=0; add=mf[new]; at=np.full(nb,-1); k=hs>=0; at[hs[k]]=np.flatnonzero(k); fresh=np.unique(add[ms[add]<0]); num=np.full(len(ms),-1); num[ms>=0]=at[ms[ms>=0]]; num[fresh]=len(hs)+np.arange(len(fresh)); assert (num[add]>=0).all()
F=np.r_[hf[~drop],num[add]]; out={}
for q in ('v','n','c','r','micro','eye','k','zone'): out[q]=np.r_[h[q],m[q][fresh].astype(h[q].dtype)]
i=np.flatnonzero(ms>=0); j=at[ms[i]]; ok=j>=0; touched=np.unique(add[ms[add]>=0])
for q in ('n','c','r','micro','k'): out[q][num[touched]]=m[q][touched]
use=np.zeros(len(out['v']),bool); use[F]=1; ren=np.cumsum(use)-1; out={q:x[use] for q,x in out.items()}; F=ren[F]; e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); _,c=np.unique(e[:,0]*len(use)+e[:,1],return_counts=True)
np.savez(sys.argv[3],f=F.astype(np.int32),src=np.r_[hs,np.full(len(fresh),-1)][use],**out); print(os.path.basename(sys.argv[3]),'points',use.sum(),'triangles exchanged',drop.sum(),'for',len(add),'open edges',(c==1).sum(),'more than two sides',(c>2).sum())

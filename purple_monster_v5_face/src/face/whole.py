"""the complete body from the stored volume with the new head block in it; every point that is the same as before is recognised"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import sys,time; sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.spatial, pm5_build as B; from skimage.measure import marching_cubes
t=time.time(); W=REPO+'/purple_monster_v5/model/work/'; H=.0035
F=np.load(W+'q_dread_field.npy',mmap_mode='r'); z=np.load('newbox.npz'); b=np.load('box.npz'); i0,i1,o=b['i0'],b['i1'],b['o']
# the lower body needs no new surface: only the slab from the chest up is run again
k0=int(round((1.55-o[2])/H)); G0=np.pad(np.asarray(F[:,:,k0:],np.float32),1,constant_values=.03); G0[:,:,0]=G0[:,:,1]; ov,of,_,_=marching_cubes(G0,0.); ov=(ov-1)*H+o+(0,0,k0*H); ov,of=B.whole(ov,of); oraw=ov.copy(); [ov:=B.smooth(ov,of,it) for it in (3,5)]; G=np.asarray(F[:,:,k0:],np.float32).copy(); G[i0[0]:i1[0],i0[1]:i1[1],i0[2]-k0:i1[2]-k0]=z['F']; G=np.pad(G,1,constant_values=.03); G[:,:,0]=G[:,:,1]
v,f,_,_=marching_cubes(G,0.); v=(v-1)*H+o+(0,0,k0*H); v,f=B.whole(v,f); raw=v.copy()
for it in (3,5): v=B.smooth(v,f,it)
if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*v[f[:,0]]).sum()<0: f=f[:,::-1]
q=np.load(W+'q_dread.npz'); qv,qf=q['v'].astype(float),q['f']; e,k1=scipy.spatial.cKDTree(qv).query(ov,workers=4); good=e<2e-6; e2,k2=scipy.spatial.cKDTree(oraw).query(raw,workers=4); same=(e2<1e-7)&good[k2]; k=k1[k2]; i_=np.flatnonzero(same); _,first=np.unique(k[i_],return_index=True); keep=np.zeros(len(i_),bool); keep[first]=1; same[i_[~keep]]=0
v[same]=qv[k[same]]; LA=B.laplace(f,len(v)); fr=~same
for _ in range(6): m_=(LA@v-v)*.5; v[fr]+=m_[fr]; m_=(LA@v-v)*-.52; v[fr]+=m_[fr]
 
print('slab',len(v),'same',same.sum(),round(time.time()-t))
# join: old triangles below a level where everything is the same, new ones above it
lev=1.70; oc=qv[qf][:,:,2].max(1); low=qf[oc<lev]; nc=v[f][:,:,2].max(1); top=f[nc>=lev]; bad=~same[top].all(1)&(v[top][:,:,2].min(1)<lev+.02); print('triangles at the join that differ',bad.sum())
new=np.full(len(v),-1); new[same]=k[same]; ex=np.unique(top); ex=ex[~same[ex]]; new[ex]=len(qv)+np.arange(len(ex)); V=np.concatenate([qv,v[ex]]); T=np.concatenate([low,new[top]]); u=np.unique(T); m=np.full(len(V),-1); m[u]=np.arange(len(u)); V=V[u]; T=m[T]; src=np.where(u<len(qv),u,-1)
ed=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); key=ed[:,0].astype(np.int64)*len(V)+ed[:,1]; _,c=np.unique(key,return_counts=True); print('points',len(V),'new',(src<0).sum(),'triangles',len(T),'open edges',(c==1).sum(),'edges with more than two',(c>2).sum(),'handles',(2-(len(V)-len(c)+len(T)))//2,'before',(2-(len(qv)-len(qf)*3//2+len(qf)))//2)
np.savez('whole.npz',v=V,f=T.astype(np.int32),src=src); print(round(time.time()-t),'s')

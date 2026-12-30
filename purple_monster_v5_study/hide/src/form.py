"""the clean body: under.npz without its lumps, with the drawn anatomy kept.     python form.py [size of the lumps to take out, metres]     writes form.npz (v, f, lift)"""
import os,sys,time; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.spatial, pm5_build as B; from skimage.measure import marching_cubes; from scipy import ndimage as nd; from scipy.sparse.csgraph import connected_components; import scipy.sparse as sp
KD=scipy.spatial.cKDTree; step=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); t0=time.time(); LUMP=float(sys.argv[1]) if len(sys.argv)>1 else .026; SHARP=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
z=np.load('under.npz'); F,lo,h=z['F'],z['lo'],float(z['h']); q=.005/h; n=((np.array(F.shape)-1)/q).astype(int); F=nd.zoom(F,[(m-1)*q/(s-1)*0+m/s for m,s in zip(n,F.shape)],order=1,grid_mode=False); hh=(np.array(z['F'].shape)-1)*h/(np.array(F.shape)-1); v,f,_,_=marching_cubes(F,0.,allow_degenerate=False); v=v*hh+lo; f=f.astype(np.int64)
if np.einsum('ij,ij->',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]]))<0: f=f[:,::-1]
def biggest(v,f): l=connected_components(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),)*2),directed=False)[1]; k=l==np.bincount(l).argmax(); i=np.cumsum(k)-1; return v[k],i[f[k[f[:,0]]]]
v,f=biggest(v,f); A=B.laplace(f,len(v)).tocsr().astype(float)
def blur(x,s):
    for _ in range(max(1,int(round(s*s/(.45*.005**2))))): x=.5*(x+A@x) if 0 else A@x
    return x
def low(x,s): g=blur(x,s); return 2*g-blur(g,s)          # keeps the large form at full size, takes everything smaller than about 3 s
o=np.load(REPO+'/purple_monster_v5_face/model/work/s_x_face.npz'); st=np.load('strokes.npz'); src=o['src']; m=src>=0; bv,bn=o['v'][m].astype(float),o['n'][m].astype(float); a=st['a'][src[m]].astype(float); cl=st['cleft'][src[m]].astype(float)
nn=B.normals(v,f).astype(float); nn=blur(nn,.01); nn/=np.linalg.norm(nn,axis=1)[:,None]; e,j=KD(bv).query(v,k=8,workers=4); w=np.exp(-(e/.008)**2)*np.clip((bn[j]*nn[:,None]).sum(2),.02,1)+1e-9; w/=w.sum(1)[:,None]; a=(a[j]*w).sum(1); cl=(cl[j]*w).sum(1); a=blur(a,.006); cl=blur(cl,.006)
feet=step(v[:,2],.05,.20); s=low(v,LUMP); x=v+(s-v)*(.35+.65*feet)[:,None]; keep=a-low(a,LUMP); x=x+nn*(SHARP*keep)[:,None]; x=x+(.5*(A@x-x))
print(len(v),'points; taken off, mm',np.quantile(((s-v)*nn).sum(1)*1000,[.02,.25,.5,.75,.98]).round(1),'anatomy put back',np.quantile(keep*1000,[.02,.5,.98]).round(1),round(time.time()-t0),'s')
np.savez('form.npz',v=x.astype(np.float32),f=f.astype(np.int32),a=a.astype(np.float32),cleft=cl.astype(np.float32),under=v.astype(np.float32))
if len(sys.argv)>3: c=np.full((len(v),3),.1,np.float32); np.savez(sys.argv[3],v=x.astype(np.float32),f=f.astype(np.int32),n=B.normals(x,f).astype(np.float32),c=c,r=np.full(len(v),.8,np.float32),micro=np.zeros(len(v),np.float32),eye=np.zeros(len(v),np.float32),k=np.ones(len(v),np.float32))

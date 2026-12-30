"""what the hide needs to know about the body, for every point of the refined net: run of the hide (along limbs, bent by the drawn muscles and bones), joints and their bending side, bone close under the hide, old wounds and old colour, distance to the head and the pincers.
    python field.py       form.npz -> field.npz"""
import os,sys,time; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.sparse as sp, scipy.spatial, pm5_build as B; from scipy.sparse.linalg import cg
KD=scipy.spatial.cKDTree; step=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); unit=lambda q:q/(np.linalg.norm(q,axis=-1)[...,None]+1e-12); t0=time.time()
z=np.load('form.npz'); v,f=z['v'].astype(float),z['f'].astype(np.int64); A=B.laplace(f,len(v)).tocsr().astype(float)
o=np.load(REPO+'/purple_monster_v5_face/model/work/s_x_face.npz'); rb=np.load(REPO+'/purple_monster_v5/model/work/refine_base.npz'); src=o['src']; m=src>=0; free=np.zeros(len(src)); free[m]=rb['free'][src[m]]; part=np.full(len(src),5); part[m]=rb['part'][src[m]]; bv,bn=o['v'].astype(float),o['n'].astype(float)
def blur(x,s):
    for _ in range(max(1,int(round(s*s/(.45*.005**2))))): x=A@x
    return x
nn=unit(B.normals(v,f).astype(float)); nw=unit(blur(nn,.012)); e,j=KD(bv).query(v,k=12,workers=4); w=np.exp(-(e/.010)**2)*np.clip((bn[j]*nw[:,None]).sum(2),.01,1)**2+1e-12; w/=w.sum(1)[:,None]; take=lambda q:(q[j]*(w[...,None] if q.ndim>1 else w)).sum(1)
fr=take(free); pt=part[j[np.arange(len(v)),(w).argmax(1)]]; hide=take(o['k'].astype(float)); 
# colour of the old hide only, evened out over a hand's breadth
kk=np.clip(o['k'],0,1); wh=w*kk[j]+1e-9; col=(o['c'][j]*wh[...,None]).sum(1)/wh.sum(1)[:,None]; tr=wh.sum(1); col=blur(col*tr[:,None],.018)/blur(tr,.018)[:,None]; rough=blur(take(o['r'].astype(float)),.02); wound=blur(hide,.010)
# locked parts: distance from them
lock=free<=0; lv=bv[lock]; dl=KD(lv).query(v,workers=4,distance_upper_bound=.30)[0]; dl=np.minimum(dl,.30); s0=np.where(np.isin(pt,(5,)),0,1)
# the run: a potential that rises from soles and claw tips to the crown; its slope follows every limb
zero=(v[:,2]<.03)|((dl<.004)&(v[:,2]<1.45)&(v[:,1]<-.35)); one=(v[:,2]>2.30); fix=zero|one; val=one*1.0; L=sp.identity(len(v),format='csr')-A; deg=np.asarray((A>0).sum(1)).ravel(); L=sp.diags(deg)@L; u=np.flatnonzero(~fix); Lu=L[u][:,u]; r=-(L[u][:,np.flatnonzero(fix)]@val[fix]); from scipy.sparse import diags; q,info=cg((Lu+Lu.T)*.5,r,rtol=1e-7,maxiter=6000,M=diags(1/deg[u])); pot=val.copy(); pot[u]=q; print('potential',info,round(time.time()-t0),'s')
e1,e2=v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]; N=np.cross(e1,e2); a2=(N**2).sum(1)[:,None]+1e-20; g=(np.cross(N,e1)*(pot[f[:,2]]-pot[f[:,0]])[:,None]-np.cross(N,e2)*(pot[f[:,1]]-pot[f[:,0]])[:,None])/a2; g=unit(g); G=np.zeros_like(v); [np.add.at(G,f[:,i],g*np.sqrt(a2)) for i in range(3)]; G=unit(G)
def ten(d): return np.stack([d[...,0]**2,d[...,1]**2,d[...,2]**2,d[...,0]*d[...,1],d[...,0]*d[...,2],d[...,1]*d[...,2]],-1)
T=ten(G)*.35; st=np.load('strokes.npz'); P,ln,kd=st['P'].astype(float),st['line'],st['kind']; seg=[]; sd=[]; sk=[]
for i in range(ln.max()+1):
    p=P[ln==i,:3]; W=P[ln==i,3]
    for a,b,wa in zip(p[:-1],p[1:],W): k=max(2,int(np.linalg.norm(b-a)/.006)); t=np.linspace(0,1,k)[:,None]; seg.append(a*(1-t)+b*t); sd.append(np.repeat(unit(b-a)[None],k,0)); sk.append(np.full(k,kd[i]))
seg,sd,sk=map(np.concatenate,(seg,sd,sk)); e,j=KD(seg).query(v,k=6,workers=4); w=np.exp(-(e/.030)**2); T=T+(ten(sd[j])*w[...,None]).sum(1)*.5; T=blur(T,.030)
bone=np.zeros(len(v)); b=seg[sk==1]; e,_=KD(b).query(v,workers=4); bone=np.exp(-(e/.020)**2)
def axis(T,n):
    M=np.empty((len(T),3,3)); M[:,0,0],M[:,1,1],M[:,2,2]=T[:,0],T[:,1],T[:,2]; M[:,0,1]=M[:,1,0]=T[:,3]; M[:,0,2]=M[:,2,0]=T[:,4]; M[:,1,2]=M[:,2,1]=T[:,5]; p=np.eye(3)-n[:,:,None]*n[:,None,:]; M=p@M@p; w,q=np.linalg.eigh(M); return q[:,:,2],np.clip((w[:,2]-w[:,1])/(w[:,2]+1e-12),0,1)
D,sure=axis(T,nw); D=D*np.sign((D*G).sum(1)+1e-9)[:,None]
# one split of every triangle into four
E=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); key,inv=np.unique(E[:,0]*len(v)+E[:,1],return_inverse=True); a,b=key//len(v),key%len(v); m0=len(v)+inv.reshape(3,-1).T; F=np.concatenate([np.c_[f[:,0],m0[:,0],m0[:,2]],np.c_[f[:,1],m0[:,1],m0[:,0]],np.c_[f[:,2],m0[:,2],m0[:,1]],m0]); up=lambda q:np.concatenate([q,.5*(q[a]+q[b])])
V=up(v)+0; Af=B.laplace(F,len(V)).tocsr().astype(float); 
for _ in range(3): q=(Af@V-V)*.5; V=V+q; q=(Af@V-V)*-.53; V=V+q
o_={k:up(q).astype(np.float32) for k,q in dict(free=fr,hide=hide,wound=wound,col=col,rough=rough,lock=dl,bone=bone,a=z['a'].astype(float),cleft=z['cleft'].astype(float),pot=pot,sure=sure).items()}
part2=np.concatenate([pt,pt[a]]).astype(np.int8); D2=unit(up(D)); NW=unit(up(nw)); np.savez('field.npz',v=V.astype(np.float32),f=F.astype(np.int32),n=NW.astype(np.float32),d=D2.astype(np.float32),part=part2,**o_); print(len(V),'points',round(time.time()-t0),'s')

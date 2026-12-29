"""the new gums and teeth set into the baseline: only the patch of surface round the teeth is exchanged; every other point keeps its number, place and colour"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..')); FACE=REPO+'/purple_monster_v5_face/src/face'
import sys,time; sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.sparse as sp, scipy.spatial, pm5_build as B; from scipy.sparse.linalg import splu; from skimage.measure import marching_cubes
import teeth as T
KD=scipy.spatial.cKDTree; H=.0035; t0=time.time(); BASE=REPO+'/purple_monster_v5_face/model/work/s_x_face.npz'; o=np.load(BASE); g0,v0,f0=o['grid'].astype(float),o['v'].astype(float),o['f']; M=np.load('head_base.npz')['M']
A_,N_=np.load('base_box.npz'),np.load('newbox.npz'); Fo,Fn,LO=A_['F'],N_['F'],A_['lo']; ch=np.argwhere(np.abs(Fo-Fn)>1e-7); lo,hi=ch.min(0)-26,ch.max(0)+27; lo=np.maximum(lo,0); hi=np.minimum(hi,Fo.shape)
def mesh(F):
    v,f,_,_=marching_cubes(np.asarray(F[tuple(slice(i,j) for i,j in zip(lo,hi))],float),0.); return (v+lo)*H+LO,f
rv,rf=mesh(Fo); nv,nf=mesh(Fn); edge=lambda v:((v<LO+(lo+1.5)*H)|(v>LO+(hi-2.5)*H)).any(1)
rm=np.load('rawmap.npz'); e,j=KD(rm['raw']).query(rv,workers=4); k=np.where(e<1e-6,rm['idx'][j],-1); u_,c_=np.unique(k[k>=0],return_counts=True); print('unmatched',(k<0).sum(),'matched twice',(c_>1).sum())          # the old patch, point for point in the baseline's numbering (-1: crumbs the baseline had dropped)
er,kr=KD(rv).query(nv,workers=4); same=(er<1e-9)&(k[kr]>=0); u=np.full(len(nv),-1); u[same]=kr[same]
near=lambda v:KD(LO+ch*H).query(v,distance_upper_bound=.05,workers=4)[0]<.05
to=rf[(near(rv)&(k>=0))[rf].all(1)]; tn=nf[near(nv)[nf].all(1)]; m=u[tn]; tid=lambda q:np.sort(q,1)@np.array([len(rv)**2,len(rv),1],np.int64)
io,im=tid(to.astype(np.int64)),np.where((m>=0).all(1),tid(m.astype(np.int64)),-1); rem=to[~np.isin(io,im)]; add=tn[~np.isin(im,io)]; rem=rem[(k[rem]>=0).all(1)]
print('triangles taken out',len(rem),'put in',len(add)); sk=lambda q:np.sort(q.astype(np.int64),1); hs=lambda q:sk(q)@np.array([1<<42,1<<21,1],np.int64); out=np.flatnonzero(np.isin(hs(f0),hs(k[rem]))); print('found in the baseline',len(out),'of',len(rem)); assert len(out)==len(rem)
ids=np.full(len(nv),-1); ids[same]=k[kr[same]]; fresh=np.unique(add); fresh=fresh[ids[fresh]<0]; ids[fresh]=len(g0)+np.arange(len(fresh)); n1=len(g0)+len(fresh); G=np.r_[g0,nv[fresh]]; keepf=np.ones(len(f0),bool); keepf[out]=0; a3=ids[add]
# same winding as the baseline
tr=G[a3[:2000]]; nn=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]); from scipy import ndimage as nd
val=nd.map_coordinates(Fn.astype(float),((tr.mean(1)+.0015*nn/(np.linalg.norm(nn,axis=1)[:,None]+1e-15)-LO)/H).T,order=1); a3=a3[:,::-1] if (val>0).mean()<.5 else a3
F1=np.r_[f0[keepf],a3]; cn,lb=sp.csgraph.connected_components(sp.coo_matrix((np.ones(2*len(F1)),(np.r_[F1[:,0],F1[:,1]],np.r_[F1[:,1],F1[:,2]])),(n1,n1)),directed=False); big=np.bincount(lb[F1[:,0]]).argmax(); print('crumbs dropped, triangles',(lb[F1[:,0]]!=big).sum()); F1=F1[lb[F1[:,0]]==big]; used=np.zeros(n1,bool); used[np.unique(F1)]=1; re=np.cumsum(used)-1; G,F1=G[used],re[F1]; idx=np.flatnonzero(used); src=np.where(idx<len(g0),idx,-1); new=src<0; n=len(G); print('points',n,'new',new.sum(),'gone',(~used[:len(g0)]).sum(),round(time.time()-t0),'s')
A=B.laplace(F1,n).tocsr().astype(float); Adj=(A>0).astype(float)
def ring(m,j):
    m=m.astype(float)
    for _ in range(j): m=((Adj@m)+m>0).astype(float)
    return m>0
for _ in range(9): q=(A@G-G)*.5; G[new]+=q[new]; q=(A@G-G)*-.52; G[new]+=q[new]          # settle the new points only
d=np.zeros((n,3)); aff=lambda p:np.c_[p,np.ones(len(p))]@M; d[~new]=v0[src[~new]]-aff(g0[src[~new]]); i=np.flatnonzero(new); L=sp.identity(n,format='csr')-A; nr=np.flatnonzero(ring(new,1)); Kq=L[nr]; Q=(Kq.T@Kq).tocsr(); r=-(Q[i][:,np.flatnonzero(~new)]@d[~new]); lu=splu((Q[i][:,i]+1e-9*sp.identity(len(i))).tocsc()); d[i]=np.stack([lu.solve(r[:,j]) for j in range(3)],1); V=aff(G)+d; V[~new]=v0[src[~new]]
ed=np.sort(np.concatenate([F1[:,[0,1]],F1[:,[1,2]],F1[:,[2,0]]]),1); _,c=np.unique(ed[:,0].astype(np.int64)*n+ed[:,1],return_counts=True); lost=np.unique(f0[keepf]); print('baseline points lost with crumbs',(~np.isin(lost,src[src>=0])).sum()); print('open edges',(c==1).sum(),'edges with more than two sides',(c>2).sum())
# colour of the new gum: from the flesh next to it, never from a tooth
st=T.step; noise=T.noise; mix=lambda a,b,t:a+(np.asarray(b)-a)*np.asarray(t)[...,None]
co,ro,mo=o['c'].astype(float),o['r'].astype(float),o['micro'].astype(float); told=nd.map_coordinates(N_['T0'].astype(float) if 'T0' in N_.files else np.load('gum.npz')['T0'].astype(float),((g0-LO)/H).T,order=1,cval=.2,mode='constant'); box=((g0>LO+lo*H)&(g0<LO+hi*H)).all(1); pal=np.flatnonzero(box&(told>.0045)); e6,j6=KD(g0[pal]).query(G[new],k=8,workers=4); w=1/(e6+.0015)**1.5; w/=w.sum(1)[:,None]; tk=lambda q:(q[pal][j6]*(w[...,None] if q.ndim>1 else w)).sum(1)
all_t=T.all_teeth(); D=np.full(new.sum(),1.)
for q,up,seed in all_t: C=T.line(q,up,np.linspace(-.4,.05,14)); D=np.minimum(D,KD(C).query(G[new])[0]-q['w']/2000)
gum=np.array((.0090,.0028,.0054)); p_=G[new]; x=tk(co); f1,f2=noise(p_,.013,3),noise(p_,.006,4); w_=1-st(D,.002,.010); x=mix(x,gum*(1+.25*f1+.16*f2)[:,None],.8*w_); x=mix(x,x*.42,1-st(D,-.0005,.0030)); r_=tk(ro)*(1-w_)+w_*.64; k_=tk(mo)*(1-w_)+w_*.32
Cc=np.zeros((n,3)); Rr=np.zeros(n); Kk=np.zeros(n); Cc[~new],Rr[~new],Kk[~new]=o['c'][src[~new]],o['r'][src[~new]],o['micro'][src[~new]]; Cc[new],Rr[new],Kk[new]=x,r_,k_
# old points that were tinted as a tooth root but now lie on open gum
tint=(~new)&False; stale=np.zeros(n,bool); stale[~new]=(told[src[~new]]<.0045)&box[src[~new]]; e6,j6=KD(g0[pal]).query(G[stale],k=8,workers=4); w=1/(e6+.0015)**1.5; w/=w.sum(1)[:,None]; Cc[stale]=tk(co); Rr[stale]=tk(ro); Kk[stale]=tk(mo); print('old points repainted from tooth to gum',stale.sum())
# teeth
s=np.load('shells.npz'); sv_,sf,si,ss,stt=[s[q] for q in ('v','f','tooth','s','t')]; pv=aff(sv_); gp=np.flatnonzero(((G>LO+lo*H)&(G<LO+hi*H)).all(1)); KT=KD(G[gp]); lin=lambda c:np.array([(q/255+.055)**2.4/1.055**2.4 for q in c]); BONE,STAIN,ROT=lin((74,69,60)),lin((42,30,24)),lin((13,8,9))          # the approved teeth's own three colours
import json,os
if os.path.exists('palette.json'): BONE,STAIN,ROT=[np.array(q) for q in json.load(open('palette.json'))]
tc=np.zeros((len(sv_),3)); tr_=np.zeros(len(sv_)); tm=np.zeros(len(sv_))
for a,(q,up,seed) in enumerate(all_t):
    m=si==a; root=T.line(q,up,0.); e,j=KT.query(root,k=60); wt=np.exp(-(e/.010)**2); dd=(d[gp[j]]*wt[:,None]).sum(0)/wt.sum(); pv[m]+=dd; mm=ss[m]*q['len']; p=sv_[m]; along=np.c_[p[:,:2],p[:,2]*.25]; n1_,n2_,n3_=noise(p,.016,2,seed),noise(along,.0050,1,seed),noise(p,.0040,3,seed); deep=min(34.,.72*q['len']); sk_=nd.map_coordinates(Fn.astype(float),((p-LO)/H).T,order=1)*1000; reach=min(19.,.42*q['len']); dirt=np.maximum((1-st(sk_+3.2*n1_+1.8*n2_,.0,reach))*(1-st(ss[m]+.08*n1_,.22,.62)),1-st(mm+4*n1_,2.,14.)); assert np.isfinite(dirt).all(); crk=np.exp(-np.abs(noise(np.c_[np.cos(stt[m])*.02,np.sin(stt[m])*.02,mm/1000*.16],.0072,3,seed))/.055)*st(noise(p,.020,2,seed+5),-.15,.35)*(1-st(ss[m],.70,.92)); t_=np.clip(.5+1.1*n2_+.5*noise(p,.028,1,seed),0,1); patch=st(noise(np.c_[p[:,:2],p[:,2]*.5],.009,4,seed),.10,.42); tip=st(ss[m],.55,.95); c_=mix(np.tile(BONE,(m.sum(),1)),STAIN,np.clip((.30+.62*t_)*(1-.45*tip),0,1)); c_=mix(c_,ROT,np.clip(1.05*dirt+.70*crk+.55*patch*(1-.6*tip)+.35*st(n2_,.30,.75)*(1-tip),0,.95)); c_=c_*(1+.12*n3_)[:,None]
    if q['snap']: lat_=np.linalg.norm(p-T.line(q,up,ss[m]),axis=1)*1000; c_=mix(c_,STAIN*.8,.8*(np.abs((p[:,2]-root[2])*up*1000-mm)>1.2))          # the broken face
    tc[m]=c_; tr_[m]=.52+.22*dirt+.06*n3_; tm[m]=.55-.25*dirt; print(('upper' if up<0 else 'lower'),q['x'],'mm: gum at z',round(q['z'],4),'moved with the pose by',(np.linalg.norm(dd)*1000).round(1),'mm')
VV=np.r_[V,pv]; FF=np.r_[F1,sf+n].astype(np.int32); nt=len(pv); z8=lambda q,v_:np.r_[q,np.full(nt,v_)]; k0,zn,ey=np.zeros(n,np.float32),np.zeros(n,np.int8),np.zeros(n,np.float32); k0[~new]=o['k'][src[~new]]; zn[~new]=o['zone'][src[~new]]; zn[new]=2
ot=nd.map_coordinates(np.load('gum.npz')['T0'].astype(float),((g0-LO)/H).T,order=1,cval=.2,mode='constant')<.0008; print('old teeth: colour quartiles',np.percentile(o['c'][ot].mean(1),[10,25,50,75,90]).round(4),'dullness',np.median(o['r'][ot]).round(2)); vis=ss*np.array([q['len'] for q,_,_ in all_t])[si]>1; print('new teeth: colour quartiles',np.percentile(tc[vis].mean(1),[10,25,50,75,90]).round(4),'dullness',np.median(tr_[vis]).round(2))
np.savez('s_x_teeth.npz',v=VV.astype(np.float32),f=FF,n=B.normals(VV,FF).astype(np.float32),c=np.clip(np.r_[Cc,tc],0,1).astype(np.float32),r=np.clip(np.r_[Rr,tr_],.3,.97).astype(np.float32),micro=np.clip(np.r_[Kk,tm],0,1).astype(np.float32),eye=z8(ey,0).astype(np.float32),k=z8(k0,0).astype(np.float32),src=np.r_[src,np.full(nt,-1)],zone=z8(zn,4).astype(np.int8),grid=np.r_[G,sv_].astype(np.float32),tooth=np.r_[np.full(n,-1),si].astype(np.int16)); print('done',round(time.time()-t0),'s')

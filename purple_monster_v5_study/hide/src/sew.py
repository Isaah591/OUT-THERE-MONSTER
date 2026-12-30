"""the approved head and pincers, point for point from the corrected sculpt, sewn to a new hide.     python sew.py HIDE.npz OUT.npz"""
import os,sys,time; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.sparse as sp, scipy.spatial, pm5_build as B; from scipy.sparse.csgraph import connected_components
KD=scipy.spatial.cKDTree; step=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); t0=time.time()
def comp(F,n): return connected_components(sp.coo_matrix((np.ones(2*len(F)),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(n,n)),directed=False)[1]
def loops(F,n):
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); b=e[~np.isin(e[:,0]*n+e[:,1],e[:,1]*n+e[:,0])]; nx={}; [nx.setdefault(a,[]).append(c) for a,c in b.tolist()]; out=[]
    while nx:
        a=next(iter(nx)); l=[a]
        while True:
            c=nx.get(l[-1])
            if not c: break
            q=c.pop()
            if not c: del nx[l[-1]]
            if q==a: break
            l.append(q)
        out.append(np.array(l))
    return sorted(out,key=len,reverse=True)
def strip(P,Q):
    """triangles between two rims that run the same way: the cheapest walk round both"""
    n,m=len(P),len(Q); D=((P[:,None]-Q[None])**2).sum(2); i0,j0=np.unravel_index(D.argmin(),D.shape); D=np.roll(np.roll(D,-i0,0),-j0,1); D=np.pad(D,((0,1),(0,1)),mode='wrap'); C=np.full((n+1,m+1),np.inf); C[0,0]=0; W=np.zeros((n+1,m+1),np.int8)
    for i in range(n+1):
        for j in range(m+1):
            if i and C[i-1,j]+D[i,j]<C[i,j]: C[i,j]=C[i-1,j]+D[i,j]; W[i,j]=1
            if j and C[i,j-1]+D[i,j]<C[i,j]: C[i,j]=C[i,j-1]+D[i,j]; W[i,j]=2
    i,j=n,m; T=[]
    while i or j:
        if W[i,j]==1: T.append((0,(i-1+i0)%n,(i+i0)%n,(j+j0)%m)); i-=1
        else: T.append((1,(j-1+j0)%m,(j+j0)%m,(i+i0)%n)); j-=1
    return T
def close(P,no=()):
    """the smallest skin over a closed line of points; no: pairs that are joined already"""
    n=len(P); C=np.zeros((n,n)); X=np.zeros((n,n))
    for i,j in no: X[i,j]=1e3
    K_=np.zeros((n,n),int); ar=lambda a,b,c:np.linalg.norm(np.cross(b-a,c-a),axis=-1)/2+.04*np.maximum(np.maximum(((a-b)**2).sum(-1),((b-c)**2).sum(-1)),((a-c)**2).sum(-1))
    for g in range(2,n):
        for i in range(n-g): j=i+g; k=np.arange(i+1,j); c=C[i,k]+C[k,j]+ar(P[i],P[k],P[j]); m=c.argmin(); C[i,j]=c[m]+X[i,j]; K_[i,j]=k[m]
    T,todo=[],[(0,n-1)]
    while todo:
        i,j=todo.pop()
        if j-i>1: k=K_[i,j]; T.append((i,k,j)); todo+=[(i,k),(k,j)]
    return T
o=np.load(REPO+'/purple_monster_v5_face/model/work/s_x_face.npz'); rb=np.load(REPO+'/purple_monster_v5/model/work/refine_base.npz'); s=o['src']; m=s>=0; free=np.zeros(len(s)); free[m]=rb['free'][s[m]]; bv,bf=o['v'].astype(float),o['f'].astype(np.int64); F=bf[(free[bf]<=0).all(1)]; l=comp(F,len(bv)); c=np.bincount(l[F[:,0]]); F=F[c[l[F[:,0]]]>5000]; own=np.unique(F)
h=np.load(sys.argv[1]); v,f=h['v'].astype(float),h['f'].astype(np.int64); n=len(v)
# what the approved parts cover goes; islands of it are put back, so that only one rim per joint is left
off=(h['free']<.05)|(h['lock']<.0045); lk=h['lock'].astype(float).copy(); T=KD(bv); bn=o['n'].astype(float); hn=h['n'].astype(float); A=B.laplace(f,n).tocsr().astype(float)
# wrists: the approved hide hangs there in flaps. The new hide is first laid on the outermost approved surface and then cut where it runs onto the approved part, so that no rim slips under a flap
wr=np.flatnonzero((np.abs(v[:,0])>.40)&(lk<.10)); al=np.arange(len(wr))
for reach,low,soft in ((.034,.024,150),(.016,.008,50),(.009,.006,12)):          # first softly, then closer and closer; holes in the old wrist are not followed
    top_=np.full(len(wr),np.nan)
    for x in np.arange(reach,-low,-.003):
        m=np.flatnonzero(np.isnan(top_)); e,j=T.query(v[wr[m]]+hn[wr[m]]*x,k=5,workers=4,distance_upper_bound=.0035); ok=np.isfinite(e); j=np.where(ok,j,0); ok&=(bn[j]*hn[wr[m]][:,None]).sum(2)>.35; g=ok.any(1); j=j[np.arange(len(m)),ok.argmax(1)][g]; top_[m[g]]=((bv[j]-v[wr[m[g]]])*hn[wr[m[g]]]).sum(1)
    g=~np.isnan(top_); W=np.zeros(n); Q=np.zeros(n); W[wr[g]]=1; Q[wr[g]]=top_[g]
    for _ in range(soft): W,Q=A@W,A@Q
    Q=np.where(W>.02,Q/np.maximum(W,.02),0); print('wrists: hide moved mm',np.quantile(Q[wr]*1000,[.05,.5,.95]).round(1)); v[wr]+=hn[wr]*(Q[wr]*(1-step(lk[wr],.020,.095)))[:,None]
    q=v.copy()
    for _ in range(6): q=A@q
    v[wr]+=(q-v)[wr]*(.6*(1-step(lk[wr],.012,.05)))[:,None]; hn=B.normals(v,f)
mine=np.zeros(len(bv),bool); mine[own]=1; e,j=T.query(v[wr],k=6,workers=4); ok=(bn[j]*hn[wr][:,None]).sum(2)>.2; i=ok.argmax(1); j=j[np.arange(len(wr)),i]; e=e[np.arange(len(wr)),i]; d=KD(bv[own]).query(v[wr],workers=4)[0]; off[wr]=(mine[j]&(e<.009))|(d<.0040); lk[wr]=np.where(off[wr],0,np.maximum(d,.0045))
q=off[f].any(1); l=comp(f[q],n); c=np.bincount(l[f[q][:,0]],minlength=l.max()+1); top=np.argsort(-c)[:3]; print('covered pieces',c[top],'put back',(c>0).sum()-3); kill=q&np.isin(l[f[:,0]],top)
K=f[~kill]; l=comp(K,n); c=np.bincount(l[K[:,0]]); K=K[l[K[:,0]]==c.argmax()]; use=np.unique(K)
# no vertex may be touched by two rims' corners: trim points whose fan is broken
for _ in range(6):
    e=np.concatenate([K[:,[0,1]],K[:,[1,2]],K[:,[2,0]]]); b=e[~np.isin(e[:,0]*n+e[:,1],e[:,1]*n+e[:,0])]; x=np.flatnonzero(np.bincount(b[:,0],minlength=n)>1)
    if not len(x): break
    K=K[~np.isin(K,x).any(1)]; l=comp(K,n); c=np.bincount(l[K[:,0]]); K=K[l[K[:,0]]==c.argmax()]
use=np.unique(K)
# beside the seam the new hide lies on the approved surface
nr=use[lk[use]<.05]; e,j=T.query(v[nr],k=16,workers=4); w=np.exp(-(e/.006)**2)*np.clip((bn[j]*hn[nr][:,None]).sum(2),0,1)**2+1e-12; w/=w.sum(1)[:,None]; d=((bv[j]-v[nr][:,None])*hn[nr][:,None]).sum(2); d=np.clip((d*w).sum(1),-.03,.03); D=np.zeros(n); D[nr]=d
for _ in range(12): D[nr]=(A@D)[nr]
D[wr]=0; t=1-step(lk,.006,.045); v=v+hn*(D*t)[:,None]          # the wrists lie there already
L1,L2=loops(F,len(bv)),loops(K,n); print('rims, approved parts',[len(x) for x in L1][:9],'new hide',[len(x) for x in L2][:9]); assert len(L2)==3,len(L2)
i1=np.full(len(bv),-1); i1[own]=np.arange(len(own)); i2=np.full(n,-1); i2[use]=len(own)+np.arange(len(use)); V=np.r_[bv[own],v[use]]; FF=[i1[F],i2[K]]; seam=[]
def joined(a): G=F[np.isin(F,a).sum(1)>1]; e=np.unique(np.sort(np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]),1),axis=0); at={p:i for i,p in enumerate(a.tolist())}; return [tuple(sorted((at[p],at[q]))) for p,q in e.tolist() if p in at and q in at and abs(at[p]-at[q])>1]
for q,a in enumerate(L1[:3]):          # its left wrist: under one flap the rim turns back into a pocket nobody sees. The pocket is closed, and the hide is sewn to the outer edge
    if bv[a][:,0].mean()<.4: continue
    x,y=(int(np.linalg.norm(bv[a]-np.array(w),axis=1).argmin()) for w in ((.4935,-.4730,1.169),(.517,-.460,1.180))); a=np.roll(a,-x); m=(y-x)%len(a); assert 60<m<130,m; seam+=[(i1[a[k]],i1[a[i]],i1[a[j]]) for i,k,j in close(bv[a[:m+1]],joined(a[:m+1]))]; L1[q]=np.r_[a[m:],a[:1]]; print('pocket under the flap closed with',m-1,'triangles')
for a in L1[:3]:
    b=min(L2,key=lambda q:np.linalg.norm(v[q].mean(0)-bv[a].mean(0))); r=b[::-1]; 
    for k,x,y,z in strip(bv[a],v[r]): seam.append((i1[a[y]],i1[a[x]],i2[r[z]]) if k==0 else (i2[r[x]],i2[r[y]],i1[a[z]]))
extra=[]
for a in L1[3:]:          # small openings behind the jaw, inside the neck
    c=len(V)+len(extra); extra.append(bv[a].mean(0)); seam+= [(i1[a[(k+1)%len(a)]],i1[a[k]],c) for k in range(len(a))]
V=np.r_[V,np.array(extra).reshape(-1,3)]
while True:          # a seam edge that runs along an edge the approved part has already gets a point of its own in the middle
    G=np.concatenate(FF+[np.array(seam)]); nV=len(V); e=np.sort(np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]),1); key,c=np.unique(e[:,0]*nV+e[:,1],return_counts=True); bad=key[c>2]
    if not len(bad): break
    p_,q_=divmod(int(bad[0]),nV); two=[i for i,t in enumerate(seam) if p_ in t and q_ in t]; assert len(two)>1,two; two=two[:2]; new_=[]          # neighbours in the strip
    for i in two: t=list(seam[i]); r_=[x for x in t if x not in(p_,q_)][0]; k=t.index(r_); x,y=t[(k+1)%3],t[(k+2)%3]; new_+=[(x,nV,r_),(nV,y,r_)]
    seam=[t for i,t in enumerate(seam) if i not in two]+new_; rs=[[x for x in seam_ if x not in(p_,q_,nV)] for seam_ in new_]; m=.5*(V[p_]+V[q_]); V=np.r_[V,(m+.15*(np.mean([V[r[0]] for r in rs if r],0)-m))[None]]; extra.append(V[-1]); print('doubled seam edge split')
FF=G; N=len(V); src=np.r_[own,np.full(N-len(own),-1)]
e=np.sort(np.concatenate([FF[:,[0,1]],FF[:,[1,2]],FF[:,[2,0]]]),1); _,c=np.unique(e[:,0]*N+e[:,1],return_counts=True); d=np.concatenate([FF[:,[0,1]],FF[:,[1,2]],FF[:,[2,0]]]); _,cd=np.unique(d[:,0]*N+d[:,1],return_counts=True); print('seam triangles',len(seam),'open edges',(c==1).sum(),'more than two sides',(c>2).sum(),'turned over',(cd>1).sum())
# the seam settles; approved points do not move
A=B.laplace(FF,N).tocsr().astype(float); new=src<0; lkN=np.zeros(N); lkN[len(own):len(own)+len(use)]=lk[use]; z=new&(lkN<.012); 
for _ in range(10): q=A@V-V; V[z]+=.5*q[z]
get=lambda k,x: np.r_[o[k][own],h[k][use],np.repeat(np.asarray(o[k][own[:1]]),len(extra),0)] if x is None else x
C,R,M,Kk=(np.r_[o[k][own],h[k][use],np.repeat(o[k][own[:1]],len(extra),0)].astype(float) for k in ('c','r','micro','k')); nr=np.flatnonzero(new&(lkN<.06)); nr=nr[nr<len(own)+len(use)]; nn=B.normals(V,FF); M_=np.zeros(N); e,j=T.query(V[nr],k=6,workers=4); w=np.exp(-(e/.004)**2)*np.clip((bn[j]*nn[nr][:,None]).sum(2),.02,1)+1e-12; w/=w.sum(1)[:,None]; t=1-step(lkN[nr],.002,.055)
for q,k in ((C,'c'),(R,'r'),(M,'micro'),(Kk,'k')): x=o[k][j].astype(float); x=(x*(w[...,None] if x.ndim>2 else w)).sum(1); tt=t[:,None] if q.ndim>1 else t; q[nr]=q[nr]*(1-tt)+x*tt
if len(sys.argv)>3 and sys.argv[3]=='head':
    # option: the skull keeps its form and every opening, only its hide is made of the same stuff as the new body
    z0=np.zeros(N,np.int8); z0[~new]=o['zone'][own]; hd=(~new)&(V[:,2]>1.79)&(np.abs(V[:,0])<.22); Tz=KD(V[hd&(z0>0)]); dz=np.zeros(N); i=np.flatnonzero(hd|(new&(lkN<.05))); dz[i]=Tz.query(V[i],workers=4,distance_upper_bound=.05)[0].clip(0,.05); ks=np.ones(N); ks[~new]=o['k'][own]; near=new&(lkN<.05)&(V[:,2]>1.79)&(np.abs(V[:,0])<.25); M_=np.zeros(N); M_[hd]=(step(dz,.005,.018)*step(ks,.3,.8))[hd]; M_[near]=1-step(lkN[near],.02,.05)
    for _ in range(4): M_=.5*(M_+A@M_)
    M_*=step(dz,.003,.010)+near*0.; M_[hd&(z0>0)]=0
    def low_(x,n):
        g=x.copy()
        for _ in range(n): g=A@g
        q=g.copy()
        for _ in range(n): q=A@q
        return 2*g-q
    U=low_(V,34); V0=V.copy(); V=V+(U-V)*(.80*M_)[:,None]; nn=B.normals(V,FF); i=np.flatnonzero(M_>.01); e,j=KD(h['v'].astype(float)).query(V[i],k=4,workers=4); w=np.exp(-(e/.003)**2-0*e)+1e-9; w/=w.sum(1)[:,None]; tk=lambda q:(q[j]*w).sum(1); rl,dk,pl=np.zeros(N),np.zeros(N),np.zeros(N); rl[i],dk[i],pl[i]=tk(h['relief'].astype(float)),tk(h['dark'].astype(float)),tk(h['pale'].astype(float)); body=np.ones(N); body[near]=1-step(lkN[near],.004,.045); V=V+nn*(np.clip(rl,-.007,.003)*M_*body)[:,None]; nn=B.normals(V,FF); w=np.where(ks>.5,1.,0)*(M_>.01)+1e-6; q=C*w[:,None]; ww=w.copy()
    for _ in range(40): q=A@q; ww=A@ww
    E=q/ww[:,None]; m=E.mean(1,keepdims=True); E=E*(1+.75*pl)[:,None]*(1-.85*np.clip(dk,0,1))[:,None]; t=(.85*M_*body)[:,None]; C=C*(1-t)+E*t; print('skull hide: moved mm',np.quantile(np.linalg.norm(V-V0,axis=1)[hd&(M_>.5)]*1000,[.5,.95,1]).round(1),'openings moved',np.abs(V-V0)[hd&(z0>0)].max())
nn[~new]=np.where(M_[~new][:,None]>0,nn[~new],np.where((np.isin(np.arange(N),np.unique(np.array(seam))))[~new][:,None],nn[~new],o['n'][own])); zn=np.zeros(N,np.int8); zn[~new]=o['zone'][own]
assert M_.any() or np.array_equal(V[~new].astype(np.float32),o['v'][own]); np.savez(sys.argv[2],v=V.astype(np.float32),f=FF.astype(np.int32),n=nn.astype(np.float32),c=C.astype(np.float32),r=R.astype(np.float32),micro=M.astype(np.float32),eye=np.zeros(N,np.float32),k=Kk.astype(np.float32),src=src,zone=zn); print('points',N,'approved',(~new).sum(),round(time.time()-t0),'s')

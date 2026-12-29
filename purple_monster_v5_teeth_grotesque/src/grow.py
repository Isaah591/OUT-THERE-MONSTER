"""malformed teeth. Every tooth has the form of the approved ones (purple_monster_v5/src/pm5_dread.py, class Tooth: a worn, thick crown over a narrower root, uneven all round, the end broken at a slant),
but laid along a crooked path, twisted, pressed against its neighbours, chipped, cracked, split, decayed or grown together with the next one. sets.py holds the tables, one for each variation.
    python grow.py VARIATION ...        in the work folder; needs gum.npz (the corrected mouth with bare gums); writes shells_X.npz (the teeth) and box_X.npz (the gum drawn up round them)"""
import sys,time; import os; sys.dont_write_bytecode=True; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'..','..','purple_monster_v5','src')]
import numpy as np, pm5_noise, pm5_build as B; from scipy import ndimage; from scipy.spatial import cKDTree as KD; from scipy.interpolate import CubicSpline; from skimage.measure import marching_cubes
H=.0035; h=.00075; ROOT=.013
step=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,t:a+(np.asarray(b)-a)*np.asarray(t)[...,None]
def smin(a,b,k): u=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-u)+a*u-k*u*(1-u)
smax=lambda a,b,k:-smin(-a,-b,k); noise=lambda p,s,c=0,o=0.: pm5_noise.noise(np.asarray(p,float),s,c,o); ARC=lambda x:4.6*(x-.024)**2
lin=lambda c:np.array([((q/255+.055)/1.055)**2.4 for q in c])
IVORY,YELLOW,STAIN,ROT,DEAD=lin((89,83,69)),lin((74,64,46)),lin((42,31,22)),lin((13,9,7)),lin((39,34,29)); GUMC=np.array((.0100,.0034,.0056))
z_=np.load('gum.npz'); GUM,LO=z_['F'].astype(float),z_['lo']; flesh=lambda p:ndimage.map_coordinates(GUM,((np.asarray(p)-LO)/H).T,order=1,mode='nearest')
def gumline(x,y,up): zz=np.arange(0,.16,.0005)*(-up)+(2.01 if up<0 else 1.985); return float(zz[np.argmax(flesh(np.c_[np.full(len(zz),x),np.full(len(zz),y),zz])<0)])
D0=dict(back=0.,twist=0.,flat=None,taper=0.,wide=None,end=(None,None),jag=0.,chips=0,crack=0,split=None,pits=0,tone=0.,grp=None,sink=1.5,swell=2.4,collar=5.0,rough=1.,belly=0.,tip=2.5,knob=.15,kink=1.9)
class Tooth:
    """x: place along the jaw; path: points (to its left, back into the mouth, out of the gum) the tooth runs through, all in mm; w: thickness"""
    def __init__(s,row,x,w,path,**k):
        s.__dict__.update(D0); s.__dict__.update(k); s.up=-1 if row=='U' else 1; s.x=x; s.seed=k.get('seed',int(abs(x)*7+len(path)*3+w)); g=np.random.default_rng(s.seed); X=x/1000; s.R=w/2000; y=(-.344 if s.up<0 else -.2860)+s.back/1000+ARC(X)*(1 if s.up<0 else .5)
        c=g.uniform(-.45,.45,2); s.cut=[a if a is not None else b for a,b in zip(s.end,c)]; s.fl=s.flat or g.uniform(.66,.86); s.wd=s.wide or g.uniform(.35,.75); s.g=g; s.root=np.array((X,y,gumline(X,y,s.up)-s.sink/1000*s.up)); q=np.array([(0,0,0)]+list(path),float)/1000; q[:,2]*=s.up; k_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; cs=CubicSpline(k_,q,bc_type='natural') if len(q)>2 else (lambda t:q[0]+(q[1]-q[0])*np.asarray(t)[:,None]/k_[-1]); u=np.linspace(0,k_[-1],240); c_=cs(u); kk=np.stack([noise(np.c_[u*0+s.seed*.31,u,u*0],.013,1),noise(np.c_[u*0+s.seed*.31,u,u*0],.013,3),u*0],-1)-np.array([noise(np.array([[s.seed*.31,0,0]]),.013,j)[0] for j in (1,3)]+[0]); c_=c_+s.kink/1000*1.6*kk*step(u,0,.012)[:,None]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c_,axis=0),axis=1))]; s.L=L[-1]
        e0=(c_[1]-c_[0])/np.linalg.norm(c_[1]-c_[0]); e1=(c_[-1]-c_[-2])/np.linalg.norm(c_[-1]-c_[-2]); dn=np.array((0,.25 if s.up>0 else .10,-s.up)); dn/=np.linalg.norm(dn); a=np.linspace(-ROOT-.006,0,24)[:-1]; ra=np.clip(-a/.010,0,1)[:,None]; dr=-e0*(1-ra)+dn*ra; dr/=np.linalg.norm(dr,axis=1)[:,None]; st_=np.r_[np.diff(a),0-a[-1]][:,None]; low=np.cumsum((dr*st_)[::-1],0)[::-1]; b=np.linspace(0,.012,18)[1:]; s.t=np.r_[a,L,s.L+b]; s.C=s.root+np.r_[low,c_,c_[-1]+e1*b[:,None]]; T=np.gradient(s.C,s.t,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; s.T=T; x0=np.array((1.,0,0)); F=[]
        for i in range(len(T)): x0=x0-T[i]*(x0@T[i]); x0/=np.linalg.norm(x0); F.append(x0)          # carried along the path without turning
        F=np.array(F); Y=np.cross(T,F); Y*=np.sign(Y[0,1]); w_=np.radians(s.twist)*np.clip(s.t/s.L,0,1); s.X=F*np.cos(w_)[:,None]+Y*np.sin(w_)[:,None]; s.Y=Y*np.cos(w_)[:,None]-F*np.sin(w_)[:,None]; s.tree=KD(s.C); m=max(s.R*1.7,.006); s.lo,s.hi=s.C.min(0)-m,s.C.max(0)+m
        s.ch=[(g.uniform(.30,.95),g.uniform(0,2*np.pi),g.uniform(.0030,.0065),g.uniform(.0011,.0026)) for _ in range(s.chips)]; s.cr=[(g.uniform(0,2*np.pi),g.uniform(.05,.5)) for _ in range(s.crack)]; s.pt=[(g.uniform(.12,.60),g.uniform(-2.7,-.4),g.uniform(.0030,.0052)) for _ in range(s.pits)]
    def frame(s,P): i=s.tree.query(P)[1]; e=P-s.C[i]; dt=(e*s.T[i]).sum(1); t=s.t[i]+dt; e=e-dt[:,None]*s.T[i]; return (e*s.X[i]).sum(1),(e*s.Y[i]).sum(1),t
    def __call__(s,P,marks=False):
        a,b,t=s.frame(P); k=np.clip(t/s.L,0,1); Q=np.stack([a,b,t],-1)+s.seed*.37; y=b/s.fl; rad=np.sqrt(a*a+y*y)+1e-9
        r=s.R*(.80+.30*np.exp(-((k-s.wd*.6)/.28)**2)-.20*step(k,.45,1.05))*(1+.22*noise(Q*(1,1,.45),.012,1)+.10*noise(Q*(1,1,.25),.005,3)); r=r*(1-s.taper*step(k,.25,1.02))*(1+s.knob*1.4*noise(np.stack([t*0+s.seed*.73,t,t*0],-1),.0125,2))*(1+s.belly*np.exp(-((k-.55)/.20)**2)); th=np.arctan2(y,a); r=r*(1+.035*s.rough*noise(np.stack([np.cos(th)*.012,np.sin(th)*.012,t*.22],-1)+s.seed,.0050,4)+.06*s.rough*noise(Q,.0062,2)+.028*s.rough*noise(Q,.0029,3))          # growth ridges along the crown, lumps
        r=r+.0011*np.exp(-((t-.0085-.003*noise(np.stack([np.cos(th)*.01,np.sin(th)*.01,t*0],-1)+s.seed,.007,3))/.0036)**2)*step(noise(Q,.0065,3,2),-.15,.35)
        d=rad-r; mk=np.zeros((4,len(P)))
        for th0,k0 in s.cr: w=(np.angle(np.exp(1j*(th-th0-.35*noise(np.stack([t,t*0,t*0],-1)+s.seed+th0,.011,2)))))*r; g_=np.exp(-(w/.00075)**2)*step(k,k0,k0+.12); d=d+.0012*g_; mk[0]=np.maximum(mk[0],g_)
        end=t-s.L+s.cut[0]*a+s.cut[1]*b+.0035*noise(Q,.007,2)+s.jag*(.0050*noise(Q*(1,1,.3),.0062,3)+.0022*noise(Q*(1,1,.3),.0030,1)); kk=s.tip/1000 if not s.jag else .0006; d1=smax(d,end,kk); mk[1]=step(-np.abs(end-d1),-.0012,-.0002)*(d1>d+.0002)*(1. if s.jag else .45); d=np.maximum(d1,-t-ROOT)
        for k1,t1,rc,dp in s.ch: r1=s.R*.95; c=np.array((np.cos(t1)*(r1+rc-dp),np.sin(t1)*s.fl*(r1+rc-dp),k1*s.L)); q=-(np.linalg.norm((np.stack([a,b,t],-1)-c)*(1,1,.75),axis=1)-rc-.0016*noise(Q,.0055,2)-.0006*noise(Q,.0025,3)); mk[1]=np.maximum(mk[1],step(-np.abs(q-np.maximum(d,q)),-.0010,-.0001)*(q>d-.0002)); d=smax(d,q,.0004)
        for k1,t1,rc in s.pt: r1=s.R*.85; c=np.array((np.cos(t1)*r1,np.sin(t1)*s.fl*r1,k1*s.L)); l=np.linalg.norm((np.stack([a,b,t],-1)-c)*(1,1,.55),axis=1)-rc*(1+.75*noise(Q,.0055,2)+.45*noise(Q,.0026,3)); w=step(-l,-.0004,.0022); d=d+.0013*w*(1+.6*noise(Q,.0024,1)); mk[2]=np.maximum(mk[2],step(-l,-.0022,.0014)*(.75+.35*noise(Q,.0030,4)))
        if s.split: fi,k0,op=s.split; c=a*np.cos(fi)+b*np.sin(fi)+.0022*noise(Q*(0,0,1),.012,1); q=-(np.abs(c)-op/1000*np.clip((t/s.L-k0)/(1-k0),-.2,1)); q=np.where(t/s.L>k0-.05,q,-.01); mk[1]=np.maximum(mk[1],step(q,-.0012,-.0002)); d=smax(d,q,.0006)
        return (d*.85,mk,a,b,t,k,Q) if marks else d*.85
def paint(q,P,mk,a,b,t,k,Q,gd,cav):
    """dirty ivory: yellowed enamel, brown in the ridges and at the neck, dentine where it is broken, black in the pits; q.tone: 0 ivory .. 1 dead"""
    n1,n2,n3,n4=noise(Q*(1,1,.30),.0052,1),noise(Q,.016,2),noise(Q*(1,1,.12),.0034,4),noise(Q,.0075,1,3); c=mix(np.tile(IVORY,(len(P),1)),YELLOW,np.clip(.45+.60*n2+.30*n1,0,1)); c=mix(c,STAIN,np.clip(.20+.75*n1+.55*n3+.45*n2,0,.88)); c=mix(c,DEAD,np.clip(q.tone*(.9+.6*n2),0,.95)); c=mix(c,STAIN*.7,.65*step(n4,.18,.50)); run=1-step(k+.30*n1+.22*n3+.18*n2,.05,.80); c=mix(c,STAIN*.55,.88*run); c=mix(c,ROT,.62*np.clip(run*1.5-.7,0,1)); neck=1-step(gd+.0045*n2+.0022*n1,.001,.0150); c=mix(c,STAIN*.62,.90*neck); c=mix(c,ROT,np.clip(1.1*(1-step(gd+.0022*n1,.0006,.0062)),0,.90)); c=mix(c,STAIN*.95,.75*mk[1]); c=mix(c,ROT,np.clip(.80*mk[0]+.95*mk[2],0,.95)); c=mix(c,ROT,.55*step(n3,.30,.75)*(1-.4*k)); wear=step(k+.10*n1,.70,1.02)*(1-.8*mk[1]); c=mix(c,IVORY*1.10,.40*wear*(1-.8*q.tone)); c=c*.80; c=c*(1+.18*noise(Q,.0030,3)+.16*noise(Q,.0055,2)+.14*n2)[:,None]; c=c*(1-.62*np.clip(cav,0,1)+.30*np.clip(-cav,0,1))[:,None]; c=mix(c,ROT,.35*np.clip(cav-.4,0,1)); film=1-step(gd+.0042*n2+.0024*n1+.0012*n3,.0004,.0060); c=mix(c,GUMC*(.85+.3*n4)[:,None],.88*film)
    return c,np.clip(.80+.10*neck+.05*n2+.06*mk[1],.6,.95),np.clip(.28-.15*neck-.15*mk[1],.03,1)
def build(T_,name):
    t0=time.time(); groups=[]; [groups.append([q]) if q.grp is None or not any(q.grp==g[0].grp for g in groups) else next(g for g in groups if g[0].grp==q.grp).append(q) for q in T_]; V,F,I,TT,C,R,M,rt=[],[],[],[],[],[],[],[]; nv=0; done=[]; G=GUM.copy(); sh=G.shape
    def gd_(g,P):
        d=np.full(len(P),.05)
        for q in g: i=np.flatnonzero(((P>q.lo)&(P<q.hi)).all(1)); i=i[np.isfinite(q.tree.query(P[i],distance_upper_bound=q.R*1.45+.0015)[0])]; d[i]=smin(d[i],q(P[i]),.0045 if len(g)>1 else 1e-5)
        return d
    for g in groups:
        lo=np.min([q.lo for q in g],0); hi=np.max([q.hi for q in g],0)
        # the gum swells up round the root
        lo2,hi2=np.floor((lo-LO)/H).astype(int)-4,np.ceil((hi-LO)/H).astype(int)+5; lo2=np.maximum(lo2,0); hi2=np.minimum(hi2,sh); sl=tuple(slice(i,j) for i,j in zip(lo2,hi2)); P=np.stack(np.meshgrid(*[LO[j]+H*np.arange(lo2[j],hi2[j]) for j in range(3)],indexing='ij'),-1).reshape(-1,3); x=G[sl].ravel()
        for q in g: a,b,t=q.frame(P); rr=q.R*(.86+.12*noise(P,.012,1))+q.swell/1000*(1+.5*noise(P,.017,2)); rr=rr*(1-.5*step(-t,.001,.012)); x=smin(x,smax(np.sqrt(a*a+(b/q.fl)**2)-rr,np.maximum(t-q.collar/1000*(.8+1.0*noise(P,.013,4)),-t-.012),.004),.0095)
        G[sl]=x.reshape(G[sl].shape)
    near_gum=lambda p:ndimage.map_coordinates(G,((p-LO)/H).T,order=1,mode='nearest')
    for gi,g in enumerate(groups):
        lo=np.min([q.lo for q in g],0); hi=np.max([q.hi for q in g],0); n=np.ceil((hi-lo)/h).astype(int)+1; P=np.stack(np.meshgrid(*[lo[j]+h*np.arange(n[j]) for j in range(3)],indexing='ij'),-1).reshape(-1,3); d=gd_(g,P); d0=d.copy()
        for o,olo,ohi in done:
            i=((P>olo)&(P<ohi)).all(1)&(d<.004)
            if i.any(): d[i]=smax(d[i],-gd_(o,P[i])+.0003,.0006)          # pressed against the tooth that was there first
        dep=np.full(len(P),9.); i=np.flatnonzero(d<.003); mn=np.full(len(i),9.)          # a buried root stays buried, also where the jaw slopes away beside it
        for q in g: ti=q.frame(P[i])[2]; di=q(P[i]); u=di<mn; mn[u]=di[u]; dep[i[u]]=ti[u]-q.sink/1000
        d=smax(d,near_gum(P)+.0012-.05*step(dep,-.0060,-.0015),.0006)
        cutd=(d>d0+.0004)&(d<.003)&(dep>0)
        if cutd.any():          # no paper-thin hoods where a tooth was pressed away: thinner than about 3 mm goes
            I3=(d<0).reshape(n); core=ndimage.distance_transform_edt(I3)*h>.0015; near=ndimage.gaussian_filter((ndimage.distance_transform_edt(~cutd.reshape(n))*h<.004).astype(float),1.5).ravel(); far=ndimage.gaussian_filter(ndimage.distance_transform_edt(~core)*h,1.).ravel()-.0018; d=np.where(near>.5,np.maximum(d,far),d)
        done.append((g,lo,hi)); lab,cnt=ndimage.label(d.reshape(n)<0); 
        if cnt>1: rt_=(near_gum(P)<-.003).astype(float); big=(ndimage.sum(rt_,lab.ravel(),np.arange(1,cnt+1))+1e-6*np.bincount(lab.ravel())[1:]).argmax()+1; d=np.where((d<0)&(lab.ravel()!=big),.0004,d)
        d=np.pad(d.reshape(n),1,constant_values=.05); v,f,_,_=marching_cubes(d,0.); v=B.smooth(v,f,2); v=(v-1)*h+lo; t=v[f]; f=f if (np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*(t[:,0]-v.mean(0))).sum()>0 else f[:,::-1]
        c=np.zeros((len(v),3)); r=np.zeros(len(v)); m=np.zeros(len(v)); tt=np.zeros(len(v)); best=np.full(len(v),9.); gd=near_gum(v); nn=B.normals(v,f); LA=B.laplace(f,len(v)); cav=((LA@v-v)*nn).sum(1)
        for _ in range(4): cav=LA@cav
        cav=np.clip(cav/.000035,-1,1)
        for q in g:
            dq,mk,a,b,tq,k,Q=q(v,True); u=dq<best; cc,rr,mm=paint(q,v,mk,a,b,tq,k,Q,gd,cav); w=u; c[w],r[w],m[w],tt[w]=cc[w],rr[w],mm[w],tq[w]; best[u]=dq[u]
        V.append(v); F.append(f+nv); nv+=len(v); I.append(np.full(len(v),gi)); TT.append(tt); C.append(c); R.append(r); M.append(m); rt.append(np.mean([q.root for q in g],0))
    keep={k:z_[k] for k in z_.files}; keep['F']=G.astype(np.float32); np.savez(f'box_{name}.npz',**keep); np.savez(f'shells_{name}.npz',v=np.concatenate(V),f=np.concatenate(F),tooth=np.concatenate(I),t=np.concatenate(TT),c=np.concatenate(C),r=np.concatenate(R),m=np.concatenate(M),root=np.array(rt)); print(name,'teeth',len(T_),'in',len(groups),'pieces, triangles',sum(map(len,F)),round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':
    import sets
    for n in sys.argv[1:]: build(sets.ALL[n](),n)

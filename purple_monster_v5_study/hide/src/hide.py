"""a hide for the clean body. Everything follows the body: creases run with or across the pull of the hide, folds gather on the bending side of every joint, bone shows where it lies close, wounds stay where the approved creature has them.
    python hide.py KIND OUT.npz       needs field.npz in the work folder"""
import os,sys,time; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..')); sys.path[:0]=[HERE,REPO+'/purple_monster_v5/src']; sys.dont_write_bytecode=True
import numpy as np, scipy.spatial, pm5_build as B, pm5_noise; from scipy import ndimage as nd
KD=scipy.spatial.cKDTree; step=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); unit=lambda q:q/(np.linalg.norm(q,axis=-1)[...,None]+1e-12); bell=lambda x,c,w:np.exp(-((x-c)/w)**2); mix=lambda a,b,t:a+(b-a)*(t[...,None] if np.ndim(a)>np.ndim(t) else t)
class Skin:
    def __init__(s,path='field.npz'):
        z=np.load(path); s.__dict__.update({k:z[k] for k in z.files}); s.v=s.v.astype(float); s.n=s.n.astype(float); s.d=s.d.astype(float); s.calm=step(s.lock,.004,.045); q=np.load('keep.npz')['lift'] if os.path.exists('keep.npz') else 0*s.lock; s.v=s.v+s.n*(q*s.calm)[:,None]; s.n=B.normals(s.v,s.f); s.d=unit(s.d-s.n*(s.d*s.n).sum(1)[:,None]); s.b=unit(np.cross(s.n,s.d)); s.N=len(s.v); s.nc=int(s.f.max())+1; s.h=np.zeros(s.N); s.dark=np.zeros(s.N); s.pale=np.zeros(s.N); s.raw=np.zeros(s.N); s.tint=np.zeros(s.N); s.tone=np.zeros(s.N); s.rng=np.random.default_rng(7); s.on=np.flatnonzero(s.lock>1e-3)
        s.coarse=np.flatnonzero(np.arange(s.N)<460025); t=s.v[s.f]; s.area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum()/2
        kn=np.exp(-(np.linalg.norm(s.v-np.array((-.285,-.17,.70)),axis=1)/.12)**2)+np.exp(-(np.linalg.norm(s.v-np.array((.238,-.10,.70)),axis=1)/.12)**2); s.a=s.a*(1-.75*np.clip(kn,0,1))
        s.calm=step(s.lock,.004,.045)          # nothing coarse right beside the head and the pincers, where the approved surface goes on
    def noise(s,size,ch,p=None): n=len(pm5_noise._lat); return pm5_noise.noise((s.v if p is None else p)+(ch//n)*3.7,size,ch%n,0.)
    def cells(s,*a,**k):
        """the nets are worked out once and kept"""
        import hashlib; c='cells_'+hashlib.md5(repr((a,sorted(k.items()),s.N,round(float(np.abs(s.v[::97]).sum()),3),round(float(np.abs(s.d[::97]).sum()),2))).encode()).hexdigest()[:10]+'.npz'
        if not os.path.exists(c): np.savez(c,*[q.astype(np.float32) for q in s.net(*a,**k)])
        z=np.load(c); return tuple(z[f'arr_{i}'].astype(float) for i in range(3))
    def net(s,long,wide,seed,keep=.35,wob=.18,turn=0.,relax=2,k=14):
        """net of creases: cells `long` along the run of the hide and `wide` across it. Returns distance to the nearest crease (metres), its strength 0..1, and a number per cell"""
        r=np.random.default_rng(seed); a=np.radians(turn); D=s.d*np.cos(a)+s.b*np.sin(a); n=int(s.area/(long*wide)); C=s.coarse; w=r.choice(C,n,replace=False); q=np.c_[s.noise(long*.9,seed%7),s.noise(long*.9,(seed+1)%7),s.noise(long*.9,(seed+2)%7)]*wob*wide+s.v
        def near(P,S,k):
            t=KD(q[S]); e,j=t.query(q[P],k=k,workers=4); m=np.zeros(e.shape,np.float32); dd=D[S]; bb=unit(np.cross(s.n[S],dd)); nn=s.n[S]
            for i in range(0,len(P),200000): c=slice(i,i+200000); x=q[P[c]][:,None]-q[S][j[c]]; u=(x*dd[j[c]]).sum(2)/long; g=(x*bb[j[c]]).sum(2)/wide; h=(x*nn[j[c]]).sum(2)/(.6*wide); m[c]=np.sqrt(u*u+g*g+h*h+4*(np.clip(-(s.n[P[c]][:,None]*nn[j[c]]).sum(2)+.1,0,1)>0))
            return m,j
        for _ in range(relax):
            m,j=near(C[::3],w,8); l=j[np.arange(len(m)),m.argmin(1)]; c=np.bincount(l,minlength=len(w)); g=np.stack([np.bincount(l,q[C[::3],i],len(w)) for i in range(3)],1)/np.maximum(c,1)[:,None]; g=np.where((c>0)[:,None],g,q[w]); w=C[KD(q[C]).query(g,workers=4)[1]]; w=np.unique(w)
        m,j=near(s.on,w,k); o=np.argpartition(m,1,axis=1)[:,:2]; i=np.arange(len(m)); a_,b_=m[i,o[:,0]],m[i,o[:,1]]; x,y=j[i,o[:,0]],j[i,o[:,1]]; sw=a_>b_; a_,b_=np.where(sw,b_,a_),np.where(sw,a_,b_); x,y=np.where(sw,y,x),np.where(sw,x,y); S=lambda q,fill=0.:(lambda t:(t.__setitem__(s.on,q),t)[1])(np.full(s.N,fill)); u=np.sin(np.minimum(x,y)*12.9898+np.maximum(x,y)*78.233)*43758.5453; u=u-np.floor(u); p=np.sin(x*91.7+3.1)*9871.3; p=p-np.floor(p)
        return S((b_-a_)*.5*wide,1.),S(keep+(1-keep)*u),S(p)
    def crease(s,cell,deep,wide,where=1.,dark=.6,plate=0.,sharp=1.3):
        e,u,p=cell; g=np.exp(-(e/(wide*(.6+.4*u)))**sharp)*u*where; s.h-=deep*g; s.dark=1-(1-s.dark)*(1-np.clip(dark*g,0,1)); q=step(e,0,wide*1.5)*where; s.h+=plate*(p-.5)*q; s.tone+=np.clip(plate/.0012,.0,1)*.35*(p-.5)*q; return g
    # folds: lines that fan out from the outside of a joint to its bending side
    JOINTS=dict( # name: point on the outside the folds run together at, hinge, middle direction of the fan, half opening (degrees), reach from the point (from, to), part
        elbowR=((-.59,.13,1.485),(1,.1,0),(.0,-1,-.10),38,(.10,.40),(1,)),elbowL=((.50,-.05,1.485),(1,-.1,0),(.0,-1,-.35),38,(.09,.38),(2,)),
        kneeR=((-.285,-.20,.70),(1,0,0),(0,1,.05),34,(.16,.45),(3,)),kneeL=((.238,-.13,.70),(1,0,0),(0,1,.05),34,(.14,.40),(4,)),
        ankleR=((-.41,.10,.21),(1,0,0),(0,-1,.25),26,(.14,.40),(3,)),ankleL=((.33,.36,.21),(1,0,0),(0,-1,.25),26,(.14,.42),(4,)),
        waist=((0,.42,1.535),(1,0,0),(0,-1,0),13,(.16,.75),(0,)),
        hipR=((-.40,.20,1.25),(.62,.1,-.72),(.35,-1,.2),24,(.12,.45),(0,3)),hipL=((.38,.20,1.25),(.62,-.1,.72),(-.35,-1,.2),24,(.12,.45),(0,4)),
        shoulderR=((-.47,.0,2.10),(0,1,0),(.60,0,-1),30,(.12,.36),(0,1)),shoulderL=((.42,.0,2.07),(0,1,0),(-.60,0,-1),30,(.12,.36),(0,2)),
        nape=((0,-.10,1.90),(1,0,0),(0,.45,1),40,(.20,.60),(0,)))
    def folds(s,lines,deep,wide,names=None,power=1.,seed=3,dark=.85,roll=.35):
        """few lines per joint, unevenly spaced; each a narrow cut with a flat fold beside it that leans a little over it"""
        tot=np.zeros(s.N)
        for name,(p,hinge,mid,op,(r0,r1),parts) in s.JOINTS.items():
            if names is not None and name not in names: continue
            hinge=unit(np.array(hinge,float)); mid=np.array(mid,float); mid=unit(mid-hinge*(mid@hinge)); oth=np.cross(hinge,mid); k=np.flatnonzero(np.isin(s.part,parts)&(np.linalg.norm(s.v-np.array(p),axis=1)<r1*1.35)); x=s.v[k]-np.array(p); a,b=x@mid,x@oth; r=np.hypot(a,b); th=np.degrees(np.arctan2(b,a)); rr=np.random.default_rng(seed+sum(map(ord,name)))
            th=th+s.noise(.11,1,s.v[k])*op*.20+s.noise(.035,2,s.v[k])*op*.055; n=lines; pos=np.sort((np.linspace(-1,1,n)+rr.uniform(-.5,.5,n)*(2/n))*op*.9); st_=rr.uniform(.45,1,n)*(1-.55*(np.abs(pos)/op)**2); w=step(r,r0*.7,r0*1.3)*(1-step(r,r1*.85,r1*1.3))*(1-step(np.abs(th),op*.85,op*1.35))*step(a/np.maximum(r,1e-6),-.2,.5); h=np.zeros(len(k)); dk=np.zeros(len(k))
            for i in range(n):
                run=s.noise(.09,(i+3)%7,s.v[k]+i*.37)          # a line fades in and out along its way
                y=np.radians(th-pos[i])*r; t=st_[i]*step(run,-.75,.05); g=np.exp(-(np.abs(y)/(wide*(.55+.45*t)))**1.25)*t; h-=deep*g; dk=np.maximum(dk,g); h+=roll*deep*t*np.where(y>0,np.exp(-y/(wide*2.6)),0)*(1-g)
            s.h[k]+=h*w*power; tot[k]=np.maximum(tot[k],dk*w); 
        s.dark=1-(1-s.dark)*(1-np.clip(dark*tot,0,1)); return tot
    def near_joint(s):
        w=np.zeros(s.N)
        for p,hinge,mid,op,(r0,r1),parts in s.JOINTS.values(): c=np.array(p)+unit(np.array(mid,float))*(r0+r1)*.5; w=np.maximum(w,np.exp(-(np.linalg.norm(s.v-c,axis=1)/(r1*.62))**2)*np.isin(s.part,parts))
        return w
    def open(s,view,at,long,wide,parts,much=1.1):
        """marks a new place where the hide has gone, long with the pull of the hide"""
        w=np.array(s.VIEW[view],float); ax=0 if view in 'FB' else 1; C=s.coarse; k=C[np.isin(s.part[C],parts)&(s.n[C]@w>.2)]; j=k[np.hypot(s.v[k,ax]-at[0],s.v[k,2]-at[1])<.012]; j=j[s.v[j]@w>(s.v[j]@w).max()-.02]; c=s.v[j].mean(0); d=unit(s.d[j].mean(0)); k=np.flatnonzero(np.isin(s.part,parts)&(np.linalg.norm(s.v-c,axis=1)<long*2)&(s.n@w>-.2)); r=s.v[k]-c; a=r@d; b=np.linalg.norm(r-a[:,None]*d,axis=1); s.wound[k]-=much*np.exp(-(a/long)**2-(b/(wide*(1+.5*s.noise(.05,3,s.v[k]))))**2)
    def wounds(s,least,want=.45,floor=.009,edge=.0022,seed=0,grow=0.,only=None):
        """the biggest windows of bare tissue the approved body has, with a thin dry torn edge instead of a rolled one. Returns depth inside (metres from the edge, positive inside)"""
        w=s.wound+.10*s.noise(.030,4)+.05*s.noise(.011,5)+.42*(s.strands(.0090,5)-.5)-grow; ins=(w<want)&(s.lock>.02); C=ins[:460025]; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components; f=s.f; q=ins[f].all(1); F=f[q]; l=connected_components(sp.coo_matrix((np.ones(2*len(F)),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(s.N,)*2),directed=False)[1]; c=np.bincount(l[ins],minlength=l.max()+1); a=s.area/s.N; ok=c*a>least; ins=ins&ok[l]
        if only is not None: ins&=only
        rim=np.flatnonzero(~ins&(np.bincount(f.ravel(),np.repeat(ins[f].any(1),3),s.N)>0)); t=KD(s.v[rim]); out=np.full(s.N,-.1); k=np.flatnonzero(ins); out[k]=t.query(s.v[k],workers=4)[0]; k=np.flatnonzero(~ins); e=t.query(s.v[k],workers=4,distance_upper_bound=.05)[0]; out[k]=-np.minimum(e,.1); s.nw=int(ok[np.unique(l[ins])].sum()) if ins.any() else 0; return out
    VIEW=dict(F=(0,-1,0),B=(0,1,0),R=(-1,0,0),L=(1,0,0))          # seen from the front, the back, its right, its left
    def line(s,view,pts,parts,reach,wander=.006,seed=0):
        """a line drawn as seen in a view, laid on the body: points near it, distance across (signed) and place along it 0..1 and in metres"""
        w=np.array(s.VIEW[view],float); ax=0 if view in 'FB' else 1; C=s.coarse; k=C[np.isin(s.part[C],parts)&(s.n[C]@w>.15)]; q=s.v[k]; pts=np.array(pts,float); from scipy.interpolate import PchipInterpolator as PI; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; u=np.linspace(0,t[-1],max(8,int(t[-1]/.006))); x=PI(t,pts)(u); r=np.random.default_rng(seed+int(abs(pts).sum()*1000)); x+=nd.gaussian_filter1d(r.normal(0,1,x.shape),4,axis=0)*wander*2.5; T=KD(q[:,[ax,2]]); P=[]
        for a in x: j=T.query_ball_point(a,.010) or list(T.query(a,k=6)[1]); d=q[j]@w; g=d>d.max()-.02; P.append(q[np.array(j)[g]].mean(0))
        P=nd.gaussian_filter1d(np.array(P),1.5,axis=0); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; D=np.gradient(P,axis=0); D=unit(D); k=np.flatnonzero(np.isin(s.part,parts)&((s.v>P.min(0)-reach)&(s.v<P.max(0)+reach)).all(1)); e,j=KD(P).query(s.v[k],workers=4,distance_upper_bound=reach); o=np.isfinite(e); k,j=k[o],j[o]; r_=s.v[k]-P[j]; al=(r_*D[j]).sum(1); m=unit(np.cross(s.n[k],D[j])); y=(r_*m).sum(1); y=np.where(np.abs(al)>.006,np.hypot(y,al)*np.sign(y+1e-12),y); return k,y,(L[j]+al)/L[-1],L[j]+al
    def rake(s,view,pts,parts,n=3,gap=.030,deep=.0065,wide=.0040,seed=1):
        """old claw marks: a few cuts side by side, unequal, open in the middle, dry thin edges"""
        r=np.random.default_rng(seed); pts=np.array(pts,float); d=unit(pts[-1]-pts[0]); m=np.array((-d[1],d[0]))
        for i in range(n):
            o=(i-(n-1)/2)*gap*r.uniform(.8,1.2); cut=pts+m*o+d*r.uniform(-.035,.035); k,y,u,l=s.line(view,cut,parts,.030,.004,seed+i); a=step(u,.0,.25)*step(1-u,.0,.35)*r.uniform(.6,1); w=wide*(.35+.65*a)*(1+.35*s.noise(.02,i%6,s.v[k])); g=1-step(np.abs(y),w*.55,w*1.25); g*=a>0.02; s.h[k]-=deep*a*g; s.h[k]+=.0022*a*np.exp(-((np.abs(y)-w*1.9)/(w*.8))**2); s.dark[k]=np.maximum(s.dark[k]*(1-g),.92*g*a); s.pale[k]+=.7*a*np.exp(-((np.abs(y)-w*1.7)/(w*.6))**2); s.tint[k]=np.maximum(s.tint[k],.7*a*np.exp(-(y/(w*3.5))**2))
    def scar(s,view,pts,parts,wide=.0055,high=.0030,seed=1,stitch=.55):
        """a healed wound: a sunken pale line between two thin welts, hide drawn towards it in short puckers"""
        k,y,u,l=s.line(view,pts,parts,.045,.007,seed); a=step(u,-.02,.15)*step(1-u,-.02,.15); w=wide*(1+.35*s.noise(.03,2,s.v[k])); s.h[k]*=1-.7*a*np.exp(-(y/(w*2.2))**2); s.h[k]+=a*high*(np.exp(-((np.abs(y)-w)/(w*.42))**2)-1.1*np.exp(-(y/(w*.5))**2)); q=np.sin(l/.0095*np.pi+2.2*s.noise(.03,4,s.v[k])); p=np.clip(q-.35,0,1)*np.exp(-((np.abs(y)-w*2.6)/(w*1.6))**2)*a*stitch; s.h[k]-=p*.0034; s.dark[k]=np.maximum(s.dark[k],.6*p); s.pale[k]+=a*(1.3*np.exp(-(y/(w*.55))**2)+.5*np.exp(-((np.abs(y)-w)/(w*.4))**2)); s.tint[k]=np.maximum(s.tint[k],a*.55*np.exp(-(y/(w*1.9))**2))
    def strands(s,size,ch=1,steps=9,hop=.0075):
        """streaks that run with the pull of the hide: one noise, averaged along the way both ahead and back. About 0..1"""
        if not hasattr(s,'way'): T=KD(s.v); s.way=[T.query(s.v+x*hop*s.d,workers=4)[1] for x in (1,-1)]
        q=s.noise(size,ch); tot=q.copy()
        for w in s.way:
            k=w
            for _ in range(steps): tot+=q[k]; k=w[k]
        lo,hi=np.quantile(tot,[.03,.97]); return np.clip((tot-lo)/(hi-lo),0,1)
    def finish(s,out,tone=1.,wear=1.,limit=.016):
        s.full=np.clip(s.h,-limit,limit*.6); s.h=s.full*s.calm; V=s.v+s.n*s.h[:,None]; Af=B.laplace(s.f,s.N).tocsr().astype(float); q=(Af@V-V)*.35; V=V+q; V=V-(Af@q)*.35; n=B.normals(V,s.f)
        A=Af; g=V.copy(); 
        for _ in range(10): g=A@g
        c1=((g-V)*n).sum(1); g2=g.copy()
        for _ in range(60): g2=A@g2
        c2=((g2-g)*s.n).sum(1); c1,c2=c1/.0018,c2/.0042; g3=g2.copy()
        for _ in range(260): g3=A@g3
        c3=((g3-g2)*s.n).sum(1)/.0085; s.pale=s.pale+.25*np.clip(np.tanh(-c3),0,1)*wear; s.dark=1-(1-np.clip(s.dark,0,1))*(1-.72*np.clip(np.tanh(1.2*c2),0,1))*(1-.50*np.clip(np.tanh(c3),0,1))*(1-.35*np.clip(np.tanh(c1),0,1)); s.pale=s.pale+(.50*np.clip(np.tanh(-c2),0,1)+.30*np.clip(np.tanh(-c1),0,1))*wear
        c=s.col.astype(float); m=c.mean(1,keepdims=True); mott=s.noise(.085,2)*.5+s.noise(.030,3)*.3; c=c*(1+.22*mott)[:,None]; c=mix(c,m*np.array((1.0,.40,1.60)),.35*step(s.noise(.13,6),.0,.8)); c=c*(1+s.pale*1.15)[:,None]; c=mix(c,m*np.array((.86,.40,1.74))*1.7,np.clip(s.pale,0,1)*.45); c=c*(1-.90*np.clip(s.dark,0,1)**.9)[:,None]; c=mix(c,c.mean(1,keepdims=True)*np.array((1.55,.55,1.30)),np.clip(s.tint,0,1)*.6); c=c*(1+.10*s.noise(.006,1)+.55*s.tone)[:,None]*tone
        r=s.rough*(1+.03*s.noise(.02,5)); r=mix(r-.10*np.clip(s.pale,0,1),np.full(s.N,.95),np.clip(s.dark,0,1)*.8); k=np.ones(s.N); mi=1-.75*np.clip(s.dark,0,1)
        if s.raw.any(): t=np.clip(s.raw,0,1); c=mix(c,s.rawc,t); r=mix(r,s.rawr,t); k=1-t; mi=mix(mi,np.full(s.N,.04),t)
        np.savez(out,relief=s.full.astype(np.float32),dark=s.dark.astype(np.float32),pale=s.pale.astype(np.float32),v=V.astype(np.float32),f=s.f,n=n.astype(np.float32),c=np.clip(c,0,1).astype(np.float32),r=np.clip(r,.35,.97).astype(np.float32),micro=np.clip(mi,0,1).astype(np.float32),eye=np.zeros(s.N,np.float32),k=k.astype(np.float32),free=s.free,lock=s.lock)
    def bare(s,ins,floor,edge=None,lip=.0015,c=(.0046,.00098,.0021),rough=.78):
        """ins: distance inside a wound. A step down with a thin dry edge, then strands of sinew that run on below the hide"""
        t=step(ins,-.0005,.0035); a,b=s.strands(.0050),s.strands(.0110,3); g=.65*a+.35*b; s.h=s.h*(1-t)-t*(floor*step(ins,0,.010)+.0075*(1-step(g,.15,.8))-.0010); s.h+=lip*np.exp(-((ins+.0025)/.0022)**2); s.dark=np.maximum(s.dark*(1-t),.55*np.exp(-((ins+.0035)/.0045)**2)); s.pale*=1-t; s.pale+=.45*np.exp(-((ins+.0015)/.0012)**2); s.tint*=1-t
        col=np.array(c)[None]*(.12+1.45*step(g,.15,.9)**1.5)[:,None]; col=mix(col,np.array((.0008,.0004,.0007))[None]*np.ones((s.N,1)),(1-step(ins,.0,.013))*.9); s.rawc=col*(1+.25*s.noise(.02,4))[:,None]; s.rawr=np.full(s.N,rough)+.08*(1-g); s.raw=np.maximum(s.raw,t)
if __name__=='__main__':
    t0=time.time(); import kinds; s=Skin(); getattr(kinds,sys.argv[1])(s); s.finish(sys.argv[2]); print(sys.argv[1],'points',s.N,'relief mm',np.quantile(s.h*1000,[.01,.25,.5,.75,.99]).round(1),round(time.time()-t0),'s')

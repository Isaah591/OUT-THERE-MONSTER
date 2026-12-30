"""teeth that are not fangs. Kinds: Slab (a flat human-like cutting tooth on a bared root), Molar (a grinding tooth with cusps), Quill (a thin horn bristle), Plate (a broken piece of one grown-together ridge), Hook (a horny spine of the mouth lining, bent towards the throat).
    python forms.py SET ...       in the work folder; needs gum.npz; writes shells_X.npz and box_X.npz for join.py of the grotesque teeth. Tables: sets.py"""
import os,sys,time; sys.dont_write_bytecode=True; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..')); sys.path[:0]=[HERE]; sys.path+=[REPO+'/purple_monster_v5_teeth_grotesque/src',REPO+'/purple_monster_v5/src']
import numpy as np, grow as G, pm5_build as B; from scipy import ndimage; from scipy.spatial import cKDTree as KD; from scipy.interpolate import CubicSpline; from skimage.measure import marching_cubes
step,mix,smin,smax,noise,lin,LO,H=G.step,G.mix,G.smin,G.smax,G.noise,G.lin,G.LO,G.H; unit=lambda q:q/(np.linalg.norm(q,axis=-1)[...,None]+1e-12); ROOT=.012
def normal(p): p=np.atleast_2d(p); return unit(np.stack([G.flesh(p+e)-G.flesh(p-e) for e in np.eye(3)*.006],-1))
def cast(p,d,far=.12):
    """where a straight look from p along d first meets the gum"""
    t=np.arange(.001,far,.0005); q=np.array(p,float)+unit(np.array(d,float))*t[:,None]; i=np.flatnonzero(G.flesh(q)<0); return None if not len(i) else q[i[0]]
class Piece:
    grp=None; sink=1.; swell=1.6; collar=2.4; fl=1.; tone=0.; fuse=1e-5; wob=.8; bury=ROOT
    def lay(s,root,path,across=(1,0,0),turn=0.,out=None,seed=0):
        """root: a point on the gum; path: points in metres from there; across: the wide side; turn: degrees the wide side is turned about the tooth"""
        s.seed=seed; s.g=np.random.default_rng(seed); s.root=np.array(root,float); out=normal(root)[0] if out is None else unit(np.array(out,float)); s.root=s.root-out*s.sink/1000; q=np.r_[np.zeros((1,3)),np.array(path,float)]; k_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; cs=CubicSpline(k_,q,bc_type='natural') if len(q)>2 else (lambda t:q[1]*(np.asarray(t)[:,None]/k_[-1])); u=np.linspace(0,k_[-1],160); c=cs(u); w=np.stack([noise(np.c_[u*0+seed*.31,u,u*0],.015,j) for j in (1,2,3)],-1); c=c+s.wob/1000*(w-w[0])*step(u,0,.010)[:,None]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; s.L=L[-1]
        e0,e1=unit(c[1]-c[0]),unit(c[-1]-c[-2]); a=np.linspace(-s.bury-.004,0,20)[:-1]; ra=np.clip(-a/.010,0,1)[:,None]; dr=unit(-e0*(1-ra)-out*ra); st=np.r_[np.diff(a),0-a[-1]][:,None]; low=np.cumsum((dr*st)[::-1],0)[::-1]; b=np.linspace(0,.010,14)[1:]; s.t=np.r_[a,L,s.L+b]; s.C=s.root+np.r_[low,c,c[-1]+e1*b[:,None]]; s.T=unit(np.gradient(s.C,s.t,axis=0)); x=np.array(across,float); F=[]
        for i in range(len(s.T)): x=unit(x-s.T[i]*(x@s.T[i])); F.append(x)
        F=np.array(F); Y=np.cross(s.T,F); Y*=np.sign(Y[30,1]+1e-9); w=np.radians(turn); s.X=F*np.cos(w)+Y*np.sin(w); s.Y=Y*np.cos(w)-F*np.sin(w); s.tree=KD(s.C); m=s.R*1.5+.003; s.lo,s.hi=s.C.min(0)-m,s.C.max(0)+m; return s
    def frame(s,P): i=s.tree.query(P)[1]; e=P-s.C[i]; dt=(e*s.T[i]).sum(1); e=e-dt[:,None]*s.T[i]; return (e*s.X[i]).sum(1),(e*s.Y[i]).sum(1),s.t[i]+dt
    def row(s,up,x,back,path,turn=0.,seed=0):
        """on the jaw's rim: up 'U' or 'L', place x and distance behind the rim in mm, path (to its left, back, out of the gum) in mm"""
        u=-1 if up=='U' else 1; X=x/1000; y=(-.344 if u<0 else -.2860)+back/1000+G.ARC(X)*(1 if u<0 else .5); q=np.array(path,float)/1000; q[:,2]*=u; tan=unit(np.array((1,9.2*(X-.024)*(1 if u<0 else .5),0))); return s.lay((X,y,G.gumline(X,y,u)),q,tan,turn,(0,-.25 if u>0 else -.10,u),seed)
def crack(s,a,b,t,Q,n):
    m=np.zeros(len(a)); 
    for i in range(n): x0=s.R*(-.6+1.2*((s.seed*.37+i*.61)%1)); w=a-x0-.0014*noise(np.stack([t,t*0,t*0],-1)+s.seed+i,.010,2); m=np.maximum(m,np.exp(-(w/.00055)**2)*step(t/s.L,.15+.3*((s.seed*.53+i*.27)%1),.75))
    return m
class Slab(Piece):
    """w: width, crown: height of the crown, bare: length of root the gum has left standing, thick: share of the width"""
    def __init__(s,w,crown,bare,thick=.44,slant=0.,wear=0.,chip=0,cracks=1,tone=0.,neck=.66,**k): s.R=w/2000; s.crown,s.bare,s.thick,s.slant,s.wear,s.chip,s.cracks,s.tone,s.neck=crown/1000,bare/1000,thick,slant,wear/1000,chip,cracks,tone,neck; s.fl=min(1.,thick*1.5); s.__dict__.update(k)
    def __call__(s,P,marks=False):
        a,b,t=s.frame(P); Q=np.stack([a,b,t],-1)+s.seed*.37; e=max(s.L-s.crown,.0005); u=(t-e)/s.crown; k=np.clip(t/s.L,0,1); R=s.R; w=step(u,-.05,.62); ra=R*(s.neck+(1-s.neck)*w-.10*step(u,.72,1.05)); ra=ra*np.where(t<e,1-.22*step(-(t-e),0,e+.010),1); rb=2*R*s.thick*(.50+.10*np.exp(-((u-.10)/.16)**2)-.34*step(u,.15,1.0)); rb=rb*np.where(t<e,1-.18*step(-(t-e),0,e+.010),1)
        b_=b+.35*(a*a)/(2*R)*step(u,-.1,.3)+.0010*step(u,.2,.9)*0; n=2+1.4*step(u,-.1,.35); g=(np.abs(a/ra)**n+np.abs(b_/rb)**n)**(1/n); d=(g-1)*np.minimum(ra,rb)*(.55+.45*np.clip(rb/ra,0,1)); d=d-.00055*noise(Q,.0075,2)-.00030*noise(Q*(1,1,.35),.0034,3)-.0003*step(u,.1,.3)*np.cos(a/R*5.2+s.seed)          # three faint lobes on the face
        d=d-.0007*np.exp(-((t-e-.0008*noise(Q*(1,0,0),.006,4))/.0014)**2)*(1-.6*step(u,0,.2)); cr=crack(s,a,b,t,Q,s.cracks); d=d+.0006*cr
        end=t-s.L+s.slant*a+s.wear*np.clip(np.abs(a/R),0,1)**2+.0016*np.clip(np.abs(a/R),0,1)**6+.0006*noise(np.stack([a,b*.3,a*0],-1)+s.seed,.0065,2)+.0004*noise(Q,.0022,1); br=np.zeros(len(P))
        if s.chip: c0=(1 if s.seed%2 else -1); q=t-s.L+s.chip/1000*step(c0*a/R+.35*noise(Q,.006,3),-.15,.55)+.0009*noise(Q,.0032,2); br=step(q-end,.0004,.0016)*step(np.abs(q),.0028,.0008); end=np.maximum(end,q)
        d=smax(d,end,.0011); d=np.maximum(d,-t-s.bury); mk=np.zeros((4,len(P))); mk[0]=cr; mk[1]=br; mk[2]=step(noise(Q,.0065,4),.62,.85)*step(np.abs(u-.12),.30,.05); mk[3]=np.clip(u,-1,1); return (d*.8,mk,a,b,t,k,Q) if marks else d*.8
class Molar(Piece):
    def __init__(s,w,crown,bare,long=1.15,cracks=1,tone=0.,worn=.4,**k): s.R=w/2000; s.crown,s.bare,s.long,s.cracks,s.tone,s.worn=crown/1000,bare/1000,long,cracks,tone,worn; s.fl=min(1.,long); s.__dict__.update(k)
    def __call__(s,P,marks=False):
        a,b,t=s.frame(P); Q=np.stack([a,b,t],-1)+s.seed*.37; e=max(s.L-s.crown,.0005); u=(t-e)/s.crown; k=np.clip(t/s.L,0,1); R=s.R; f=.80+.20*np.exp(-((u-.45)/.42)**2); f=f*np.where(t<e,1-.22*step(-(t-e),0,e+.010),1); ra=R*f; rb=R*s.long*.86*f; n=2.0+1.2*step(u,-.1,.3); g=(np.abs(a/ra)**n+np.abs(b/rb)**n)**(1/n); fur=np.exp(-(a/(.16*R))**2)*step(-u,-.35,.25); d=(g-1)*np.minimum(ra,rb)*.9+.0016*fur; d=d-.0006*noise(Q,.0080,2)-.0003*noise(Q*(1,1,.4),.0036,3); d=d-.0007*np.exp(-((t-e)/.0015)**2)
        x,y=a/R,b/(R*s.long*.86); cu=sum(h*np.exp(-(((x-i)**2+(y-j)**2)/.13)) for i,j,h in ((-.48,-.48,1.),(.50,-.42,.8),(-.45,.50,.75),(.46,.52,.95),(.02,.05,-.35))); cu=np.minimum(cu,1.15-s.worn); fi=np.exp(-((x+.12*np.sin(y*4+s.seed))/.09)**2)+np.exp(-((y+.10*np.sin(x*5+s.seed))/.09)**2); end=t-s.L+.0042-.0050*cu+.0014*np.clip(fi,0,1)+.0006*noise(Q,.0035,1); cr=crack(s,a,b,t,Q,s.cracks); d=d+.0006*cr; d=smax(d,end,.0010); d=np.maximum(d,-t-s.bury); mk=np.zeros((4,len(P))); mk[0]=cr; mk[2]=np.clip(fi,0,1)*step(end,-.0016,-.0002)*.9; mk[3]=np.clip(u,-1,1); return (d*.8,mk,a,b,t,k,Q) if marks else d*.8
class Quill(Piece):
    """a horny bristle: w thick at the foot, thin at the end, the end worn off or snapped"""
    sink=.6; swell=1.0; collar=1.2; wob=1.3; bury=.009
    def __init__(s,w,flat=.75,snap=0,tone=0.,**k): s.R=w/2000; s.fl=flat; s.snap,s.tone=snap,tone; s.__dict__.update(k)
    def __call__(s,P,marks=False):
        a,b,t=s.frame(P); Q=np.stack([a,b,t],-1)+s.seed*.37; k=np.clip(t/s.L,0,1); r=np.maximum(s.R*(1.12-.30*step(k,0,.35)-(.42 if not s.snap else .22)*step(k,.35,1.0)),.00092)*(1+.10*noise(Q*(0,0,1),.009,2)); d=np.sqrt(a*a+(b/s.fl)**2)-r-.00022*np.cos(np.arctan2(b/s.fl,a)*5+s.seed)*step(k,0,.2); end=t-s.L+(.9*a+.0016*noise(Q*(1,1,.2),.0022,3) if s.snap else 0); d=smax(d,end,.0004 if s.snap else s.R*.7); d=np.maximum(d,-t-s.bury); mk=np.zeros((4,len(P))); mk[1]=step(np.abs(end),.0010,.0002)*bool(s.snap); mk[3]=k; return (d*.85,mk,a,b,t,k,Q) if marks else d*.85
class Plate(Piece):
    """a piece of ridge: as wide as it likes, bent with the jaw; edge: list of (place -1..1, height share) of its broken edge"""
    swell=2.2; collar=3.; wob=.6
    def __init__(s,w,edge,foot=8.,thin=2.2,bend=0.,tone=0.,ribs=5,cracks=3,**k): s.R=w/2000; s.edge=np.array(edge,float); s.foot,s.thin,s.bend,s.ribs,s.cracks,s.tone=foot/1000,thin/1000,bend,ribs,cracks,tone; s.fl=min(1.,s.foot/2/s.R*1.5); s.__dict__.update(k)
    def __call__(s,P,marks=False):
        a,b,t=s.frame(P); Q=np.stack([a,b,t],-1)+s.seed*.37; b=b-s.bend*a*a; k=np.clip(t/s.L,0,1); x=a/s.R; top=np.interp(x+.05*noise(Q,.010,2),s.edge[:,0],s.edge[:,1])*s.L+.0016*noise(np.stack([a,a*0,a*0],-1)+s.seed,.0042,3)+.0010*noise(Q*(1,1,.3),.0020,1); u=np.clip(t/np.maximum(top,.004),-.5,1.2); rb=.5*(s.foot+(s.thin-s.foot)*step(u,-.1,1.)); rib=np.cos(x*np.pi*s.ribs*.5+s.seed+1.2*noise(np.stack([a*0,a*0,t],-1)+s.seed,.03,1)); rb=rb*(1+.16*rib*(1-.5*u))+.00035*noise(Q*(.35,1,1.6),.0030,4)+.0005*noise(Q,.0085,2)
        d=np.abs(b)-rb; side=np.abs(a)-s.R*(1-.04*step(u,.2,1.))-.0010*noise(np.stack([t,t*0,a*0+np.sign(a)],-1)+s.seed,.008,3); d=smax(d,side,.0016); cr=crack(s,a,b,t,Q,s.cracks); d=d+.0010*cr; end=t-top; d1=smax(d,end*.75,.0005); mk=np.zeros((4,len(P))); mk[0]=cr; mk[1]=step(np.abs(end),.0022,.0004); mk[2]=np.clip(-rib,0,1)*.35*(1-u); mk[3]=u; d=np.maximum(d1,-t-s.bury); return (d*.8,mk,a,b,t,k,Q) if marks else d*.8
class Hook(Piece):
    """soft at the foot, horn at the end"""
    sink=.5; swell=2.0; collar=2.0; wob=.5; bury=.008
    def __init__(s,w,blunt=.35,flat=.85,tone=0.,**k): s.R=w/2000; s.blunt,s.fl,s.tone=blunt,flat,tone; s.__dict__.update(k)
    def __call__(s,P,marks=False):
        a,b,t=s.frame(P); Q=np.stack([a,b,t],-1)+s.seed*.37; k=np.clip(t/s.L,0,1); r=s.R*(1.15-.25*step(k,0,.25)-(.9-s.blunt)*step(k,.12,1.05))*(1+.10*noise(Q,.009,2)); r=r+.00025*np.sin(t/.0011+2*noise(Q,.006,1))*(1-step(k,.4,.8)); d=np.sqrt(a*a+(b/s.fl)**2)-r; d=smax(d,t-s.L,s.R*s.blunt*.9); d=np.maximum(d,-t-s.bury); mk=np.zeros((4,len(P))); mk[3]=k; return (d*.85,mk,a,b,t,k,Q) if marks else d*.85
# ---- colours: linear, dark enough for a torch at five metres
ENAMEL,TARTAR,ROOTC,BROWN,BLACK,HORN,HORNTIP,BONE=lin((96,89,73)),lin((58,46,28)),lin((66,52,34)),lin((36,25,17)),lin((11,8,7)),lin((52,38,25)),lin((98,88,68)),lin((92,83,66)); GUMC=G.GUMC
def paint(q,P,mk,a,b,t,k,Q,gd,cav):
    n1,n2,n3=noise(Q*(1,1,.35),.0050,1),noise(Q,.015,2),noise(Q*(1,1,.10),.0028,4); T=lambda c:np.tile(c,(len(P),1)); u=mk[3]; neck=1-step(gd+.004*n2+.002*n1,.0008,.0085); film=1-step(gd+.0030*n2+.0020*n1,.0002,.0036); r=np.full(len(P),.62)
    if isinstance(q,(Quill,Hook)) and (gd>.0005).sum()>8: t0=np.percentile(t[gd>.0005],2); k=np.clip((t-t0)/max(np.percentile(t,99.5)-t0,.002),0,1)          # colour runs from where the horn leaves the gum, not from its buried root
    if isinstance(q,(Slab,Molar)):
        cr=step(u,-.03,.05); c=mix(T(ROOTC),T(BROWN),np.clip(.30+.7*n1+.5*n2,0,.9)); e=mix(T(ENAMEL),T(TARTAR),np.clip(.22+.55*n2+.45*n3,0,.85)); e=mix(e,ENAMEL*np.array((.80,.86,.95)),.35*step(u,.72,.98)); e=mix(e,BROWN,.60*np.clip(n3-.10,0,1)); e=mix(e,TARTAR*.7,.65*(1-step(u+.35*n1+.25*n2,.10,.75))); e=mix(e,BROWN*.8,.5*step(noise(Q,.0075,3)+.3*n1,.30,.70)); c=mix(c,e,cr); tar=np.exp(-((u-.05-.09*n1)/.17)**2)*step(n2+.4*n1,-.70,.20); c=mix(c,TARTAR*.55,.80*tar); c=mix(c,BLACK,.45*tar*step(n1,.1,.6)); c=mix(c,BLACK,np.clip(.85*mk[0]*(.5+.5*step(n2,-.3,.3))+.85*mk[2],0,.92)); c=mix(c,TARTAR*.8,.7*mk[1]); r=.72-.14*cr+.12*tar
    elif isinstance(q,Quill): kk=k+.24*noise(np.tile(q.root*3+q.seed*.77,(len(P),1)),.05,2)+.12*n1; c=mix(T(HORN*.34),T(HORNTIP*.95),step(kk,.50,1.12)); c=mix(c,BROWN*.45,np.clip(.35+.8*n3+.4*n2,0,.8)*(1-.8*step(kk,.55,.95))); c=mix(c,BLACK*.8,.8*(1-step(kk,.05,.55))); c=mix(c,HORN*.7,.6*mk[1]); r=np.full(len(P),.60)
    elif isinstance(q,Plate): c=mix(T(BROWN*.8),T(BONE),step(u+.30*n1+.20*n2+.18*n3,.12,.85)); c=mix(c,TARTAR,np.clip(.25+.7*n3+.4*n2,0,.8)*(1-.5*step(u,.6,1))); c=mix(c,BONE*1.12,.65*mk[1]); c=mix(c,BLACK,np.clip(.9*mk[0]+.6*mk[2],0,.92)); r=.74+0*u
    else: c=mix(T(GUMC*np.array((1.1,.95,.95))),T(HORNTIP*.92),step(k+.14*n1+.08*n2,.34,.80)); c=mix(c,BROWN*.7,.80*np.exp(-((k+.12*n1-.40)/.14)**2)); r=.60-.0*k
    c=mix(c,lin((44,38,31)),np.clip(q.tone*(.9+.6*n2),0,.9)); c=mix(c,BROWN*.55,.70*neck*(not isinstance(q,Hook))); c=c*(.60 if isinstance(q,Quill) else .43 if isinstance(q,Plate) else .54 if isinstance(q,Hook) else .47)*(1+.16*noise(Q,.0030,3)+.12*n2)[:,None]; c=c*(1-.55*np.clip(cav,0,1)+.22*np.clip(-cav,0,1))[:,None]; c=mix(c,GUMC*(.85+.3*n2)[:,None],.85*film); m=(.10+.22*step(u,.0,.6)) if isinstance(q,(Slab,Molar)) else (.02+.20*step(k,.55,1.)) if isinstance(q,Quill) else .08*np.ones(len(P)) if isinstance(q,Plate) else .06+.20*step(k,.4,.9); r=np.where(k<.5,np.maximum(r,.82),r) if isinstance(q,Quill) else r; return c,np.clip(r+.10*neck,.45,.95),np.clip(m*(1-.8*neck),.02,1)
def build(S,name,h=.00075):
    t0=time.time(); gs={}; [gs.setdefault(q.grp if q.grp is not None else ('',i),[]).append(q) for i,q in enumerate(S)]; gs=list(gs.values()); V,F,I,TT,C,R,M,rt=[],[],[],[],[],[],[],[]; nv=0; done=[]; Gm=G.GUM.copy(); sh=Gm.shape
    def gd_(g,P):
        d=np.full(len(P),.05)
        for q in g:
            i=np.flatnonzero(((P>q.lo)&(P<q.hi)).all(1))
            if len(i): i=i[np.isfinite(q.tree.query(P[i],distance_upper_bound=q.R*1.5+.002)[0])]
            if len(i): d[i]=smin(d[i],q(P[i]),q.fuse if len(g)>1 else 1e-5)
        return d
    for g in gs:          # the gum swells up round every root
        for q in g:
            lo2,hi2=np.floor((q.lo-LO)/H).astype(int)-4,np.ceil((q.hi-LO)/H).astype(int)+5; lo2=np.maximum(lo2,0); hi2=np.minimum(hi2,sh); sl=tuple(slice(i,j) for i,j in zip(lo2,hi2)); P=np.stack(np.meshgrid(*[LO[j]+H*np.arange(lo2[j],hi2[j]) for j in range(3)],indexing='ij'),-1).reshape(-1,3); x=Gm[sl].ravel(); a,b,t=q.frame(P); b=b-getattr(q,'bend',0)*a*a; rr=q.R*(.86+.12*noise(P,.012,1))+q.swell/1000*(1+.5*noise(P,.017,2)); rr=rr*(1-.5*step(-t,.001,.012)); x=smin(x,smax((np.sqrt(a*a+(b/q.fl)**2)-rr)*min(1,q.fl*1.4),np.maximum(t-q.collar/1000*(.8+1.0*noise(P,.013,4)),-t-.012),.004),.0085); Gm[sl]=x.reshape(Gm[sl].shape)
    near=lambda p:ndimage.map_coordinates(Gm,((p-LO)/H).T,order=1,mode='nearest'); gone=0
    for gi,g in enumerate(gs):
        lo=np.min([q.lo for q in g],0); hi=np.max([q.hi for q in g],0); n=np.ceil((hi-lo)/h).astype(int)+1; P=np.stack(np.meshgrid(*[lo[j]+h*np.arange(n[j]) for j in range(3)],indexing='ij'),-1).reshape(-1,3); d=gd_(g,P)
        for o,olo,ohi in done:
            if (olo<hi).all() and (ohi>lo).all():
                i=((P>olo)&(P<ohi)).all(1)&(d<.003)
                if i.any(): d[i]=smax(d[i],-gd_(o,P[i])+.0003,.0004)
        dep=np.full(len(P),9.); i=np.flatnonzero(d<.003); mn=np.full(len(i),9.)
        for q in g: ti=q.frame(P[i])[2]; di=q(P[i]); u=di<mn; mn[u]=di[u]; dep[i[u]]=ti[u]-q.sink/1000
        d=smax(d,near(P)+.0012-.05*step(dep,-.0060,-.0015),.0005); lab,cnt=ndimage.label(d.reshape(n)<0)
        if cnt==0: gone+=1; continue
        rt_=(near(P)<-.002).astype(float); w=ndimage.sum(rt_,lab.ravel(),np.arange(1,cnt+1)); ok=np.r_[False,w>=(w.max()*.999 if len(g)==1 else 12)]
        if not ok.any() or w.max()<4: gone+=1; continue
        d=np.where((d<0)&~ok[lab.ravel()],.0004,d); done.append((g,lo,hi)); d=np.pad(d.reshape(n),1,constant_values=.05); v,f,_,_=marching_cubes(d,0.); v=B.smooth(v,f,2 if h>.0006 else 1); v=(v-1)*h+lo; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; l=cc(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),)*2),directed=False)[1]; n_=np.bincount(l); u=np.flatnonzero(n_[l]>=(n_.max() if len(g)==1 else 60)); at=np.full(len(v),-1); at[u]=np.arange(len(u)); f=at[f[(at[f]>=0).all(1)]]; v=v[u]; t=v[f];          # crumbs go
        f=f if np.einsum('ij,ij->',np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),t[:,0]-v.mean(0))>0 else f[:,::-1]
        c=np.zeros((len(v),3)); r,m,tt=np.zeros(len(v)),np.zeros(len(v)),np.zeros(len(v)); best=np.full(len(v),9.); gd=near(v); nn=B.normals(v,f); A=B.laplace(f,len(v)); cav=((A@v-v)*nn).sum(1)
        for _ in range(4): cav=A@cav
        cav=np.clip(cav/.000035*(.00075/h)**2*.7,-1,1)
        for q in g: dq,mk,a,b,tq,k,Q=q(v,True); u=dq<best; cc,rr,mm=paint(q,v,mk,a,b,tq,k,Q,gd,cav); c[u],r[u],m[u],tt[u]=cc[u],rr[u],mm[u],tq[u]; best[u]=dq[u]
        V.append(v); F.append(f+nv); nv+=len(v); I.append(np.full(len(v),len(rt))); TT.append(tt); C.append(c); R.append(r); M.append(m); rt.append(np.mean([q.root for q in g],0))
    keep={k:G.z_[k] for k in G.z_.files}; keep['F']=Gm.astype(np.float32); np.savez(f'box_{name}.npz',**keep); np.savez(f'shells_{name}.npz',v=np.concatenate(V),f=np.concatenate(F),tooth=np.concatenate(I),t=np.concatenate(TT),c=np.concatenate(C),r=np.concatenate(R),m=np.concatenate(M),root=np.array(rt)); print(name,'teeth',len(S),'pieces',len(rt),'not placed',gone,'triangles',sum(map(len,F)),round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':
    import forms, mouths          # the tables must see the same classes as the painter
    for n in sys.argv[1:]: t,h=mouths.ALL[n](); forms.build(t,n,h)

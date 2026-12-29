"""the new teeth: each one a closed, curved, pointed shell of its own, rooted in the gum; and the cuffs of gum they stand in (added to the toothless volume)"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..')); FACE=REPO+'/purple_monster_v5_face/src/face'
import sys; sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.spatial, pm5_noise
from scipy import ndimage
H=.0035; step=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
noise=lambda p,s,c=0,o=0.: pm5_noise.noise(np.asarray(p,float),s,c,o)
ARC=lambda x: 4.6*(x-.024)**2
# millimetres. x, z: where it leaves the gum; len: visible length; w: width at the gum; flat: thickness front to back against width; back: set back;
# lean: how far the point stands to its left; hook: how far the point is drawn back into the mouth; bow: sideways belly; full: 0 needle .. 1 stout; keel: sharp edges; turn: degrees round its own axis; snap: broken to a splinter
K=('x','y','len','w','flat','lean','hook','bow','full','keel','turn','snap')
UP=[(-46,-322, 31,14.0,.80, -4, 9, 1.5,.35,.10, 25,0),          # behind the canine, raked back
    (-27,-333, 65,21.5,.88,  1,14,-5.5,.66,.13,  8,0),          # canine, its right
    ( -9,-339, 24,11.0,.75,  3, 2, 0.5,.32,.06,-20,0),          # needle, crowded against it
    (  3,-342, 15, 8.0,.80, -1, 1, 0.0,.40,.05, 15,0),          # just through the gum
    ( 18,-343, 48,16.0,.80, -8, 7, 3.0,.52,.11,-12,0),          # crooked front tooth
    ( 37,-341, 36,15.0,.82, -1, 2, 0.5,.70,.07, 18,1),          # snapped off, a splinter left standing
    ( 54,-337, 37,12.5,.82, -4, 6,-2.0,.42,.10,-15,0),          # thin, leaning away from the canine
    ( 71,-324, 71,22.5,.88,  2,14, 6.0,.68,.13,-10,0),          # canine, its left: the longest
    ( 91,-318, 28,12.0,.80,  2, 9,-1.0,.40,.10,-30,0)]
LOW=[(-29,-280, 25,12.0,.80, -3, 7, 1.0,.35,.10, 20,0),
     (-11,-284, 50,18.0,.88, -2, 9,-4.5,.64,.13, 12,0),         # canine, its right
     (  3,-285, 20, 9.5,.78,  2, 3, 0.0,.35,.06,-15,0),
     ( 14,-288, 14, 8.0,.80, -1, 2, 0.0,.40,.05, 10,0),
     ( 28,-290, 41,14.5,.80, -6, 5,-2.5,.50,.10, 20,0),         # crooked front tooth
     ( 42,-286, 22,10.5,.78,  1, 3, 0.5,.45,.07,-10,0),
     ( 59,-285, 60,20.0,.88,  3,12, 5.5,.66,.13,-12,0),         # canine, its left
     ( 77,-280, 31,12.5,.80,  3, 9, 1.0,.40,.10,-25,0)]
_F=[None]
def gumline(x,y,up):
    """height at which the bare gum begins above or below the opening"""
    if _F[0] is None: z=np.load('gum.npz'); _F[0]=(z['F'].astype(float),z['lo'])
    F,LO=_F[0]; zz=np.arange(0,.16,.0005)*(-up)+(2.01 if up<0 else 1.985); p=np.c_[np.full(len(zz),x),np.full(len(zz),y),zz]; g=ndimage.map_coordinates(F,((p-LO)/H).T,order=1); return float(zz[np.argmax(g<0)])
BR=2.75          # which side of the broken tooth is left standing
def axes(q,up):
    """centre line: from the gum, a little forward first, then hooked back"""
    l=q['len']/1000; s=np.linspace(0,1,41); a=np.array((q['x']/1000,q['y']/1000,q['z'])); return a,l
def line(q,up,s):
    a,l=axes(q,up); s=np.asarray(s,float); t=np.clip(s,0,None); x=q['lean']/1000*s+q['bow']/1000*np.sin(np.pi*np.clip(s,-.5,1)); y=q['hook']/1000*(t**2.1)-.10*l*np.sin(np.pi*np.clip(s,-.5,1))*.35; return np.stack([a[0]+x,a[1]+y,a[2]+up*l*s],-1)
def width(q,s):
    """half width along the tooth: 1 at the gum, a true point at the end"""
    f=q['full']; t=np.clip(s,0,1); k=(1-t)*(1+f*1.15*t); k=k+.055*np.exp(-((t-.10)/.09)**2); return np.where(s<0,1-.35*np.clip(-s*q['len']/12,0,1.2)**1.5,k)*q['w']/2000
def shell(q,up,seed,root=.013,ns=150,nt=96):
    l=q['len']/1000; g=np.random.default_rng(seed); r0=root/l; s=np.concatenate([np.linspace(-r0,0,16)[:-1],1-(1-np.linspace(0,1,ns-15))**1.25]); th=np.linspace(0,2*np.pi,nt,endpoint=False); S,T=np.meshgrid(s,th,indexing='ij'); C=line(q,up,s); d=np.gradient(C,s,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]
    X=np.array((1.,0,0))-d*d[:,:1]; X/=np.linalg.norm(X,axis=1)[:,None]; Y=np.cross(d,X); Y*=np.sign(Y[:,1:2]); tw=np.radians(q['turn'])*(1+.35*s); c,n=np.cos(tw)[:,None],np.sin(tw)[:,None]; X,Y=X*c+Y*n,Y*c-X*n
    r=width(q,S); fl=q['flat']; m=2.15; rho=(np.abs(np.cos(T))**m+np.abs(np.sin(T)/fl)**m)**(-1/m); on=step(S,-.05,.12); ed=lambda t0,wd:np.exp(-((((T-t0)+np.pi)%(2*np.pi)-np.pi)/wd)**2); e1,e2=(.25+g.uniform(-.2,.2)),(np.pi-.35+g.uniform(-.2,.2)); rho=rho*(1+q['keel']*on*(ed(e1,.24)+.8*ed(e2,.22)))          # two cutting edges, not opposite each other
    R=np.stack([np.cos(T)*.02,np.sin(T)*.02,S*l*.22],-1).reshape(-1,3)+seed*1.7; R2=np.stack([np.cos(T)*.02,np.sin(T)*.02,S*l],-1).reshape(-1,3)+seed*.9; sh=S.shape; small=1-step(S,.80,1.0)
    w=1+on*small*(.045*noise(R,.0085,1)+.030*noise(R,.0042,3)).reshape(sh)+small*(.060*noise(R2,.021,2)+.022*noise(R2,.008,4)).reshape(sh)          # fine grooves along it, and lumps
    for _ in range(int(g.integers(1,4)) if l>.02 else 1):          # chips on the edges
        s0,t0=g.uniform(.25,.80),(e1 if g.random()<.6 else e2)+g.uniform(-.25,.25); hs,ht=g.uniform(.0016,.0034)/l,g.uniform(.22,.42); dd=((S-s0)/hs)**2+((((T-t0+np.pi)%(2*np.pi)-np.pi))/ht)**2; w=w-g.uniform(.10,.20)*np.exp(-dd**1.6)
    P=C[:,None]+(r*rho*w)[...,None]*(np.cos(T)[...,None]*X[:,None]+np.sin(T)[...,None]*Y[:,None])
    if q['snap']:          # the crown is broken off at a slant: every point above the break is laid down onto it, so the outline stays whole and the high side ends in a sharp splinter
        lat=(r*rho*w); a1,b1=lat*np.cos(T-BR)/(q['w']/2000),lat*np.sin(T-BR)/(q['w']/2000); lim=.40+.30*a1+.42*np.clip(a1,0,1)**2.2-.10*np.abs(b1)+.040*noise(np.stack([a1,b1,0*a1],-1).reshape(-1,3)*.01,.0042,5).reshape(sh)+.05*noise(np.stack([a1,b1,0*a1],-1).reshape(-1,3)*.01,.011,3).reshape(sh); s1=np.minimum(S,lim); P=line(q,up,s1)+lat[...,None]*(np.cos(T)[...,None]*X[:,None]+np.sin(T)[...,None]*Y[:,None])
    v=P.reshape(-1,3); i=np.arange(len(s)*nt).reshape(len(s),nt); j=np.roll(i,-1,1); a,b,c_,d_=i[:-1],j[:-1],j[1:],i[1:]; f=np.concatenate([np.stack([a,b,c_],-1).reshape(-1,3),np.stack([a,c_,d_],-1).reshape(-1,3)])
    tip=np.arange(i[-1,0],i[-1,0]+nt); f[np.isin(f,tip)]=tip[0]; v[tip[0]]=v[tip].mean(0); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; b0=len(v); v=np.vstack([v,C[0]]); ring=i[0]; f=np.vstack([f,np.stack([np.roll(ring,-1),ring,np.full(nt,b0)],-1)]); u=np.unique(f); k=np.full(len(v),-1); k[u]=np.arange(len(u)); st=np.r_[S.ravel(),-r0][u]; tt=np.r_[T.ravel(),0][u]; v,f=v[u],k[f]
    t=v[f]; vol=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*(t[:,0]-v.mean(0))).sum(); f=f if vol>0 else f[:,::-1]; return v,f,st,tt
def all_teeth():
    out=[]
    for row,up in ((UP,-1),(LOW,1)):
        for i,r in enumerate(row): q=dict(zip(K,r)); q['z']=gumline(q['x']/1000,q['y']/1000,up)-.0015*up; out.append((q,up,11*i+(5 if up>0 else 0)+3))
    return out
def cuffs(P,F):
    """gum drawn up round every root"""
    G=F.copy()
    for q,up,seed in all_teeth():
        top=min(.0045,.07*q['len']/1000); s=np.linspace(-.012,top,12)/(q['len']/1000); C=line(q,up,s); w=q['w']/2000; i=np.flatnonzero((np.abs(P-C.mean(0))<w+.022).all(1)); e,k=scipy.spatial.cKDTree(C).query(P[i]); sl=s[k]*q['len']/1000; r=w*(1.02-.10*step(sl,-.002,top))*(1-.55*step(-sl,.001,.012))+.0028-.0024*step(sl,-.002,top)+.0011*noise(P[i],.010,1); G[i]=smin(G[i],e-r,.0075)
    return G
if __name__=='__main__':
    z=np.load('gum.npz'); F=z['F'].astype(float); LO=z['lo']; sh=F.shape; P=np.stack(np.meshgrid(*[LO[k]+H*np.arange(sh[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3); look=lambda p: ndimage.map_coordinates(F,((p-LO)/H).T,order=1)
    for q,up,seed in all_teeth():          # does each one start at the gum?
        s=np.linspace(-1.2,1,400); g=look(line(q,up,s)); a=s[np.flatnonzero(g<0)]; a=a.max() if len(a) else np.nan; print('upper' if up<0 else 'lower',q['x'],'length',q['len'],'flesh reaches',round(float(a*q['len']),1),'mm along it')
    G=cuffs(P,F.ravel()).reshape(sh); np.savez('newbox.npz',**{k:(G.astype(np.float32) if k=='F' else z[k]) for k in z.files}); V,Fc,I,S,T=[],[],[],[],[]; n=0
    for i,(q,up,seed) in enumerate(all_teeth()): v,f,s,t=shell(q,up,seed); V.append(v); Fc.append(f+n); n+=len(v); I.append(np.full(len(v),i)); S.append(s); T.append(t)
    np.savez('shells.npz',v=np.concatenate(V),f=np.concatenate(Fc),tooth=np.concatenate(I),s=np.concatenate(S),t=np.concatenate(T)); print('teeth',len(V),'triangles',sum(map(len,Fc)))

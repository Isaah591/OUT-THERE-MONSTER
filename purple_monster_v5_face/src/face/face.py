"""new insides for the mouth and the three sockets, added to the stored volume of the approved head; matter is only ever added, and only behind the visible rim"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import sys; sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.spatial, pm5_build as B
from scipy.interpolate import CubicSpline
from scipy import ndimage
import pm5_noise
def noise(p,s,ch=0,seed=0): return pm5_noise.noise(np.asarray(p,float)+(ch//6)*.37,s,ch%6,seed)
H=.0035
step=lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
z=np.load('box.npz'); an=np.load('anat.npz'); F0=z['F']; LO=z['lo']; SH=F0.shape
P=np.stack(np.meshgrid(*[LO[k]+H*np.arange(SH[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3); D=an['D'].ravel()+B.INSET; _m=an['m'].copy(); _k=int(round((2.035-LO[2])/H)); _m[:,:,_k:]=_m[:,:,_k:_k+1]; MZ=_m.ravel(); RIM=an['rim']
EYES=[((.041,2.236),(.0360,.0480),0,(1.00,.96,1.02,1.12,1.06,.92,.94,.98,1.02,1.10,1.16,1.02)),((-.043,2.160),(.0350,.0410),-36,(.92,1.00,1.04,.98,.96,1.06,1.16,1.26,1.24,1.08,.92,.88)),((.121,2.162),(.0350,.0440),30,(.94,.96,.98,.96,1.02,.98,.90,.92,1.08,1.34,1.30,1.08))]
CX=.024
def sockets(p):
    """each socket its own bowl: the approved rim, a shelf of shrivelled tissue behind it, folds that run together, a closed back. returns distance (inside < 0), depth behind the rim, which"""
    d=np.full(len(p),.2); dep=np.zeros(len(p))
    for n,((c,r,yaw,out),y0) in enumerate(zip(EYES,RIM)):
        t=np.radians(yaw); w=np.array([np.sin(t),-np.cos(t),.06]); w/=np.linalg.norm(w); u=np.array([np.cos(t),np.sin(t),0]); v=-np.cross(w,u); q=p-(c[0],y0,c[1]); h,a,b=q@w,q@u,q@v; dp=-h
        off=step(dp,.02,.075); a=a-off*(.004,-.005,.004)[n]; b=b-off*(-.004,.005,.006)[n]          # the bottom lies a little off-centre
        th=np.arctan2(b/r[1],a/r[0])%(2*np.pi); k=CubicSpline(np.linspace(0,2*np.pi,13),out+out[:1],bc_type='periodic')(th)
        prof=np.interp(dp,(-.05,.0,.010,.020,.029,.036,.046,.060,.074,.084),(1.35,1.16,1.13,1.04,.82,.74,.76,.62,.38,.10))
        ring=np.c_[np.cos(th),np.sin(th),0*th+yaw]*.05; tw=th+dp*9; fold=np.sin(tw*7+3*noise(ring,.05,3)+yaw)*.5+np.sin(tw*12+1.7+yaw)*.3+.7*noise(np.c_[np.cos(tw)*.05,np.sin(tw)*.05,dp*.35],.016,2,n)
        k=k*prof*(1+step(dp,.012,.032)*(.125*fold))+.05*noise(p,.022,3,n)*step(dp,.01,.03); g=np.hypot(a/r[0],b/r[1]); e=(g/np.maximum(k,.06)-1)*r[0]*np.clip(k,.35,1); e=np.maximum(e,dp-.083-.003*noise(p,.02,2)); i=e<d; d=np.where(i,e,d); dep=np.where(i,dp,dep)
    return d,dep
def bubble(p):
    """the old smooth hollow behind each rim, from 12 mm behind the face"""
    d=np.full(len(p),.2)
    for (c,r,yaw,out),y0 in zip(EYES,RIM):
        t=np.radians(yaw); w=np.array([np.sin(t),-np.cos(t),.06]); w/=np.linalg.norm(w); u=np.array([np.cos(t),np.sin(t),0]); v=-np.cross(w,u); q=p-(c[0],y0,c[1]); h,a,b=q@w,q@u,q@v; d=np.minimum(d,np.maximum((np.hypot(a/r[0],b/r[1])/1.75-1)*r[0],np.maximum(h+.013,-h-.175)))
    return d
def opening(p):
    """the approved gap between the lips, kept clear"""
    x,y,zz=p.T; rag=.0050*noise(p*(1,.3,1),.024,2)+.0035*noise(p*(1,.3,1),.010,1); top=np.interp(x,(-.075,-.055,-.02,.03,.07,.10,.125),(2.010,2.040,2.066,2.078,2.072,2.046,2.006)); bot=np.interp(x,(-.05,-.02,.01,.04,.07,.10),(1.962,1.926,1.905,1.901,1.914,1.952)); l,r=np.interp(zz,(1.89,1.93,1.98,2.03,2.07),(.008,-.016,-.036,-.050,-.056)),np.interp(zz,(1.89,1.93,1.98,2.03,2.07),(.056,.074,.086,.098,.100)); return np.maximum(np.maximum(np.maximum(l-x,x-r),np.maximum(zz-top,bot-zz))+rag-.001,y+.285)
def tongue(p):
    x,y,zz=p.T; s=np.clip((y+.274)/.108,0,1)                                   # 0 at the tip, 1 at the root
    cx=CX+.004*np.sin(s*4.2+.4)-.003; top=np.interp(s,(0,.10,.35,.65,.85,1),(1.912,1.926,1.940,1.956,1.968,1.974)); half=np.interp(s,(0,.05,.18,.45,.75,1),(.012,.019,.0260,.031,.035,.036)); u=(x-cx)/half
    sur=top-.0115*np.abs(u)**2.6-.0055*np.exp(-(u/.17)**2)*step(s,.03,.2)*(1-.6*step(s,.75,1))+.0028*noise(p*(1,.75,.2),.0125,4)+.0018*noise(p,.0075,2)
    crack=np.abs(noise(p*(1,.5,0)+(0,0,.3),.024,1,7)); sur=sur-.0042*np.exp(-crack/.10)
    d=np.maximum(np.maximum(zz-sur,1.878-zz),(np.abs(u)-1)*half); return np.maximum(d,-.274+.010*np.abs(u)**2.5-y),u,s
def mouth(p):
    """the hollow of the mouth: gum ridges, ribbed palate, cheeks with cords, tongue bed, throat that closes"""
    x,y,zz=p.T; u=(x-CX)/.072; f=np.clip((y+.350)/.160,0,1)                                                      # 0 behind the front teeth, 1 at the throat
    roof=2.0835-.019*np.abs(u)**2.2-.034*step(f,.55,1.05)-.008*(1-step(f,.05,.34)); rug=np.sin((y+.55*np.abs(x-CX)**1.0+.004*noise(p*(1,1,0),.03,2))*2*np.pi/.0145); roof=roof-.0052*np.clip(rug,-.45,1)*step(f,.03,.12)*(1-step(f,.62,.80))*np.exp(-(np.abs(u)/.85)**6)-.0045*np.exp(-((x-CX-.004*noise(p*(0,1,0),.05,1))/.0045)**2)*(1-step(f,.6,.8)); roof=roof+.0016*noise(p,.011,3)
    ridge=.0135*np.exp(-((MZ_(p)+.0290)/.0095)**2)*step(-y,.20,.26); roof=roof-ridge                              # the gum the upper teeth stand in
    floor=1.8945+.0060*np.abs(u)**2+.0125*np.exp(-((MZ_(p)+.0250)/.0085)**2)*step(-y,.19,.24)+.030*step(f,.70,1.1)+.0016*noise(p,.012,5)
    cord=.0070*(np.exp(-np.abs(noise(p*(1,1,.22),.0165,2,41))/.24)-.42)+.0022*noise(p,.012,6); wall=MZ_(p)+.0262+.8*cord
    d=smax(smax(zz-roof,floor-zz,.010),wall,.012)
    d=smax(d,y+.205+.010*noise(p,.03,8)*0-.012*np.exp(-((x-CX)/.03)**2),.018)                                     # back wall, with the arch of the throat in it
    t=np.clip((y+.215)/.085,0,1); ax,az=.022,np.interp(t,(0,.5,1),(1.998,1.985,1.955)); rr=np.interp(t,(0,.35,.8,1),(1.,.86,.52,.12)); an_=np.arctan2(zz-az,x-ax); pl=1+.085*np.sin(an_*9+2*noise(p,.03,3)+t*3)*step(t,.05,.4)+.05*np.sin((y+.3*zz)*2*np.pi/.0165); th=(np.hypot((x-ax)/.0335,(zz-az)/.0375)/(rr*pl)-1)*.030*np.clip(rr,.4,1); th=np.maximum(np.maximum(th,y+.128),-.235-y); d=smin(d,th,.008); ph=np.arctan2(zz-1.996,x-ax); top_=.5+.5*np.sin(ph); el=(np.hypot((x-ax)/.0335,(zz-1.996)/.0390)/(1+.11*noise(np.c_[np.cos(ph)*.03,np.sin(ph)*.03,0*ph],.020,4)-.16*np.exp(-((ph-1.45)/.30)**2)+.10*np.exp(-((ph-.75)/.35)**2)+.07*np.exp(-((ph-2.5)/.4)**2))-1)*.036
    rg=np.hypot(el-.002,(y+.212-.006*top_)*(.75+.35*top_))-(.0025+.0085*step(top_,.10,.75))*(1+.30*noise(p,.018,4)+.18*noise(p,.008,2)); return smax(d,-rg,.013)
def MZ_(p): return MZ if len(p)==len(MZ) else _mz(p)
UP=[(-.056,2.030),(-.045,2.040),(-.027,2.060),(-.006,2.070),(.016,2.076),(.035,2.077),(.054,2.071),(.074,2.058),(.090,2.038),(.099,2.026)]; LOW=[(-.036,1.950),(-.021,1.932),(-.002,1.910),(.018,1.898),(.039,1.894),(.057,1.902),(.074,1.931),(.086,1.950)]
def gums(p):
    """the flesh both rows of teeth stand in: a swollen, uneven ridge behind the lips"""
    d=np.full(len(p),.2)
    for row,y0,up in ((UP,-.346,1),(LOW,-.298,-1)):
        r=np.array(row); xs=np.linspace(r[0,0],r[-1,0],60); zs=np.interp(xs,r[:,0],r[:,1])+up*.0080; ys=y0+.0205+4.6*(xs-CX)**2; c=np.c_[xs,ys,zs]; i=np.flatnonzero((np.abs(p-(.022,y0+.03,(2.05 if up>0 else 1.92)))<(.10,.06,.06)).all(1)); q,k=scipy.spatial.cKDTree(c).query(p[i]); d[i]=np.minimum(d[i],q-.0098-.0016*noise(p[i],.011,1)-.0015*np.sin(c[k,0]*2*np.pi/.0185))
    return d
def pockets(F,r,where,deep=0):
    """narrow slots and closed bubbles a ball of radius r cannot enter from outside, filled and smoothed over"""
    air=F>0; e=ndimage.distance_transform_edt(air)*H; core=e>r; l,n=ndimage.label(core); size=np.bincount(l.ravel()); size[0]=0; core=l==size.argmax() if n else core; opened=ndimage.distance_transform_edt(~core)*H<=r; fill=air&~opened&where; fill=fill&(ndimage.distance_transform_edt(~opened)*H>deep) if deep else fill; G=np.where(fill,-.0035,F); near=ndimage.binary_dilation(fill,iterations=2)&where; S=ndimage.gaussian_filter(G,.9); return np.where(near,np.minimum(S,G),F),int(fill.sum())
def maws(p):
    x,y,zz=p.T; return np.maximum.reduce([MZ+.0245,zz-2.090,1.888-zz])
def teeth():
    """distance to the nearest approved tooth surface"""
    q=np.load(W_+'q_dread.npz'); t=(q['teeth']<.0006)&(q['part']==5)|(q['teeth']<-.0002); v=q['v'][t&(q['v'][:,2]>1.88)&(q['v'][:,2]<2.09)&(q['v'][:,1]<-.2)]; o=np.full(len(P),.2); i=np.flatnonzero((P>v.min(0)-.02).all(1)&(P<v.max(0)+.02).all(1)); o[i]=scipy.spatial.cKDTree(v).query(P[i],workers=4)[0]; return o
W_=REPO+'/purple_monster_v5/model/work/'
def build():
    F=F0.ravel().astype(float).copy(); x,y,zz=P.T; TD=teeth()
    # sockets: fill the bubble behind the face, leave three bowls
    s,dep=sockets(P); E=np.minimum(D+.0095,np.maximum(bubble(P),D+.003)); reg=np.maximum.reduce([np.abs(x-.04)-.150,np.abs(zz-2.19)-.105,y+.12]); fill=smax(np.maximum(E,reg),-s,.004); fill=np.where(dep<.0,np.maximum(fill,.004),fill); F1=smin(F,fill,.004)
    # mouth
    m=smin(mouth(P),opening(P),.006); tg,_,_=tongue(P); core_=np.maximum(D+.0060,np.abs(x-.022)-.050); E=np.where((zz<2.05)&(y>-.30),np.minimum(np.maximum(D+.0030,MZ+.0110),np.where(y>-.215,core_,9)),D+.0060); under=np.interp(y,(-.235,-.190,-.182,-.172),(1.889,1.925,1.925,1.880)); reg=np.maximum.reduce([np.abs(x-CX)-.105,under-zz,zz-2.105,y+.080]); solid=smax(np.maximum(E,reg),-m,.004); solid=smin(solid,np.maximum(np.maximum(tg,reg),-(y+.276)),.006); solid=smin(solid,np.maximum(gums(P),reg),.006); solid=np.maximum(solid,np.where((zz<2.052)&(y<-.255),.0035-TD,-1)); F2=smin(F1,solid,.004)
    inside=np.maximum.reduce([mouth(P)+.0015,-smin(tg,np.maximum(gums(P),-9),.004)-.0005,.0048-TD,-.290-y]); F2=np.maximum(F2,-inside)          # torn leftovers of the old floor and walls inside the mouth are cleared; teeth, lips and cheeks stay
    F2=np.where(np.abs(F2-F)<1e-5,F,F2).reshape(SH); eye=(np.maximum(bubble(P),-(dep-.010))<.004).reshape(SH)|((bubble(P)<.0)).reshape(SH); F2,a=pockets(F2,.0060,eye)
    side=((np.abs(x-CX)<.115)&(zz>under+.006)&(zz<2.075)&(y>-.315)&(y<-.16)&(MZ<.012)&(TD>.0055)).reshape(SH); F2,b=pockets(F2,.0125,side,.0060); lip=((np.abs(x-CX)<.09)&(zz>2.045)&(zz<2.10)&(y<-.28)&(y>-.40)&(an['m'].ravel()<.0035)&(zz>np.interp(x,[a for a,_ in UP],[b for _,b in UP])-.001)).reshape(SH); F2,c=pockets(F2,.0068,lip,.0030); print('pocket cells filled: sockets',a,'mouth sides',b,'lip',c)
    F0_=F0.astype(float); cavity=((bubble(P)<.012)|(np.minimum(m,opening(P))<.012)|(maws(P)<.004)).reshape(SH); outer=(F0_>0)&~cavity&~((y>-.225)&(np.abs(x-CX)<.080)&(zz>1.880)&(zz<2.09)).reshape(SH)&~((np.abs(x-CX)<.115)&(zz>1.885)&(zz<2.075)&(y>-.335)&(y<-.12)&(MZ<.020)).reshape(SH); air=np.pad(F0_>0,20,constant_values=True); air[:,:,:20]=air[:,:,20:21]; air[:,-20:]=air[:,-21:-20]; ball=ndimage.distance_transform_edt(air)*H>.040; bl,_n=ndimage.label(ball); ball=bl==bl[0,0,-1]; touch=(ndimage.distance_transform_edt(~ball)*H<=.040)[20:-20,20:-20,20:-20]&(F0_>0)&~((MZ<-.010)&(y>-.352)&(zz<2.088)&(zz>1.89)).reshape(SH)&~((bubble(P)<-.009)).reshape(SH); keep=ndimage.binary_dilation(outer|touch,iterations=2); print('guarded cells that would have changed',(keep&(np.abs(F2-F0_)>1e-5)).sum()); F2=np.where(keep,F0_,F2)
    # pinholes beside and above single teeth (found by pin.py): each one filled on its own, nothing else near the teeth touched
    PIN=(((.0924,-.3122,2.0396),(.013,.014,.013),.0060,0),((-.0509,-.3087,2.0385),(.013,.014,.013),.0060,0),((.0530,-.3177,2.0333),(.011,.012,.012),.0055,0),((.0049,-.3457,2.0681),(.010,.012,.010),.0055,0)); pin=np.zeros(SH,bool)
    for c,h,r,dp in PIN: a_=F2; F2,q=pockets(F2,r,(np.abs(P-np.array(c))<np.array(h)).all(1).reshape(SH),dp); pin|=np.abs(F2-a_)>1e-5; print('pinhole',c,'cells filled',q)
    keep=np.asarray(keep)&~pin
    # the rear lower tooth on its left stands free, as approved: the thin web the new cheek wall left between the two is taken out again
    lo_,hi_=np.array((.050,-.312,1.9285)),np.array((.086,-.2680,2.0560)); edge=np.maximum(lo_-P,P-hi_).max(1); notch=np.minimum(F0_.ravel(),.004-edge).reshape(SH); a_=F2; F2=np.where(pin,F2,np.maximum(F2,notch)); print('gap beside the tooth: cells opened',int(((F2>0)&(a_<=0)).sum()))
    G=ndimage.gaussian_filter(F2,.75); w=(~keep)*ndimage.gaussian_filter((np.abs(F2-F0_)>1e-4).astype(float),1.0)*np.clip((TD.reshape(SH)-.002)/.004,0,1)*(ndimage.minimum_filter(np.abs(F2-F0_),3)>1e-4); F2=F2+(G-F2)*np.clip(w,0,1); return np.clip(F2,-.03,.03).astype(np.float32),s.reshape(SH),dep.reshape(SH),m.reshape(SH),tg.reshape(SH)
def surface(F):
    from skimage.measure import marching_cubes
    G=np.pad(F,1,constant_values=.03); v,f,_,_=marching_cubes(G,0.); v=(v-1)*H+LO; v,f=B.whole(v,f)
    for it in (3,5): v=B.smooth(v,f,it)
    if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*v[f[:,0]]).sum()<0: f=f[:,::-1]
    return v,f
if __name__=='__main__':
    F,s,dep,m,tg=build(); np.savez('newbox.npz',F=F,lo=LO,s=s.astype(np.float32),dep=dep.astype(np.float32),m=m.astype(np.float32),tg=tg.astype(np.float32)); print('cells changed',(F!=F0).mean())
    M=np.load('head_base.npz')['M']
    for n,G in (('old',F0),('new',F)):
        v,f=surface(G); w=np.c_[v,np.ones(len(v))]@M; np.savez(f'pv_{n}.npz',v=w.astype(np.float32),f=f.astype(np.int32),n=B.normals(w,f),c=np.full((len(v),3),.4,np.float32),r=np.full(len(v),.8,np.float32),micro=np.zeros(len(v),np.float32),eye=np.zeros(len(v),np.float32)); print(n,len(f))

"""colour, dullness and grain: old points keep theirs; only the new insides and the places that were painted black for lack of an inside are painted as flesh"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import sys,os; sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, pm5_build as B, pm5_noise, scipy.spatial; from scipy import ndimage
noise=lambda p,s,c=0: pm5_noise.noise(np.asarray(p,float),s,c); step=lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,t: a+(np.asarray(b)-a)*np.asarray(t)[...,None]
WK=REPO+'/purple_monster_v5/model/work/'; z=np.load('whole.npz'); a,f,src=z['v'],z['f'],z['src']; p=np.load(sys.argv[1]); v=p['v']; w=p['w']; o=np.load(WK+'s_x_arms.npz'); q=np.load(WK+'q_dread.npz'); nb=np.load('newbox.npz'); n=len(a); has=src>=0; new=~has
mv=np.linalg.norm(v-p['b0'],axis=1)*1000; hd=np.zeros(n,bool); hd[has]=q['part'][src[has]]==5; face=hd&(a[:,1]<-.24)&(a[:,2]>1.88); print('face points',face.sum(),'moved over .05 mm',(mv[face]>.05).sum(),'max',mv[face].max().round(2)); th=np.zeros(n,bool); th[has]=q['teeth'][src[has]]<.0005; th&=hd; print('teeth',th.sum(),'moved',(mv[th]>.05).sum())
if len(sys.argv)<3: raise SystemExit
def samp(k): G=(a-nb['lo'])/.0035; I=((G>=0)&(G<=np.array(nb[k].shape)-1)).all(1); r=np.full(n,.2); r[I]=ndimage.map_coordinates(nb[k],G[I].T,order=1); return r
sk,dep,mo,tg=[samp(k) for k in ('s','dep','m','tg')]; C=np.zeros((n,3)); R=np.full(n,.86); K=np.zeros(n); C[has],R[has],K[has]=o['c'][src[has]],o['r'][src[has]],o['micro'][src[has]]
maw=np.zeros(n); hole=np.full(n,-.1); tooth=np.zeros(n); maw[has]=q['maw'][src[has]]; hole[has]=q['hole'][src[has]]; tooth[has]=step(-q['teeth'][src[has]],-.0025,.0)
# hide beside a new point: taken over from the nearest old, unpainted hide
plain=np.flatnonzero(has&(maw<.05)&(hole<.0)&(tooth<.02)&hd); e,j=scipy.spatial.cKDTree(a[plain]).query(a,k=6,distance_upper_bound=.08,workers=4); ok=np.isfinite(e); j=np.where(ok,j,0); g=np.where(ok,1/(e+.002),0); s_=g.sum(1)+1e-9; hide=(C[plain][j]*g[...,None]).sum(1)/s_[:,None]; hr=(R[plain][j]*g).sum(1)/s_
Nn=B.normals(a,f); A=B.laplace(f,n); lap=((A@a-a)*Nn).sum(1); 
for _ in range(3): lap=A@lap
cav=np.clip(lap/.00045,-1,1)                                                              # + in a hollow, - on a ridge
x,y,zz=a.T; f1,f2,f3=noise(a,.034,1),noise(a,.013,3),noise(a,.006,4); vein=np.exp(-np.abs(noise(a*(1,1,.6),.028,2))/.10)*step(f1,-.4,.4)
# mouth
back=step(y,-.285,-.165); throat=step(y,-.196,-.132)
flesh=np.array((.0098,.0027,.0052)); gum=np.array((.0090,.0028,.0054)); tongue=np.array((.0074,.0026,.0053)); roof=np.array((.0125,.0038,.0076)); black=np.array((.0011,.0005,.0009))
c=np.tile(flesh,(n,1)); c=mix(c,roof,step(zz,2.045,2.070)*back**.0); up=np.array([[-.056,2.030],[-.027,2.060],[.016,2.076],[.054,2.071],[.074,2.058],[.099,2.026]]); lo_=np.array([[-.036,1.950],[-.002,1.910],[.018,1.898],[.057,1.902],[.086,1.950]])
arc=4.6*(x-.024)**2; gu=np.exp(-(np.hypot(y-(-.333+arc),zz-np.interp(x,*up.T)-.004)/.017)**2)+np.exp(-(np.hypot(y-(-.283+arc),zz-np.interp(x,*lo_.T)+.004)/.017)**2); c=mix(c,gum,np.clip(gu,0,1)); tn=step(-tg,-.004,.001); c=mix(c,tongue,tn)
c=c*(1+.34*f1+.26*f2+.16*f3)[:,None]; c=mix(c,(.0105,.0036,.0095),.45*step(noise(a,.05,5),.05,.6)); c=mix(c,(.0120,.0028,.0060),.45*vein*(1-tn)); c=c*(1-.50*np.clip(cav,0,1)+.30*np.clip(-cav,0,1))[:,None]; c=mix(c,black,np.clip(.35*back+.63*throat,0,.97)); mr=.66-.08*tn+.06*f2+.22*throat; mk=(.34+.10*f3)*(1-throat)
# sockets: hide, then shrivelled tissue, then dark
s0=np.array((.0015,.0006,.0023)); h=mix(np.tile(s0,(n,1)),(.0021,.0007,.0021),step(f1,-.3,.6))*(1+.30*f2+.18*f3-.52*np.clip(cav,0,1)+.45*np.clip(-cav,0,1))[:,None]; h=mix(h,hide*.55,1-step(dep,.000,.007)); h=mix(h,(.0006,.0004,.0008),step(dep,.004,.034)); er=.80+.05*f2; ek=.22*(1-step(dep,.03,.06))
# tears in the cheeks: raw, dry flesh in the recess
t=np.array((.0140,.0046,.0088))*(1+.35*f1+.3*f2-.45*np.clip(cav,0,1))[:,None]
isock=(sk<.009)&(dep>-.004)&(np.abs(sk)<.012); near=samp('m')
eyew=np.where(new,isock,np.clip(step(hole,.0005,.012),0,1)*(1-0)).astype(float); mw=np.where(new,(~isock)&(mo<.006),np.clip(maw,0,1)).astype(float)*(1-eyew); tw=np.where(new,(~isock)&(mo>=.006),0).astype(float)*(1-eyew)*(1-mw)
crack=np.zeros(n); crack[has]=(hole[has]>.0)&(sk[has]>.012); eyew=eyew*(1-crack)                          # the split in the forehead stays as it was
W3=np.stack([eyew,mw,tw],1)*(1-tooth)[:,None]; A2=A
for _ in range(2): W3=np.where(new[:,None]|(W3>0),.5*W3+.5*(A2@W3),W3)
tot=np.clip(W3.sum(1),0,1); base_c=np.where(new[:,None],hide,C); base_r=np.where(new,hr,R); base_k=np.where(new,.5,K); W3=W3/np.maximum(W3.sum(1),1)[:,None]
CC=base_c*(1-tot)[:,None]+W3[:,0:1]*h+W3[:,1:2]*c+W3[:,2:3]*t; RR=base_r*(1-tot)+W3[:,0]*er+W3[:,1]*mr+W3[:,2]*.82; KK=base_k*(1-tot)+W3[:,0]*ek+W3[:,1]*mk+W3[:,2]*.3; same=has&(tot<1e-6); CC[same],RR[same],KK[same]=C[same],R[same],K[same]
zone=np.where(tot<.5,0,1+W3.argmax(1)); print('unchanged colour',same.sum(),'of',n,'zones',np.bincount(zone)); print('hide median',np.median(hide[plain],0).round(4))
eye=np.zeros(n,np.float32); ky=np.zeros(n,np.float32); ky[has]=o['k'][src[has]]; np.savez(sys.argv[2],v=v.astype(np.float32),f=f.astype(np.int32),n=B.normals(v,f).astype(np.float32),c=np.clip(CC,0,1).astype(np.float32),r=np.clip(RR,.3,.97).astype(np.float32),micro=np.clip(KK,0,1).astype(np.float32),eye=eye,k=ky,src=src,zone=zone.astype(np.int8),grid=a.astype(np.float32))

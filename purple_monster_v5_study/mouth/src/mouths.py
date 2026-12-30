"""the concepts. Places along the jaw in mm; paths (to its left, back into the mouth, out of the gum)"""
import numpy as np; from forms import Slab,Molar,Quill,Plate,Hook,cast,normal,unit,step,G
def HUMAN():
    """1 SOMEONE ELSE'S TEETH: flat cutting teeth and grinding teeth like a person's, too many and in the wrong places: long in the root, turned, worn, a second lot pushing in behind"""
    U=[ # x, kind, width, crown, bare root, lean (left, back), turn, behind, more
       (-47,'m',18,12,5,(-4,1),25,5,{}),(-34,'s',14,17,12,(-6,1),-38,3,dict(slant=.25,tone=.2)),(-21,'s',17.5,21,17,(3,-2),14,0,dict(wear=1.5)),(-12,'s',11,12,8,(5,3),70,11,dict(tone=.6)),(-3,'s',18,23,21,(-4,-1),-10,0,dict(chip=7)),
       (11,'s',15,8,5,(1,1),12,3,dict(tone=.6,chip=3)),(16,'s',10,14,9,(-3,4),-55,13,dict(tone=.4)),(28,'s',18.5,23,24,(-9,-2),32,0,dict(slant=-.18)),(41,'s',14.5,17,9,(4,1),-24,4,dict(tone=.25)),(48,'s',10,12,6,(-4,4),80,13,dict(tone=.5)),
       (57,'m',20,13,14,(3,0),-18,1,{}),(74,'s',16,20,15,(7,1),58,2,dict(chip=5,tone=.2)),(84,'s',11,12,5,(2,3),-30,10,dict(tone=.5)),(92,'m',17,11,4,(5,2),10,5,dict(tone=.4))]
    L=[(-24,'m',17,11,6,(-3,1),18,3,{}),(-12,'s',10,12,5,(4,3),65,10,dict(tone=.5)),(-7,'s',14,17,12,(-7,0),-22,1,dict(slant=.3)),(7,'s',15.5,19,21,(4,-2),18,0,dict(wear=1.2)),(15,'s',10,12,6,(-3,4),55,10,dict(tone=.4)),(23,'s',14,18,10,(-5,0),-38,1,dict(chip=6)),(35,'s',11,7,3,(0,2),20,4,dict(tone=.7)),(47,'s',15,18,18,(9,0),27,1,dict(slant=-.25,tone=.15)),(58,'s',13,8,5,(0,1),-14,3,dict(tone=.6)),(70,'m',18,12,7,(4,1),20,3,{})]
    out=[]
    for up,rows in (('U',U),('L',L)):
        for i,(x,k,w,c,e,(dx,dy),turn,back,more) in enumerate(rows): Z=(Slab if k=='s' else Molar)(w,c,e,**more); n=c+e; out.append(Z.row(up,x,back,[(dx*.45,dy*.5,n*.55),(dx,dy,n)],turn,seed=11+i+(50 if up=='L' else 0)))
    order=sorted(range(len(out)),key=lambda i:-out[i].R); return [out[i] for i in order],.00075
def QUILLS():
    """2 FRAYED COMB: no teeth in the usual sense; the upper jaw hangs full of thin dark horn bristles, clotted, bent and snapped, worn pale at the ends; a few stand up from below"""
    r=np.random.default_rng(5); out=[]
    for up,tufts in (('U',((-46,14,20,-.10),(-33,20,42,.10),(-18,12,22,.25),(-5,20,34,-.15),(9,22,62,.12),(23,14,28,-.2),(37,18,38,.1),(52,20,54,-.18),(68,14,30,.05),(80,16,46,-.25),(92,8,20,-.1))),('L',((-24,12,17,.2),(-6,16,24,-.1),(8,18,34,-.15),(24,9,14,.1),(42,18,30,.25),(58,12,20,.05),(74,12,22,-.2)))):
        for j,(x0,n,ln,lean) in enumerate(tufts):
            for i in range(n):
                u=r.normal(0,1); b=abs(r.normal(0,4.))+(5 if i%4==0 else 0); l=ln*np.exp(-.45*u*u)*r.uniform(.35,1.12)+4; w=r.uniform(2.3,3.6)*(1+.011*l); f=lean+.09*u+r.normal(0,.05); g=r.normal(.10,.08); s2=r.normal(0,.10); out.append(Quill(w,flat=r.uniform(.55,.95),snap=int(r.random()<.25),tone=float(r.random()<.15)*.5).row(up,x0+u*4.6,b,[(f*l*.30,g*l*.35,l*.50),((f*.8+s2)*l,(g+r.normal(.08,.08))*l,l*r.uniform(.9,1.))],r.uniform(0,90),seed=200+len(out)))
    return out,.00058
def RIDGE():
    """3 BROKEN RIDGE: the teeth have grown together into one blade of bare bone along each jaw; the blade is worn slanting, cracked through, and has lost whole pieces"""
    e=lambda *q:list(zip(np.linspace(-1,1,len(q)),q)); K=4.6
    U=[(-39,31,31,2,dict(edge=e(.50,.56,.70,.72,.74,.92,.96,.95),ribs=5)),(-7,34,41,0,dict(edge=e(.90,.92,.93,1.,.98,.96,.70,.68,.66),ribs=5)),(24,28,30,0,dict(edge=e(.72,.70,.40,.34,.36,.40,.82,.86),ribs=4,tone=.15)),(56,37,43,0,dict(edge=e(.74,.76,.78,.97,1.,.98,.96,.62,.60),ribs=6)),(87,25,28,2,dict(edge=e(.92,.96,.94,.60,.56,.52),ribs=4))]
    L=[(-17,31,27,1,dict(edge=e(.56,.60,.90,.94,.96,.92,.64),ribs=4)),(12,28,34,0,dict(edge=e(.96,1.,.98,.72,.70,.44,.40),ribs=4)),(38,18,14,1,dict(edge=e(.7,.9,.8,.5),ribs=2,tone=.3)),(64,36,33,0,dict(edge=e(.50,.54,.92,.96,.98,.95,.70,.66),ribs=5))]
    out=[]
    for up,rows in (('U',U),('L',L)):
        for i,(x,w,l,back,m) in enumerate(rows): m=dict(m); ed=m.pop('edge'); s=(-1)**i; out.append(Plate(w,ed,foot=10.,thin=2.8,bend=K*(1 if up=='U' else .5)*.9,**m).row(up,x,back,[(s*.02*l,.02*l,l*.5),(s*.05*l,.05*l,l)],s*3,seed=31+i+(40 if up=='L' else 0)))
    return out,.00075
M_=np.load('head_base.npz')['M']; IM=np.linalg.inv(M_[:3]); back=lambda P:(np.atleast_2d(P)-M_[3])@IM          # from the finished head back to the block the mouth is worked in
RIM=np.array(((100,168),(152,112),(212,90),(288,84),(322,108),(328,160),(322,240),(308,316),(276,356),(230,368),(188,334),(158,288),(118,215)),float); RIM=np.c_[.037+(RIM[:,0]-213)*.000632,1.93-(RIM[:,1]-213)*.000632]; PIT=np.array((.052,1.921))
def inside(P,R):
    c=np.zeros(len(P),bool)
    for (x0,y0),(x1,y1) in zip(R,np.roll(R,-1,0)): m=(y0>P[:,1])!=(y1>P[:,1]); c^=m&(P[:,0]<(x1-x0)*(P[:,1]-y0)/(y1-y0+1e-12)+x0)
    return c
def THROAT():
    """4 LINED: no teeth on the jaws; horny points stand all over the lining of the mouth, short at the lips, long round the throat, every one leaning inwards"""
    r=np.random.default_rng(9); out=[]; pts=[]; cand=np.c_[r.uniform(-.045,.120,5200),r.uniform(1.828,2.016,5200)]; cand=cand[inside(cand,RIM)]; d0=back((PIT[0],-.40,PIT[1]))[0]; way=back((0,1.,0))[0]-back((0,0,0))[0]
    for x,z in cand:
        p=cast(back((x,-.66,z))[0],way,.36)
        if p is None: continue
        w3=np.r_[p,1]@M_; q=np.array((x,z))-PIT; d=np.hypot(q[0]/.95,q[1]/1.12); near=np.exp(-((d-.030)/.022)**2); far=step(d,.045,.085); gap=.0092+.0026*(1-far)*(1-near)+.0008*near
        if d<.010 or (len(pts) and np.min(np.linalg.norm(np.array(pts)-p,axis=1))<gap) or r.random()<.10: continue
        if G.noise(np.array([[x,z,.3]]),.035,2)[0]>.62: continue          # bald places
        nn=normal(p)[0]; ln=(14.+12*near-3.*far)*r.uniform(.55,1.30)/1000; w=(6.8+1.6*near-.4*far)*r.uniform(.8,1.12); to=back((PIT[0]*.8+x*.2,w3[1]+.05,PIT[1]*.8+z*.2))[0]-p; inn=unit(to); a=unit(nn+inn*.25+r.normal(0,.12,3)); b=unit(nn*.35+inn+r.normal(0,.12,3)); pts.append(p); out.append(Hook(w,blunt=r.uniform(.16,.34),flat=r.uniform(.7,1.),tone=float(r.random()<.2)*.6).lay(p,[a*ln*.5,a*ln*.5+b*ln*.55],(1,.01,.02),r.uniform(0,90),nn,seed=300+len(out)))
    return out,.00070
ALL=dict(HUMAN=HUMAN,QUILLS=QUILLS,RIDGE=RIDGE,THROAT=THROAT)

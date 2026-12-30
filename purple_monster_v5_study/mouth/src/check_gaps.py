"""small deep spots in the mouth: is the edge of each a tooth, new gum or approved surface?   python check_gaps.py MOUTH.npz BASELINE.npz   (needs embreex)"""
import sys,math,numpy as np
from scipy import ndimage as nd
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
n=sys.argv[1]; z=np.load(n); b=np.load(sys.argv[2]); v,f=z['v'].astype(np.float32),z['f']; g=z['grid']; tooth=z['tooth']>=0 if 'tooth' in z.files else None
key=lambda a:np.ascontiguousarray(a.astype(np.float64)).view('V24').ravel()
kept=np.isin(key(z['v']),key(b['v'])); kind=np.where(kept,2,1)
if tooth is not None: kind[tooth]=0
print(n,'tooth',(kind==0).sum(),'new gum',(kind==1).sum(),'approved',(kind==2).sum())
k=(v[:,2]>1.70)&(v[:,1]<-.05); F=f[k[f].any(1)]; s=R.EmbreeScene(); TriangleMesh(s,v[F]); fk=np.where((kind[F]==0).any(1),0,np.where((kind[F]==1).any(1),1,2))
res=700; size=.42; px=size/res; T=np.array((.02,-.45,1.97)); yy,xx=np.mgrid[-5:6,-5:6]; disc=(xx**2+yy**2)<=5.5**2; tot=np.zeros(3,int); left=[]
for az in range(-90,91,15):
    for el in (-40,-20,0,20,40):
        a,e=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); x=np.array([math.cos(a),math.sin(a),0]); y=np.cross(d,x); q=((np.arange(res)+.5)/res-.5)*size; X,Y=np.meshgrid(q,q); o=T+d*2+X.reshape(-1,1)*x+Y.reshape(-1,1)*y
        r=s.run(o.astype(np.float32),np.tile(-d,(len(o),1)).astype(np.float32),query='INTERSECT',output=True); t=np.where(r['primID']>=0,r['tfar'],3.).reshape(res,res); p=r['primID'].reshape(res,res); op=nd.grey_opening(t,footprint=disc); l,m_=nd.label(t-op>.012)
        for i,sl in enumerate(nd.find_objects(l)):
            m=l[sl]==i+1; A=m.sum()*px*px*1e6
            if A<1.5: continue
            sub=(slice(max(sl[0].start-3,0),sl[0].stop+3),slice(max(sl[1].start-3,0),sl[1].stop+3)); rim=nd.binary_dilation(l[sub]==i+1,iterations=2)&(l[sub]!=i+1); tr=t[sub][rim]; tm=np.median(t[sl][m])
            if (tr<tm-.008).mean()<.93: continue
            j=p[sub][rim]; j=j[j>=0]; w=np.bincount(fk[j],minlength=3)/len(j)
            if w[0]>0: tot[0]+=1; continue             # a tooth stands at its edge: a space beside or between teeth
            if w[1]==0: tot[2]+=1; continue            # approved surface only
            tot[1]+=1; q2=p[sl][m]; q2=q2[q2>=0]; left.append([*g[F[j]].mean((0,1)).round(3),round(A,1),round(tm-np.median(tr),3),az,el,round(w[1],2),*(np.bincount(fk[q2],minlength=3)/max(len(q2),1)).round(2)])
print('  spots with a tooth at the edge',tot[0],' approved surface only',tot[2],' partly or wholly new gum, no tooth',tot[1])
for r in sorted(left,key=lambda r:-r[7]*r[3])[:12]: print('   ',*r)

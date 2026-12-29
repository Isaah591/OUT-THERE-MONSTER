"""what a viewer sees of the face, old against new: how far has the visible outer surface moved"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import numpy as np, sys
from embreex import rtcore_scene as R; from embreex.mesh_construction import TriangleMesh
q=np.load(REPO+'/purple_monster_v5/model/work/q_dread.npz'); z=np.load(sys.argv[1]); qv,qf=q['v'],q['f']; m=(qv[:,2]>1.86)&(qv[:,1]<.0); qf=qf[m[qf].all(1)]; f=z['f']; v=z['v'].astype(np.float32); m=(v[:,2]>1.86)&(v[:,1]<.0); f=f[m[f].all(1)]
inner=((q['maw']>.05)|(q['hole']>.0005))&~(q['teeth']<.0006); tooth=q['teeth']<.0006
A,B=R.EmbreeScene(),R.EmbreeScene(); TriangleMesh(A,qv[qf]); TriangleMesh(B,v[f]); out=[]; img=[]
for az in (-75,-40,0,40,75):
    for el in (-15,10):
        a,e=np.radians((az,el)); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); x=np.array([np.cos(a),np.sin(a),0]); y=np.cross(d,x); g=(np.arange(420)+.5)/420-.5; X,Y=np.meshgrid(g*.52,-g*.52); o=(np.array((.02,-.30,2.12))+d*3+X.reshape(-1,1)*x+Y.reshape(-1,1)*y).astype(np.float32); D=np.tile(-d,(len(o),1)).astype(np.float32); r=A.run(o,D,query='INTERSECT',output=True); s=B.run(o,D,query='INTERSECT',output=True)
        h=r['primID']>=0; c=qf[np.maximum(r['primID'],0)]; w=np.stack([1-r['u']-r['v'],r['u'],r['v']],1); inn=(inner[c]*w).sum(1)>.02; tt=(tooth[c]*w).sum(1)>.5; h2=s['primID']>=0; dd=np.where(h&h2,(r['tfar']-s['tfar'])*1000,np.where(h!=h2,99,0)); k=h&~inn; out.append((dd[k],tt[k])); outline=(h!=h2).sum(); im=np.zeros((420*420,3),np.uint8); im[h&inn]=(60,60,60); im[k]=np.stack([np.clip(np.abs(dd[k])*60,0,255),np.clip(200-np.abs(dd[k])*60,0,200),np.where(tt[k],160,40)],1); img.append(im.reshape(420,420,3)); print(az,el,'outer pixels',k.sum(),'moved >.1/.5/2 mm',[(np.abs(dd[k])>t).mean().round(4) for t in (.1,.5,2)],'teeth >.5 mm',(np.abs(dd[k][tt[k]])>.5).mean().round(3),'outline pixels changed',outline)
a=np.concatenate([o[0] for o in out]); t=np.concatenate([o[1] for o in out]); print('all: exactly the same (<.05 mm)',(np.abs(a)<.05).mean().round(4),' teeth',(np.abs(a[t])<.05).mean().round(4))
from PIL import Image; Image.fromarray(np.concatenate([np.concatenate(img[0::2],1),np.concatenate(img[1::2],1)])).save('depth.png')

"""share of the visible surface whose back faces the viewer (Roblox leaves those out: a hole), per zone"""
import sys,math,numpy as np
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
def scan(v,f,centre,size,dirs,res=700):
    v=v.astype(np.float32); s=R.EmbreeScene(); TriangleMesh(s,v[f]); t=v[f]; N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); out=[]; pts=[]
    for az,el in dirs:
        a,e=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); x=np.array([math.cos(a),math.sin(a),0]); y=np.cross(d,x)
        g=(np.arange(res)+.5)/res-.5; X,Y=np.meshgrid(g*size,g*size); o=np.array(centre)+d*5+X.reshape(-1,1)*x+Y.reshape(-1,1)*y; D=np.tile(-d,(len(o),1)); r=s.run(o.astype(np.float32),D.astype(np.float32),query='INTERSECT',output=True); p=r['primID']; h=p>=0; b=np.zeros(len(p),bool); b[h]=(N[p[h]]@d)<0; out.append((h.sum(),b.sum())); pts.append(o[b]-d*r['tfar'][b][:,None])
    o=np.array(out); mm2=(size/res*1000)**2; return o[:,1]*mm2,o[:,1]/o[:,0],np.concatenate(pts)
if __name__=='__main__':
    z=np.load(sys.argv[1]); v,f=z['v'],z['f']
    for n,c,s,dd in (('mouth',(.02,-.60,1.88),.30,[(a,e) for a in (-60,-30,0,30,60) for e in (-35,-10,15)]),('eyes',(.02,-.60,2.09),.30,[(a,e) for a in (-60,-30,0,30,60) for e in (-20,5,30)]),('whole body',(0,0,1.2),2.6,[(a,e) for a in range(0,360,30) for e in (-15,10,35)])):
        q,sh,pt=scan(v,f,c,s,dd); print(f'{n:11s} surface seen from behind: on average {q.mean():7.0f} mm2 a view, worst {q.max():7.0f} mm2 = {sh.max():.2%} of what is seen')

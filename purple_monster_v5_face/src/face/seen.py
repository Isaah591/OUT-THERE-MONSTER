import math,numpy as np
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
def dirs(n):
    k=np.arange(n)+.5; z=1-2*k/n; p=np.pi*(1+5**.5)*k; q=np.c_[np.sqrt(1-z*z)*np.cos(p),np.sqrt(1-z*z)*np.sin(p),z]; return q[q[:,2]>-.75]
def back(v,f,D,step=.0022,box=None):
    """triangles that show their back to a viewer outside, and the area seen that way per view (mm2)"""
    v=v.astype(np.float32); t=v[f]; s=R.EmbreeScene(); TriangleMesh(s,t); N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); lo,hi=(v.min(0),v.max(0)) if box is None else map(np.array,box); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2; hit=np.zeros(len(f),bool); ar=[]
    for d in D:
        x=np.cross(d,(0,0,1.)); x/=np.linalg.norm(x); y=np.cross(d,x); g=np.arange(-r,r,step); X,Y=np.meshgrid(g,g); o=c+d*(r+3)+X.reshape(-1,1)*x+Y.reshape(-1,1)*y
        pr=s.run(o.astype(np.float32),np.tile(-d,(len(o),1)).astype(np.float32)); h=pr>=0; q=pr[h]; b=(N[q]@d)<0; hit[q[b]]=1; ar.append(b.sum()*(step*1000)**2)
    return hit,np.array(ar)

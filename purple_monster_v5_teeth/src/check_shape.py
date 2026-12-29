"""outline of the head and of the whole creature, baseline against new teeth"""
import math,sys,numpy as np
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
S=[]
for p in sys.argv[1:3]: z=np.load(p); s=R.EmbreeScene(); TriangleMesh(s,z['v'][z['f']].astype(np.float32)); S.append(s)
res=1000
for nm,c,size in (('whole creature',(0,0,1.25),2.6),('head',(0,-.35,2.05),.62)):
    r=[]
    for az in range(0,360,30):
        a=math.radians(az); d=np.array([math.sin(a),-math.cos(a),0]); x=np.array([math.cos(a),math.sin(a),0]); q=((np.arange(res)+.5)/res-.5)*size; X,Y=np.meshgrid(q,q); o=np.array(c)+d*5+X.reshape(-1,1)*x+Y.reshape(-1,1)*np.array((0,0,1.)); H=[s.run(o.astype(np.float32),np.tile(-d,(len(o),1)).astype(np.float32),query='INTERSECT')>=0 for s in S]; r.append((az,100*(H[0]!=H[1]).sum()/H[0].sum()))
    print(nm,'outline changed, per cent by viewing angle',[(a,round(float(b),3)) for a,b in r])

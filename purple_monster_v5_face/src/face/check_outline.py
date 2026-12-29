"""outline of the whole creature, approved against corrected"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import math,sys,numpy as np
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
A=REPO+'/purple_monster_v5/model/work/s_x_arms.npz'; S=[]
for p in (A,sys.argv[1]): z=np.load(p); s=R.EmbreeScene(); TriangleMesh(s,z['v'][z['f']].astype(np.float32)); S.append(s); print(p.split('/')[-1],'size m',np.ptp(z['v'],0).round(4),'lowest',z['v'][:,2].min().round(4))
res=1300; size=2.6
for az in range(0,360,30):
    a=math.radians(az); d=np.array([math.sin(a),-math.cos(a),0]); x=np.array([math.cos(a),math.sin(a),0]); q=((np.arange(res)+.5)/res-.5)*size; X,Y=np.meshgrid(q,q); o=np.array((0,0,1.25))+d*5+X.reshape(-1,1)*x+Y.reshape(-1,1)*np.array((0,0,1.)); H=[s.run(o.astype(np.float32),np.tile(-d,(len(o),1)).astype(np.float32),query='INTERSECT')>=0 for s in S]; print(az,'outline area m2 %.4f %.4f'%tuple(h.sum()*(size/res)**2 for h in H),'share changed %.3f%%'%(100*(H[0]!=H[1]).sum()/H[0].sum()))

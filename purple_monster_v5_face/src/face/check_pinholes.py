"""small deep spots in the visible face: pinholes and tunnels.  pin.py MESH.npz"""
import sys,math,numpy as np
from scipy import ndimage as nd
from embreex import rtcore_scene as R
from embreex.mesh_construction import TriangleMesh
z=np.load(sys.argv[1]); v,f=z['v'].astype(np.float32),z['f']; g=z['grid'] if 'grid' in z.files else v; k=(v[:,2]>1.70)&(v[:,1]<-.05); s=R.EmbreeScene(); TriangleMesh(s,v[f[k[f].any(1)]]); F=f[k[f].any(1)]
res=700; size=.42; px=size/res; T=np.array((.02,-.45,1.97)); yy,xx=np.mgrid[-5:6,-5:6]; disc=(xx**2+yy**2)<=5.5**2; H=[]
for az in range(-90,91,15):
    for el in (-40,-20,0,20,40):
        a,e=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); x=np.array([math.cos(a),math.sin(a),0]); y=np.cross(d,x); q=((np.arange(res)+.5)/res-.5)*size; X,Y=np.meshgrid(q,q); o=T+d*2+X.reshape(-1,1)*x+Y.reshape(-1,1)*y
        r=s.run(o.astype(np.float32),np.tile(-d,(len(o),1)).astype(np.float32),query='INTERSECT',output=True); t=np.where(r['primID']>=0,r['tfar'],3.).reshape(res,res); p=r['primID'].reshape(res,res); op=nd.grey_opening(t,footprint=disc); l,n=nd.label(t-op>.012)
        for i,sl in enumerate(nd.find_objects(l)):
            m=l[sl]==i+1; A=m.sum()*px*px*1e6
            if A<1.5: continue
            ring=nd.binary_dilation(l==i+1,iterations=2)[max(sl[0].start-3,0):sl[0].stop+3,max(sl[1].start-3,0):sl[1].stop+3]; sub=(slice(max(sl[0].start-3,0),sl[0].stop+3),slice(max(sl[1].start-3,0),sl[1].stop+3)); rim=ring&(l[sub]!=i+1); tr=t[sub][rim]; tm=np.median(t[sl][m])
            if (tr<tm-.008).mean()<.93: continue          # open to one side: a gap, not a hole
            j=p[sub][rim]; j=j[j>=0]; c=g[F[j]].mean((0,1)); H.append((*c,A,tm-np.median(tr),az,el))
H=np.array(H).reshape(-1,7); lab=np.full(len(H),-1); n=0
for i in range(len(H)):
    if lab[i]<0: lab[(np.linalg.norm(H[:,:3]-H[i,:3],axis=1)<.012)&(lab<0)]=n; n+=1
rows=sorted(([ (lab==c).sum(),*H[lab==c][:,:3].mean(0).round(4),H[lab==c][:,3].max().round(1),H[lab==c][:,4].max().round(3),*H[lab==c][H[lab==c][:,3].argmax(),5:]] for c in range(n)),key=lambda r:-r[0]*r[4])
print(len(rows),'spots; views, grid place, largest mm2, depth m, best seen from'); [print(*r) for r in rows[:28]]

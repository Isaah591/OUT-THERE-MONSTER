"""ASTRA R08, refinement: does any wound break through the wall it is cut into?    python a_wounds.py -> analysis/wounds.json"""
import json, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.dirname(HERE)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; O = []
import numpy as np, pickle, a_rods as A
from embreex import rtcore_scene as S; from embreex.mesh_construction import TriangleMesh
I=pickle.load(open('work/info.pkl','rb'))
for name in ('body','head'):
    z=np.load(f'work/skin_{name}.npz'); B,Q,N0,H,wd,who=z['base'],z['Q'],z['N'],z['H'],z['wound'],z['who']; import r_lib as R; N=R.normals(B,Q); sc=S.EmbreeScene(); TriangleMesh(sc,A.tris(B,Q).astype(np.float32)); m=np.flatnonzero(wd>.004); h=sc.run((B[m]-N[m]*.002).astype(np.float32),(-N[m]).astype(np.float32),query='DISTANCE')+.002
    W=[w for w in I['wounds'] if (w['part'] in I['headparts'])==(name=='head')]+I['new_'+name]
    for i in np.unique(who[m]):
        k=who[m]==i; t=np.percentile(h[k],3); bad=(-H[m][k]>h[k]-.004).sum()
        O.append(dict(where=name, wound=int(i), thinnest_mm=round(float(t)*1000), deepest_mm=round(float(-H[m][k].min())*1000), points=int(k.sum()), breaking_through=int(bad)))
        if bad or t<.05: print(name,i,W[i].get('part'),'c',np.round(W[i]['c'],2),'thinnest',round(float(t),3),'deepest',round(float(-H[m][k].min()),3),'through',int(bad),'of',int(k.sum()))
json.dump(O, open('analysis/wounds.json', 'w'), indent=1); print(len(O), 'wounds, points breaking through', sum(o['breaking_through'] for o in O))

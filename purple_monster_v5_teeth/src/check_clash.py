"""does any tooth run into flesh or into another tooth, does any root show"""
import sys; sys.dont_write_bytecode=True
import numpy as np, scipy.spatial, teeth as T; from scipy import ndimage
s=np.load('shells.npz'); N=np.load('newbox.npz'); F,LO=N['F'].astype(float),N['lo']; al=T.all_teeth(); g=ndimage.map_coordinates(F,((s['v']-LO)/T.H).T,order=1); z=np.load('s_x_teeth.npz'); m=z['tooth']>=0; pv=z['v'][m]; print('mouth centre posed',pv.mean(0).round(3),pv.min(0).round(3),pv.max(0).round(3))
nm=lambda a:('U' if al[a][1]<0 else 'L')+str(al[a][0]['x'])
for a in range(len(al)):
    k=s['tooth']==a; mm=s['s'][k]*al[a][0]['len']; free=mm>4; deep=mm<-3; w=g[k]; near=[]
    for b in range(len(al)):
        if b!=a: d=scipy.spatial.cKDTree(pv[(s['tooth']==b)&(s['s']>0.05)]).query(pv[k][mm>1.5])[0].min()*1000; near.append((d,nm(b)))
    print(f'{nm(a):5s} crown inside flesh {(w[free]<-.0005).mean():5.1%} up to {mm[(w<-.0005)].max():5.1f} mm; root showing {(w[deep]>-.0003).mean():5.1%}; nearest tooth {min(near)[0]:4.1f} mm {min(near)[1]}')

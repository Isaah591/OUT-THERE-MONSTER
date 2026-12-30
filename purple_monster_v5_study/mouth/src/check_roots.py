"""is every new tooth rooted in the flesh, and is anything floating?     python check_roots.py SET ...   (in the work folder, after forms.py)"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.abspath(os.path.join(HERE,'..','..','..','purple_monster_v5_teeth_grotesque','src'))); sys.dont_write_bytecode=True
import numpy as np, grow as G, scipy.sparse as sp; from scipy import ndimage; from scipy.sparse.csgraph import connected_components as cc
for n in sys.argv[1:]:
    s=np.load(f'shells_{n}.npz'); N=np.load(f'box_{n}.npz'); v,f,to,t=s['v'],s['f'],s['tooth'],s['t']; g=ndimage.map_coordinates(N['F'].astype(float),((v-N['lo'])/G.H).T,order=1,mode='nearest'); K=to.max()+1
    lab=cc(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),)*2),directed=False)[1]; m=lab.max()+1; deep=np.array([-ndimage.minimum(g,lab,np.arange(m))])[0]*1000; share=ndimage.mean(g<0,lab,np.arange(m)); out=ndimage.maximum(g,lab,np.arange(m))*1000; size=np.bincount(lab)
    fl=np.flatnonzero(share==0); print(f'{n}: {K} teeth in {m} pieces; root depth in the flesh mm: least {deep.min():.1f}, middle {np.median(deep):.1f}; pieces that touch no flesh: {len(fl)} (points {size[fl].tolist()[:8]}); rooted less than 2 mm deep: {(deep<2).sum()}; stand out of the flesh by {np.quantile(out,.05):.0f} to {out.max():.0f} mm')

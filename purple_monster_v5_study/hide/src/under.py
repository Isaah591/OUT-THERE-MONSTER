"""the form under the waxy layer: the corrected sculpt filled with volume, its tears and grooves closed, its lumps taken out, and the mass that costs put back.
    python under.py        in the work folder; writes under.npz (F: signed distance, metres, inside negative; lo, h)"""
import os,sys,time; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..')); sys.path[:0]=[HERE,REPO+'/purple_monster_v5/src']; sys.dont_write_bytecode=True
import numpy as np, scipy.spatial; from scipy import ndimage as nd
import pm5_horror_base as Z
H=.004
def sdf(I): return ((nd.distance_transform_edt(~I)-nd.distance_transform_edt(I))*H).astype(np.float32)
if __name__=='__main__':
    t0=time.time(); o=np.load(REPO+'/purple_monster_v5_face/model/work/s_x_face.npz'); v,f=o['v'].astype(float),o['f']; lo,hi=v.min(0)-.05,v.max(0)+.05; C=Z.Clay(lo,hi,H); I=C.inside(Z.Flesh(v,f)); print('volume, litres',round(I.sum()*H**3*1000,1),I.shape,round(time.time()-t0),'s',flush=True)
    r=.013; out=nd.distance_transform_edt(~I)*H; full=nd.distance_transform_edt(out<=r)*H>r; full|=I; x=np.stack(np.meshgrid(*[C.lo[i]+H*np.arange(I.shape[i]) for i in (0,2)],indexing='ij'),-1); box=(np.abs(np.abs(x[...,0]+.02)-.27)<.13)&(x[...,1]>1.88)&(x[...,1]<2.16); wide=nd.distance_transform_edt(out<=.034)*H>.034; full|=wide&box[:,None,:]; del wide; full=nd.binary_fill_holes(full); print('closed',round(full.sum()*H**3*1000,1),round(time.time()-t0),'s',flush=True)
    D=sdf(full); near=np.abs(D)<.03
    s=float(sys.argv[1]) if len(sys.argv)>1 else .013; G=nd.gaussian_filter(D,s/H)          # lumps and lips out
    for it in range(2):          # what the smoothing took from round limbs comes back, over a wide area
        e=np.where(near,np.clip(D-G,-.012,.012),0).astype(np.float32); w=nd.gaussian_filter(near.astype(np.float32),.035/H); G=G+nd.gaussian_filter(e,.035/H)/np.maximum(w,.02)
    np.savez('under.npz',F=G.astype(np.float32),lo=C.lo,h=H,raw=np.packbits(I),full=np.packbits(full),dim=I.shape); print('smooth',round((G<0).sum()*H**3*1000,1),round(time.time()-t0),'s')

"""head box of the original volume, and the map from there to the approved pose"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import numpy as np
W=REPO+'/purple_monster_v5/model/work/'
O=np.array([-.884,-.784,-.02]); H=.0035
LO=np.array([170,20,480]); HI=np.array([360,330,720])          # grid box round the head
def load():
    q=np.load(W+'q_dread.npz'); s=np.load(W+'s_x_arms.npz'); return q,s
if __name__=='__main__':
    q,s=load(); a,b,f=q['v'].astype(float),s['v'].astype(float),q['f']; F=np.load(W+'q_dread_field.npy',mmap_mode='r'); o=q['origin'].astype(float); print(o,float(q['voxel']))
    face=(a[:,1]<-.30)&(a[:,2]>1.86)&(np.abs(a[:,0]-.02)<.2)&(q['part']==5); X=np.c_[a[face],np.ones(face.sum())]; M=np.linalg.lstsq(X,b[face],rcond=None)[0]
    for _ in range(20): e=np.linalg.norm(X@M-b[face],axis=1); g=e<=max(np.quantile(e,.5),1e-6); M=np.linalg.lstsq(X[g],b[face][g],rcond=None)[0]
    e=np.linalg.norm(np.c_[a,np.ones(len(a))]@M-b,axis=1)*1000; print(M.round(4)); 
    for y0,y1 in ((-.5,-.35),(-.35,-.3),(-.3,-.25),(-.25,-.2),(-.2,-.15),(-.15,-.1),(-.1,0)):
        k=(a[:,1]>y0)&(a[:,1]<y1)&(a[:,2]>1.86)&(np.abs(a[:,0]-.02)<.17)&(q['part']==5); print(y0,k.sum(),'off by mm',np.percentile(e[k],[50,90,99,100]).round(2))
    np.savez('head_base.npz',M=M,o=o); lo,hi=[-.18,-.46,1.82],[.24,.02,2.5]; i0=np.round((np.array(lo)-o)/H).astype(int); i1=np.minimum(np.round((np.array(hi)-o)/H).astype(int),F.shape); print(i0,i1); np.savez('box.npz',F=np.asarray(F[i0[0]:i1[0],i0[1]:i1[1],i0[2]:i1[2]],np.float32),lo=o+i0*H,i0=i0,i1=i1,o=o)

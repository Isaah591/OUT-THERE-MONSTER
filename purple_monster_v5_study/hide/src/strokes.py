"""the anatomy that was drawn into the approved body (pm5_refine.py), on its own: for every point of the original how far muscle, bone and furrow lines raise or lower it, and the lines themselves as they lie on the body.
    python strokes.py       writes strokes.npz in the work folder"""
import os,sys; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True
import numpy as np, scipy.spatial, pm5_refine_base as R, pm5_refine as Q
rec=[]; name=['']; old=R.Body.line
def line(s,view,pts,parts,wide):
    q=pts if view is None else s.land(view,pts,parts); q=np.array(q,float); rec.append((name[0],q)); return old(s,None,q,parts,wide)
R.Body.line=line
for n in ('mass','bone','rift','edge'):
    def w(f,n): return lambda s,*a,**k:(name.__setitem__(0,n),f(s,*a,**k))[1]
    setattr(R.Body,n,w(getattr(R.Body,n),n))
s=Q.refine(); a=s.a*3.2; a=a-s.wide(a,.10); a=.046*np.tanh(a/.046); lap=s.around()
for _ in range(14): a=.5*(a+lap@a)
P=np.concatenate([q[:,:4] for _,q in rec]); L=np.concatenate([np.full(len(q),i) for i,(_,q) in enumerate(rec)]); K=np.array([('mass','bone','rift','edge').index(n) for n,_ in rec])
np.savez('strokes.npz',a=(a*s.free).astype(np.float32),cleft=s.cleft.astype(np.float32),P=P.astype(np.float32),line=L,kind=K); print(len(rec),'lines',np.quantile(a*1000,[0,.05,.5,.95,1]).round(1))

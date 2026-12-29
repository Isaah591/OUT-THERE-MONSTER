"""the corrected mouth without its teeth: face.py's own lining, run on the head's volume as it was before the teeth were added; away from the old teeth the corrected volume stays"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..')); FACE=REPO+'/purple_monster_v5_face/src/face'
import sys,numpy as np; FD=FACE+'/'
s=open(FD+'face.py').read().split("if __name__=='__main__':")[0].replace("HERE=os.path.dirname(os.path.abspath(__file__))","HERE=%r"%FD.rstrip('/'))
exec(s); b=np.load('bare.npz'); sl=tuple(slice(i,j) for i,j in zip(b['lo'],b['hi'])); old=np.load('base_box.npz'); T0=np.full(SH,.2); T0[sl]=b['t'].min(0)          # distance to the old teeth, negative inside
F0=F0.copy(); new=b['b']; F0[sl]=np.where(np.abs(b['a']-b['b'])<1e-7,F0[sl],new)
_td=teeth; teeth=lambda: np.full(len(P),.2)
F,sk,dep,m,tg=build(); B_=old['F'].astype(float); st=lambda x,p,q:(lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1)); w=1-st(T0,.0075,.0125); G=B_+(F-B_)*w; G=np.where(w<=0,B_,G); ch=np.abs(G-B_)>1e-6; print('cells changed',ch.sum(),'box',(P.reshape(*SH,3)[ch].min(0)).round(3),(P.reshape(*SH,3)[ch].max(0)).round(3)); print('air to flesh',((B_>0)&(G<0)).sum(),'flesh to air',((B_<0)&(G>0)).sum())
np.savez('gum.npz',F=G.astype(np.float32),lo=LO,s=old['s'],dep=old['dep'],m=old['m'],tg=old['tg'],T0=T0.astype(np.float32))

"""which raw point of the volume's surface became which point of the baseline: whole.py run again unchanged, its numbering written down"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..')); FACE=REPO+'/purple_monster_v5_face/src/face'
import sys,os; HERE_=FACE; S=open(HERE_+'/whole.py').read().replace("HERE=os.path.dirname(os.path.abspath(__file__))","HERE=%r"%HERE_).replace("np.savez('whole.npz',v=V,f=T.astype(np.int32),src=src)","fin=V,T,src")
S=S.replace("np.load('newbox.npz')","np.load('base_box.npz')"); exec(S); w=np.load(REPO+'/purple_monster_v5_face/model/work/s_x_face.npz'); print('identical to the baseline:',np.array_equal(w['grid'],fin[0].astype(np.float32)),np.array_equal(w['f'],fin[1]),np.array_equal(w['src'],fin[2]))
r=np.full(len(raw),-1); ok=new>=0; r[ok]=m[new[ok]]; ok=r>=0; np.savez('rawmap.npz',raw=raw[ok],idx=r[ok]); print('raw points with a number',ok.sum())

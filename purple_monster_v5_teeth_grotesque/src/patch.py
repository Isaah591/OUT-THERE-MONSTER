"""each variation as a small difference to the corrected baseline:   python patch.py save VARIATION SCULPT.npz | restore VARIATION OUT.npz"""
import os,sys,lzma,json,io,hashlib; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..'))
import numpy as np
BASE=REPO+'/purple_monster_v5_face/model/work/s_x_face.npz'; FILE=os.path.join(HERE,'..','model',f'teeth_{sys.argv[2]}.npz.xz'); V=('v','c','r','micro','eye','k','zone','grid'); ORDER=V+('f','n','src','tooth')
content=lambda d: hashlib.sha256(b''.join(np.ascontiguousarray(d[k]).tobytes() for k in ORDER)).hexdigest()
def normals(v,f):
    sys.path.insert(0,REPO+'/purple_monster_v5/src'); sys.dont_write_bytecode=True; import pm5_build as B; return B.normals(v,f)
if sys.argv[1]=='save':
    o,z=np.load(BASE),dict(np.load(sys.argv[3])); s=z['src']; k=s>=0; m=k.sum(); assert k[:m].all(); d={'gone':np.setdiff1d(np.arange(len(o['v'])),s[:m]).astype(np.int32)}
    for q in V: same=(z[q][:m]==o[q][s[:m]]); same=same.reshape(m,-1).all(1); d[q+'_new']=z[q][m:]; d[q+'_at']=np.flatnonzero(~same).astype(np.int32); d[q+'_to']=z[q][:m][~same]
    re=np.full(len(o['v']),-1,np.int64); re[s[:m]]=np.arange(m); of=re[o['f']]; h=lambda f:np.sort(f.astype(np.int64),1)@np.array([1<<42,1<<21,1],np.int64); alive=(of>=0).all(1); keep=alive.copy(); hn=h(z['f']); keep[alive]=np.isin(h(of[alive]),hn); nk=keep.sum(); assert np.array_equal(of[keep],z['f'][:nk]); d['f_out']=np.flatnonzero(alive&~keep).astype(np.int32); d['f_new']=z['f'][nk:]; d['tooth_new']=z['tooth'][m:]; n=z['n'][:m]; same=(n==o['n'][s[:m]]).all(1); d['n_at']=np.flatnonzero(~same).astype(np.int32); d['n_to']=n[~same]; d['n_new']=z['n'][m:]
    b=io.BytesIO(); np.savez(b,**d); open(FILE,'wb').write(lzma.compress(b.getvalue(),preset=6)); json.dump({'baseline':'purple_monster_v5_face/model/work/s_x_face.npz','points':int(len(z['v'])),'triangles':int(len(z['f'])),'content':content(z)},open(FILE.replace('.npz.xz','.json'),'w'),indent=1); print('saved',round(os.path.getsize(FILE)/1e6,1),'MB')
else:
    o=np.load(BASE); d=np.load(io.BytesIO(lzma.decompress(open(FILE,'rb').read()))); s=np.setdiff1d(np.arange(len(o['v'])),d['gone']); m=len(s); r={}
    for q in V+('n',): a=o[q][s].copy(); a[d[q+'_at']]=d[q+'_to']; r[q]=np.concatenate([a,d[q+'_new']])
    re=np.full(len(o['v']),-1,np.int64); re[s]=np.arange(m); of=re[o['f']]; keep=(of>=0).all(1); keep[d['f_out']]=0; r['f']=np.concatenate([of[keep].astype(np.int32),d['f_new']]); r['src']=np.concatenate([s,np.full(len(r['v'])-m,-1)]); r['tooth']=np.concatenate([np.full(m,-1),d['tooth_new']]).astype(np.int16)
    j=json.load(open(FILE.replace('.npz.xz','.json'))); print('content as saved:',content(r)==j['content']); np.savez(sys.argv[3],**r)

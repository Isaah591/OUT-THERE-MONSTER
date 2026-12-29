import sys,numpy as np
d=np.load(sys.argv[1]); v,f=d['v'],d['f']; m=(v[:,2]>1.5)&(v[:,1]<.12)&(abs(v[:,0])<.36); g=f[m[f].all(1)]; u=np.unique(g); n=np.full(len(v),-1); n[u]=np.arange(len(u)); np.savez(sys.argv[2],f=n[g].astype(np.int32),idx=u,**{q:d[q][u] for q in ('v','n','c','r','micro','eye')})

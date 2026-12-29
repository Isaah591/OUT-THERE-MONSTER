import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
s=open(HERE+'/pose.py').read(); k=s.index("new=~has;"); exec(s[:k])
import seen; from scipy.spatial import cKDTree
new=~has; d=solve(d,new); b=base+d; D=seen.dirs(64); N=B.normals(a,f); KT=cKDTree(a); u0=b-a; w=np.zeros(n); bent=b.copy(); q_=np.load(W+'q_dread.npz'); hd=np.zeros(n); hd[has]=q_['part'][src[has]]==5; st=lambda x,p,q:np.clip((x-p)/(q-p),0,1); lock=hd*has*np.maximum(st(-a[:,1],.20,.26)*st(a[:,2],1.88,1.90),st(-a[:,1],.10,.18)*st(a[:,2],2.05,2.09)); R1,R2,SG=[float(q) for q in sys.argv[1].split(',')]
def blurmat(i):
    """mean over the neighbours that hang together with a point through flesh, not across a gap"""
    e,j=KT.query(a[i],k=140,distance_upper_bound=.026,workers=4); r=np.repeat(np.arange(len(i)),140); j=j.ravel(); e=e.ravel(); g=j<n; r,j,e=r[g],j[g],e[g]; q=a[j]-a[i[r]]; front=(q*N[i[r]]).sum(1); ok=(front<.0022)|(((N[i[r]]*N[j]).sum(1)>.35)&(front<.007)); r,j,e=r[ok],j[ok],e[ok]; W_=np.exp(-.5*(e/SG)**2); M_=sp.coo_matrix((W_,(r,j)),(len(i),n)).tocsr(); return sp.diags(1/np.asarray(M_.sum(1)).ravel())@M_
for it in range(6):
    h,ar=seen.back(bent,f,D,.0030); print('round',it,'inside-out triangles that show',h.sum(),'mm2 a view',ar.mean().round(),'worst',ar.max().round(),'points in play',(w>0).sum(),round(time.time()-t),'s',flush=True)
    if h.sum()<40 or it==5 or time.time()-t>88: break
    c=np.unique(f[h]); e=cKDTree(a[c]).query(a,distance_upper_bound=R2+.005*it,workers=4)[0]; r1,r2=R1+.003*it,R2+.005*it; x=np.clip((r2-e)/(r2-r1),0,1); w=np.maximum(w,x*x*(3-2*x))*(1-lock); i=np.flatnonzero(w>0); BM=blurmat(i); u=u0.copy()
    for _ in range(5+3*it): u[i]=u0[i]*(1-w[i])[:,None]+w[i][:,None]*(BM@u)
    bent=a+u
mv=np.linalg.norm(bent-b,axis=1)*1000; g=mv>.05; print('points moved more than .05 mm',g.sum(),f'= {g.mean():.2%}','how far mm',np.percentile(mv[g],[50,90,99,100]).round(2)); np.savez('posed_%s.npz'%sys.argv[2]+'',v=bent,b0=b,free=g,new=new,w=w); print(round(time.time()-t))

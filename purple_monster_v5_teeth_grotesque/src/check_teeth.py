"""is every tooth rooted in flesh, does any cut through another one, how long are they:   python check_teeth.py VARIATION ...   (in the work folder, after grow.py and join.py)"""
import sys; sys.dont_write_bytecode=True
import numpy as np, scipy.spatial as S; from scipy import ndimage; import grow as G, sets
for n in sys.argv[1:]:
    s=np.load(f'shells_{n}.npz'); N=np.load(f'box_{n}.npz'); al=sets.ALL[n](); g=ndimage.map_coordinates(N['F'].astype(float),((s['v']-N['lo'])/G.H).T,order=1); v,f,to,t=s['v'],s['f'],s['tooth'],s['t']; nn=G.B.normals(v,f); K=to.max()+1; vis=[]; bad=[]; cut=[]
    grp=[]; [grp.append([q]) if q.grp is None or not any(q.grp==h[0].grp for h in grp) else next(h for h in grp if h[0].grp==q.grp).append(q) for q in al]
    for a in range(K):
        k=to==a; q=grp[a]; name='+'.join(('U' if p.up<0 else 'L')+str(p.x) for p in q); out=k&(g>.0005); inside=(k&(g<-.002)).sum()
        if inside<60 or g[k].min()>-.004: bad.append((name,int(inside),round(float(g[k].min()*1000),1)))
        for p in q: d=np.full(len(v),9.); d[k]=p(v[k]); m=out&(d<.0012); tt=p.frame(v[m])[2] if m.any() else np.zeros(1); vis.append((round(float((tt.max()-max(tt.min(),0))*1000)),('U' if p.up<0 else 'L')+str(p.x),p.R*2000))
        for b in range(K):
            if b==a: continue
            kb=to==b; lo,hi=v[kb].min(0),v[kb].max(0); m=k&((v>lo)&(v<hi)).all(1)
            if not m.any(): continue
            dd,j=S.cKDTree(v[kb]).query(v[m]); dep=((v[m]-v[kb][j])*nn[kb][j]).sum(1)*1000; w=(dep<-.25)&(dd<.004)
            if w.any(): cut.append((name,b,int(w.sum()),round(float(dep[w].min()),2)))
    vis.sort(); print(f'{n}: {len(al)} teeth; showing {vis[0][0]} to {vis[-1][0]} mm, longest five',[x[:2] for x in vis[-5:]],'shorter than 20 mm:',sum(x[0]<20 for x in vis),'; thickness',f'{min(x[2] for x in vis):.0f} to {max(x[2] for x in vis):.0f} mm'); print('   not rooted:',bad or 'none','; cutting into another tooth by more than .25 mm:',cut or 'none')

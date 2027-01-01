"""Groups the sewn panels of a bag into the parts they belong to. Used by bag.py for "parts" and "ids" in a bag's config."""
import numpy as np
def groups(V,F,P,own):
    """number of the part of every panel in P, biggest part = 0"""
    _,at=np.unique(np.round(V,5),axis=0,return_inverse=True); at=at.ravel(); far=at.max()+1; par=list(range(len(P)))
    def root(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    first={}
    for n,p in enumerate(P):
        for v in np.unique(at[F[p["f"]][:,:,0]])+(far if p.get("extra") else 0): m=first.setdefault(v,n); par[root(m)]=root(n)
    c={}
    for n,p in enumerate(P): c.setdefault(tuple(np.round(p["box"],3)),[]).append(n)                   # twins on the same spot
    for g in c.values():
        for n in g[1:]: par[root(n)]=root(g[0])
    r=np.array([root(n) for n in range(len(P))]); size={}; late={r[n] for n,p in enumerate(P) if p.get("extra")}                      # parts only the worn model has come last, so that the other numbers stay
    for n,p in enumerate(P): size[r[n]]=size.get(r[n],0)+p["B"]*p["k"]**2
    order={q:i for i,q in enumerate(sorted(size,key=lambda q:(q in late,-size[q])))}; return np.array([order[q] for q in r])

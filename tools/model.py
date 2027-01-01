"""Read an exported OBJ and find its sewn panels (UV islands) with their real scale.   model.py <obj> <texture px> [min px]   lists them"""
import numpy as np,sys
def load(path,group=None):
    """group: only the faces of the n-th material (0, 1, ...), for models with more than one."""
    V=[];T=[];F=[]; n=-2                                # the first "g" line names the model, the next ones its materials
    for l in open(path):
        p=l.split()
        if l.startswith("g "): n+=1
        if l.startswith("f ") and group is not None and n!=group: continue
        if l.startswith("v "): V.append([float(x) for x in p[1:4]])
        elif l.startswith("vt "): T.append([float(x) for x in p[1:3]])
        elif l.startswith("f "):
            q=[[int(y)-1 for y in x.split("/")[:2]] for x in p[1:]]; F+=[[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]
    return np.array(V),np.array(T),np.array(F)
def islands(T,F):
    """List of face-index arrays, one per UV island (faces that share UV corners)."""
    _,lab=np.unique(np.round(T,5),axis=0,return_inverse=True); lab=lab.ravel(); par=list(range(lab.max()+1))
    def root(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for a,b,c in lab[F[:,:,1]]:
        a=root(a); b=root(b); par[b]=a; par[root(c)]=a
    g={}
    for n,f in enumerate(F): g.setdefault(root(lab[f[0][1]]),[]).append(n)
    return [np.array(x) for x in g.values()]
def measure(V,T,F,g):
    """uv box (x0,y0,x1,y1, y down), metres per uv unit, and the jacobian: world direction of +u and of +v(down), averaged over the island by area."""
    v=V[F[g][:,:,0]]; u=T[F[g][:,:,1]].copy(); u[...,1]=1-u[...,1]
    e1,e2=v[:,1]-v[:,0],v[:,2]-v[:,0]; d1,d2=u[:,1]-u[:,0],u[:,2]-u[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]
    A=np.linalg.norm(np.cross(e1,e2),axis=1).sum(); B=np.abs(det).sum(); s=np.sign(det)[:,None]
    du=((e1*d2[:,1:2]-e2*d1[:,1:2])*s).sum(0); dv=((e2*d1[:,0:1]-e1*d2[:,0:1])*s).sum(0)
    return np.r_[u.min((0,1)),u.max((0,1))],(A/max(B,1e-12))**.5,du/(np.linalg.norm(du)+1e-12),dv/(np.linalg.norm(dv)+1e-12),B
if __name__=="__main__":
    V,T,F=load(sys.argv[1]); N=int(sys.argv[2]); mn=float(sys.argv[3]) if len(sys.argv)>3 else 60
    print("size m",np.ptp(V,axis=0).round(3))
    r=[]
    for g in islands(T,F): b,k,du,dv,B=measure(V,T,F,g); r.append((B,b,k,du,dv))
    for B,b,k,du,dv in sorted(r,key=lambda x:-x[0]):
        if max(b[2]-b[0],b[3]-b[1])*N>=mn: print("box",(b*N).round().astype(int).tolist(),"cm %.0f x %.0f"%((b[2]-b[0])*k*100,(b[3]-b[1])*k*100),"px/m %.0f"%(N/k),"+u",du.round(1).tolist(),"+v",dv.round(1).tolist())

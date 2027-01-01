"""Mystery Ranch Terraframe (olive drab). Coordinates as if each texture were 1024 px, numbers from parts.py terraframe."""
import sys,numpy as np
def _nofold(M,key,tries=40,enough=15):
    """Big panels that hang together can run over the edge of a pattern sheet, where the tool mirrors the print. For this bag several places in the sheet are tried and the one with the least mirrored cloth (cm2) is taken. Same seed, same result."""
    T=getattr(M,"Tex",None)
    if T is None or key in getattr(T,"nofold",()): return
    T.nofold=getattr(T,"nofold",())+(key,); old=T.cuts
    def cuts(s,PXM,size,tile,seed,low):
        if tile or s.key!=key: return old(s,PXM,size,tile,seed,low)
        y,x=np.nonzero(s.m[::8,::8,0]>.5); o=s.own[::8,::8][y,x]; u,v=(x*8+4)/s.N,(y*8+4)/s.N; at={n:np.nonzero(o==n)[0] for n in np.unique(o)}; best=None
        for k in range(tries):
            A=old(s,PXM,size,tile,seed+k*131,low); bad=0
            for i,p in enumerate(s.P):
                j=at.get(p.get("of",i)+1)
                if j is None: continue
                a=A[i+1]; c=np.unique(np.floor((a[0]*u[j]+a[1]*v[j]+a[2])/size[0])*100+np.floor((a[3]*u[j]+a[4]*v[j]+a[5])/size[1]),return_counts=True)[1]; bad+=(c.sum()-c.max())*(8/s.N*p["k"]*100)**2
            if best is None or bad<best[0]: best=(bad,A,s.warp)
            if bad<enough: break
        s.warp=best[2]; s.fold=best[0]; print(key,"mirrored cloth cm2",round(float(best[0])),"try",k); return best[1]
    T.cuts=cuts
[_nofold(sys.modules.get(n),"terraframe") for n in("__main__","piece")]
import sys
def _last(M):
    """Four loose triangles of the mesh (51, 52, 146, 147) lie across half the texture. They only get the places nobody else uses, or they would cut holes into straps, mesh and antlers."""
    if M is None or not hasattr(M,"panels") or hasattr(M.panels,"loose"): return
    f=M.panels
    def panels(u,C,name):
        o=f(u,C,name)
        if name=="item_equipment_backpack_mr_terraframe_d" and len(o[0])>147: [o[0][i].update(extra=True) for i in(51,52,146,147)]
        return o
    panels.loose=True; M.panels=panels
[_last(sys.modules.get(n)) for n in("__main__","piece")]
k=1024/1900                                                                                                    # measured on the map picture (1900 px)
C=dict(angle=25,
 untouched=[],
 textures={
  'item_equipment_backpack_mr_terraframe_d':dict(fabric_width=99,soft=True,
   ids=dict(fabric=[0,1,3,5,6,7,13,20,21,27,30,146,147,52],
    pad=[4,39,53,8,10,11,12,14,15,16,17,18,24,31,32,35,36,38,55],                                                       # mesh, belt, shoulder straps, gray frame
    web=[2,19,29,26,33,40,42,43,44,45,46,47,48,49,50,56,57,58,59,61,62,67,68,72,73,76,78,81,82,83,85,86,87,88,89,90,91,92,93,94,95,96,98,99,100,101,102,104,105,108,111,112,115,120,123,125,127,132,133,134,135,136,139,145,164,166,169,170,171,176,177,178,183,185,193,202,274,275,276,277],
    keep=[9,22,25,28,34,37,41,51,63,74,77,110,23]),
   by_color=[("web",(103,106,77)),("web",(60,60,42)),("web",(70,58,44)),("hard",(75,76,77)),("hard",(42,42,43))],
   draw=[("web",[(1040*k,1733*k,1342*k,1824*k),(1378*k,1729*k,1696*k,1816*k)],[4]),("web",[(40*k,[(878*k,1236*k),(900*k,1430*k),(928*k,1700*k)])],[6])]),
 })

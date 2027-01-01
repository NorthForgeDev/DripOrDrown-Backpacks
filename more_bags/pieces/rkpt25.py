"""Tehinkom RK-PT-25 (EMR original, webbing plain tan). Coordinates as if each texture were 1024 px, numbers from parts.py rkpt25."""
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
[_nofold(sys.modules.get(n),"rkpt25") for n in("__main__","piece")]
EMR=[(84,78,56),(52,55,42),(52,42,30),(24,24,20)]
k=1024/1900                                                                                                    # measured on the map picture
C=dict(angle=25,
 untouched=[],
 textures={
  'backpack_tehinkom_patrol_d':dict(fabric_width=99,soft=True,old_camo=dict(colors=EMR,on=("fabric","pad")),
   by_panel=[("web",(62,54,44)),("web",(38,33,26)),("web",(18,15,11)),("hard",(44,44,44)),("hard",(28,28,27)),("keep",(80,67,30)),("keep",(28,36,48)),("keep",(52,44,48)),("keep",(74,75,73))],
   ids=dict(fabric=[0,2,3,4,5,6,7,10,11,12,13,15,16,18,20,21,22,23,24,25,26,27,31,38,46,87,92,100,207,19],pad=[14],
    web=[28,29,30,33,34,35,39,40,41,43,44,47,48,49,50,51,52,53,55,57,59,61,62,64,65,66,67,70,72,73,76,77,78,79,80,81,86,88,90,91,93,94,95,97,98,99,101,102,103,104,105,106,108,109,110,112,113,119,123,125,127,128,135,137,138,142,143,147,149,150,152,153,158,159,161,163,165,166,169,170,171,175,182,183,187],
    keep=[68,202,209,259,272,300,310,315,1,8,9,17,32,36,37,42,45,54,56,58,60,63,69,71,74,75,82,83,89,107,114,117,129,130,148,162,164,168,184,189,198,199,211,238,245,287],
    hard=[115,118,124,144,145,155,160,172,179,188,190,217,218,222]),
   draw=[
    ("web",[(18,785,283,810),(18,831,278,856),(65,880,229,901),(35,924,252,948)],[0]),
    ("web",[(352,841,447,863),(321,879,482,904),(318,924,486,947),(317,965,486,989)],[3]),
    ("web",[(751,588,776,778),(797,588,821,778)],[10]),("web",[(560,774,792,793),(553,774,572,890)],[2]),("web",[(577,969,604,1024),(748,969,775,1024)],[5]),("web",[(854,862,881,886)],[27]),
    ("web",[[(650*k,1030*k),(950*k,1030*k),(1060*k,1020*k),(1325*k,1005*k),(1325*k,1056*k),(1060*k,1072*k),(950*k,1076*k),(650*k,1070*k)]],[15]),
    ("web",[(1305*k,330*k,1432*k,360*k),(1305*k,400*k,1432*k,430*k),(1305*k,467*k,1432*k,502*k)],[4])]),
 })

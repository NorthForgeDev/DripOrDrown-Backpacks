"""Mystery Ranch NICE COMM 3 BVS (coyote). Coordinates as if each texture were 1024 px, numbers from parts.py nicecomm."""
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
[_nofold(sys.modules.get(n),"nicecomm") for n in("__main__","piece")]
def _d(S,k=1024/1900):
    """shapes measured on the map picture (1900 px)"""
    o=[]
    for s in S:
        if len(s)==4 and not hasattr(s[0],"__len__"): o.append(tuple(v*k for v in s))
        elif len(s)==2 and not hasattr(s[0],"__len__"): o.append((s[0]*k,(s[1][0]*k,s[1][1]*k)) if not hasattr(s[1][0],"__len__") else (s[0]*k,[(x*k,y*k) for x,y in s[1]]))
        else: o.append([(x*k,y*k) for x,y in s])
    return o
PATCH=_d([(58,(290,1313)),(38,1346,97,1562),[(168,1670),(372,1648),(378,1698),(398,1706),(398,1778),(234,1766),(238,1712),(178,1722)]])+[[(53.5,909),(78,924),(79,965),(77,968),(32,968),(30.5,965),(31,923)]]
ZIP=_d([(570,320,604,1326),(0,600,44,1180),(1060,1241,1645,1278),(1502,112,1540,830)])
C=dict(angle=25,
 untouched=[],
 textures={
  'Backpack_Mystery_Ranch_boss3_d':dict(fabric_width=99,soft=True,
   ids=dict(fabric=[0,1,4,6,8,9,12,13,16,17,19,24,25,26,52,64],plain=[3,7,15],pad=[2,5,10,11,14,18,20],
    hard=[22,28,38,42,60,63,66,69,78,94,96,99,110,112,113,115,117,121,122,123,131,134,138,142,143,144,147,148,189,196,197],
    keep=[135,166,211,213,219,227,21,23,30,32,39,44,45,53,56,57,58,59,61,62,67,68,74,92,100,104,105,125,126,127,129,130,139,140,141,145,146,149,150,154,156,160,162,163,164,175,176,177,178,179,180,186,188,190,198,199,203,212,216,218]),
   draw=[
    ("web",_d([(98,1300,424,1347),(98,1390,424,1438),(98,1480,424,1528),(98,1573,424,1620)]),[0]),("keep",PATCH,[0]),
    ("web",_d([(762,570,968,606),(842,518,890,575),(47,[(856,740),(866,860),(878,960),(876,1040),(862,1130),(860,1300),(858,1560)])]),[4]),("hard",_d([(803,1116,894,1168)]),[4]),
    ("keep",ZIP[:1],[1]),("web",_d([(662,1300,706,1899)]),[1]),
    ("keep",ZIP[1:2],[8]),("web",_d([(49,668,196,716),(49,760,196,805),(49,848,196,893),(49,937,196,982)]),[8]),
    ("keep",ZIP[2:3],[9]),("web",_d([(1265,1088,1308,1235),(1352,1088,1397,1235),(1440,1088,1484,1235),(1530,1088,1573,1235)]),[9]),
    ("keep",ZIP[3:],[13]),
    ("web",_d([(1242,795,1290,1040),(1340,795,1392,1040)]),[16]),("web",_d([(218,612,446,660),(218,706,446,752)]),[19]),
    ("web",_d([(865,1700,990,1784)]),[6])],
   gray=dict(at=PATCH+ZIP,light=1.)),
 })

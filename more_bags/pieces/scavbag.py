"""Scav backpack. Coordinates as if each texture were 1024 px, numbers from parts.py scavbag."""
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
[_nofold(sys.modules.get(n),"scavbag") for n in("__main__","piece")]
def _m(S,fx,fy):
    """shapes measured on a crop: brought to the right scale"""
    o=[]
    for s in S:
        if len(s)==4 and not hasattr(s[0],"__len__"): o.append((fx(s[0]),fy(s[1]),fx(s[2]),fy(s[3])))
        elif len(s)==2 and not hasattr(s[0],"__len__"): o.append((s[0],[(fx(x),fy(y)) for x,y in s[1]]))
        else: o.append([(fx(x),fy(y)) for x,y in s])
    return o
F=lambda S:_m(S,lambda x:x*1.0107,lambda y:(y-426.7)*1.0107+431)                       # front
Z=lambda S:_m(S,lambda x:(x-320)*1.0103+323.4,lambda y:(y-53.3)*1.0103+53.9)            # side
B=lambda S:_m(S,lambda x:x*1.0105,lambda y:(y-314.7)*1.0107+318)                        # shoulder strap
C=dict(angle=25,
 untouched=[],
 textures={
  'baselard_backpack_d':dict(fabric_width=5,soft=True,
   ids=dict(fabric=[0,2,3,7,10],web=[6],pad=[11],
    keep=[83,129,148,185,187,92,111,115,73,1,4,5,8,9,12,13,14,15,16,17,18,19,20,21,36,59,61,63,64,68,71,72,75,79,81,97,110,114,116,121,122,125,126,128,165,166,180,181,182],
    hard=[37,38,45,46,47,50,65,70,78,80,86,89,93,94,95,96,98,100,48,127,138,161,169]),
   draw=[
    ("pad",[[(372,604),(393,571),(426,569),(450,598),(455,647),(447,717),(439,808),(447,862),(452,916),(377,900),(371,862),(367,700)],
      [(466,598),(488,569),(517,569),(539,598),(547,674),(550,808),(544,895),(469,919),(469,862),(479,798),(474,717),(462,647)]],[2]),
    # webbing on the front
    ("web",F([[(65,579),(263,569),(271,660),(65,660)],[(73,769),(260,757),(260,781),(74,793)],[(73,815),(266,803),(266,829),(75,838)],[(76,862),(266,850),(266,875),(81,884)]]),[0]),
    ("keep",F([(129,553,197,575)]),[0]),
    ("keep",F([(7,[(46,655),(41,590),(52,535),(81,511),(117,495)]),(7,[(179,489),(234,503),(261,527),(282,573),(291,644)]),(5,[(87,514),(136,533),(185,527),(228,505)]),
      (7,[(57,880),(52,807),(57,747),(76,715),(109,703),(179,694),(247,690),(266,709),(280,763),(288,829),(288,867)])]),[0]),
    # side
    ("keep",Z([(8,[(349,93),(391,87),(450,92),(537,92),(577,98),(630,118),(723,142),(816,162),(913,180)])]),[3]),
    ("web",Z([[(345,117),(379,107),(414,107),(415,149),(335,156)],[(480,112),(493,110),(586,124),(586,134),(602,138),(600,154),(582,160),(484,152)],[(617,121),(645,128),(627,224),(600,213)],[(645,128),(695,142),(673,230),(625,224)],
      [(720,146),(747,151),(726,245),(699,236)],[(771,159),(797,163),(777,262),(750,255)],[(819,170),(870,179),(857,273),(799,268)],[(871,179),(895,183),(879,277),(853,274)]]),[3]),
    # shoulder straps
    ("web",B([[(43,347),(72,350),(67,398),(39,395)],[(100,354),(134,360),(129,414),(95,408)],[(167,367),(205,368),(196,418),(160,416)],[(234,366),(271,364),(276,415),(240,418)],[(301,360),(332,356),(336,407),(305,411)],[(358,351),(385,346),(388,399),(361,403)],
      (73,367,96,392),(132,374,164,400),(202,379,237,402),(275,376,304,399),(335,369,358,393),[(387,361),(550,335),(550,383),(388,386)],(25,357,41,373)]),[10]),
    # the bag's straps round the mat
    ("web",[(560,559,700,585),(560,765,700,792)],[4]),("web",[(340,0,365,60),(546,0,570,60)],[8]),("web",[(880,544,990,574),(880,746,990,776)],[9]),
    ("web",[(78,197,98,235)],[38]),("web",[(148,157,174,193)],[46]),("web",[(723,976,747,1011)],[50]),("web",[(970,972,1003,1004)],[47])],
   gray=dict(at=F([(7,[(46,655),(41,590),(52,535),(81,511),(117,495)]),(7,[(179,489),(234,503),(261,527),(282,573),(291,644)]),
      (7,[(57,880),(52,807),(57,747),(76,715),(109,703),(179,694),(247,690),(266,709),(280,763),(288,829),(288,867)])])+Z([(8,[(349,93),(391,87),(450,92),(537,92),(577,98),(630,118),(723,142),(816,162),(913,180)])]),light=.8)),
 })

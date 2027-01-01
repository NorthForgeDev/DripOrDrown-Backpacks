"""The Camelbak Tri-Zip, painted by its own script (it was the first bag). The stencil is drawn by hand, the cuts are placed by hand."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
import bag,paths
S=paths.EXPORT+"trizip/"; N=2048
src=Image.open(S+"backpack_TriZip_d.png"); rgb=np.array(src.convert("RGB").resize((N,N),Image.LANCZOS)).astype(np.float32)/255
alpha=src.getchannel("A").resize((N,N),Image.LANCZOS)
# --- where every texel sits on the bag
V=[];T=[];F=[]
for l in open(S+"BP_CamelBak_Tri_Zip_Drop_lod0.obj"):
    p=l.split()
    if l.startswith("v "): V.append([float(x) for x in p[1:4]])
    elif l.startswith("vt "): T.append([float(x) for x in p[1:3]])
    elif l.startswith("f "): F.append([[int(y)-1 for y in x.split("/")[:2]] for x in p[1:4]])
V=np.array(V);T=np.array(T); print("size of the bag",np.ptp(V,axis=0).round(3))
pos=np.zeros((N,N,3),np.float32); hit=np.zeros((N,N),bool)
for f in F:
    v=V[[i[0] for i in f]]; uv=T[[i[1] for i in f]].copy(); uv[:,0]-=np.floor(uv[:,0].mean()); q=np.c_[uv[:,0]*N-.5,(1-uv[:,1])*N-.5]
    x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+2,N)
    if x1<=x0 or y1<=y0: continue
    X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); (ax,ay),(bx,by),(cx,cy)=q; d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
    if abs(d)<1e-9: continue
    a=((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/d; b=((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/d; c=1-a-b; m=(a>-.01)&(b>-.01)&(c>-.01)
    pos[y0:y1,x0:x1][m]=(a[...,None]*v[0]+b[...,None]*v[1]+c[...,None]*v[2])[m]; hit[y0:y1,x0:x1]|=m
real=hit.copy()
for _ in range(12):                                # carry on a little past the edges, so distance never shows a border
    for ax,s in((0,1),(0,-1),(1,1),(1,-1)):
        h=np.roll(hit,s,ax); n=h&~hit; pos[n]=np.roll(pos,s,ax)[n]; hit|=n
# --- stencil (coordinates in the original 1024 px texture)
def mask(polys=(),lines=(),blur=.8):
    im=Image.new("L",(N,N)); d=ImageDraw.Draw(im); k=N/1024
    for p in polys:
        if len(p)==4 and not hasattr(p[0],"__len__"): x0,y0,x1,y1=p; p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        d.polygon([(x*k,y*k) for x,y in p],fill=255)
    for w,p in lines: d.line([(x*k,y*k) for x,y in p],fill=255,width=int(w*k),joint="curve")
    return np.array(im.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)/255
web=mask([[(455,646),(601,657),(601,711),(455,705)],[(621,657),(769,640),(771,692),(621,711)],[(454,729),(601,739),(601,769),(454,761)],[(621,740),(772,724),(773,753),(621,769)],
 [(453,787),(601,795),(601,825),(453,818)],[(621,796),(773,779),(774,809),(621,825)],[(453,845),(601,851),(601,936),(456,929)],[(621,852),(774,837),(774,926),(621,936)],
 [(270,634),(437,629),(437,656),(272,660)],(290,717,400,747),(282,778,404,806),(281,834,405,863),(286,892,396,920),(780,630,982,657),(848,717,952,747),(842,777,960,806),(840,835,962,863),(845,892,955,920),
 [(0,282),(30,205),(50,246),(337,246),(337,283)],[(0,1024),(45,925),(76,970),(481,970),(481,1024)],(798,976,1020,1020),[(472,360),(560,342),(650,342),(726,366),(712,428),(650,384),(545,386),(496,428)],[(604,215),(640,170),(750,164),(808,195),(796,222),(745,198),(660,200),(622,236)],(568,440,650,484),(874,370,1022,488)],
 [(27,[(14,28),(55,58),(100,76),(190,92),(330,92),(470,97),(560,103),(590,104)])])
pad=mask([[(58,525),(236,525),(236,972),(12,972),(12,625),(58,622)],[(0,104),(18,107),(39,114),(80,144),(118,153),(191,156),(478,163),(494,235),(372,287),(332,245),(249,231),(159,222),(104,212),(62,198),(0,156)],(796,0,1020,348),[(226,515),(250,510),(268,640),(262,960),(226,960)],[(984,505),(1024,505),(1024,960),(992,965),(986,640)]],blur=2)
hard=mask([(724,0,808,168),(488,205,616,346),(626,208,802,334),(754,360,874,494),(430,256,486,314),(96,482,140,528)])
def blur(x,r): return np.array(Image.fromarray((np.clip(x,0,1)*255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
sm=np.stack([blur(rgb[...,i],3) for i in range(3)],-1); chroma=(sm[...,0]-sm[...,2])/(sm.sum(-1)+.02)
step=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
webInBuckle=hard*step(chroma,.05,.085)
rings=mask([(76,46,116,94),(176,68,222,114),(302,68,344,114),(402,620,432,668),(782,620,812,668)])*(1-step(chroma,.035,.06))
zips=mask(lines=[(17,[(462,532),(610,592),(754,526)]),(15,[(611,592),(612,1022)])])*(1-step(chroma,.035,.07)); zips=np.maximum(zips,mask(lines=[(15,[(250,518),(428,514)]),(15,[(798,512),(986,516)])]))
keep=np.clip(np.maximum.reduce([hard-webInBuckle,rings,zips]),0,1); web=np.clip(np.maximum(web,webInBuckle)*(1-keep),0,1); pad=np.clip(pad*(1-web)*(1-keep),0,1); fab=np.clip(1-web-pad-keep,0,1)
# --- shading: the original's folds, stitching and dirt, without its color
lum=rgb@np.array([.3,.59,.11],np.float32)
def shade(m,g=1.0): ref=np.percentile(lum[(m>.9)&real],62); return np.clip(lum/ref,0,2.2)**g
shF,shW,shP=shade(fab,.95),shade(web,.95),shade(pad,.95)
# --- M81: every sewn panel is cut from its own place in the pattern, at real-life size
def islands():
    par=list(range(len(T)))
    def root(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    key={}
    for n,t in enumerate(np.round(T,5)): par[root(n)]=root(key.setdefault(tuple(t),n))
    for f in F: a,b,c=(root(i[1]) for i in f); par[b]=a; par[root(c)]=a
    g={}
    for f in F: g.setdefault(root(f[0][1]),[]).append(f)
    return list(g.values())
# panel: (a point inside it in the 1024 px texture, where it is cut from the cloth in cm, turned a quarter)
PLACES=((610,700),(340,700),(880,700),(230,400),(300,60))                            # front, left side, right side, top, strap (points in the 1024 px texture)
cuts=lambda *w:[(pt,at,int(k==4)) for k,(pt,at) in enumerate(zip(PLACES,w))]
def cloth(PAT,PXM,CUT,rest,tile=False):
    """PAT: the cloth in color (0-1). PXM: its pixels per metre. CUT: see above, measured in cm. rest: where small parts are cut. tile: the picture is one seamless repeat of the print (otherwise it is mirrored at its edges)."""
    im=np.zeros((N,N,3),np.float32); im[:]=PAT[::7,::7].reshape(-1,3).mean(0)
    for g in islands():
        t=T[[i[1] for f in g for i in f]]
        if t[:,0].mean()<0: continue
        v3=V[np.array([[i[0] for i in f] for f in g])]; u3=T[np.array([[i[1] for i in f] for f in g])]
        A=np.linalg.norm(np.cross(v3[:,1]-v3[:,0],v3[:,2]-v3[:,0]),axis=1).sum(); e1,e2=u3[:,1]-u3[:,0],u3[:,2]-u3[:,0]; B=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()
        if B<2e-3: continue
        k=(A/B)**.5; x0,y0=t[:,0].min(),1-t[:,1].max(); x1,y1=t[:,0].max(),1-t[:,1].min(); c=[c for c in CUT if x0*1024<c[0][0]<x1*1024 and y0*1024<c[0][1]<y1*1024]
        cut,turn=(c[0][1],c[0][2]) if c else (rest,0); print("panel",[round(z*1024) for z in(x0,y0,x1,y1)],"%.0f x %.0f cm"%((x1-x0)*k*100,(y1-y0)*k*100),cut)
        a,b,c_,d=[int(np.clip(z*N+o,0,N)) for z,o in((x0,-8),(x1,8),(y0,-8),(y1,8))]
        X,Y=np.meshgrid((np.arange(a,b)+.5)/N-x0,(np.arange(c_,d)+.5)/N-y0); acc=0
        for ox in(-.33,0,.33):
            for oy in(-.33,0,.33):
                px,py=(X+ox/N)*k*PXM,(Y+oy/N)*k*PXM
                if turn: px,py=py,px
                px=(px+cut[0]*PXM/100).astype(int); py=(py+cut[1]*PXM/100).astype(int); H,W=PAT.shape[:2]
                m=lambda q,n:q%n if tile else np.where((q//n)%2,n-1-q%n,q%n)
                acc=acc+PAT[m(py,H),m(px,W)]/9
        im2=Image.new("L",(b-a+16,d-c_+16)); dr=ImageDraw.Draw(im2)
        for q in u3: dr.polygon([(z[0]*N-a+8,(1-z[1])*N-c_+8) for z in q],fill=255,outline=255)
        own=np.array(im2.filter(ImageFilter.MaxFilter(13)))[8:-8,8:-8]>0; im[c_:d,a:b][own]=acc[own]
    return im
def make(name,fabric,webbing,padding,hardware=(1,1,1),g=1.0):      # g below 1 lifts the dark folds, so a plain color reads better
    h=lambda c:c if not isinstance(c,str) else np.array([int(c[i:i+2],16) for i in(0,2,4)],np.float32)/255
    o=(fab*shF**g)[...,None]*h(fabric)+(web*shW**g)[...,None]*h(webbing)+(pad*shP**g)[...,None]*h(padding)+keep[...,None]*rgb*np.array(hardware,np.float32)
    im=Image.fromarray((np.clip(o,0,1)*255).astype("uint8")).convert("RGB"); im.putalpha(alpha); im.save(paths.texture("trizip",name)); print(name)
CUT=dict(woodland=(((26,8),(62,2),(0,20),(66,30),(40,4)),(20,30)),multicam_black=(((14,3),(0,28),(29,25),(4,45),(3,8)),(20,30)),emr=(((10,5),(38,30),(0,40),(30,75),(5,60)),(20,30)),
 flora=(((3,4),(37,22),(68,8),(30,58),(53,24)),(50,40)),atacs_fg=(((4,3),(40,8),(74,30),(38,55),(91,22)),(60,45)))      # front, left side, right side, top, strap; small parts (cm in the sheet)
def paint(key,colors):
    for c in colors:
        if c in bag.SOLID: f,w,p,k=bag.SOLID[c]; make(c,f,w,p,g=k); continue
        P,x,t=bag.sheet(c); w,p,k=bag.CAMO[c]; make(c,cloth(P,x,cuts(*CUT[c][0]),CUT[c][1],t),w,p,g=k)

"""Paints one backpack in other colors. Every sewn panel is cut from its own place in the cloth, at real-life size. What is cloth, webbing, padding or hardware on a bag is in bags/<key>.py."""
import sys,importlib.util,numpy as np
from PIL import Image,ImageDraw,ImageFilter
import model,paths,multicam,gray
R=paths.ROOT; N=2048; CLS=("fabric","web","pad","keep")
hexa=lambda c:np.array([int(c[i:i+2],16) for i in(0,2,4)],np.float32)/255
pic=lambda f:np.array(Image.open(R+f))
# --- solid colors: fabric, webbing, padding, g (below 1 lifts the dark folds)
SOLID=dict(black=("2b2b2c","272727","242425",1.),ranger_green=("4b4f41","464a3c","404437",.75),olive_drab=("42442c","3e4029","383a26",.75),
 coyote=("614f38","5a4933","51422e",.8),wolf_gray=("565755","51524f","4a4b49",.8))         # coyote, wolf gray: measure_solids.py, toned down like the approved greens
# --- camo: how to get the sheet (colors 0-1), px per metre, seamless repeat or not, webbing, padding, g
def sheet(name):
    if name=="woodland": return np.array([[106,95,74],[57,67,48],[67,55,42],[33,31,28]],np.float32)[pic("patterns/m81.png")]/255,772*4,True
    if name=="multicam_black": return np.clip((pic("patterns/multicam_black.png").astype(np.float32)-34)*1.45+37,6,255)/255,1300*3,False
    if name=="multicam_black_big": return np.clip((pic("patterns/multicam_black_big.png").astype(np.float32)+1.6-34)*1.45+37,6,255)/255,1300*3,False
    if name=="emr": return np.array([[97,97,72],[62,71,49],[67,54,43],[35,37,33]],np.float32)[pic("patterns/emr.png")]/255,222,False
    if name=="flora": return np.array([[104,101,70],[54,68,48],[80,65,46]],np.float32)[pic("patterns/flora.png")]/255,1227*3,False
    if name=="multicam": return multicam.fix(pic("patterns/multicam.png")[...,:3].astype(np.float32)*.9)/255,920*3,False
    if name=="atacs_fg": return np.clip(pic("patterns/atacs_fg.png").astype(np.float32)*.86,0,255)/255,933*3,False
CAMO=dict(woodland=("40442f","363929",1.),multicam_black=("252523","222221",.85),emr=("454c37","393f2f",.85),flora=("40472f","363b29",.85),multicam=("5a503a","4a4331",.85),atacs_fg=("4a4f3b","3e4232",.85))
# --- colored plastic (buckles, sliders, D-rings, toggles and their cords), a little darker than the webbing of the same color; only bags with "hard" in the config
HARD=dict(black="222223",multicam_black="212121",ranger_green="3d4135",olive_drab="353724",coyote="4b3d2b",wolf_gray="3f403f",woodland="373b28",emr="3b4230",flora="373d28",atacs_fg="3f4432",multicam="4c4331")
def bl(x,r):                                       # gaussian blur of a float image
    n=int(np.ceil(2.6*r)); k=np.exp(-np.arange(-n,n+1)**2/(2*r*r)); k=(k/k.sum()).astype(np.float32); x=x.astype(np.float32)
    for ax in(0,1):
        p=np.pad(x,[(n,n) if a==ax else (0,0) for a in(0,1)],mode="edge"); o=np.zeros_like(x)
        for i,w in enumerate(k): o+=w*(p[i:i+x.shape[0]] if ax==0 else p[:,i:i+x.shape[1]])
        x=o
    return x
def wbl(x,w,r):                                    # blur that only counts where w is set; coarse for big radii
    if r>=5:
        s=2 if r<12 else 4 if r<30 else 8; f=lambda q:np.array(Image.fromarray(q.astype(np.float32)).resize((N//s,N//s),Image.BOX)); a,b=bl(f(x*w),r/s),bl(f(w),r/s)
        return np.array(Image.fromarray(a/np.maximum(b,1e-3)).resize((N,N),Image.BICUBIC))
    return bl(x*w,r)/np.maximum(bl(w.astype(np.float32),r),1e-3)
class Bag:
    @staticmethod
    def config(key): sp=importlib.util.spec_from_file_location("cfg",R+f"bags/{key}.py"); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m.C
    def __init__(s,key,mat=0):
        s.key,s.C=key,s.config(key); D=paths.EXPORT+key+"/"
        s.M=s.C["materials"][mat]; s.tag="" if len(s.C["materials"])==1 else f"__{mat+1}"; s.spread=paths.BAGS[key].get("spread",[])
        o=Image.open(D+s.M["texture"]+".png").convert("RGBA"); s.alpha=o.getchannel("A").resize((N,N),Image.LANCZOS) if o.width!=N else o.getchannel("A")
        s.rgb=np.array(o.convert("RGB").resize((N,N),Image.LANCZOS)).astype(np.float32)/255; s.V,s.T,s.F=model.load(D+s.C["obj"]+".obj",s.M.get("group")); s.panels(); s.stencil(); s.shading()
    def panels(s):
        """owner: which panel each texel belongs to; near: the closest texel inside a panel (so that everything goes on past the edges)."""
        g=[]
        for f in model.islands(s.T,s.F):
            b,k,du,dv,B=model.measure(s.V,s.T,s.F,f); sh=np.floor((b[[0,1]]+b[[2,3]])/2); g.append(dict(f=f,box=b-np.r_[sh,sh],shift=sh,k=k,du=du,dv=dv,B=B))
        g.sort(key=lambda p:-p["B"]*p["k"]**2); s.P=g
        im=Image.new("I",(N,N),0); d=ImageDraw.Draw(im)
        for n,p in enumerate(g):
            u=s.T[s.F[p["f"]][:,:,1]].copy(); u[...,1]=1-u[...,1]; u=(u-p["shift"])*N-.5
            for t in u: d.polygon([tuple(q) for q in t],fill=n+1,outline=n+1)
        own=np.array(im); own=s.worn(own); s.real=own>0; s.unit=N/1024; Y,X=np.mgrid[:N,:N].astype(np.int32)
        for _ in range(14):
            for ax,v in((0,1),(0,-1),(1,1),(1,-1)):
                h=np.roll(own,v,ax); m=(h>0)&(own==0); own[m]=h[m]; Y[m]=np.roll(Y,v,ax)[m]; X[m]=np.roll(X,v,ax)[m]
        s.own,s.near=own,(Y,X)
        for p in g: w,h=(p["box"][2]-p["box"][0])*p["k"]*100,(p["box"][3]-p["box"][1])*p["k"]*100; p["cm"]=(w,h); p["width"]=min(p["B"]*p["k"]**2*5e3/max(w,h,1e-6),w,h)
    def worn(s,own):
        """Config worn=[obj, ...]: places of the texture that only the worn models use. Their panels are added behind the others (numbers of the others stay)."""
        for name in s.C.get("worn",()):
            V,T,F=model.load(paths.EXPORT+f"{s.key}/{name}.obj",s.M.get("group")); nv,nt,nf=len(s.V),len(s.T),len(s.F); add=[]
            for f in model.islands(T,F):
                b,k,du,dv,B=model.measure(V,T,F,f); sh=np.floor((b[[0,1]]+b[[2,3]])/2); u=T[F[f][:,:,1]].copy(); u[...,1]=1-u[...,1]; u=(u-sh)*N-.5; x0,y0=np.maximum(np.floor(u.min((0,1))).astype(int)-1,0); x1,y1=np.ceil(u.max((0,1))).astype(int)+2
                im=Image.new("L",(max(x1-x0,1),max(y1-y0,1))); d=ImageDraw.Draw(im)
                for t in u: d.polygon([(q[0]-x0,q[1]-y0) for q in t],fill=1,outline=1)
                part=own[y0:y1,x0:x1]; a=np.array(im)[:part.shape[0],:part.shape[1]]>0
                if a.sum()>60 and (part[a]>0).mean()<.5: add.append((B*k*k,dict(f=f+nf,box=b-np.r_[sh,sh],shift=sh,k=k,du=du,dv=dv,B=B,extra=True),(slice(y0,y0+part.shape[0]),slice(x0,x0+part.shape[1])),a))
            for _,p,w,a in sorted(add,key=lambda q:-q[0]):
                free=a&(own[w]==0)
                if free.sum()>60: s.P.append(p); own[w]=np.where(free,len(s.P),own[w])
            s.V=np.concatenate([s.V,V]); s.T=np.concatenate([s.T,T]); s.F=np.concatenate([s.F,np.stack([F[...,0]+nv,F[...,1]+nt],-1)])
        return own
    def draw(s,items,blur=.8):
        """items: box (x0,y0,x1,y1), polygon [(x,y),...] or line (width,[(x,y),...]); as if the texture were 1024 px."""
        im=Image.new("L",(N,N)); d=ImageDraw.Draw(im); k=N/1024
        for p in items:
            if len(p)==2 and not hasattr(p[0],"__len__"): d.line([(x*k,y*k) for x,y in p[1]],fill=255,width=max(1,int(p[0]*k)),joint="curve"); continue
            if not hasattr(p[0],"__len__"): x0,y0,x1,y1=p; p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            d.polygon([(x*k,y*k) for x,y in p],fill=255)
        return np.array(im.filter(ImageFilter.GaussianBlur(blur*k/2))).astype(np.float32)/255
    def stencil(s):
        M=s.M; base=np.array([0]+[0 if p["width"]>=M.get("fabric_width",5) else 1 for p in s.P],np.uint8)      # wide panels are cloth, narrow ones webbing ...
        if "parts" in M:                                                                                      # whole parts of the model by number, see parts.py
            import parts; G=parts.groups(s.V,s.F,s.P,s.own)
            for c in CLS:
                for g in M["parts"].get(c,()): base[1:][G==g]=CLS.index(c)
        for c in CLS:
            for n in M.get("ids",{}).get(c,()):                                                               # single panels by number, twins on the same spot too
                for i,p in enumerate(s.P): base[i+1]=CLS.index(c) if np.abs(p["box"]-s.P[n]["box"]).max()<1e-3 else base[i+1]
        for c in CLS:
            for x,y in M.get("panels",{}).get(c,()): base[s.own[int(y*2),int(x*2)]]=CLS.index(c)                    # ... unless the config names the panel by a point inside it
        b=base[s.own]; m=np.stack([(b==i)*1. for i in range(4)],-1).astype(np.float32)
        if "by_color" in M:                                                                                   # cloth, webbing and mesh of different color in the original: on the cloth panels every spot goes to the nearest color [(class,(r,g,b)),...], brightness does not count
            a=np.stack([bl(s.rgb[...,i],M.get("by_color_blur",2.)) for i in range(3)],-1); a/=a.sum(-1,keepdims=True)+.01; K=np.array([c for _,c in M["by_color"]],np.float32); K/=K.sum(1,keepdims=True); lab=np.stack([((a-k)**2).sum(-1) for k in K],-1).argmin(-1)
            cl=np.array([CLS.index(c) for c,_ in M["by_color"]])[lab]; w=np.stack([np.array(Image.fromarray(((cl==i)*255).astype("uint8")).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(.8))) for i in range(4)],-1).astype(np.float32)/255; w/=np.maximum(w.sum(-1,keepdims=True),.01); on=m[...,:1]*(s.own>0)[...,None]; m=m*(1-on)+w*on
        for c,items in M.get("draw",()):                                                                     # painted over that, in the order of the config
            if c.endswith("!"):                                                                                  # "keep!": only whole small panels that lie (mostly) under the shapes, never the cloth beside them
                w=s.draw(items); n=len(s.P)+1; a=np.bincount(s.own.ravel(),minlength=n); q=np.bincount(s.own.ravel(),weights=w.ravel(),minlength=n)/np.maximum(a,1); q[0]=0; w=(q>.6)[s.own].astype(np.float32)[...,None]
            else: w=s.draw(items)[...,None]
            m*=1-w; m[...,CLS.index(c.rstrip("!"))]+=w[...,0]
        if "logo" in M:                                                                                       # boxes with a white logo on a print: only what is bright and bluish stays, the cloth around it does not
            l=bl(s.rgb.mean(-1),.8); c=bl((s.rgb[...,2]-s.rgb[...,0])/(s.rgb.sum(-1)+.02),.8); w=(s.draw(M["logo"])*np.clip((l-.245)/.05,0,1)*np.clip((c+.012)/.015,0,1))[...,None]; m*=1-w; m[...,3]+=w[...,0]
        if "keep_neutral" in M:                                                                              # camo original: inside "keep" only gray, black and blue parts stay, green and tan scraps between them become webbing (or cloth, in the boxes "scraps_fabric")
            q=M["keep_neutral"]; a=np.stack([bl(s.rgb[...,i],q.get("blur",1.2)) for i in range(3)],-1); t=np.clip(((a[...,1]-a[...,2])/(a.sum(-1)+.02)-q.get("at",.022))/.02,0,1)*(1-s.draw(q.get("not_in",())) if q.get("not_in") else 1)
            t=np.where(a.sum(-1)<.12,t*.6,t); w=m[...,3]*t; m[...,3]-=w; f=s.draw(q["scraps_fabric"],2) if q.get("scraps_fabric") else 0*w; p=s.draw(q["scraps_pad"],2) if q.get("scraps_pad") else 0*w; m[...,0]+=w*f*(1-p); m[...,2]+=w*p; m[...,1]+=w*(1-f)*(1-p)
        s.m=m[s.near]; s.rgbn=s.rgb[s.near]
        if "hard" in M: s.hardware(M["hard"])
    def hardware(s,Q):
        """Which of the kept spots are colored plastic, and its light and shadow without its color. hard=dict(but=[numbers of panels], but_at=[shapes]: no plastic, stay as they are; gray=[shapes]: black or metal parts with colored scraps around them, only the colored spots count; prints=True: scraps of an old print inside)."""
        k=s.m[...,3]; q=np.ones((N,N),np.float32); c=np.stack([bl(s.rgb[...,i],.7) for i in range(3)],-1); L=s.rgb@np.array([.3,.59,.11],np.float32); ch=c/(c.sum(-1,keepdims=True)+.02)
        for n in Q.get("but",()): q[s.own==n+1]=0
        if Q.get("but_at"): q*=1-s.draw(Q["but_at"])
        if Q.get("gray"): w=s.draw(Q["gray"]); q*=1-w*(1-np.clip((np.maximum(ch[...,0],ch[...,1])-ch[...,2]-.05)/.05,0,1))
        s.hard=k*q[s.near]; ok=(k*q>.9)&s.real; f=ok&(L>np.percentile(L[ok],45)); r=np.median(L[f]); l=L/r; w=(ok*1.).astype(np.float32); lo=wbl(l,w,30)
        l=l/np.clip(lo,.35,1.6)**Q.get("even",.45)                                                            # buckles in the shade of the original and bright ones move towards each other
        if Q.get("prints"):                                                                                   # spots without the color of the plastic: print seen through the buckle, white and dark shapes flattened
            p=np.median(ch[f],0); t=np.clip((np.abs(ch-p).sum(-1)-.05)/.05,0,1); t=bl(t,.8); l=l*(1-t)+t*(.35+.35*np.clip(wbl(l,w,5),0,1.4))
        l=np.where(l>1.05,1.05+(l-1.05)*.45,l); s.hl=np.clip(l,.0,1.5)[s.near]
    def shading(s):
        """Folds, stitching and dirt of the original without its color. Median-bright cloth = 1."""
        lum=s.rgb@np.array([.3,.59,.11],np.float32); real=s.real; s.sh=[]; Q=s.M.get("shade",{})
        clean=s.uncamo((s.m[...,0]+s.m[...,2])*real) if "old_camo" in s.M else None
        for i,c in enumerate(CLS[:3]):
            q=dict(g=.95,even=0.,pct=62); q.update(Q.get(c,{})); w=s.m[...,i]; ok=(w>.9)&real; L=lum
            if not ok.any(): s.sh.append(lum[s.near]); continue
            if i!=1 and clean is not None: L=clean
            if i==1 and clean is not None and s.M["old_camo"].get("web"): L=s.uncamo(w*real)                      # webbing printed too
            if i==1 and "raw" in s.M:                                                                              # boxes of webbing without print on a printed bag (loop fields): their own brightness, brought to the level of the rest
                f=s.draw(s.M["raw"]); z=(f>.9)&ok; L=L*(1-f)+f*np.clip(lum/np.median(lum[z]),0,1.8)**.7*np.median(L[ok&(f<.1)])
            r=np.percentile(L[ok],q["pct"]); L=L/r
            if q["even"]: lo=wbl(L,(w>.5)*real,q.get("r",45)*1.); L=L/np.clip(lo,.15,3)**q["even"]; L=L/np.percentile(L[ok],q["pct"])         # panels that are lighter or darker than the rest move towards the middle
            s.sh.append((np.clip(L,0,q.get("top",2.2))**q["g"])[s.near])
    def uncamo(s,w):
        """The brightness of printed cloth without the print: light and color of every spot are told apart in turns (which of the old colors is it, how much light falls on it), then every spot is divided by its own color."""
        if s.M["old_camo"].get("soft"): import soft; s.lab=np.zeros((N,N),int); return soft.light(s,w,bl,wbl)       # prints with soft edges
        if s.M["old_camo"].get("edges"): import uncamo; return uncamo.by_edges(s,w,bl,wbl)                       # prints with big shapes
        O=s.M["old_camo"]; K=np.array(O["colors"],np.float32)/255; a=s.rgb; W=np.array([.3,.59,.11],np.float32); lum=a@W; k=K@W; ok=w>.5; I=wbl(lum,w,14)/k.mean()
        for n in range(7):
            f=a/np.maximum(I,.05)[...,None]; ch=f/np.maximum(f.sum(-1),.02)[...,None]; D=np.stack([((ch-c/c.sum())**2).sum(-1)*O.get("hue",260)+((f@W-l)**2)*O.get("light",18) for c,l in zip(K,k)],-1); lab=D.argmin(-1)
            smp=ok&(lum>.06); K=np.array([np.median(f[smp&(lab==i)][::7],0) if (smp&(lab==i)).sum()>999 else K[i] for i in range(len(K))]); k=K@W; I=wbl(lum/k[lab],w*(lum>.01),(14,10,8,7,6,6,6)[n])
        print("old colors",(K*255).round().tolist(),"share",np.bincount(lab[ok],minlength=len(K))/ok.sum()); s.lab=lab
        soft=np.exp(-D/.02); soft/=np.maximum(soft.sum(-1),1e-9)[...,None]; e=np.stack([bl(soft[...,i],.7) for i in range(len(K))],-1)@k; res=lum/np.maximum(e*I,.01)            # weave and stitches that are left
        fine=np.clip(res,.4,1.6); fine=np.array(Image.fromarray((fine*150).astype("uint8")).filter(ImageFilter.MedianFilter(3))).astype(np.float32)/150; return I*fine**O.get("fine",.35)*s.relief(O.get("relief",.5))
    def relief(s,k):
        """Small folds and stitching from the normal map (light from the top left of the texture)."""
        if not k or "normal" not in s.M: return 1.
        n=np.array(Image.open(paths.EXPORT+f"{s.key}/{s.M['normal']}.png").convert("RGBA").resize((N,N),Image.LANCZOS)).astype(np.float32)/127.5-1; x,y=n[...,3],n[...,1]; z=np.sqrt(np.clip(1-x*x-y*y,0,1)); return np.clip(1+k*((-.35*x+.6*y)+(z-1)*1.2),.45,1.5)
    def cloth_sheet(s,name): return "multicam_black_big" if name=="multicam_black" and name in s.spread else name
    def cloth(s,name):
        """Every panel cut from its own place. Up in the pattern is up on the worn bag (from the model), flat panels: up is towards the wearer."""
        PAT,PXM,tile=sheet(s.cloth_sheet(name)); H,W=PAT.shape[:2]; r=np.random.default_rng(sum(map(ord,s.key+name))+s.M.get("seed",0)); A=np.zeros((len(s.P)+1,6),np.float32); cuts={}
        for (x,y),v in s.M.get("cuts",{}).items(): cuts[s.own[int(y*2),int(x*2)]]=v
        done={}
        for n,p in enumerate(s.P):
            down=np.array([-p["du"][2],-p["dv"][2]]);
            if np.hypot(*down)<.4: b=np.array(s.C.get("toward_front",(0,1,0)),float); down=np.array([p["du"]@b,p["dv"]@b])
            a=np.arctan2(down[1],down[0])-np.pi/2; q=np.round(a/(np.pi/2))*np.pi/2; a=q if abs(a-q)<np.radians(9) else a                # turn; nearly straight is straight
            c,z=np.cos(a),np.sin(a); M=np.array([[c,z],[-z,c]])*p["k"]*PXM; b=p["box"]; co=np.array([M@v for v in((b[0],b[1]),(b[2],b[1]),(b[0],b[3]),(b[2],b[3]))]); lo,hi=co.min(0),co.max(0)
            fr=np.array([W,H])-(hi-lo); o=np.where(tile,r.random(2)*[W,H],np.where(fr>0,r.random(2)*np.maximum(fr,0),0))
            if n+1 in cuts: o=np.array(cuts[n+1])*PXM/100
            o=o-lo; A[n+1]=[M[0,0],M[0,1],o[0],M[1,0],M[1,1],o[1]]
        out=np.zeros((N,N,3),np.float32); out[:]=PAT[::7,::7].reshape(-1,3).mean(0); y,x=np.nonzero(s.own); B=A[s.own[y,x]]; acc=0
        fold=(lambda q,n:q%n) if tile else (lambda q,n:np.where((q//n)%2,n-1-q%n,q%n))
        for ox in(-.33,0,.33):
            for oy in(-.33,0,.33):
                u,v=(x+.5+ox)/N,(y+.5+oy)/N; acc=acc+PAT[fold(np.floor(B[:,3]*u+B[:,4]*v+B[:,5]).astype(int),H),fold(np.floor(B[:,0]*u+B[:,1]*v+B[:,2]).astype(int),W)]/9
        out[y,x]=acc; return out
    def make(s,name):
        if name in SOLID: f,w,p,g=SOLID[name]; f=hexa(f)
        else: w,p,g=CAMO[name]; f=s.cloth(name)
        m=s.m; o=(m[...,0]*s.sh[0]**g)[...,None]*f+(m[...,1]*s.sh[1]**g)[...,None]*hexa(w)+(m[...,2]*s.sh[2]**g)[...,None]*hexa(p)+(m[...,3:] if (h:=getattr(s,"hard",None)) is None else (m[...,3]-h)[...,None])*s.rgbn
        if h is not None: o=o+(h*s.hl**.85)[...,None]*hexa(HARD[name])
        t=s.M.get("comp",s.M.get("tint",1))                                                                                   # the game's material multiplies the texture with this color: made up for, except on the kept parts
        if t!=1: o=o/(t+(1-t)*(m[...,3:] if h is None else (m[...,3]-h)[...,None]))
        im=Image.fromarray((np.clip(o,0,1)*255+.5).astype("uint8")).convert("RGB"); im.putalpha(s.alpha); im=gray.after(im) if s.key=='satl' else im; im.save(paths.TEXTURES+f"{s.key}_{name}{s.tag}.png"); print(s.key,name,"mean",(np.clip(o,0,1)[(m[...,0]>.9)&s.real].mean(0)*255).round().tolist())
    def show(s):
        c=np.array([[60,190,70],[220,60,50],[170,90,220],[60,110,240]],np.float32); o=(s.m@c)*(.25+.9*np.clip((s.rgbn.mean(-1)/max(np.percentile(s.rgbn.mean(-1)[s.real],85),.01)),0,1))[...,None]*(.45+.55*s.real[...,None]); Image.fromarray(np.clip(o,0,255).astype("uint8")).resize((1600,1600)).save(paths.RENDERS+f"_{s.key}{s.tag}_stencil.png")
        if s.sh: Image.fromarray(np.clip(sum(s.sh[i]*s.m[...,i] for i in range(3))*120,0,255).astype("uint8")).resize((1600,1600)).save(paths.RENDERS+f"_{s.key}{s.tag}_shading.png")
def spread(b,name,tries=600):
    """Cuts for the cloth panels, biggest first: of many random places the one that shares least with the panels near it on the bag."""
    PAT,PXM,_=sheet(b.cloth_sheet(name)); H,W=PAT.shape[:2]; r=np.random.default_rng(sum(map(ord,b.key+name))+b.M.get("seed",0)); cuts={}; done=[]
    flat=b.own.ravel(); order=np.argsort(flat,kind="stable"); cnt=np.bincount(flat,minlength=len(b.P)+1); st=np.r_[0,np.cumsum(cnt)]; fab=np.bincount(flat,weights=b.m[...,0].ravel(),minlength=len(b.P)+1)
    for n,p in enumerate(b.P):
        if fab[n+1]<400: continue
        i=order[st[n+1]:st[n+2]]; i=i[len(i)//2]; y,x=divmod(int(i),b.own.shape[1])
        down=np.array([-p["du"][2],-p["dv"][2]])
        if np.hypot(*down)<.4: f=np.array(b.C.get("toward_front",(0,1,0)),float); down=np.array([p["du"]@f,p["dv"]@f])
        a=np.arctan2(down[1],down[0])-np.pi/2; q=np.round(a/(np.pi/2))*np.pi/2; a=q if abs(a-q)<np.radians(9) else a
        c,z=np.cos(a),np.sin(a); M=np.array([[c,z],[-z,c]])*p["k"]*PXM; q=p["box"]; co=np.array([M@v for v in((q[0],q[1]),(q[2],q[1]),(q[0],q[3]),(q[2],q[3]))]); s=co.max(0)-co.min(0)
        at=b.V[b.F[p["f"]][:,:,0]].mean((0,1)); fr=np.maximum(np.array([W,H])-s,0); T=r.random((tries,2))*fr; cost=np.zeros(tries)
        for (o2,s2,at2) in done:
            w=np.clip(np.minimum(T+s,o2+s2)-np.maximum(T,o2),0,None).prod(1)/min(s.prod(),s2.prod()); cost+=w*np.exp(-np.linalg.norm(at-at2)/.2)
        o=T[cost.argmin()]; done.append((o,s,at)); cuts[(x/2,y/2)]=tuple(o*100/PXM)
        if s.prod()>(.12*PXM)**2: print("  cut %3d  %.0f x %.0f cm at %.0f, %.0f  shared %.2f%s"%(n,*(s*100/PXM),*(o*100/PXM),cost.min(),"  BIGGER THAN THE SHEET" if (s>[W,H]).any() else ""))
    return cuts
def normal(key,mat=0):
    """The normal map the way Blender wants it, for tools/sheet.py."""
    b=Bag.config(key)["materials"][mat]; t="" if len(Bag.config(key)["materials"])==1 else f"__{mat+1}"
    n=np.array(Image.open(paths.EXPORT+f"{key}/{b['normal']}.png").convert("RGBA")).astype(np.float32)/127.5-1; x,y=n[...,3],n[...,1]; Image.fromarray(((np.stack([x,y,np.sqrt(np.clip(1-x*x-y*y,0,1))],-1)*.5+.5)*255).astype("uint8")).save(paths.RENDERS+f"_{key}{t}_normal.png")
def paint(key,colors):
    """Colors in "spread" (bags.json) get their cuts spread over the sheet, so that neighboring panels never show the same part of it."""
    for mat in range(len(Bag.config(key)["materials"])):
        b=Bag(key,mat); own=b.M.get("cuts",{})
        for c in colors: b.M["cuts"]=spread(b,c) if c in b.spread else own; b.make(c)

"""Pictures of a bag, front and back, rendered with Blender.   sheet.py <bag> <out name> <original|color> ...  -> <work>/renders/<bag>_<out name>.png
An out name that starts with "worn" shows the worn model (config worn=[...]) instead of the dropped one.
Two materials: both textures are laid side by side in one picture and the model gets matching coordinates (the renderer knows only one texture per model).
The "tint" of a config (color of the game's material, multiplied onto the texture) is put on here, so the sheet looks like the game."""
import sys,subprocess,numpy as np
from PIL import Image
import model,bag,paths
Image.MAX_IMAGE_PIXELS=None
O=paths.RENDERS; key,out,*what=sys.argv[1:]; assert key!="trizip","not for the Tri-Zip"
C=bag.Bag.config(key); n=len(C["materials"]); [bag.normal(key,i) for i in range(n)]; obj=paths.EXPORT+f"{key}/{C['worn'][0] if out.startswith('worn') else C['obj']}.obj"
def name(c,i):
    if c=="original": return paths.EXPORT+f"{key}/{C['materials'][i]['texture']}.png"
    return O+f"_{key}"+("" if n==1 else f"__{i+1}")+"_normal.png" if c=="normal" else paths.texture(key,c,i)
def tint(im,i,c):
    t=C["materials"][i].get("tint",1); return im if t==1 or c=="normal" else im.convert("RGB").point(lambda v:int(v*t+.5))
def joined(c):
    if n==1:
        if C["materials"][0].get("tint",1)==1 or c=="normal": return name(c,0)
        p=O+f"_{key}_t_{c}.png"; tint(Image.open(name(c,0)),0,c).save(p); return p
    a=[tint(Image.open(name(c,i)).convert("RGB"),i,c) for i in range(n)]; s=max(q.width for q in a); w=Image.new("RGB",(s*n,s)); [w.paste(q.resize((s,s)),(s*i,0)) for i,q in enumerate(a)]; p=O+f"_{key}_j_{c}.png"; w.save(p,compress_level=1); return p
if n>1:
    L=["g x"]; o=[0,0]
    for i in range(n):
        V,T,F=model.load(obj,C["materials"][i].get("group")); B=T.copy()
        for g in model.islands(T,F):
            u=T[F[g][:,:,1]]; sh=np.floor((u.min((0,1))+u.max((0,1)))/2); q=np.unique(F[g][:,:,1]); B[q]=T[q]-sh
        B[:,0]=(np.clip(B[:,0],.0005,.9995)+i)/n; L+=["v %.6f %.6f %.6f"%tuple(v) for v in V]+["vt %.6f %.6f"%tuple(t) for t in B]+["f "+" ".join(f"{a+1+o[0]}/{b+1+o[1]}" for a,b in f) for f in F]; o[0]+=len(V); o[1]+=len(T)
    obj=O+f"_{key}_{out}_joined.obj"; open(obj,"w",newline="\n").write("\n".join(L)+"\n")
import msvcrt,time
slot=None                                                                             # never more than two renders at a time; the lock goes away with the process
while slot is None:
    for i in(1,2):
        h=open(O+f"_render{i}.lock","a+"); h.seek(0)
        try: msvcrt.locking(h.fileno(),msvcrt.LK_NBLCK,1); slot=h; break
        except OSError: h.close()
    else: time.sleep(2)
r=subprocess.run([paths.BLENDER,"-b","--factory-startup","-P",paths.ROOT+"tools/render_item.py","--",obj,joined("normal"),O+f"{key}_{out}.png",str(C["angle"])]+[joined(c) for c in what],capture_output=True,text=True); print(r.stdout[-300:],r.stderr[-300:])

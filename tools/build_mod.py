"""Step 3. Build the mod "Drip Or Drown - Backpacks": one small bundle per color (our color texture, and the bag's setup) + item list. Only reads the game.
The models and the detail textures are not in it: the bundle points to them in the game's own bundle, which is listed as a dependency in bundles.json.
Output: <work>/pkg
Item IDs come from the item's key ("trizip:black"). Never change a key once a character owns the item, or the item disappears from the character."""
import json,os,hashlib,shutil,UnityPy
from UnityPy.streams import EndianBinaryReader
from UnityPy.files.SerializedFile import FileIdentifier
from UnityPy.enums import TextureFormat as TF
from UnityPy.export.Texture2DConverter import image_to_texture2d
from PIL import Image
import paths
W,OUT,GEAR=paths.WINDOWS,paths.MOD,paths.BAGS
load=lambda p:json.load(open(p,encoding="utf8"))
ITEMS,LOC,MAN=load(paths.DATABASE+"templates/items.json"),load(paths.DATABASE+"locales/global/en.json"),load(W+"Windows.json")
mid=lambda key:hashlib.md5(("DripOrDrown:"+key).encode()).hexdigest()[:24]
def textures(g,col):
    """[(name of the color texture in the bundle, our picture)]"""
    t=GEAR[g]["texture"]; return [(n,paths.texture(g,col,i)) for i,n in enumerate([t] if isinstance(t,str) else t)]

def mips(img):
    out=b""; n=0
    while True:
        b,f=image_to_texture2d(img,TF.BC7); out+=b; n+=1
        if img.width==1 and img.height==1: return out,n,f
        # shrink the color on its own: a plain RGBA resize would be weighted by the shine in alpha
        s=(max(1,img.width//2),max(1,img.height//2)); r,g,b_,a=img.split(); img=Image.merge("RGBA",[c.resize(s,Image.BOX) for c in(r,g,b_,a)])

def refs(x):
    """Every reference to another object inside a typetree."""
    if isinstance(x,dict):
        if "m_PathID" in x and "m_FileID" in x: yield x
        else:
            for v in x.values(): yield from refs(v)
    elif isinstance(x,(list,tuple)):
        for v in x: yield from refs(v)

def bundle(src,key,tex_png,dst):
    """The game's bundle under its own name (Unity refuses two bundles with the same inner name) with our color texture(s). Models and the other textures are taken out; what used them now points to the game's own bundle."""
    e=UnityPy.load(src); b=e.file; old=next(n for n in b.files if not n.endswith(".resS")); new="CAB-"+hashlib.md5(("DripOrDrown:"+key).encode()).hexdigest()
    f=b.files[old]; flags=b.files[old+".resS"].flags; names=[t for t,_ in tex_png]; hit=[]; data=b""
    x=FileIdentifier.__new__(FileIdentifier); x.temp_empty=""; x.guid=b"\0"*16; x.type=0; x.path=f"archive:/{old}/{old}"; f.externals.append(x); ext=len(f.externals)
    trees={o.path_id:(o,o.read_typetree()) for o in e.objects}
    gone={i for i,(o,d) in trees.items() if o.type.name=="Mesh" or (o.type.name=="Texture2D" and d["m_Name"] not in names)}
    for i,(o,d) in trees.items():
        if i in gone: del f.objects[i]; continue
        t=o.type.name; change=False
        for q in refs(d):
            if q["m_FileID"]==0 and q["m_PathID"] in gone: q["m_FileID"]=ext; change=True
        if t=="AssetBundle":
            assert d["m_AssetBundleName"] in src.replace("\\","/"); d["m_Name"]=d["m_AssetBundleName"]=key; assert len(d["m_Container"])==1; change=True
            c=d["m_Container"][0]; d["m_Container"]=[("assets/dripordrown/"+os.path.basename(key).replace(".bundle",".prefab"),c[1])]; d["m_Dependencies"]=list(d["m_Dependencies"])+[old.lower()]
        elif t=="Texture2D":
            q=names.index(d["m_Name"]); hit.append(q); img=Image.open(tex_png[q][1]).convert("RGBA"); tex,n,fmt=mips(img); data+=b"\0"*(-len(data)%16); change=True
            d.update(m_Name=os.path.basename(key)[:-7]+("_d" if len(names)==1 else f"_{q+1}_d"),m_Width=img.width,m_Height=img.height,m_MipCount=n,m_TextureFormat=int(fmt),m_CompleteImageSize=len(tex))
            d["image data"]=b""; d["m_StreamData"].update(path=f"archive:/{new}/{new}.resS",offset=len(data),size=len(tex)); data+=tex
        if change: o.save_typetree(d)
    assert sorted(hit)==list(range(len(names))),(names,hit)
    r=EndianBinaryReader(data); r.flags=flags; f.name=new if hasattr(f,"name") else None
    b.files={new:f,new+".resS":r}; os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,"wb").write(b.save(packer="lz4"))

if __name__=="__main__":
    import sys; quick="all" not in sys.argv      # model files newer than their pictures stay as they are; "all" makes every one again
    shutil.rmtree(OUT+"db" if quick else OUT,ignore_errors=True); os.makedirs(OUT+"db"); man=[]; gear=[]
    for g,x in GEAR.items():
        c=x["clone"]; path=ITEMS[c]["_props"]["Prefab"]["path"]; assert x["cut"] in LOC[c+" Name"]
        for col,label in x["colors"].items():
            i=mid(f"{g}:{col}"); assert i not in ITEMS; key=f"dripordrown/{g}/{g}_{col}.bundle"
            b=OUT+"bundles/"+key; fresh=quick and os.path.exists(b) and os.path.getmtime(b)>max(os.path.getmtime(f) for _,f in textures(g,col))
            if not fresh: bundle(W+path,key,textures(g,col),OUT+"bundles/"+key)
            man.append({"key":key,"dependencyKeys":MAN[path]["Dependencies"]+[path]})
            gear.append({"Id":i,"Original":c,"Cut":x["cut"].strip(),"Put":f"({label})","Label":label,"Bundle":key}); print(i,LOC[c+" Name"].replace(x["cut"],f" ({label})"),"|",os.path.getsize(OUT+"bundles/"+key)//1024,"KB")
    json.dump(gear,open(OUT+"db/gear.json","w",encoding="utf8"),indent=2)      # the server part makes the items from this list
    assert len(man)==len(gear) and all(os.path.exists(OUT+"bundles/"+m["key"]) for m in man)
    json.dump({"manifest":man},open(OUT+"bundles.json","w",encoding="utf8"),indent=2)
    shutil.copy2(paths.DLL,OUT); shutil.copy2(paths.ROOT+"LICENSE",OUT+"/LICENSE.txt")

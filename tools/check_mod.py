"""Step 4. Check every built bundle against the game's original: every object we kept is the same except names and our color texture, and everything we took out is pointed to in the game's own bundle."""
import UnityPy,glob,os,json,sys,numpy as np
from PIL import Image
import build_mod as M
B={m["key"]:m for m in json.load(open(M.OUT+"bundles.json",encoding="utf8"))["manifest"]}; cabs=set(); total=0; orig={}
ser=lambda e:next((n,f) for n,f in e.file.files.items() if not n.endswith("resS"))
for f in sorted(glob.glob(M.OUT+"bundles/**/*.bundle",recursive=True)):
    key=os.path.relpath(f,M.OUT+"bundles").replace("\\","/"); g=os.path.basename(os.path.dirname(f))
    if g not in M.GEAR: continue      # more_bags
    col=os.path.basename(f)[len(g)+1:-7]; path=M.ITEMS[M.GEAR[g]["clone"]]["_props"]["Prefab"]["path"]; total+=os.path.getsize(f)
    if g not in orig:
        e=UnityPy.load(M.W+path); orig={g:(ser(e)[0],[x.path for x in ser(e)[1].externals],{o.path_id:(o.type.name,o.read_typetree()) for o in e.objects})}
    cab,ex,A=orig[g]; b=UnityPy.load(f); n,s=ser(b); assert n not in cabs; cabs.add(n); O={o.path_id:o for o in b.objects}; x2=[x.path for x in s.externals]
    assert x2==ex+[f"archive:/{cab}/{cab}"],x2; assert path in B[key]["dependencyKeys"]; names=[t for t,_ in M.textures(g,col)]; E=len(x2)
    gone=set(A)-set(O); assert set(O)<=set(A) and all(A[i][0]=="Mesh" or (A[i][0]=="Texture2D" and A[i][1]["m_Name"] not in names) for i in gone); pointed=set(); tex=[]
    for i,o in O.items():
        t,a=A[i]; d=o.read_typetree(); assert o.type.name==t
        for q in M.refs(d):
            if q["m_FileID"]==E: assert q["m_PathID"] in gone; pointed.add(q["m_PathID"]); q["m_FileID"]=0
            elif q["m_FileID"]==0 and q["m_PathID"]: assert q["m_PathID"] in O,(t,q)
        if t=="Texture2D":
            src=Image.open(M.textures(g,col)[names.index(a["m_Name"])][1]).convert("RGBA"); df=np.abs(np.array(o.read().image).astype(int)-np.array(src).astype(int)); tex.append("color %.2f shine %.2f"%(df[...,:3].mean(),df[...,3].mean())); continue
        diff=[k for k in a if a[k]!=d[k]]; assert not diff or (t=="AssetBundle" and set(diff)<={"m_Name","m_AssetBundleName","m_Container","m_Dependencies"}),(t,diff)
    assert pointed==gone,(gone-pointed); print(key,len(O),"kept,",len(gone),"from the game, error",tex,os.path.getsize(f)//1024,"KB")
assert len(cabs)==sum(k.split("/")[1] in M.GEAR for k in B); print("ALL OK",len(cabs),"bundles, total %.2f GB"%(total/1e9))

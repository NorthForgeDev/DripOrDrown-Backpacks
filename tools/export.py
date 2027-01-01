"""Step 1. Take the models and textures of the original bags out of your own SPT installation (only reads it).   export.py [bag ...]"""
import os,sys,json,UnityPy
import paths
ITEMS=json.load(open(paths.DATABASE+"templates/items.json",encoding="utf8"))
for key in sys.argv[1:] or paths.BAGS:
    out=paths.EXPORT+key+"/"; os.makedirs(out,exist_ok=True); n=0
    for o in UnityPy.load(paths.WINDOWS+ITEMS[paths.BAGS[key]["clone"]]["_props"]["Prefab"]["path"]).objects:
        if o.type.name=="Texture2D": x=o.read(); x.image.save(f"{out}{x.m_Name}.png"); n+=1
        elif o.type.name=="Mesh":
            x=o.read(); s=x.export()
            if isinstance(s,str): open(f"{out}{x.m_Name}.obj","w",newline="\n").write(s); n+=1
    print(key,n,"files")

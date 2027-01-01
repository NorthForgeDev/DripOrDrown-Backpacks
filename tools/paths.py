"""Where things are. Copy local.example.json to local.json and put your own folders in it."""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\","/")+"/"
_f=ROOT+"local.json"
if not os.path.exists(_f): raise SystemExit("local.json is missing: copy local.example.json to local.json and fill in your folders")
_c=json.load(open(_f,encoding="utf8")); _d=lambda k:_c[k].replace("\\","/").rstrip("/")+"/"
SPT=_d("spt")                                                    # the SPT installation; only read, never changed
WORK=_d("work")                                                  # everything that is made: exports of the game's bags, textures, renders, the finished mod
WINDOWS=SPT+"EscapeFromTarkov_Data/StreamingAssets/Windows/"; DATABASE=SPT+"SPT_Runtime/SPT_Data/database/"
EXPORT,TEXTURES,RENDERS=WORK+"export/",WORK+"textures/",WORK+"renders/"
MOD=WORK+"pkg/SPT_Runtime/user/mods/DripOrDrownBackpacks/"; DLL=WORK+"bin/DripOrDrownBackpacks.dll"
BLENDER=_c.get("blender","blender")
BAGS=json.load(open(ROOT+"bags/bags.json",encoding="utf8"))      # which game item, which texture, which colors
def texture(key,color,i=0): return TEXTURES+f"{key}_{color}"+("" if isinstance(BAGS[key]["texture"],str) else f"__{i+1}")+".png"
for d in(EXPORT,TEXTURES,RENDERS): os.makedirs(d,exist_ok=True)

"""Step 2. Paint the color textures.   textures.py            -> every color of every bag that is not there yet
                                    textures.py all        -> all of them again
                                    textures.py <bag> [color ...]"""
import os,sys
import paths
a=sys.argv[1:]; again=a==["all"]; jobs={a[0]:a[1:] or list(paths.BAGS[a[0]]["colors"])} if a and not again else {k:[c for c in b["colors"] if again or not os.path.exists(paths.texture(k,c))] for k,b in paths.BAGS.items()}
for key,colors in jobs.items():
    if not colors: continue
    if key=="trizip": import trizip as painter
    else: import bag as painter
    painter.paint(key,colors); print("painted",key,colors,flush=True)

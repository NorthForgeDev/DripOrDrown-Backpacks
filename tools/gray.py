"""No blue on the SATL. Lid and tape black, bottle gray. after(image) is the last step for a finished color texture (RGBA); the shine in alpha stays as it is."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
def after(im):
    N=im.width; a=np.array(im.convert("RGB")).astype(np.float32); hi=np.maximum(a[...,0],a[...,1]); lum=a@np.array([.3,.59,.11],np.float32)
    t=np.clip((a[...,2]-hi*1.06-1)/8,0,1); t=np.array(Image.fromarray((t*255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255       # everything blue, a little past its edge
    dark=np.clip(lum*.42+8,0,62)[...,None]*np.array([1,1,1.01],np.float32); o=a*(1-t[...,None])+dark*t[...,None]
    m=Image.new("L",(N,N)); k=N/1400; ImageDraw.Draw(m).rectangle([966*k,160*k,1086*k,456*k],fill=255); w=(np.array(m)>0)*np.clip((lum-52)/25,0,1)*(np.abs(a[...,0]-a[...,2])<26)                     # the white body of the bottle
    body=(lum*.46)[...,None]*np.array([.98,1,1.02],np.float32); o=o*(1-w[...,None])+body*w[...,None]; r=Image.fromarray(np.clip(o+.5,0,255).astype("uint8")); r.putalpha(im.getchannel("A")); return r

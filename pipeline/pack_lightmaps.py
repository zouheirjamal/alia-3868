"""Float lightmaps (npy from build_interior.py) -> 8-bit sRGB JPG + lightmaps.json (scale to recover linear values)."""
import numpy as np, json
from PIL import Image
import sys
# usage: pack_lightmaps.py [folder with lm_shell.npy / lm_furn.npy]   (default: the Block B simplex)
INT=(sys.argv[1].rstrip('/')+'/') if len(sys.argv)>1 else '/home/user/alia/out/interior/'; meta={}
from scipy import ndimage as ndi
def denoise(a,sig=1.6):
    """Bake output is not denoised: median (fireflies) then mask-normalised gaussian so islands do not bleed into empty texels."""
    m=(a.sum(2)>1e-6).astype(np.float32); out=np.empty_like(a)
    w=ndi.gaussian_filter(m,sig)+1e-6
    for c in range(3):
        ch=ndi.median_filter(a[...,c],size=3); out[...,c]=ndi.gaussian_filter(ch*m,sig)/w
    return out*(w>0.02)[...,None]

def enc(v): return np.where(v<=0.0031308,v*12.92,1.055*np.power(np.clip(v,1e-8,1),1/2.4)-0.055)
sh=np.load(INT+'lm_shell.npy'); lit=sh[sh.sum(2)>1e-5]
K=float(np.percentile(lit,99.7)); print('shell p50',np.percentile(lit,50),'p95',np.percentile(lit,95),'p99.7',K,'max',lit.max())
# walls/ceilings are large flat areas: smooth the low-frequency bake noise harder there
for name,group in (('lm_shell','shell'),('lm_furn','furn')):
    a=denoise(np.load(INT+name+'.npy'),3.5 if group=='shell' else 1.6); img=(enc(np.clip(a/K,0,1))*255+0.5).astype(np.uint8)
    Image.fromarray(img).save(INT+name+'.jpg',quality=93,subsampling=0); meta[group]={'file':name+'.jpg','scale':K}
import os
if os.path.exists(INT+'props_scale.json'): meta['props']=json.load(open(INT+'props_scale.json'))   # per-vertex bake scale written by build_interior.py
json.dump(meta,open(INT+'lightmaps.json','w')); print(meta)
